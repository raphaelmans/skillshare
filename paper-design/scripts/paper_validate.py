#!/usr/bin/env python3
"""Mechanical validator and Schema 1->2 helper for paper-design artifacts.

Subcommands:
  manifest <path>              Validate docs/agents/paper.md (Schema 1 or 2).
  pages <json> [<json> ...]    Validate Paper page-tree JSON files and cross-file ownership.
  inventory <path>             Validate docs/agents/design-inventory/<area>.md.
  verification-config <root>   Resolve & validate ## Verification (paper.local.md > paper.md).
  detect-tools [root]          Locate installed impeccable assets and real browser runtimes.
  parity-check <report.json>   Validate canvas, code-parity, live-parity, or delivery verdict JSON.
  upgrade-manifest <path>      Upgrade a Schema 1 manifest to Schema 2, preserving rows.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

VALID_TARGET_STATUSES = {"Active", "Full", "Archived"}
VALID_INVENTORY_KINDS = {"Visible", "Nonvisual"}
VALID_INVENTORY_STATUSES = {"Keep", "Change", "Retire"}
VALID_PARITY_MODES = {"canvas", "code-parity", "live-parity", "delivery"}
VALID_LEDGER_BUCKETS = {
    "Matched",
    "Code Drift",
    "Missing in Code",
    "Uncovered in Paper",
    "Pending Evidence",
}
NON_BROWSER_EVIDENCE = {"vitest", "jest", "jsdom", "happy-dom", "lint", "tsc", "static", "check:design"}
IMPECCABLE_PROVENANCE_RE = re.compile(r"^(?:impeccable:\s*)?(?:loaded\s+\S+|unavailable\b)", re.IGNORECASE)
ABSENT_STATUS_RE = re.compile(r"^Absent at \S+", re.IGNORECASE)
INVENTORY_ID_RE = re.compile(r"^R-\d+$")

VALID_VERIFICATION_RUNNERS = {"local", "remote-t3-thread"}
VALID_VERIFICATION_WORKTREES = {"match-branch", "existing-worktree", "root"}
VALID_RUNTIME_MODES = {"approval-required", "auto-accept-edits", "auto", "full-access"}
VERIFICATION_KEY_MAP = {
    "runner": "runner",
    "environment": "environment",
    "project": "project",
    "worktree": "worktree",
    "worktree path": "worktree_path",
    "branch": "branch",
    "start from origin": "start_from_origin",
    "model": "model",
    "effort": "effort",
    "runtime mode": "runtime_mode",
    "app url": "app_url",
    "start command": "start_command",
    "viewports": "viewports",
}

SPEC_SEGMENT_RE = re.compile(
    r"^(?:#\d+|[A-Z]{1,6}-\d+|S\d+|T\d+|SPEC[-_ ]?\d+|PR[-_ ]?\d+)$",
    re.IGNORECASE,
)
AMBIGUOUS_PAGE_RE = re.compile(
    r"^(?:untitled|draft|misc|miscellaneous|scratch|temp|tmp|wip|page\s*\d*)$",
    re.IGNORECASE,
)
VERIFICATION_LINE_RE = re.compile(r"^[-*]?\s*\**([^:*]+?)\**\s*:\s*(.*?)\s*$")
WHITESPACE_RE = re.compile(r"\s+")
APP_URL_RE = re.compile(r"^https?://\S+$")

SCHEMA2_TABLES: dict[str, list[str]] = {
    "Paper Targets": [
        "Target",
        "File",
        "URL",
        "File ID hint",
        "Scope",
        "Status",
        "Inspected",
    ],
    "Pages": ["Target", "Type", "Page", "Page ID hint"],
    "Component Families": [
        "Target",
        "Owner page",
        "Component family",
        "States or variations",
        "Node ID hint",
        "Workspace",
        "Repository paths",
        "Verified commit",
    ],
    "Screen Artboards": [
        "Target",
        "Owner page",
        "Artboard",
        "Scenario",
        "Viewport",
        "Node ID hint",
        "Workspace",
        "Repository paths",
        "Verified commit",
    ],
    "UI System Context": [
        "Workspace",
        "Classification",
        "Configuration and component roots",
        "Verified commit",
    ],
}

SCHEMA1_TABLES: dict[str, list[str]] = {
    "Pages": ["Type", "Page", "Page ID hint"],
    "Component Families": [
        "Owner page",
        "Component family",
        "States or variations",
        "Node ID hint",
        "Workspace",
        "Repository paths",
        "Verified commit",
    ],
    "Screen Artboards": [
        "Owner page",
        "Artboard",
        "Scenario",
        "Viewport",
        "Node ID hint",
        "Workspace",
        "Repository paths",
        "Verified commit",
    ],
    "UI System Context": [
        "Workspace",
        "Classification",
        "Configuration and component roots",
        "Verified commit",
    ],
}

INVENTORY_REQUIRED_COLS = ["ID", "Requirement", "Kind", "Evidence", "Status"]


@dataclass
class Finding:
    code: str
    location: str
    message: str


def classify_page_name(name: str) -> tuple[str, str | None]:
    """Classify a Paper page name per Page Arrangement precedence rules.

    Returns (classification, error_reason_or_none).
    Precedence: reserved component & Exceptional forms before <Module> / <Feature>.
    """
    cleaned = name.strip()
    if not cleaned:
        return "invalid", "Page name is empty"

    parts = [p.strip() for p in cleaned.split("/")]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return (
            "invalid",
            f"Page '{cleaned}' must have two '/' segments (<Module> / <Feature>, "
            "<Module> / Components, Shared / Components, Sketch / <Name>, or Archive / <Name>)",
        )

    left, right = parts
    left_low, right_low = left.lower(), right.lower()

    if left_low == "shared" and right_low == "components":
        return "shared-components", None
    if right_low == "components":
        if SPEC_SEGMENT_RE.match(left) or AMBIGUOUS_PAGE_RE.match(left):
            return "invalid", f"Module component page '{cleaned}' uses a spec/ambiguous module name"
        return "module-components", None
    if left_low in ("sketch", "exploration"):
        if AMBIGUOUS_PAGE_RE.match(right):
            return "invalid", f"Sketch page '{cleaned}' uses an unnamed/ambiguous name"
        return "sketch", None
    if left_low == "archive":
        if AMBIGUOUS_PAGE_RE.match(right):
            return "invalid", f"Archive page '{cleaned}' uses an unnamed/ambiguous name"
        return "archive", None

    if SPEC_SEGMENT_RE.match(left) or SPEC_SEGMENT_RE.match(right):
        return "invalid", f"Spec-named page '{cleaned}' owns nothing canonical"
    if AMBIGUOUS_PAGE_RE.match(left) or AMBIGUOUS_PAGE_RE.match(right):
        return "invalid", f"Ambiguous or unnamed page '{cleaned}' owns nothing canonical"
    return "feature", None


def validate_surface_name(page_class: str, node_name: str) -> str | None:
    """Validate a canonical surface name on a component or feature page."""
    cleaned = node_name.strip()
    parts = [p.strip() for p in cleaned.split("/")]
    if page_class in ("module-components", "shared-components"):
        if len(parts) < 2 or parts[0].lower() != "component" or not parts[1]:
            return f"Component frame '{cleaned}' must match 'Component / <Name>'"
        return None
    if page_class == "feature":
        if (
            len(parts) != 4
            or parts[0].lower() != "screen"
            or any(not p for p in parts[1:])
        ):
            return (
                f"Screen artboard '{cleaned}' must match "
                "'Screen / <Surface> / <Scenario> / <Viewport>'"
            )
        return None
    return None


def _split_md_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    cells: list[str] = []
    buf: list[str] = []
    escaped = False
    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == "|":
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def _is_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c.strip()) for c in cells)


def parse_markdown_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"_preamble": []}
    current = "_preamble"
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1).strip()
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return sections


def parse_section_table(lines: list[str]) -> tuple[list[str] | None, list[dict[str, str]], bool]:
    """Parse first Markdown table in lines.

    Returns (headers_or_none, rows, has_none_observed).
    """
    non_empty = [ln.strip() for ln in lines if ln.strip()]
    has_none = any(ln.lower() == "none observed" for ln in non_empty)
    table_lines = [ln for ln in non_empty if ln.startswith("|")]
    if len(table_lines) < 2:
        return None, [], has_none
    headers = _split_md_row(table_lines[0])
    sep = _split_md_row(table_lines[1])
    if not _is_separator_row(sep):
        return None, [], has_none
    rows: list[dict[str, str]] = []
    for raw in table_lines[2:]:
        cells = _split_md_row(raw)
        if len(cells) < len(headers):
            cells.extend([""] * (len(headers) - len(cells)))
        rows.append(dict(zip(headers, cells)))
    return headers, rows, has_none


def validate_manifest(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not path.is_file():
        return [Finding("missing_file", str(path), f"Manifest file not found: {path}")]

    if path.name == "PAPER.md" and path.parent.name != "agents":
        findings.append(
            Finding(
                "legacy_manifest_path",
                str(path),
                "Legacy root PAPER.md detected; requires Manifest Migration approval to docs/agents/paper.md (Schema 2)",
            )
        )

    text = path.read_text(encoding="utf-8", errors="replace")
    sections = parse_markdown_sections(text)

    if "Planning Convention" in sections:
        findings.append(
            Finding(
                "legacy_planning_convention",
                f"{path} :: ## Planning Convention",
                "Legacy '## Planning Convention' section must be dropped on refresh",
            )
        )

    schema_match = re.search(r"^Schema:\s*(\S+)\s*$", "\n".join(sections["_preamble"]), re.M)
    if not schema_match:
        findings.append(
            Finding(
                "missing_schema",
                str(path),
                "Missing 'Schema: 1' or 'Schema: 2' header; requires Manifest Migration",
            )
        )
        return findings

    schema = schema_match.group(1)
    if schema not in ("1", "2"):
        findings.append(
            Finding(
                "unsupported_schema",
                str(path),
                f"Unsupported manifest schema '{schema}'; requires Manifest Migration to Schema 2",
            )
        )
        return findings

    expected_tables = SCHEMA2_TABLES if schema == "2" else SCHEMA1_TABLES
    parsed_rows: dict[str, list[dict[str, str]]] = {}

    for sec_name, req_cols in expected_tables.items():
        if sec_name not in sections:
            findings.append(
                Finding(
                    "missing_section",
                    f"{path} :: ## {sec_name}",
                    f"Required section '## {sec_name}' is missing for Schema {schema}",
                )
            )
            parsed_rows[sec_name] = []
            continue

        headers, rows, has_none = parse_section_table(sections[sec_name])
        if headers is None:
            if not has_none or sec_name == "Paper Targets":
                findings.append(
                    Finding(
                        "missing_table",
                        f"{path} :: ## {sec_name}",
                        f"Section '## {sec_name}' must contain a valid Markdown table"
                        + ("" if sec_name == "Paper Targets" else " or 'None observed'"),
                    )
                )
            parsed_rows[sec_name] = []
            continue

        missing_cols = [c for c in req_cols if c not in headers]
        if missing_cols:
            findings.append(
                Finding(
                    "missing_columns",
                    f"{path} :: ## {sec_name}",
                    f"Missing required column(s): {', '.join(missing_cols)}",
                )
            )
        parsed_rows[sec_name] = rows

    target_status: dict[str, str] = {}
    if schema == "2":
        t_rows = parsed_rows.get("Paper Targets", [])
        if not t_rows:
            findings.append(
                Finding(
                    "empty_targets",
                    f"{path} :: ## Paper Targets",
                    "Schema 2 manifest must list at least one Paper Target",
                )
            )
        for idx, row in enumerate(t_rows, 1):
            label = row.get("Target", "").strip()
            status = row.get("Status", "").strip()
            url = row.get("URL", "").strip()
            if not label:
                findings.append(
                    Finding("empty_target_label", f"{path} :: Paper Targets[{idx}]", "Target label is empty")
                )
                continue
            if label in target_status:
                findings.append(
                    Finding("duplicate_target", f"{path} :: Paper Targets[{idx}]", f"Duplicate Target label '{label}'")
                )
            if status not in VALID_TARGET_STATUSES:
                findings.append(
                    Finding(
                        "invalid_target_status",
                        f"{path} :: Paper Targets[{label}]",
                        f"Status '{status}' must be one of {sorted(VALID_TARGET_STATUSES)}",
                    )
                )
            if not url:
                findings.append(
                    Finding("missing_target_url", f"{path} :: Paper Targets[{label}]", "Target URL is empty")
                )
            target_status[label] = status
    else:
        if "Paper Target" not in sections:
            findings.append(
                Finding("missing_section", f"{path} :: ## Paper Target", "Schema 1 manifest requires '## Paper Target'")
            )
        target_status["_default"] = "Active"

    # Validate Pages table
    for idx, row in enumerate(parsed_rows.get("Pages", []), 1):
        tgt = row.get("Target", "_default").strip() if schema == "2" else "_default"
        if schema == "2" and tgt not in target_status:
            findings.append(
                Finding("unknown_target", f"{path} :: Pages[{idx}]", f"Undeclared Target '{tgt}'")
            )
        page_name = row.get("Page", "").strip()
        p_class, err = classify_page_name(page_name)
        if err:
            findings.append(Finding("invalid_page_name", f"{path} :: Pages[{idx}]", err))

    # Validate Component Families & cross-file single ownership
    seen_components: dict[str, tuple[str, str]] = {}
    for idx, row in enumerate(parsed_rows.get("Component Families", []), 1):
        tgt = row.get("Target", "_default").strip() if schema == "2" else "_default"
        if schema == "2" and tgt not in target_status:
            findings.append(
                Finding("unknown_target", f"{path} :: Component Families[{idx}]", f"Undeclared Target '{tgt}'")
            )
        owner_page = row.get("Owner page", "").strip()
        family = row.get("Component family", "").strip()
        p_class, err = classify_page_name(owner_page)
        if err or p_class not in ("module-components", "shared-components"):
            findings.append(
                Finding(
                    "invalid_component_owner",
                    f"{path} :: Component Families[{idx}]",
                    f"Component family '{family}' owner page '{owner_page}' must be '<Module> / Components' or 'Shared / Components'",
                )
            )
        if target_status.get(tgt) != "Archived" and family:
            key = family.lower()
            if key in seen_components:
                prev_tgt, prev_page = seen_components[key]
                findings.append(
                    Finding(
                        "duplicate_canonical_component",
                        f"{path} :: Component Families[{idx}]",
                        f"Duplicate canonical Component Family '{family}': "
                        f"owned by ({prev_tgt}, {prev_page}) and ({tgt}, {owner_page})",
                    )
                )
            else:
                seen_components[key] = (tgt, owner_page)

    # Validate Screen Artboards & cross-file single ownership
    seen_screens: dict[tuple[str, str, str], tuple[str, str]] = {}
    for idx, row in enumerate(parsed_rows.get("Screen Artboards", []), 1):
        tgt = row.get("Target", "_default").strip() if schema == "2" else "_default"
        if schema == "2" and tgt not in target_status:
            findings.append(
                Finding("unknown_target", f"{path} :: Screen Artboards[{idx}]", f"Undeclared Target '{tgt}'")
            )
        owner_page = row.get("Owner page", "").strip()
        artboard = row.get("Artboard", "").strip()
        scenario = row.get("Scenario", "").strip()
        viewport = row.get("Viewport", "").strip()
        p_class, err = classify_page_name(owner_page)
        if err or p_class != "feature":
            findings.append(
                Finding(
                    "invalid_screen_owner",
                    f"{path} :: Screen Artboards[{idx}]",
                    f"Screen artboard '{artboard}' owner page '{owner_page}' must be a canonical '<Module> / <Feature>' page",
                )
            )
        if target_status.get(tgt) != "Archived" and artboard:
            key = (artboard.lower(), scenario.lower(), viewport.lower())
            if key in seen_screens:
                prev_tgt, prev_page = seen_screens[key]
                findings.append(
                    Finding(
                        "duplicate_canonical_screen",
                        f"{path} :: Screen Artboards[{idx}]",
                        f"Duplicate canonical Screen Artboard '{artboard}' ({scenario} / {viewport}): "
                        f"owned by ({prev_tgt}, {prev_page}) and ({tgt}, {owner_page})",
                    )
                )
            else:
                seen_screens[key] = (tgt, owner_page)

    if "Verification" in sections:
        _, v_findings = parse_and_validate_verification_section(
            sections["Verification"], f"{path} :: ## Verification"
        )
        findings.extend(v_findings)

    return findings


def parse_and_validate_verification_section(
    lines: list[str],
    location: str,
    *,
    require_complete: bool = True,
) -> tuple[dict[str, Any], list[Finding]]:
    """Parse key-value bullets in a ## Verification section and validate fields."""
    raw_cfg: dict[str, Any] = {}
    findings: list[Finding] = []

    for ln in lines:
        stripped = ln.strip()
        if not stripped or stripped.startswith("<!--"):
            continue
        m = VERIFICATION_LINE_RE.match(stripped)
        if not m:
            findings.append(
                Finding(
                    "malformed_verification_line",
                    location,
                    f"Expected '- Key: value' entry in ## Verification, got: {stripped!r}",
                )
            )
            continue
        raw_key = WHITESPACE_RE.sub(" ", m.group(1).strip().lower())
        val = m.group(2).strip().strip("`")
        if raw_key not in VERIFICATION_KEY_MAP:
            findings.append(
                Finding(
                    "unknown_verification_key",
                    location,
                    f"Unknown ## Verification key '{m.group(1).strip()}'; allowed: {', '.join(sorted(VERIFICATION_KEY_MAP))}",
                )
            )
            continue
        norm_key = VERIFICATION_KEY_MAP[raw_key]
        if norm_key == "start_from_origin":
            if val.lower() not in ("true", "false"):
                findings.append(
                    Finding(
                        "invalid_verification_bool",
                        location,
                        f"'Start from origin' must be true or false, got '{val}'",
                    )
                )
            else:
                raw_cfg[norm_key] = val.lower() == "true"
        elif norm_key == "viewports":
            items = [v.strip() for v in val.split(",") if v.strip()]
            if not items:
                findings.append(
                    Finding(
                        "invalid_verification_viewports",
                        location,
                        "'Viewports' must list at least one viewport (e.g. '1440, 768, 390')",
                    )
                )
            else:
                raw_cfg[norm_key] = items
        else:
            raw_cfg[norm_key] = val

    if require_complete:
        findings.extend(_validate_verification_values(raw_cfg, location))
    return raw_cfg, findings


