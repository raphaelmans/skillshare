#!/usr/bin/env python3
"""Inventory unstructured agent-facing text in a repository.

Discovers root/nested instruction files, editor rules, project skills,
standards/architecture/spec docs, and local files pointed to from always-loaded
instructions. Reports exact byte sizes, always-loaded vs on-demand split,
symlink/content deduplication, and estimated tokens.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".cache",
    "coverage",
    "target",
    "vendor",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".terraform",
    ".Trash",
    ".trash",
}

INSTRUCTION_FILENAMES = {
    "agents.md",
    "claude.md",
    "claude.local.md",
    "gemini.md",
    "copilot.md",
    "codex.md",
}

EDITOR_RULE_FILES = {
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
    ".github/copilot-instructions.md",
}

EDITOR_RULE_DIR_PREFIXES = (
    ".cursor/rules/",
    ".windsurf/rules/",
    ".clinerules/",
    ".roo/rules/",
    ".kilocode/rules/",
    ".github/instructions/",
)

SKILL_DIR_PREFIXES = (
    ".claude/skills/",
    ".agents/skills/",
    ".codex/skills/",
    ".skillshare/skills/",
    ".cursor/skills/",
    ".gemini/skills/",
    ".github/skills/",
    "skills/",
)

STANDARDS_DOC_NAMES = {
    "coding_standards.md",
    "conventions.md",
    "contributing.md",
    "styleguide.md",
    "style_guide.md",
    "code_style.md",
}

ARCH_SPEC_ROOT_NAMES = {
    "architecture.md",
    "design.md",
    "verification.md",
    "deployment.md",
    "glossary.md",
    "system.md",
    "playbook.md",
    "development.md",
    "testing.md",
    "spec.md",
    "mvp.md",
}

ARCH_SPEC_DIR_NAMES = {
    "docs",
    "doc",
    "specs",
    "spec",
    "adr",
    "adrs",
    "rfcs",
    "rfc",
    "architecture",
    "prompts",
    ".prompts",
}

TEXT_EXTENSIONS = {".md", ".mdx", ".mdc", ".txt", ".prompt", ".instructions"}

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
BACKTICK_PATH_RE = re.compile(
    r"`([A-Za-z0-9_./-]+\.(?:md|mdx|mdc|txt|prompt|instructions))`"
)


@dataclass
class InventoryEntry:
    path: str
    category: str
    load_mode: str
    bytes: int
    always_loaded_bytes: int
    on_demand_bytes: int
    lines: int
    est_tokens: int
    symlink_to: str | None = None
    duplicate_of: str | None = None
    notes: list[str] = field(default_factory=list)


def list_repo_files(repo: Path) -> list[str]:
    """List repo-relative POSIX paths, honoring .gitignore when inside git."""
    try:
        proc = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=repo,
            capture_output=True,
            check=True,
        )
        raw = proc.stdout.decode("utf-8", errors="surrogateescape")
        return sorted({p for p in raw.split("\0") if p})
    except (subprocess.CalledProcessError, FileNotFoundError):
        results: list[str] = []
        for root, dirs, files in os.walk(repo):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            root_path = Path(root)
            for name in files:
                results.append((root_path / name).relative_to(repo).as_posix())
        return sorted(results)


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse flat YAML frontmatter keys without external dependencies."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    parsed: dict[str, str] = {}
    current_key: str | None = None
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_key, current_lines
        if current_key is not None:
            parsed[current_key] = "\n".join(current_lines).strip().strip("\"'")
            current_key = None
            current_lines = []

    for line in match.group(1).splitlines():
        key_match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if key_match and not line.startswith((" ", "\t")):
            flush()
            current_key = key_match.group(1).strip()
            val = key_match.group(2).strip()
            current_lines = [] if val in ("|", ">", "|-", ">-") else [val]
        elif current_key is not None and (line.startswith((" ", "\t")) or line == ""):
            current_lines.append(line.strip())
    flush()
    return parsed


def read_openai_yaml_implicit(skill_dir: Path) -> bool | None:
    """Return False if agents/openai.yaml sets allow_implicit_invocation: false."""
    yaml_path = skill_dir / "agents" / "openai.yaml"
    if not yaml_path.is_file():
        return None
    try:
        content = yaml_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    m = re.search(r"allow_implicit_invocation\s*:\s*(true|false)", content, re.I)
    return None if not m else m.group(1).lower() == "true"


def find_skill_roots(rel_paths: list[str]) -> set[str]:
    """Find repo-relative parent directories of all SKILL.md files."""
    roots: set[str] = set()
    for p in rel_paths:
        if p.lower().endswith("/skill.md") or p.lower() == "skill.md":
            parent = p.rsplit("/", 1)[0] if "/" in p else ""
            if parent:
                roots.add(parent)
    return roots


def _enclosing_skill_root(rel: str, skill_roots: set[str]) -> str | None:
    """Return the enclosing skill root for rel in O(path_depth), or None."""
    if not skill_roots:
        return None
    idx = rel.rfind("/")
    while idx != -1:
        parent = rel[:idx]
        if parent in skill_roots:
            return parent
        idx = rel.rfind("/", 0, idx)
    return None


def classify_path(
    rel: str,
    skill_roots: set[str],
    include_readme: bool = False,
) -> tuple[str, str] | None:
    """Return (category, default_load_mode) if rel is agent-facing text, else None."""
    low = rel.lower()
    slash_idx = low.rfind("/")
    name_low = low[slash_idx + 1 :] if slash_idx != -1 else low
    dot_idx = name_low.rfind(".")
    suffix_low = name_low[dot_idx:] if dot_idx > 0 else ""

    # Fast up-front filter: reject non-text source/binary/config paths cheaply
    is_skill_manifest = low.endswith("/agents/openai.yaml") or low == "agents/openai.yaml"
    if (
        suffix_low not in TEXT_EXTENSIONS
        and low not in EDITOR_RULE_FILES
        and not is_skill_manifest
        and not (suffix_low == "" and low.startswith(EDITOR_RULE_DIR_PREFIXES))
    ):
        return None

    if name_low in INSTRUCTION_FILENAMES:
        return (
            ("root-instruction", "always-loaded")
            if slash_idx == -1
            else ("nested-instruction", "glob-scoped")
        )

    if low in EDITOR_RULE_FILES:
        return ("editor-rule", "always-loaded")

    if low.startswith(EDITOR_RULE_DIR_PREFIXES):
        return ("editor-rule", "glob-scoped")

    if name_low == "skill.md":
        return ("skill-entry", "metadata-always+body-ondemand")

    skill_root = _enclosing_skill_root(rel, skill_roots)
    if skill_root is not None:
        sub = rel[len(skill_root) + 1 :]
        if sub.startswith(("scripts/", "assets/")):
            return None
        if suffix_low in TEXT_EXTENSIONS or sub == "agents/openai.yaml":
            return ("skill-resource", "on-demand")
        return None

    if low.startswith(SKILL_DIR_PREFIXES):
        if suffix_low in TEXT_EXTENSIONS or is_skill_manifest:
            return ("skill-resource", "on-demand")
        return None

    if is_skill_manifest:
        return None

    if name_low in STANDARDS_DOC_NAMES:
        return ("standards-doc", "on-demand")

    if slash_idx == -1 and name_low in ARCH_SPEC_ROOT_NAMES:
        return ("arch-spec-doc", "on-demand")

    if include_readme and name_low == "readme.md":
        return ("readme-doc", "on-demand")

    if slash_idx != -1:
        dir_parts = low[:slash_idx].split("/")
        if any(part in ARCH_SPEC_DIR_NAMES for part in dir_parts):
            return ("arch-spec-doc", "on-demand")

    return None


def extract_pointed_paths(repo: Path, source_rel: str, text: str) -> list[str]:
    """Find local markdown/text paths referenced from an instruction file."""
    base_dir = (repo / source_rel).parent
    found: list[str] = []
    candidates = dict.fromkeys(MD_LINK_RE.findall(text) + BACKTICK_PATH_RE.findall(text))
    for raw in candidates:
        if "://" in raw or raw.startswith(("mailto:", "#", "~", "/")):
            continue
        dot_idx = raw.rfind(".")
        if dot_idx <= 0 or raw[dot_idx:].lower() not in TEXT_EXTENSIONS:
            continue
        cleaned = raw.lstrip("./")
        for candidate_path in (base_dir / raw, repo / cleaned):
            try:
                resolved = candidate_path.resolve()
                rel = resolved.relative_to(repo).as_posix()
            except (OSError, ValueError):
                continue
            if resolved.is_file():
                found.append(rel)
                break
    return sorted(set(found))


def build_inventory(repo: Path, include_readme: bool = False) -> dict:
    repo = repo.resolve()
    rel_paths = list_repo_files(repo)
    skill_roots = find_skill_roots(rel_paths)

    classified: dict[str, tuple[str, str]] = {}
    for rel in rel_paths:
        res = classify_path(rel, skill_roots, include_readme)
        if res is not None:
            classified[rel] = res

    # Discover docs pointed to by always-loaded instructions (cache raw bytes to avoid double reads)
    pointed_by: dict[str, list[str]] = {}
    cached_bytes: dict[str, bytes] = {}
    for rel, (_cat, load_mode) in list(classified.items()):
        if load_mode != "always-loaded":
            continue
        full = repo / rel
        if full.is_symlink() or not full.is_file():
            continue
        try:
            raw = full.read_bytes()
        except OSError:
            continue
        cached_bytes[rel] = raw
        text = raw.decode("utf-8", errors="replace")
        for target in extract_pointed_paths(repo, rel, text):
            pointed_by.setdefault(target, []).append(rel)
            if target not in classified:
                classified[target] = ("pointed-doc", "on-demand")

    entries: list[InventoryEntry] = []
    seen_hashes: dict[str, str] = {}

    for rel in sorted(classified.keys()):
        cat, load_mode = classified[rel]
        full = repo / rel
        if not full.exists() and not full.is_symlink():
            continue

        notes: list[str] = []
        if rel in pointed_by:
            sources = ", ".join(sorted(set(pointed_by[rel])))
            notes.append(f"pointed-by: {sources}")

        if full.is_symlink():
            try:
                symlink_to = full.resolve().relative_to(repo).as_posix()
            except (OSError, ValueError):
                symlink_to = os.readlink(full)
            notes.append(f"symlink -> {symlink_to}")
            entries.append(
                InventoryEntry(
                    path=rel,
                    category=cat,
                    load_mode="symlink-alias",
                    bytes=0,
                    always_loaded_bytes=0,
                    on_demand_bytes=0,
                    lines=0,
                    est_tokens=0,
                    symlink_to=symlink_to,
                    notes=notes,
                )
            )
            continue

        raw_bytes = cached_bytes.get(rel)
        if raw_bytes is None:
            try:
                raw_bytes = full.read_bytes()
            except OSError:
                continue

        size = len(raw_bytes)
        text = raw_bytes.decode("utf-8", errors="replace")
        lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        digest = hashlib.sha256(raw_bytes).hexdigest()
        duplicate_of: str | None = None
        if digest in seen_hashes:
            duplicate_of = seen_hashes[digest]
            notes.append(f"exact-duplicate-of: {duplicate_of}")
        else:
            seen_hashes[digest] = rel

        fm = parse_frontmatter(text)
        always_bytes = 0
        on_demand_bytes = size

        if cat == "editor-rule" and load_mode == "glob-scoped":
            always_apply = fm.get("alwaysApply", "").lower()
            globs = fm.get("globs") or fm.get("applyTo") or ""
            if always_apply == "true":
                load_mode = "always-loaded"
                notes.append("alwaysApply: true")
            elif globs:
                notes.append(f"globs: {globs}")
            elif rel.endswith(".mdc"):
                load_mode = "on-demand"
                notes.append("agent-requested (no alwaysApply/globs)")

        if cat == "skill-entry":
            disabled = fm.get("disable-model-invocation", "").lower() == "true"
            implicit_yaml = read_openai_yaml_implicit(full.parent)
            if disabled or implicit_yaml is False:
                load_mode = "on-demand"
                notes.append("user-invoked only (0 always-loaded)")
            else:
                meta_text = f"{fm.get('name', '')}: {fm.get('description', '')}".strip()
                always_bytes = len(meta_text.encode("utf-8"))
                on_demand_bytes = max(0, size - always_bytes)
        elif load_mode == "always-loaded":
            always_bytes = size
            on_demand_bytes = 0

        entries.append(
            InventoryEntry(
                path=rel,
                category=cat,
                load_mode=load_mode,
                bytes=size,
                always_loaded_bytes=always_bytes,
                on_demand_bytes=on_demand_bytes,
                lines=lines,
                est_tokens=round(size / 4),
                duplicate_of=duplicate_of,
                notes=notes,
            )
        )

    priority = {
        "always-loaded": 0,
        "metadata-always+body-ondemand": 1,
        "glob-scoped": 2,
        "on-demand": 3,
        "symlink-alias": 4,
    }
    entries.sort(key=lambda e: (priority.get(e.load_mode, 9), -e.bytes, e.path))

    unique_entries = [
        e for e in entries if e.symlink_to is None and e.duplicate_of is None
    ]
    total_bytes = sum(e.bytes for e in unique_entries)
    always_total = sum(e.always_loaded_bytes for e in unique_entries)
    on_demand_total = sum(e.on_demand_bytes for e in unique_entries)

    return {
        "repo": str(repo),
        "summary": {
            "total_files": len(entries),
            "unique_files": len(unique_entries),
            "symlink_aliases": sum(1 for e in entries if e.symlink_to is not None),
            "exact_duplicates": sum(1 for e in entries if e.duplicate_of is not None),
            "total_bytes": total_bytes,
            "always_loaded_bytes": always_total,
            "on_demand_bytes": on_demand_total,
            "est_total_tokens": round(total_bytes / 4),
            "est_always_loaded_tokens": round(always_total / 4),
        },
        "files": [asdict(e) for e in entries],
    }


def render_markdown(data: dict) -> str:
    s = data["summary"]
    out = [
        f"# Agent-Facing Text Inventory (`{data['repo']}`)",
        "",
        f"- **Unique files:** {s['unique_files']} (total discovered: {s['total_files']}, symlinks: {s['symlink_aliases']}, exact duplicates: {s['exact_duplicates']})",
        f"- **Total unique size:** {s['total_bytes']:,} bytes (~{s['est_total_tokens']:,} tokens)",
        f"- **Always-loaded:** {s['always_loaded_bytes']:,} bytes (~{s['est_always_loaded_tokens']:,} tokens)",
        f"- **On-demand / glob-scoped:** {s['on_demand_bytes']:,} bytes (~{round(s['on_demand_bytes'] / 4):,} tokens)",
        "",
        "| Path | Category | Load mode | Bytes | Always bytes | Lines | Notes |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for f in data["files"]:
        notes = "; ".join(f["notes"])
        out.append(
            f"| `{f['path']}` | {f['category']} | {f['load_mode']} | "
            f"{f['bytes']:,} | {f['always_loaded_bytes']:,} | {f['lines']:,} | {notes} |"
        )
    if not data["files"]:
        out.append("| *(none found)* | - | - | 0 | 0 | 0 | - |")
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inventory unstructured agent-facing text in a repository."
    )
    parser.add_argument(
        "repo",
        nargs="?",
        default=".",
        help="Path to repository root (default: current directory).",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Primary output format (default: markdown).",
    )
    parser.add_argument(
        "--include-readme",
        action="store_true",
        help="Also include README.md files.",
    )
    parser.add_argument(
        "--out",
        help="Optional file path to write primary output instead of stdout.",
    )
    parser.add_argument(
        "--json-out",
        help="Optional file path to also write JSON output in the same pass.",
    )
    args = parser.parse_args()

    repo = Path(args.repo)
    if not repo.is_dir():
        print(f"Error: directory not found: {repo}", file=sys.stderr)
        return 1

    data = build_inventory(repo, include_readme=args.include_readme)
    json_str = json.dumps(data, indent=2) + "\n"
    rendered = json_str if args.format == "json" else render_markdown(data)

    if args.json_out:
        Path(args.json_out).write_text(json_str, encoding="utf-8")

    if args.out:
        Path(args.out).write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
