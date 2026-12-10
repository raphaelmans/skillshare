#!/usr/bin/env python3
"""Deterministic harness for blinded ablation evals of agent-facing repo text.

Subcommands:
  snapshot           Verify ONLY declared text differs across conditions A/B/C and
                     materialize each condition as a standalone single-commit git repo.
  prepare            Seal eval-plan.json and copy isolated, neutrally named run repos.
  audit-transcripts  Stream transcripts for opened vs passive/never-opened files and leaks.
  blind              Build stripped, randomized judge bundles + sealed unblinding key.
  score              Unblind grades + probes and enforce the pre-registered prune rule.
  cleanup            Remove temporary run directories (or the entire scratch dir).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import secrets
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Reuse inventory_agent_text.py from the sibling scripts/ directory as single source of truth.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import inventory_agent_text as inv_mod  # noqa: E402

FIXED_GIT_ENV = {
    "GIT_AUTHOR_NAME": "Snapshot",
    "GIT_AUTHOR_EMAIL": "snapshot@example.invalid",
    "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
    "GIT_COMMITTER_NAME": "Snapshot",
    "GIT_COMMITTER_EMAIL": "snapshot@example.invalid",
    "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
}

MAX_INLINE_DIFF_BYTES = 512 * 1024

READ_TOOL_NAMES = {
    "read",
    "read_file",
    "view_file",
    "view_file_outline",
    "view_code_item",
    "open",
    "cat",
    "grep",
    "grep_search",
    "find_by_name",
    "glob",
    "search",
    "skill",
    "load_skill",
}

SHELL_TOOL_NAMES = {
    "bash",
    "run_command",
    "exec_command",
    "shell",
    "terminal",
    "cmd",
}

PATH_ARG_KEYS = {
    "path",
    "file_path",
    "filepath",
    "file",
    "target_file",
    "absolute_path",
    "directory",
    "dir",
    "search_path",
    "paths",
    "files",
    "skill",
}

CMD_ARG_KEYS = {"command", "cmd", "commandline", "script"}

SHELL_READ_CMD_RE = re.compile(
    r"\b(?:cat|head|tail|sed|awk|less|more|bat|rg|grep|ag|fd|find|wc|python3?|node)\b"
)
TEXT_FALLBACK_RE = re.compile(
    r"\b(?:"
    + "|".join(sorted(re.escape(n) for n in (READ_TOOL_NAMES | SHELL_TOOL_NAMES)))
    + r")\b|\$\s",
    re.I,
)
SIBLING_RUN_RE = re.compile(r"\brun-\d+\b")
INDEX_HASH_RE = re.compile(
    r"^index [0-9a-f]+\.\.[0-9a-f]+(?: \d+)?$", re.M
)


@dataclass
class ToolCall:
    name: str
    paths: list[str] = field(default_factory=list)
    commands: list[str] = field(default_factory=list)


def capture_path_aliases(raw: str | Path) -> tuple[Path, list[str]]:
    """Return (canonical_path, deduplicated [logical, canonical] aliases)."""
    logical = os.path.abspath(os.fspath(raw))
    canonical = Path(raw).resolve()
    aliases = list(dict.fromkeys([logical, str(canonical)]))
    aliases.sort(key=len, reverse=True)
    return canonical, aliases


def global_agent_roots() -> list[Path]:
    home = Path.home().resolve()
    return [
        home / ".claude",
        home / ".agents",
        home / ".codex",
        home / ".gemini",
        home / ".cursor",
        home / ".config" / "skillshare",
    ]


def run_git(
    cwd: Path,
    args: list[str],
    *,
    env_extra: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    env = None
    if env_extra:
        env = os.environ.copy()
        env.update(env_extra)
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        check=check,
    )


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_allowed_paths(path: Path) -> set[str]:
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return set()
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        if isinstance(data, dict) and "files" in data:
            return {
                f["path"]
                for f in data["files"]
                if isinstance(f, dict) and "path" in f
            }
        if isinstance(data, list):
            return {str(x) for x in data}
        raise ValueError(f"Unrecognized JSON structure in {path}")
    return {
        line.strip()
        for line in raw.splitlines()
        if line.strip() and not line.strip().startswith("#")
    }


def materialize_standalone_repo(
    source_repo: Path,
    source_git_dir: Path,
    tree_sha: str,
    dest: Path,
) -> str:
    """Export tree_sha into a standalone single-commit git repo at dest."""
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    fd, tmp_index = tempfile.mkstemp(prefix="ablation-idx-")
    os.close(fd)
    os.unlink(tmp_index)  # git read-tree creates a fresh index file
    try:
        idx_env = {"GIT_INDEX_FILE": tmp_index}
        run_git(
            source_repo,
            ["--git-dir", str(source_git_dir), "read-tree", tree_sha],
            env_extra=idx_env,
        )
        run_git(
            source_repo,
            [
                "--git-dir",
                str(source_git_dir),
                "--work-tree",
                str(dest),
                "checkout-index",
                "-a",
                "-f",
            ],
            env_extra=idx_env,
        )
    finally:
        if os.path.exists(tmp_index):
            os.unlink(tmp_index)

    # Remove any nested .git metadata if somehow present, then initialize fresh repo
    run_git(dest, ["init", "-q", "-b", "main"])
    run_git(dest, ["add", "-A", "-f"])
    run_git(
        dest,
        ["commit", "-q", "--allow-empty", "-m", "Baseline snapshot"],
        env_extra=FIXED_GIT_ENV,
    )
    return run_git(dest, ["rev-parse", "HEAD"]).stdout.strip()


def cmd_snapshot(args: argparse.Namespace) -> int:
    repo, repo_aliases = capture_path_aliases(args.repo)
    run_dir, run_dir_aliases = capture_path_aliases(args.run_dir)
    sealed_dir = run_dir / "sealed"
    sealed_dir.mkdir(parents=True, exist_ok=True)

    conditions: dict[str, str] = {}
    for spec in args.condition:
        if "=" not in spec:
            print(f"Error: --condition must be NAME=REF, got '{spec}'", file=sys.stderr)
            return 1
        name, ref = spec.split("=", 1)
        name, ref = name.strip(), ref.strip()
        if not name or not ref:
            print(f"Error: invalid --condition '{spec}'", file=sys.stderr)
            return 1
        conditions[name] = ref

    if len(conditions) < 2:
        print("Error: supply at least 2 --condition NAME=REF entries.", file=sys.stderr)
        return 1

    git_dir_proc = run_git(repo, ["rev-parse", "--absolute-git-dir"], check=False)
    if git_dir_proc.returncode != 0:
        print(f"Error: not a git repository: {repo}", file=sys.stderr)
        return 1
    source_git_dir = Path(git_dir_proc.stdout.strip())

    trees: dict[str, str] = {}
    for name, ref in conditions.items():
        proc = run_git(repo, ["rev-parse", f"{ref}^{{tree}}"], check=False)
        if proc.returncode != 0:
            print(
                f"Error: cannot resolve git ref '{ref}' for condition {name}: {proc.stderr.strip()}",
                file=sys.stderr,
            )
            return 1
        trees[name] = proc.stdout.strip()

    cond_names = list(conditions.keys())
    differing_paths: set[str] = set()
    identical_pairs: list[tuple[str, str]] = []
    for i, c1 in enumerate(cond_names):
        for c2 in cond_names[i + 1 :]:
            proc = run_git(repo, ["diff", "--name-only", trees[c1], trees[c2]])
            paths = [p for p in proc.stdout.splitlines() if p.strip()]
            if not paths:
                identical_pairs.append((c1, c2))
            differing_paths.update(paths)

    if identical_pairs and not args.allow_identical:
        pairs_str = ", ".join(f"{a}=={b}" for a, b in identical_pairs)
        print(
            f"Error: conditions have identical trees ({pairs_str}). "
            "Pass --allow-identical only if intentional.",
            file=sys.stderr,
        )
        return 1

    explicit_allowed: set[str] = set(args.allow_path or [])
    if args.allowed_paths:
        explicit_allowed.update(load_allowed_paths(Path(args.allowed_paths)))

    # Reuse inventory_agent_text.classify_path as single source of truth when no allowlist file is supplied
    diff_skill_roots = inv_mod.find_skill_roots(list(differing_paths))
    disallowed: list[str] = []
    for rel in sorted(differing_paths):
        if args.allowed_paths:
            if rel not in explicit_allowed:
                disallowed.append(rel)
        else:
            if rel not in explicit_allowed and inv_mod.classify_path(
                rel, diff_skill_roots, include_readme=True
            ) is None:
                disallowed.append(rel)

    if disallowed:
        print(
            "Error: non-text or undeclared files differ across conditions! "
            "Conditions MUST differ ONLY in the text under test:",
            file=sys.stderr,
        )
        for p in disallowed:
            print(f"  - {p}", file=sys.stderr)
        return 1

    repos_root = sealed_dir / "repos"
    repos_root.mkdir(parents=True, exist_ok=True)

    snapshot_entries: dict[str, Any] = {}
    for name in cond_names:
        dest = repos_root / name
        base_sha = materialize_standalone_repo(
            repo, source_git_dir, trees[name], dest
        )
        inv_data = inv_mod.build_inventory(dest, include_readme=False)
        inv_by_path = {f["path"]: f for f in inv_data["files"]}

        files_present: dict[str, dict[str, Any]] = {}
        diff_text_bytes = 0
        for rel, meta in inv_by_path.items():
            files_present[rel] = {
                "bytes": meta["bytes"],
                "load_mode": meta["load_mode"],
                "symlink_to": meta["symlink_to"],
                "duplicate_of": meta["duplicate_of"],
            }
            if rel in differing_paths and meta["symlink_to"] is None and meta["duplicate_of"] is None:
                diff_text_bytes += int(meta["bytes"])

        # Include any explicit differing paths outside default inventory categories
        for rel in sorted(differing_paths):
            if rel in files_present:
                continue
            full = dest / rel
            if full.exists() or full.is_symlink():
                is_sym = full.is_symlink()
                sz = 0 if is_sym else full.stat().st_size
                files_present[rel] = {
                    "bytes": sz,
                    "load_mode": "symlink-alias" if is_sym else "on-demand",
                    "symlink_to": os.readlink(full) if is_sym else None,
                    "duplicate_of": None,
                }
                diff_text_bytes += sz

        snapshot_entries[name] = {
            "source_ref": conditions[name],
            "tree_sha": trees[name],
            "base_sha": base_sha,
            "repo_path": str(dest),
            "diff_text_bytes": diff_text_bytes,
            "tracked_text_bytes": inv_data["summary"]["total_bytes"],
            "always_loaded_bytes": inv_data["summary"]["always_loaded_bytes"],
            "on_demand_bytes": inv_data["summary"]["on_demand_bytes"],
            "files_present": files_present,
        }

    out_data = {
        "repo": str(repo),
        "repo_aliases": repo_aliases,
        "run_dir": str(run_dir),
        "run_dir_aliases": run_dir_aliases,
        "differing_paths": sorted(differing_paths),
        "conditions": snapshot_entries,
    }
    save_json(sealed_dir / "snapshots.json", out_data)

    print(
        f"Materialized {len(cond_names)} standalone single-commit condition repos in {repos_root}"
    )
    print(f"Verified ONLY {len(differing_paths)} text path(s) differ across conditions:")
    for name in cond_names:
        info = snapshot_entries[name]
        print(
            f"  - {name}: sha={info['base_sha'][:10]} "
            f"diff_text_bytes={info['diff_text_bytes']:,} "
            f"always_loaded={info['always_loaded_bytes']:,} "
            f"on_demand={info['on_demand_bytes']:,} "
            f"files={len(info['files_present'])}"
        )
    return 0


def cmd_prepare(args: argparse.Namespace) -> int:
    run_dir, run_dir_aliases = capture_path_aliases(args.run_dir)
    sealed_dir = run_dir / "sealed"
    snapshots = load_json(sealed_dir / "snapshots.json")
    plan_src = Path(args.plan)
    plan = load_json(plan_src)

    conds: list[str] = plan["conditions"]
    replicates: int = int(plan.get("replicates", 3))
    tasks: list[dict[str, Any]] = plan["tasks"]

    for c in conds:
        if c not in snapshots["conditions"]:
            print(f"Error: condition '{c}' not found in snapshots.json", file=sys.stderr)
            return 1

    # Seal the pre-registered eval plan so blind/score enforce the frozen copy
    sealed_plan_path = sealed_dir / "eval-plan.json"
    save_json(sealed_plan_path, plan)

    combos: list[tuple[str, str, int]] = [
        (task["id"], c, rep)
        for task in tasks
        for c in conds
        for rep in range(1, replicates + 1)
    ]
    secrets.SystemRandom().shuffle(combos)

    runs_root = run_dir / "runs"
    runs_root.mkdir(parents=True, exist_ok=True)
    (run_dir / "transcripts").mkdir(parents=True, exist_ok=True)
    (run_dir / "probes").mkdir(parents=True, exist_ok=True)

    width = max(2, len(str(len(combos))))
    runs: list[dict[str, Any]] = []
    copy_jobs: list[tuple[Path, Path]] = []

    for idx, (task_id, cond, rep) in enumerate(combos, start=1):
        run_id = f"run-{idx:0{width}d}"
        dest = runs_root / run_id
        if dest.exists():
            print(f"Error: run directory already exists: {dest}", file=sys.stderr)
            return 1
        cond_info = snapshots["conditions"][cond]
        src_repo = Path(cond_info["repo_path"])
        copy_jobs.append((src_repo, dest))
        runs.append(
            {
                "run_id": run_id,
                "task_id": task_id,
                "condition": cond,
                "replicate": rep,
                "base_sha": cond_info["base_sha"],
                "run_path": str(dest),
            }
        )

    with concurrent.futures.ThreadPoolExecutor(
        max_workers=min(8, max(1, len(copy_jobs)))
    ) as pool:
        futs = [
            pool.submit(shutil.copytree, src, dst, symlinks=True) for src, dst in copy_jobs
        ]
        for fut in futs:
            fut.result()

    all_run_dir_aliases = list(
        dict.fromkeys([*snapshots.get("run_dir_aliases", []), *run_dir_aliases])
    )
    save_json(
        sealed_dir / "runs.json",
        {
            "repo": snapshots["repo"],
            "repo_aliases": snapshots.get("repo_aliases", [snapshots["repo"]]),
            "run_dir": str(run_dir),
            "run_dir_aliases": all_run_dir_aliases,
            "runs": runs,
        },
    )
    print(f"Sealed eval plan to {sealed_plan_path}")
    print(f"Created {len(runs)} standalone isolated run repos under {runs_root}")
    print("Dispatch manifest (sealed mapping saved to sealed/runs.json):")
    for r in runs:
        print(f"  {r['run_id']}  task={r['task_id']}  cwd={r['run_path']}")
    return 0


def build_run_diff(run_path: Path, base_sha: str) -> str:
    """Capture tracked + untracked diff natively using a temporary GIT_INDEX_FILE."""
    untracked_proc = run_git(
        run_path, ["ls-files", "--others", "--exclude-standard", "-z"]
    )
    untracked = [p for p in untracked_proc.stdout.split("\0") if p]

    small_untracked: list[str] = []
    oversized_stubs: list[str] = []
    for rel in sorted(untracked):
        full = run_path / rel
        try:
            st = full.lstat()
        except OSError:
            continue
        if not full.is_symlink() and st.st_size > MAX_INLINE_DIFF_BYTES:
            oversized_stubs.append(
                f"diff --git a/{rel} b/{rel}\n"
                f"new file mode 100644\n"
                f"--- /dev/null\n"
                f"+++ b/{rel}\n"
                f"@@ -0,0 +1 @@\n"
                f"+[oversized untracked file omitted: {st.st_size} bytes]\n"
            )
        else:
            small_untracked.append(rel)

    real_index = run_path / ".git" / "index"
    fd, tmp_index = tempfile.mkstemp(prefix="ablation-diff-idx-")
    os.close(fd)
    try:
        shutil.copy2(real_index, tmp_index)
        idx_env = {"GIT_INDEX_FILE": tmp_index}
        # Chunk git add -N to stay well below ARG_MAX
        for i in range(0, len(small_untracked), 200):
            chunk = small_untracked[i : i + 200]
            run_git(run_path, ["add", "-N", "--", *chunk], env_extra=idx_env)
        diff_text = run_git(
            run_path,
            ["diff", "--no-ext-diff", "--no-color", base_sha],
            env_extra=idx_env,
        ).stdout
    finally:
        if os.path.exists(tmp_index):
            os.unlink(tmp_index)

    parts = [p.rstrip("\n") for p in [diff_text, *oversized_stubs] if p.strip()]
    return "\n".join(parts) + ("\n" if parts else "")


def sanitize_text(text: str, replacements: list[tuple[str, str]]) -> str:
    out = INDEX_HASH_RE.sub("index <REDACTED>", text)
    for needle, repl in replacements:
        if needle:
            out = out.replace(needle, repl)
    return out


def _blind_one_candidate(
    run_dir: Path,
    task_dir: Path,
    task_meta: dict[str, Any],
    run_entry: dict[str, Any],
    cand_id: str,
    global_replacements: list[tuple[str, str]],
) -> dict[str, Any]:
    run_path = Path(run_entry["run_path"])
    _, run_path_aliases = capture_path_aliases(run_path)
    replacements = [
        *((a, "<WORKSPACE>") for a in run_path_aliases),
        (run_entry["run_id"], cand_id),
        *global_replacements,
    ]

    cand_dir = task_dir / cand_id
    cand_dir.mkdir(parents=True, exist_ok=True)

    diff_text = build_run_diff(run_path, run_entry["base_sha"])
    clean_diff = sanitize_text(diff_text, replacements)
    (cand_dir / "diff.patch").write_text(clean_diff, encoding="utf-8")

    probe_src = run_dir / "probes" / f"{run_entry['run_id']}.json"
    has_probes = False
    if probe_src.is_file():
        probe_raw = probe_src.read_text(encoding="utf-8", errors="replace")
        (cand_dir / "probes.json").write_text(
            sanitize_text(probe_raw, replacements), encoding="utf-8"
        )
        has_probes = True

    copied_artifacts: list[str] = []
    for rel_art in task_meta.get("artifact_paths", []):
        src = run_path / rel_art
        if not src.exists():
            continue
        dst = cand_dir / "artifacts" / rel_art
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
        copied_artifacts.append(rel_art)

    return {
        "candidate_id": cand_id,
        "diff_path": f"{cand_id}/diff.patch",
        "diff_bytes": len(clean_diff.encode("utf-8")),
        "probes_path": f"{cand_id}/probes.json" if has_probes else None,
        "artifacts": copied_artifacts,
    }


def cmd_blind(args: argparse.Namespace) -> int:
    run_dir, run_dir_aliases = capture_path_aliases(args.run_dir)
    sealed_dir = run_dir / "sealed"
    plan_path = Path(args.plan) if args.plan else sealed_dir / "eval-plan.json"
    plan = load_json(plan_path)
    runs_data = load_json(sealed_dir / "runs.json")
    snapshots = load_json(sealed_dir / "snapshots.json")

    tasks_by_id = {t["id"]: t for t in plan["tasks"]}
    blinded_root = run_dir / "blinded"
    if blinded_root.exists():
        shutil.rmtree(blinded_root)
    blinded_root.mkdir(parents=True, exist_ok=True)

    # Redact persisted logical+canonical repo/run_dir paths and commit SHAs (never bare ref names like 'main')
    repo_aliases = sorted(
        set(runs_data.get("repo_aliases", [runs_data["repo"]])), key=len, reverse=True
    )
    all_run_dir_aliases = sorted(
        set([*runs_data.get("run_dir_aliases", []), *run_dir_aliases]),
        key=len,
        reverse=True,
    )
    global_replacements: list[tuple[str, str]] = [
        *((a, "<REPO>") for a in repo_aliases),
        *((a, "<RUN_DIR>") for a in all_run_dir_aliases),
    ]
    for cond_info in snapshots["conditions"].values():
        sha = cond_info["base_sha"]
        global_replacements.extend([(sha, "<SHA>"), (sha[:12], "<SHA>"), (sha[:7], "<SHA>")])

    rng = secrets.SystemRandom()
    blind_key: dict[str, Any] = {}
    used_ids: set[str] = set()

    by_task: dict[str, list[dict[str, Any]]] = {}
    for r in runs_data["runs"]:
        by_task.setdefault(r["task_id"], []).append(r)

    total_candidates = 0
    for task_id, task_runs in by_task.items():
        task_meta = tasks_by_id.get(task_id, {})
        task_dir = blinded_root / task_id
        task_dir.mkdir(parents=True, exist_ok=True)

        shuffled = list(task_runs)
        rng.shuffle(shuffled)

        # Pre-assign opaque IDs deterministically on main thread before parallel execution
        assignments: list[tuple[dict[str, Any], str]] = []
        for r in shuffled:
            while True:
                cand_id = f"cand-{secrets.token_hex(3)}"
                if cand_id not in used_ids:
                    used_ids.add(cand_id)
                    break
            blind_key[cand_id] = {
                "run_id": r["run_id"],
                "task_id": task_id,
                "condition": r["condition"],
                "replicate": r["replicate"],
            }
            assignments.append((r, cand_id))

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=min(8, max(1, len(assignments)))
        ) as pool:
            futs = [
                pool.submit(
                    _blind_one_candidate,
                    run_dir,
                    task_dir,
                    task_meta,
                    r,
                    cid,
                    global_replacements,
                )
                for r, cid in assignments
            ]
            cand_manifest = [fut.result() for fut in futs]

        total_candidates += len(cand_manifest)
        save_json(
            task_dir / "candidates.json",
            {
                "task_id": task_id,
                "title": task_meta.get("title", task_id),
                "prompt": task_meta.get("prompt", ""),
                "rubric": task_meta.get("rubric", ""),
                "candidates": cand_manifest,
            },
        )

    save_json(sealed_dir / "blind_key.json", {"candidates": blind_key})
    print(f"Prepared {total_candidates} blinded candidates in {blinded_root}")
    print(f"Sealed unblinding key written to {sealed_dir / 'blind_key.json'}")
    print("Give the judge model ONLY paths under blinded/ (never sealed/ or transcripts/).")
    return 0


def _collect_args_from_payload(name: str, payload: Any) -> ToolCall:
    tc = ToolCall(name=name)
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            if name in SHELL_TOOL_NAMES:
                tc.commands.append(payload)
            else:
                tc.paths.append(payload)
            return tc

    if not isinstance(payload, dict):
        return tc

    for k, v in payload.items():
        kl = k.lower()
        if kl in CMD_ARG_KEYS and isinstance(v, str):
            tc.commands.append(v)
        elif kl in PATH_ARG_KEYS:
            if isinstance(v, str):
                tc.paths.append(v)
            elif isinstance(v, list):
                tc.paths.extend(str(x) for x in v if isinstance(x, str))
    return tc


def extract_tool_calls_from_obj(obj: Any, out: list[ToolCall]) -> None:
    """Extract structured ToolCall records from tool-use inputs only (skipping system prompts & outputs)."""
    if isinstance(obj, dict):
        if obj.get("role") == "system" or obj.get("type") in ("tool_result", "function_call_output"):
            return
        if obj.get("type") in ("tool_use", "tool_call", "function_call"):
            name = str(obj.get("name") or obj.get("tool") or "").lower()
            payload = obj.get("input") or obj.get("arguments") or obj.get("args") or {}
            out.append(_collect_args_from_payload(name, payload))
            return
        if isinstance(obj.get("function"), dict):
            fn = obj["function"]
            name = str(fn.get("name") or "").lower()
            out.append(_collect_args_from_payload(name, fn.get("arguments", {})))
            return
        if any(k in obj for k in ("toolName", "tool_name")):
            name = str(obj.get("toolName") or obj.get("tool_name") or "").lower()
            payload = obj.get("input") or obj.get("arguments") or obj.get("args") or obj
            out.append(_collect_args_from_payload(name, payload))
            return
        for v in obj.values():
            extract_tool_calls_from_obj(v, out)
    elif isinstance(obj, list):
        for item in obj:
            extract_tool_calls_from_obj(item, out)


def load_transcript_tool_calls(path: Path) -> tuple[list[ToolCall], str]:
    """Stream JSONL or parse JSON transcripts into structured ToolCall records."""
    calls: list[ToolCall] = []
    suffix = path.suffix.lower()

    if suffix == ".jsonl":
        parsed_any = False
        with path.open(encoding="utf-8", errors="replace") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    parsed_any = True
                    extract_tool_calls_from_obj(obj, calls)
                except json.JSONDecodeError:
                    continue
        if parsed_any:
            return calls, "jsonl-tool-calls"

    if suffix == ".json":
        try:
            obj = json.loads(path.read_text(encoding="utf-8", errors="replace"))
            extract_tool_calls_from_obj(obj, calls)
            return calls, "json-tool-calls"
        except json.JSONDecodeError:
            pass

    # Fallback heuristic for plain text / markdown logs, reusing READ_TOOL_NAMES | SHELL_TOOL_NAMES
    with path.open(encoding="utf-8", errors="replace") as fh:
        for raw_line in fh:
            if TEXT_FALLBACK_RE.search(raw_line) or SHELL_READ_CMD_RE.search(raw_line):
                calls.append(ToolCall(name="shell", commands=[raw_line.strip()]))
    return calls, "text-heuristic"


def _tokenize_command(cmd: str) -> list[str]:
    try:
        tokens = shlex.split(cmd)
    except ValueError:
        tokens = cmd.split()
    out: list[str] = []
    for tok in tokens:
        # Handle flag=value forms like --file=/path/to/foo
        if tok.startswith("-") and "=" in tok:
            out.append(tok.split("=", 1)[1])
        else:
            out.append(tok)
    return out


def _resolve_candidate_path(raw: str, run_path: Path) -> Path | None:
    cleaned = raw.strip().strip("\"'`,;:()[]{}")
    if not cleaned or cleaned.startswith("-") or "://" in cleaned:
        return None
    if cleaned.startswith("~"):
        cleaned = os.path.expanduser(cleaned)
    p = Path(cleaned)
    if not p.is_absolute():
        p = run_path / p
    try:
        return p.resolve(strict=False)
    except OSError:
        return None


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _inspect_path_token(
    raw: str,
    *,
    is_read_context: bool,
    run_id: str,
    run_path: Path,
    runs_root: Path,
    repo_root: Path,
    sealed_path: Path,
    global_roots: list[Path],
    cond_files: set[str],
    opened: set[str],
    leaks: set[str],
) -> None:
    resolved = _resolve_candidate_path(raw, run_path)
    if resolved is None:
        return

    if _is_relative_to(resolved, run_path):
        if is_read_context:
            rel = resolved.relative_to(run_path).as_posix()
            if rel in cond_files:
                opened.add(rel)
        return

    # Outside the run sandbox: check concrete containment against protected roots
    if _is_relative_to(resolved, sealed_path):
        leaks.add("accessed_sealed_dir")
    elif _is_relative_to(resolved, runs_root):
        sub_parts = resolved.relative_to(runs_root).parts
        if sub_parts and sub_parts[0] != run_id and SIBLING_RUN_RE.fullmatch(sub_parts[0]):
            leaks.add(f"accessed_sibling_run:{sub_parts[0]}")
    elif _is_relative_to(resolved, repo_root):
        leaks.add("accessed_main_repo_outside_worktree")
    elif any(_is_relative_to(resolved, g) for g in global_roots):
        leaks.add("accessed_global_agent_config")


def cmd_audit_transcripts(args: argparse.Namespace) -> int:
    run_dir, _ = capture_path_aliases(args.run_dir)
    transcripts_dir = (
        Path(args.transcripts_dir).resolve()
        if args.transcripts_dir
        else run_dir / "transcripts"
    )
    sealed_dir = run_dir / "sealed"
    runs_data = load_json(sealed_dir / "runs.json")
    snapshots = load_json(sealed_dir / "snapshots.json")

    repo_root = Path(runs_data["repo"]).resolve()
    runs_root = (run_dir / "runs").resolve()
    global_roots = global_agent_roots()

    cond_files_meta: dict[str, dict[str, dict[str, Any]]] = {}
    cond_open_counts: dict[str, dict[str, int]] = {}
    for cond, cinfo in snapshots["conditions"].items():
        fmeta = cinfo.get("files_present", {})
        cond_files_meta[cond] = fmeta
        cond_open_counts[cond] = {p: 0 for p in sorted(fmeta.keys())}

    per_run: list[dict[str, Any]] = []
    contaminated_runs: list[str] = []

    for r in runs_data["runs"]:
        run_id = r["run_id"]
        cond = r["condition"]
        run_path = Path(r["run_path"]).resolve()
        cond_files = set(cond_files_meta.get(cond, {}).keys())

        matches = sorted(transcripts_dir.glob(f"{run_id}.*"))
        if not matches:
            contaminated_runs.append(run_id)
            per_run.append(
                {
                    "run_id": run_id,
                    "task_id": r["task_id"],
                    "condition": cond,
                    "replicate": r["replicate"],
                    "transcript": None,
                    "parse_mode": None,
                    "opened_files": [],
                    "leaks": ["missing_transcript"],
                }
            )
            continue

        t_path = matches[0]
        tool_calls, parse_mode = load_transcript_tool_calls(t_path)
        opened: set[str] = set()
        leaks: set[str] = set()

        for tc in tool_calls:
            is_read_tool = tc.name in READ_TOOL_NAMES
            for raw_p in tc.paths:
                _inspect_path_token(
                    raw_p,
                    is_read_context=is_read_tool,
                    run_id=run_id,
                    run_path=run_path,
                    runs_root=runs_root,
                    repo_root=repo_root,
                    sealed_path=sealed_dir,
                    global_roots=global_roots,
                    cond_files=cond_files,
                    opened=opened,
                    leaks=leaks,
                )
            for cmd in tc.commands:
                is_read_cmd = bool(SHELL_READ_CMD_RE.search(cmd)) or parse_mode == "text-heuristic"
                for tok in _tokenize_command(cmd):
                    _inspect_path_token(
                        tok,
                        is_read_context=is_read_cmd,
                        run_id=run_id,
                        run_path=run_path,
                        runs_root=runs_root,
                        repo_root=repo_root,
                        sealed_path=sealed_dir,
                        global_roots=global_roots,
                        cond_files=cond_files,
                        opened=opened,
                        leaks=leaks,
                    )

        for rel in opened:
            cond_open_counts[cond][rel] = cond_open_counts[cond].get(rel, 0) + 1

        sorted_leaks = sorted(leaks)
        if sorted_leaks:
            contaminated_runs.append(run_id)

        per_run.append(
            {
                "run_id": run_id,
                "task_id": r["task_id"],
                "condition": cond,
                "replicate": r["replicate"],
                "transcript": str(t_path),
                "parse_mode": parse_mode,
                "opened_files": sorted(opened),
                "leaks": sorted_leaks,
            }
        )

    by_condition: dict[str, Any] = {}
    for cond in snapshots["conditions"]:
        counts = cond_open_counts.get(cond, {})
        fmeta = cond_files_meta.get(cond, {})
        opened_any = {p: c for p, c in counts.items() if c > 0}
        always_loaded_passive = sorted(
            p
            for p, c in counts.items()
            if c == 0 and fmeta.get(p, {}).get("load_mode") == "always-loaded"
        )
        on_demand_never_opened = sorted(
            p
            for p, c in counts.items()
            if c == 0
            and fmeta.get(p, {}).get("load_mode") not in ("always-loaded", "symlink-alias")
        )
        cond_leaks = [
            {"run_id": x["run_id"], "leaks": x["leaks"]}
            for x in per_run
            if x["condition"] == cond and x["leaks"]
        ]
        by_condition[cond] = {
            "opened_counts": opened_any,
            "always_loaded_passive": always_loaded_passive,
            "on_demand_never_opened": on_demand_never_opened,
            "contaminated_runs": cond_leaks,
        }

    audit = {
        "total_runs": len(per_run),
        "contaminated_run_count": len(contaminated_runs),
        "by_condition": by_condition,
        "runs": per_run,
    }
    out_path = run_dir / "transcript-audit.json"
    save_json(out_path, audit)

    print(f"# Transcript & Leak Audit ({len(per_run)} runs)\n")
    print(f"- **Contaminated runs:** {len(contaminated_runs)}")
    for cond, info in by_condition.items():
        print(f"\n## Condition {cond}")
        if info["opened_counts"]:
            opened_str = ", ".join(
                f"`{p}` ({c}x)" for p, c in sorted(info["opened_counts"].items())
            )
            print(f"- **Opened via tool calls:** {opened_str}")
        else:
            print("- **Opened via tool calls:** *(none)*")
        if info["always_loaded_passive"]:
            al_str = ", ".join(f"`{p}`" for p in info["always_loaded_passive"])
            print(f"- **Always-loaded (passive system prompt):** {al_str}")
        if info["on_demand_never_opened"]:
            never_str = ", ".join(f"`{p}`" for p in info["on_demand_never_opened"])
            print(f"- **On-demand never opened:** {never_str}")
        else:
            print("- **On-demand never opened:** *(none)*")
        if info["contaminated_runs"]:
            flags = "; ".join(
                f"{x['run_id']}: {', '.join(x['leaks'])}"
                for x in info["contaminated_runs"]
            )
            print(f"- **Leak flags:** {flags}")
        else:
            print("- **Leak flags:** clean")
    print(f"\nSaved full audit to {out_path}")
    return 0


def load_probe_rate(probes_dir: Path, run_id: str) -> float | None:
    p = probes_dir / f"{run_id}.json"
    if not p.is_file():
        return None
    data = load_json(p)
    if "pass_rate" in data:
        return float(data["pass_rate"])
    if "passed" in data and "total" in data and int(data["total"]) > 0:
        return float(data["passed"]) / float(data["total"])
    return None


def load_merged_grades(grade_paths: list[str]) -> tuple[list[str], dict[str, dict[str, Any]]]:
    """Load and merge one or more grade JSON files (or directories of JSON files)."""
    files: list[Path] = []
    for raw in grade_paths:
        p = Path(raw)
        if p.is_dir():
            files.extend(sorted(p.glob("*.json")))
        else:
            files.append(p)

    judge_models: list[str] = []
    grades_by_cand: dict[str, dict[str, Any]] = {}
    for fp in files:
        data = load_json(fp)
        jm = data.get("judge_model")
        if jm and jm not in judge_models:
            judge_models.append(str(jm))
        for g in data.get("grades", []):
            cid = g["candidate_id"]
            if cid in grades_by_cand:
                raise ValueError(f"Duplicate grade for candidate {cid} across {files}")
            grades_by_cand[cid] = g
    return judge_models, grades_by_cand


def cmd_score(args: argparse.Namespace) -> int:
    run_dir, _ = capture_path_aliases(args.run_dir)
    sealed_dir = run_dir / "sealed"
    plan_path = Path(args.plan) if args.plan else sealed_dir / "eval-plan.json"
    plan = load_json(plan_path)
    key_data = load_json(sealed_dir / "blind_key.json")["candidates"]
    snapshots = load_json(sealed_dir / "snapshots.json")["conditions"]

    judge_models, grades_by_cand = load_merged_grades(args.grades)
    judge_label = ", ".join(judge_models) if judge_models else "unspecified"

    probes_dir = run_dir / "probes"
    audit_path = run_dir / "transcript-audit.json"
    audit_data = load_json(audit_path) if audit_path.is_file() else None
    leaks_by_run: dict[str, list[str]] = {}
    if audit_data:
        for r in audit_data.get("runs", []):
            if r.get("leaks"):
                leaks_by_run[r["run_id"]] = r["leaks"]

    missing = sorted(set(key_data.keys()) - set(grades_by_cand.keys()))
    if missing and not args.allow_partial:
        print(
            f"Error: missing grades for {len(missing)} candidate(s): {', '.join(missing[:10])}",
            file=sys.stderr,
        )
        return 1

    cond_scores: dict[str, list[float]] = {c: [] for c in plan["conditions"]}
    cond_probes: dict[str, list[float]] = {c: [] for c in plan["conditions"]}
    task_cond_scores: dict[str, dict[str, list[float]]] = {
        t["id"]: {c: [] for c in plan["conditions"]} for t in plan["tasks"]
    }
    cond_leaks: dict[str, list[dict[str, Any]]] = {c: [] for c in plan["conditions"]}

    unblinded_rows: list[dict[str, Any]] = []
    for cand_id, meta in key_data.items():
        if cand_id not in grades_by_cand:
            continue
        g = grades_by_cand[cand_id]
        score = float(g["score"])
        cond = meta["condition"]
        task_id = meta["task_id"]
        run_id = meta["run_id"]
        probe_rate = load_probe_rate(probes_dir, run_id)
        run_leaks = leaks_by_run.get(run_id, [])

        cond_scores[cond].append(score)
        task_cond_scores.setdefault(task_id, {}).setdefault(cond, []).append(score)
        if probe_rate is not None:
            cond_probes[cond].append(probe_rate)
        if run_leaks:
            cond_leaks[cond].append({"run_id": run_id, "leaks": run_leaks})

        unblinded_rows.append(
            {
                "candidate_id": cand_id,
                "run_id": run_id,
                "task_id": task_id,
                "condition": cond,
                "replicate": meta["replicate"],
                "score": score,
                "probe_pass_rate": probe_rate,
                "leaks": run_leaks,
                "notes": g.get("notes", ""),
            }
        )

    def cond_size(c: str) -> tuple[int, int, str]:
        cinfo = snapshots.get(c, {})
        return (
            int(cinfo.get("diff_text_bytes", 0)),
            int(cinfo.get("tracked_text_bytes", 0)),
            c,
        )

    ordered_conds = sorted(plan["conditions"], key=cond_size)

    stats: dict[str, dict[str, Any]] = {}
    for c in ordered_conds:
        vals = cond_scores[c]
        if not vals:
            print(f"Error: no scores found for condition {c}", file=sys.stderr)
            return 1
        pvals = cond_probes[c]
        stats[c] = {
            "diff_text_bytes": snapshots[c]["diff_text_bytes"],
            "tracked_text_bytes": snapshots[c]["tracked_text_bytes"],
            "always_loaded_bytes": snapshots[c].get("always_loaded_bytes", 0),
            "n": len(vals),
            "scores": vals,
            "median": round(statistics.median(vals), 4),
            "mean": round(statistics.mean(vals), 4),
            "min": min(vals),
            "max": max(vals),
            "probe_pass_rate": round(statistics.mean(pvals), 4) if pvals else None,
            "contaminated_runs": cond_leaks[c],
        }

    rule = plan.get("prune_rule", {})
    min_delta = float(rule.get("min_median_delta", 2.0))
    max_probe_reg = float(rule.get("max_probe_regression", 0.0))

    winner = ordered_conds[0]
    decisions: list[dict[str, Any]] = [
        {
            "condition": winner,
            "decision": "BASELINE (smallest text set)",
            "delta_vs_winner": 0.0,
            "harmful": False,
        }
    ]
    for c in ordered_conds[1:]:
        delta = round(stats[c]["median"] - stats[winner]["median"], 4)
        w_probe = stats[winner]["probe_pass_rate"]
        c_probe = stats[c]["probe_pass_rate"]
        probe_ok = True
        probe_delta = None
        if w_probe is not None and c_probe is not None:
            probe_delta = round(c_probe - w_probe, 4)
            probe_ok = probe_delta >= -max_probe_reg

        if delta >= min_delta and probe_ok:
            decisions.append(
                {
                    "condition": c,
                    "decision": f"KEEP (beats {winner} by +{delta:.2f} >= +{min_delta:.2f})",
                    "delta_vs_winner": delta,
                    "probe_delta": probe_delta,
                    "harmful": False,
                }
            )
            winner = c
        else:
            reasons: list[str] = []
            if delta < min_delta:
                reasons.append(f"median delta {delta:+.2f} < +{min_delta:.2f}")
            if not probe_ok and probe_delta is not None:
                reasons.append(f"probe delta {probe_delta:+.2%} < -{max_probe_reg:.2%}")
            decisions.append(
                {
                    "condition": c,
                    "decision": f"PRUNE ({'; '.join(reasons)})",
                    "delta_vs_winner": delta,
                    "probe_delta": probe_delta,
                    "harmful": delta < 0,
                }
            )

    total_leaks = sum(len(v) for v in cond_leaks.values())
    unaudited = audit_data is None and not args.allow_unaudited
    if unaudited:
        verdict = "INCONCLUSIVE — transcript-audit.json missing; run audit-transcripts first"
        winning_condition = None
    elif total_leaks > 0:
        verdict = f"INCONCLUSIVE — {total_leaks} contaminated run(s); resolve leaks before pruning"
        winning_condition = None
    else:
        verdict = f"KEEP Condition {winner} — PRUNE all larger text sets"
        winning_condition = winner

    scorecard = {
        "judge_model": judge_label,
        "transcript_audited": audit_data is not None,
        "prune_rule": {
            "min_median_delta": min_delta,
            "max_probe_regression": max_probe_reg,
        },
        "ordered_conditions_smallest_to_largest": ordered_conds,
        "verdict": verdict,
        "winning_condition": winning_condition,
        "condition_stats": stats,
        "decisions": decisions,
        "per_task": {
            tid: {
                c: {
                    "scores": s,
                    "median": round(statistics.median(s), 4) if s else None,
                }
                for c, s in cmap.items()
            }
            for tid, cmap in task_cond_scores.items()
        },
        "unblinded_runs": unblinded_rows,
    }

    if args.out_json:
        save_json(Path(args.out_json), scorecard)

    print("# Blinded Ablation Scorecard\n")
    print(f"- **Judge model:** `{judge_label}`")
    print(
        f"- **Pre-registered prune rule:** keep larger text set only if median beats smaller by `>= +{min_delta:.2f}` "
        f"and probe pass rate regresses by `<= {max_probe_reg:.2%}`"
    )
    print(f"- **Verdict:** **{verdict}**\n")
    print(
        "| Condition | Diff text bytes | Replicates (scores) | Median | Range | Probe pass | Leaks | Rule decision |"
    )
    print("|---|---:|---|---:|---|---:|---:|---|")
    dec_by_cond = {d["condition"]: d for d in decisions}
    for c in ordered_conds:
        st = stats[c]
        d = dec_by_cond[c]
        scores_fmt = ", ".join(f"{x:g}" for x in st["scores"])
        probe_fmt = (
            f"{st['probe_pass_rate']:.0%}" if st["probe_pass_rate"] is not None else "n/a"
        )
        harm_tag = " [HURT]" if d["harmful"] else ""
        print(
            f"| **{c}** | {st['diff_text_bytes']:,} | {scores_fmt} | **{st['median']:.2f}** | "
            f"{st['min']:g}–{st['max']:g} | {probe_fmt} | {len(st['contaminated_runs'])} | "
            f"{d['decision']}{harm_tag} |"
        )

    if len(plan["tasks"]) > 1:
        print("\n## Per-task medians\n")
        header = "| Task | " + " | ".join(ordered_conds) + " |"
        sep = "|---|" + "|".join("---:" for _ in ordered_conds) + "|"
        print(header)
        print(sep)
        for t in plan["tasks"]:
            tid = t["id"]
            cells = [
                f"{scorecard['per_task'][tid][c]['median']:.2f}"
                if scorecard["per_task"][tid][c]["median"] is not None
                else "n/a"
                for c in ordered_conds
            ]
            print(f"| `{tid}` | " + " | ".join(cells) + " |")

    return 0


def cmd_cleanup(args: argparse.Namespace) -> int:
    run_dir, _ = capture_path_aliases(args.run_dir)
    if args.all:
        if run_dir.exists():
            shutil.rmtree(run_dir)
            print(f"Removed entire run directory: {run_dir}")
        else:
            print(f"Nothing to clean: {run_dir} not found.")
        return 0

    removed = 0
    for sub in (run_dir / "runs", run_dir / "sealed" / "repos"):
        if sub.exists():
            shutil.rmtree(sub)
            removed += 1
    print(f"Removed {removed} temporary repo directory tree(s) under {run_dir} (kept reports/scorecard).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deterministic harness for blinded ablation evals of agent-facing repo text."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_snap = sub.add_parser(
        "snapshot",
        help="Verify text-only diffs and materialize standalone single-commit condition repos.",
    )
    p_snap.add_argument("--repo", required=True, help="Target git repository path.")
    p_snap.add_argument("--run-dir", required=True, help="Scratch directory for this eval run.")
    p_snap.add_argument(
        "--condition",
        action="append",
        required=True,
        help="Condition mapping NAME=GIT_REF (repeatable, e.g. A=ref-a).",
    )
    p_snap.add_argument(
        "--allowed-paths",
        help="Optional inventory JSON or newline path list restricting allowed differing files.",
    )
    p_snap.add_argument(
        "--allow-path",
        action="append",
        help="Additional repo-relative path explicitly allowed to differ (repeatable).",
    )
    p_snap.add_argument(
        "--allow-identical",
        action="store_true",
        help="Allow two conditions to have identical trees.",
    )
    p_snap.set_defaults(func=cmd_snapshot)

    p_prep = sub.add_parser(
        "prepare",
        help="Seal eval-plan.json and materialize randomized isolated run repos.",
    )
    p_prep.add_argument("--run-dir", required=True, help="Scratch directory for this eval run.")
    p_prep.add_argument("--plan", required=True, help="Path to pre-registered eval-plan.json.")
    p_prep.set_defaults(func=cmd_prepare)

    p_blind = sub.add_parser("blind", help="Build stripped, randomized judge bundles.")
    p_blind.add_argument("--run-dir", required=True, help="Scratch directory for this eval run.")
    p_blind.add_argument(
        "--plan",
        help="Optional eval-plan.json override (default: <run-dir>/sealed/eval-plan.json).",
    )
    p_blind.set_defaults(func=cmd_blind)

    p_audit = sub.add_parser(
        "audit-transcripts",
        help="Audit transcripts for opened vs passive/never-opened files and leak flags.",
    )
    p_audit.add_argument("--run-dir", required=True, help="Scratch directory for this eval run.")
    p_audit.add_argument(
        "--transcripts-dir",
        help="Directory holding <run_id>.* transcripts (default: <run-dir>/transcripts).",
    )
    p_audit.set_defaults(func=cmd_audit_transcripts)

    p_score = sub.add_parser(
        "score", help="Unblind judge grades and enforce the pre-registered prune rule."
    )
    p_score.add_argument("--run-dir", required=True, help="Scratch directory for this eval run.")
    p_score.add_argument(
        "--plan",
        help="Optional eval-plan.json override (default: <run-dir>/sealed/eval-plan.json).",
    )
    p_score.add_argument(
        "--grades",
        action="append",
        required=True,
        help="Path to judge grades.json or directory of grade JSON files (repeatable).",
    )
    p_score.add_argument("--out-json", help="Optional path to write full JSON scorecard.")
    p_score.add_argument(
        "--allow-partial",
        action="store_true",
        help="Score even if some candidates lack grades.",
    )
    p_score.add_argument(
        "--allow-unaudited",
        action="store_true",
        help="Allow emitting a KEEP/PRUNE verdict even when transcript-audit.json is missing.",
    )
    p_score.set_defaults(func=cmd_score)

    p_clean = sub.add_parser("cleanup", help="Remove temporary run repos for a run.")
    p_clean.add_argument("--run-dir", required=True, help="Scratch directory for this eval run.")
    p_clean.add_argument(
        "--all",
        action="store_true",
        help="Remove the entire run directory including reports and sealed artifacts.",
    )
    p_clean.set_defaults(func=cmd_cleanup)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