def _validate_verification_values(cfg: dict[str, Any], location: str) -> list[Finding]:
    findings: list[Finding] = []
    runner = cfg.get("runner", "local")
    if runner not in VALID_VERIFICATION_RUNNERS:
        findings.append(
            Finding(
                "invalid_verification_runner",
                location,
                f"Runner '{runner}' must be one of {sorted(VALID_VERIFICATION_RUNNERS)}",
            )
        )
    worktree = cfg.get("worktree", "match-branch")
    if worktree not in VALID_VERIFICATION_WORKTREES:
        findings.append(
            Finding(
                "invalid_verification_worktree",
                location,
                f"Worktree '{worktree}' must be one of {sorted(VALID_VERIFICATION_WORKTREES)}",
            )
        )
    rt = cfg.get("runtime_mode")
    if rt and rt not in VALID_RUNTIME_MODES:
        findings.append(
            Finding(
                "invalid_verification_runtime_mode",
                location,
                f"Runtime mode '{rt}' must be one of {sorted(VALID_RUNTIME_MODES)}",
            )
        )
    if runner == "remote-t3-thread" and not cfg.get("environment"):
        findings.append(
            Finding(
                "missing_verification_environment",
                location,
                "Runner 'remote-t3-thread' requires 'Environment' (linked machine hint or environmentId)",
            )
        )
    app_url = cfg.get("app_url")
    if app_url and not APP_URL_RE.match(app_url):
        findings.append(
            Finding(
                "invalid_verification_app_url",
                location,
                f"App URL '{app_url}' must be an http:// or https:// URL",
            )
        )
    return findings


def resolve_verification_config(repo_root: Path) -> tuple[dict[str, Any], list[Finding]]:
    """Resolve effective Verification config (docs/agents/paper.local.md > docs/agents/paper.md > local)."""
    merged: dict[str, Any] = {
        "runner": "local",
        "worktree": "match-branch",
        "start_from_origin": True,
    }
    sources: list[str] = []
    findings: list[Finding] = []

    for rel in ("docs/agents/paper.md", "docs/agents/paper.local.md"):
        p = repo_root / rel
        if not p.is_file():
            continue
        sections = parse_markdown_sections(p.read_text(encoding="utf-8", errors="replace"))
        if "Verification" not in sections:
            continue
        partial, f_list = parse_and_validate_verification_section(
            sections["Verification"], f"{p} :: ## Verification", require_complete=False
        )
        findings.extend(f_list)
        merged.update(partial)
        sources.append(rel)

    findings.extend(_validate_verification_values(merged, str(repo_root)))
    return {"config": merged, "sources": sources}, findings


def validate_pages_json(paths: list[Path]) -> tuple[dict[str, Any], list[Finding]]:
    findings: list[Finding] = []
    summary_files: list[dict[str, Any]] = []
    seen_components: dict[str, tuple[str, str]] = {}
    seen_screens: dict[str, tuple[str, str]] = {}

    for p in paths:
        if not p.is_file():
            findings.append(Finding("missing_file", str(p), f"Paper JSON not found: {p}"))
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        file_label = str(data.get("name") or p.stem)
        is_archived = str(data.get("status", "Active")).lower() == "archived"
        page_summaries: list[dict[str, Any]] = []

        for page in data.get("pages", []):
            pname = str(page.get("name", ""))
            p_class, err = classify_page_name(pname)
            nodes = page.get("nodes", [])
            page_summaries.append(
                {"page": pname, "classification": p_class, "node_count": len(nodes)}
            )
            if err:
                findings.append(Finding("page_arrangement", f"{file_label} :: {pname}", err))
                continue

            if p_class in ("sketch", "archive") or is_archived:
                continue

            for node in nodes:
                nname = str(node.get("name", "") if isinstance(node, dict) else node).strip()
                if not nname:
                    findings.append(
                        Finding(
                            "unnamed_surface",
                            f"{file_label} :: {pname}",
                            "Unnamed node on canonical page",
                        )
                    )
                    continue
                n_err = validate_surface_name(p_class, nname)
                if n_err:
                    findings.append(
                        Finding("surface_naming", f"{file_label} :: {pname} :: {nname}", n_err)
                    )
                    continue

                key = nname.lower()
                if p_class in ("module-components", "shared-components"):
                    if key in seen_components:
                        prev_f, prev_p = seen_components[key]
                        findings.append(
                            Finding(
                                "duplicate_canonical_component",
                                f"{file_label} :: {pname} :: {nname}",
                                f"Competes with canonical owner ({prev_f} :: {prev_p})",
                            )
                        )
                    else:
                        seen_components[key] = (file_label, pname)
                elif p_class == "feature":
                    if key in seen_screens:
                        prev_f, prev_p = seen_screens[key]
                        findings.append(
                            Finding(
                                "duplicate_canonical_screen",
                                f"{file_label} :: {pname} :: {nname}",
                                f"Competes with canonical owner ({prev_f} :: {prev_p})",
                            )
                        )
                    else:
                        seen_screens[key] = (file_label, pname)

        summary_files.append({"file": file_label, "pages": page_summaries})

    return {"files": summary_files}, findings


def validate_inventory(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not path.is_file():
        return [Finding("missing_file", str(path), f"Requirements inventory not found: {path}")]

    text = path.read_text(encoding="utf-8", errors="replace")
    # Locate first Markdown table with ID column
    lines = text.splitlines()
    table_start = None
    for idx, ln in enumerate(lines):
        if ln.strip().startswith("|") and "ID" in _split_md_row(ln):
            table_start = idx
            break

    if table_start is None:
        return [
            Finding(
                "missing_table",
                str(path),
                "Missing Requirements Inventory table with columns: ID | Requirement | Kind | Evidence | Status",
            )
        ]

    preamble = "\n".join(lines[:table_start]).lower()
    if not any(tok in preamble for tok in ("revision", "commit", "head")):
        findings.append(
            Finding(
                "missing_metadata",
                str(path),
                "Header should record the inspected revision/commit",
            )
        )
    if not any(tok in preamble for tok in ("boundary", "area", "scope")):
        findings.append(
            Finding(
                "missing_metadata",
                str(path),
                "Header should state the inspected product boundary",
            )
        )

    headers, rows, _ = parse_section_table(lines[table_start:])
    if headers is None:
        return [Finding("malformed_table", str(path), "Requirements Inventory table is malformed")]

    missing_cols = [c for c in INVENTORY_REQUIRED_COLS if c not in headers]
    if missing_cols:
        findings.append(
            Finding(
                "missing_columns",
                str(path),
                f"Missing required column(s): {', '.join(missing_cols)}",
            )
        )
        return findings

    if not rows:
        findings.append(Finding("empty_inventory", str(path), "Requirements table has zero rows"))

    seen_ids: set[str] = set()
    for idx, row in enumerate(rows, 1):
        rid = row.get("ID", "").strip()
        req = row.get("Requirement", "").strip()
        kind = row.get("Kind", "").strip()
        ev = row.get("Evidence", "").strip()
        status = row.get("Status", "").strip()
        loc = f"{path} :: row {idx} ({rid or 'no-id'})"

        if not rid:
            findings.append(Finding("missing_id", loc, "Requirement ID is empty"))
        elif not INVENTORY_ID_RE.match(rid):
            findings.append(
                Finding(
                    "invalid_id_format",
                    loc,
                    f"Requirement ID '{rid}' must use stable 'R-<number>' format (e.g. R-1, R-12)",
                )
            )
        elif rid in seen_ids:
            findings.append(Finding("duplicate_id", loc, f"Duplicate requirement ID '{rid}'"))
        else:
            seen_ids.add(rid)

        if not req:
            findings.append(Finding("missing_requirement", loc, "Requirement description is empty"))
        if kind not in VALID_INVENTORY_KINDS:
            findings.append(
                Finding("invalid_kind", loc, f"Kind '{kind}' must be 'Visible' or 'Nonvisual'")
            )
        if not ev:
            findings.append(Finding("missing_evidence", loc, "Code evidence is empty"))
        if status not in VALID_INVENTORY_STATUSES and not ABSENT_STATUS_RE.match(status):
            findings.append(
                Finding(
                    "invalid_status",
                    loc,
                    f"Status '{status}' must be Keep, Change, Retire, or 'Absent at <revision>'",
                )
            )

    return findings


def _render_md_table(headers: list[str], rows: list[dict[str, str]]) -> str:
    if not rows:
        return "None observed"
    out = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for r in rows:
        vals = [r.get(h, "").replace("|", r"\|") for h in headers]
        out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


def upgrade_schema1_to_schema2(
    path: Path,
    *,
    existing_label: str,
    existing_status: str,
    existing_scope: str,
    add_targets: list[dict[str, str]],
) -> str:
    text = path.read_text(encoding="utf-8")
    sections = parse_markdown_sections(text)

    # Parse Schema 1 ## Paper Target key-value block or table
    t_block = "\n".join(sections.get("Paper Target", []))
    def _kv(key: str) -> str:
        m = re.search(rf"^\s*[-*]?\s*\**{re.escape(key)}\**\s*:\s*(.+?)\s*$", t_block, re.I | re.M)
        return m.group(1).strip() if m else ""

    t_headers, t_rows, _ = parse_section_table(sections.get("Paper Target", []))
    if t_rows:
        r0 = t_rows[0]
        ex_file = r0.get("File", "")
        ex_url = r0.get("URL", "")
        ex_fid = r0.get("File ID hint", "")
        ex_insp = r0.get("Inspected", "")
    else:
        ex_file = _kv("File") or existing_label
        ex_url = _kv("URL")
        ex_fid = _kv("File ID hint") or _kv("File ID")
        ex_insp = _kv("Inspected")

    targets = [
        {
            "Target": existing_label,
            "File": ex_file,
            "URL": ex_url,
            "File ID hint": ex_fid,
            "Scope": existing_scope,
            "Status": existing_status,
            "Inspected": ex_insp,
        },
        *add_targets,
    ]

    def _carry(sec_name: str, add_target_col: bool) -> str:
        _, rows, _ = parse_section_table(sections.get(sec_name, []))
        out_rows = []
        for r in rows:
            nr = dict(r)
            if add_target_col:
                nr["Target"] = existing_label
            out_rows.append(nr)
        return _render_md_table(SCHEMA2_TABLES[sec_name], out_rows)

    parts = [
        "# Paper Manifest",
        "",
        "Schema: 2",
        "",
        "## Paper Targets",
        "",
        _render_md_table(SCHEMA2_TABLES["Paper Targets"], targets),
        "",
        "## Pages",
        "",
        _carry("Pages", True),
        "",
        "## Component Families",
        "",
        _carry("Component Families", True),
        "",
        "## Screen Artboards",
        "",
        _carry("Screen Artboards", True),
        "",
        "## UI System Context",
        "",
        _carry("UI System Context", False),
    ]

    if "Paper sync pending" in sections:
        parts.extend(["", "## Paper sync pending", *sections["Paper sync pending"]])
    if "Verification" in sections:
        parts.extend(["", "## Verification", *sections["Verification"]])

    return "\n".join(parts).rstrip() + "\n"


def _portable_path(path: Path, repo_root: Path) -> str:
    """Return a clean repo-relative POSIX path when inside repo_root, else absolute."""
    try:
        return path.resolve().relative_to(repo_root).as_posix()
    except ValueError:
        return str(path.resolve())


def detect_tools(repo_root: Path, *, home_dir: Path | None = None) -> dict[str, Any]:
    """Locate installed impeccable assets and real browser runtimes deterministically."""
    repo_root = repo_root.resolve()
    home = (home_dir or Path.home()).resolve()

    candidates = [
        repo_root / ".agents" / "skills" / "impeccable",
        repo_root / ".claude" / "skills" / "impeccable",
        repo_root / ".skillshare" / "skills" / "impeccable",
        home / ".agents" / "skills" / "impeccable",
        home / ".claude" / "skills" / "impeccable",
        home / ".config" / "skillshare" / "skills" / "impeccable",
    ]
    checked: list[str] = []
    imp_info: dict[str, Any] = {"found": False, "checked_paths": checked}

    for base in candidates:
        for cand in (base, base / "impeccable"):
            skill_md = cand / "SKILL.md"
            checked.append(_portable_path(skill_md, repo_root))
            if skill_md.is_file():
                ref = cand / "reference"
                cli = cand / "scripts" / "impeccable"
                imp_info = {
                    "found": True,
                    "root": _portable_path(cand, repo_root),
                    "skill_md": _portable_path(skill_md, repo_root),
                    "critique_rubric": _portable_path(ref / "critique-rubric.md", repo_root)
                    if (ref / "critique-rubric.md").is_file()
                    else None,
                    "audit_md": _portable_path(ref / "audit.md", repo_root)
                    if (ref / "audit.md").is_file()
                    else None,
                    "audit_native_md": _portable_path(ref / "audit.native.md", repo_root)
                    if (ref / "audit.native.md").is_file()
                    else None,
                    "craft_floor": _portable_path(ref / "craft-floor.md", repo_root)
                    if (ref / "craft-floor.md").is_file()
                    else None,
                    "cli": _portable_path(cli, repo_root) if cli.is_file() else None,
                    "checked_paths": checked,
                }
                break
        if imp_info["found"]:
            break

    available_browsers: list[dict[str, str]] = []
    if imp_info.get("cli"):
        available_browsers.append({"kind": "impeccable-cli", "path": str(imp_info["cli"])})
    for cmd in ("agent-browser", "google-chrome", "chromium", "chromium-browser", "playwright"):
        hit = shutil.which(cmd)
        if hit:
            available_browsers.append({"kind": cmd, "path": hit})
    for bin_name in ("playwright", "puppeteer"):
        local_bin = repo_root / "node_modules" / ".bin" / bin_name
        if local_bin.is_file():
            available_browsers.append(
                {"kind": f"local-{bin_name}", "path": _portable_path(local_bin, repo_root)}
            )
    for app_path in (
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        Path("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"),
    ):
        if app_path.is_file():
            available_browsers.append({"kind": "chrome-app", "path": str(app_path)})

    return {
        "impeccable": imp_info,
        "browsers": {
            "has_real_browser": bool(available_browsers),
            "available": available_browsers,
        },
    }


def validate_parity_report(data: dict[str, Any], location: str = "<report>") -> list[Finding]:
    """Mechanically enforce canvas, code-parity, live-parity, and delivery verdict invariants."""
    findings: list[Finding] = []
    mode = str(data.get("mode", "")).strip().lower()
    verdict = str(data.get("verdict", "")).strip()
    verdict_low = verdict.lower()

    if mode not in VALID_PARITY_MODES:
        return [
            Finding(
                "invalid_parity_mode",
                location,
                f"Mode '{mode}' must be one of {sorted(VALID_PARITY_MODES)}",
            )
        ]
    if not verdict:
        findings.append(Finding("missing_verdict", location, "Verification report verdict is empty"))

    provenance = str(data.get("impeccable_provenance", "")).strip()
    is_canvas_pass = (
        mode == "canvas"
        and "paper verified" in verdict_low
        and "blocked" not in verdict_low
    )
    is_converged_live = (
        mode in ("live-parity", "delivery")
        and "pending evidence" not in verdict_low
        and "blocked" not in verdict_low
        and "not delivery verified" not in verdict_low
        and "not verified" not in verdict_low
    )
    if mode in ("canvas", "delivery"):
        if not provenance or not IMPECCABLE_PROVENANCE_RE.match(provenance):
            findings.append(
                Finding(
                    "missing_impeccable_provenance",
                    location,
                    "Canvas and delivery verification require impeccable_provenance "
                    "('loaded <path>' or 'unavailable (<checked paths>)')",
                )
            )
        elif re.match(r"^(?:impeccable:\s*)?loaded\s+", provenance, re.I) and (
            is_canvas_pass or is_converged_live
        ):
            scores = data.get("impeccable_scores")
            if not isinstance(scores, dict) or not scores:
                findings.append(
                    Finding(
                        "missing_impeccable_scores",
                        location,
                        "When impeccable is loaded, canvas/delivery reports must include non-empty "
                        "impeccable_scores (rubric dimension -> numeric score or per-viewport dict)",
                    )
                )

    if mode == "canvas":
        if any(tok in verdict_low for tok in ("delivery verified", "full agreement", "live parity")):
            findings.append(
                Finding(
                    "conflated_canvas_verdict",
                    location,
                    f"Canvas-only verification cannot claim '{verdict}'; use 'Paper Verified (Canvas-Only — Code Not Verified)' or 'Blocked'",
                )
            )
        if "paper verified" in verdict_low and "canvas-only" not in verdict_low:
            findings.append(
                Finding(
                    "ambiguous_canvas_verdict",
                    location,
                    "Canvas verdict must explicitly state 'Canvas-Only' so it is not conflated with code parity",
                )
            )
        if "paper verified" in verdict_low and "blocked" not in verdict_low:
            p0 = int(data.get("p0", 0) or 0)
            p1 = int(data.get("p1", 0) or 0)
            if p0 > 0 or p1 > 0:
                findings.append(
                    Finding(
                        "unresolved_blocking_findings",
                        location,
                        f"Cannot declare Paper Verified with unresolved blockers (p0={p0}, p1={p1})",
                    )
                )

    if mode == "delivery" and verdict:
        valid_delivery_verdict = (
            ("delivery verified" in verdict_low and "converged" in verdict_low)
            or "blocked" in verdict_low
            or "pending evidence" in verdict_low
        )
        if not valid_delivery_verdict:
            findings.append(
                Finding(
                    "invalid_delivery_verdict",
                    location,
                    f"Delivery verdict '{verdict}' must be 'Delivery Verified (CONVERGED)', 'Blocked (...)', or 'Pending Evidence (...)'",
                )
            )

    if mode == "code-parity":
        if any(tok in verdict_low for tok in ("delivery verified", "live parity", "full agreement")):
            findings.append(
                Finding(
                    "static_claims_live_parity",
                    location,
                    f"Static code-parity cannot claim '{verdict}'; rendered pixels are not verified",
                )
            )

    evidence_sources = [str(s).strip().lower() for s in data.get("evidence_sources", []) if str(s).strip()]
    if mode in ("live-parity", "delivery"):
        non_browser = [
            s for s in evidence_sources if any(tok in s for tok in NON_BROWSER_EVIDENCE)
        ]
        has_browser_evidence = any(
            not any(tok in s for tok in NON_BROWSER_EVIDENCE) for s in evidence_sources
        )
        if is_converged_live and not has_browser_evidence:
            if non_browser:
                findings.append(
                    Finding(
                        "non_browser_visual_evidence",
                        location,
                        f"{mode} cannot pass using non-browser evidence {non_browser}; real browser screenshots are required",
                    )
                )
            else:
                findings.append(
                    Finding(
                        "missing_browser_evidence",
                        location,
                        f"{mode} requires at least one real browser source in evidence_sources (or mark verdict 'Pending Evidence')",
                    )
                )

    rows = data.get("rows", [])
    if mode in ("code-parity", "live-parity", "delivery") and not rows and "pending evidence" not in verdict_low:
        findings.append(
            Finding("empty_parity_matrix", location, "Parity report must include at least one inspected row")
        )

    blocking_code_rows = 0
    for idx, row in enumerate(rows, 1):
        rloc = f"{location} :: row {idx}"
        bucket = str(row.get("bucket", "")).strip()
        if bucket not in VALID_LEDGER_BUCKETS:
            findings.append(
                Finding(
                    "invalid_ledger_bucket",
                    rloc,
                    f"Bucket '{bucket}' must be one of {sorted(VALID_LEDGER_BUCKETS)}",
                )
            )
        paper_ref = str(row.get("paper_ref", "")).strip()
        if bucket != "Uncovered in Paper" and not paper_ref:
            findings.append(Finding("missing_paper_ref", rloc, "Row requires a verified paper_ref"))
        if bucket == "Uncovered in Paper":
            route_blob = " ".join(
                str(row.get(k, "") or "") for k in ("next_job", "disposition", "owner", "route", "notes")
            ).lower()
            if "reconcile" not in route_blob and "paper sync pending" not in route_blob:
                findings.append(
                    Finding(
                        "missing_uncovered_routing",
                        rloc,
                        "Uncovered in Paper row must route to Reconcile or record 'Paper sync pending' "
                        "(e.g. next_job='Reconcile', disposition='Implemented — Paper sync pending')",
                    )
                )
        if mode in ("code-parity", "delivery") and bucket != "Pending Evidence":
            code_ref = str(row.get("code_ref", "")).strip()
            if not code_ref:
                findings.append(
                    Finding(
                        "missing_code_ref",
                        rloc,
                        f"{mode} row requires a verified code_ref (e.g. 'src/path/File.tsx:42')",
                    )
                )
        if is_converged_live and not str(row.get("live_screenshot", "")).strip():
            findings.append(
                Finding(
                    "missing_live_screenshot",
                    rloc,
                    f"{mode} row requires a live_screenshot path (or mark verdict 'Pending Evidence')",
                )
            )
        sev = str(row.get("severity", "")).strip().upper()
        if bucket in ("Code Drift", "Missing in Code") and sev in ("P0", "P1"):
            blocking_code_rows += 1

    is_delivery_pass = (
        mode == "delivery"
        and ("converged" in verdict_low or "delivery verified" in verdict_low)
        and "not verified" not in verdict_low
        and "pending" not in verdict_low
        and "blocked" not in verdict_low
    )
    if is_delivery_pass:
        p0 = int(data.get("p0", 0) or 0)
        p1 = int(data.get("p1", 0) or 0)
        if p0 > 0 or p1 > 0 or blocking_code_rows > 0:
            findings.append(
                Finding(
                    "unresolved_blocking_findings",
                    location,
                    f"Cannot declare CONVERGED with unresolved blockers (p0={p0}, p1={p1}, blocking_rows={blocking_code_rows})",
                )
            )
        if data.get("automated_checks_passed") is not True:
            findings.append(
                Finding(
                    "failed_automated_checks",
                    location,
                    "Delivery Verified (CONVERGED) requires automated_checks_passed=true",
                )
            )

    return findings


def _emit(findings: list[Finding], as_json: bool, extra: dict[str, Any] | None = None) -> int:
    if as_json:
        payload: dict[str, Any] = {
            "ok": not findings,
            "findings": [asdict(f) for f in findings],
        }
        if extra:
            payload.update(extra)
        print(json.dumps(payload, indent=2))
    else:
        if not findings:
            print("OK: No Structure Findings or schema violations.")
        else:
            print(f"Found {len(findings)} violation(s):")
            for f in findings:
                print(f"- [{f.code}] {f.location}: {f.message}")
    return 0 if not findings else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate paper-design manifests, page trees, and inventories.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_man = sub.add_parser("manifest", help="Validate docs/agents/paper.md (Schema 1 or 2).")
    p_man.add_argument("path", type=Path)
    p_man.add_argument("--json", action="store_true")

    p_pages = sub.add_parser("pages", help="Validate Paper page-tree JSON file(s).")
    p_pages.add_argument("paths", nargs="+", type=Path)
    p_pages.add_argument("--json", action="store_true")

    p_inv = sub.add_parser("inventory", help="Validate docs/agents/design-inventory/<area>.md.")
    p_inv.add_argument("path", type=Path)
    p_inv.add_argument("--json", action="store_true")

    p_vc = sub.add_parser(
        "verification-config",
        help="Resolve & validate ## Verification (docs/agents/paper.local.md > docs/agents/paper.md).",
    )
    p_vc.add_argument("repo_root", type=Path, nargs="?", default=Path("."))
    p_vc.add_argument("--json", action="store_true")

    p_dt = sub.add_parser(
        "detect-tools",
        help="Locate installed impeccable skill/CLI and available real browser runtimes.",
    )
    p_dt.add_argument("repo_root", type=Path, nargs="?", default=Path("."))
    p_dt.add_argument("--json", action="store_true")

    p_pc = sub.add_parser(
        "parity-check",
        help="Validate canvas, code-parity, live-parity, or delivery verification report JSON.",
    )
    p_pc.add_argument("path", type=Path)
    p_pc.add_argument("--json", action="store_true")

    p_upg = sub.add_parser("upgrade-manifest", help="Upgrade Schema 1 manifest to Schema 2.")
    p_upg.add_argument("path", type=Path)
    p_upg.add_argument("--existing-label", default="v1")
    p_upg.add_argument("--existing-status", choices=sorted(VALID_TARGET_STATUSES), default="Full")
    p_upg.add_argument("--existing-scope", default="Existing surfaces")
    p_upg.add_argument(
        "--add-target",
        action="append",
        default=[],
        help="Add target as 'Target|File|URL|File ID hint|Scope|Status|Inspected'",
    )
    p_upg.add_argument("--write", action="store_true", help="Write in place instead of stdout.")

    args = parser.parse_args()

    if args.cmd == "manifest":
        return _emit(validate_manifest(args.path), args.json)
    if args.cmd == "pages":
        extra, findings = validate_pages_json(args.paths)
        return _emit(findings, args.json, extra=extra)
    if args.cmd == "inventory":
        return _emit(validate_inventory(args.path), args.json)
    if args.cmd == "verification-config":
        extra, findings = resolve_verification_config(args.repo_root)
        return _emit(findings, args.json, extra=extra)
    if args.cmd == "detect-tools":
        info = detect_tools(args.repo_root)
        if args.json:
            print(json.dumps(info, indent=2))
        else:
            imp = info["impeccable"]
            print(f"impeccable: {'loaded ' + imp['skill_md'] if imp['found'] else 'unavailable'}")
            browsers = [f"{b['kind']} ({b['path']})" for b in info["browsers"]["available"]]
            print("browsers:", ", ".join(browsers) if browsers else "none found")
        return 0
    if args.cmd == "parity-check":
        if not args.path.is_file():
            return _emit([Finding("missing_file", str(args.path), f"Report not found: {args.path}")], args.json)
        data = json.loads(args.path.read_text(encoding="utf-8"))
        return _emit(validate_parity_report(data, str(args.path)), args.json)
    if args.cmd == "upgrade-manifest":
        added: list[dict[str, str]] = []
        for raw in args.add_target:
            cols = [c.strip() for c in raw.split("|")]
            if len(cols) != 7:
                print(
                    "Error: --add-target requires 7 pipe-delimited fields: "
                    "Target|File|URL|File ID hint|Scope|Status|Inspected",
                    file=sys.stderr,
                )
                return 2
            added.append(dict(zip(SCHEMA2_TABLES["Paper Targets"], cols)))
        rendered = upgrade_schema1_to_schema2(
            args.path,
            existing_label=args.existing_label,
            existing_status=args.existing_status,
            existing_scope=args.existing_scope,
            add_targets=added,
        )
        if args.write:
            args.path.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
