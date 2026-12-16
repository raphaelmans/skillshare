#!/usr/bin/env python3
"""Mechanical validator for tool-agnostic me-design workflows (with composable AdapterSpec support).

Subcommands:
  inventory <path|->           Validate a Requirements Inventory Markdown table (file path or '-' for stdin).
  detect-tools [root]          Locate installed impeccable assets and real browser runtimes.
  verify-check <report|->      Validate rendered-review and rendered verification report JSON (file or '-').
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

VALID_INVENTORY_KINDS = {"Visible", "Nonvisual"}
VALID_INVENTORY_STATUSES = {"Keep", "Change", "Retire"}
STANDALONE_VERIFY_MODES = frozenset({"rendered-review", "rendered"})
ADAPTER_PARITY_MODES = frozenset({"code-parity", "live-parity", "delivery"})
ADAPTER_EXTRA_MODES = frozenset({"canvas"}) | ADAPTER_PARITY_MODES
LIVE_BROWSER_MODES = frozenset({"rendered-review", "rendered", "live-parity", "delivery"})
IMPECCABLE_REQUIRED_MODES = frozenset({"rendered-review", "rendered", "canvas", "delivery"})

BASE_LEDGER_BUCKETS = frozenset({"Matched", "Code Drift", "Missing in Code", "Pending Evidence"})
LIVE_CLAIM_TOKENS = ("delivery verified", "design verified", "live parity", "full agreement")
CONVERGED_VERDICT_SPECS: dict[str, tuple[str, str, str]] = {
    "rendered": ("design verified", "invalid_rendered_verdict", "Design Verified (CONVERGED)"),
    "delivery": ("delivery verified", "invalid_delivery_verdict", "Delivery Verified (CONVERGED)"),
}
NON_BROWSER_EVIDENCE = {"vitest", "jest", "jsdom", "happy-dom", "lint", "tsc", "static", "check:design"}
IMPECCABLE_PROVENANCE_RE = re.compile(
    r"^(?:impeccable:\s*)?(?:(loaded)\s+\S+|(unavailable)\b)",
    re.IGNORECASE,
)
ABSENT_STATUS_RE = re.compile(r"^Absent at \S+", re.IGNORECASE)
INVENTORY_ID_RE = re.compile(r"^R-\d+$")
SEPARATOR_CELL_RE = re.compile(r":?-{3,}:?")

INVENTORY_REQUIRED_COLS = ["ID", "Requirement", "Kind", "Evidence", "Status"]


@dataclass
class Finding:
    code: str
    location: str
    message: str


@dataclass(frozen=True)
class AdapterSpec:
    """Declarative verification adapter specification for canvas tools composing me-design."""

    tool_name: str
    ref_keys: tuple[str, ...] = ("reference_ref",)
    uncovered_buckets: tuple[str, ...] = ("Uncovered in Reference",)
    canvas_verdict_prefix: str = "canvas verified"
    routing_keywords: tuple[str, ...] = ("reconcile", "sync pending")


def read_input_text(
    source: str | Path,
    missing_label: str,
    *,
    errors: str = "strict",
) -> tuple[str | None, str, Finding | None]:
    """Read UTF-8 text from stdin ('-') or a file path, returning (text, location, finding)."""
    if str(source) == "-":
        return sys.stdin.read(), "<stdin>", None
    path = Path(source)
    if not path.is_file():
        return None, str(path), Finding("missing_file", str(path), f"{missing_label} not found: {path}")
    return path.read_text(encoding="utf-8", errors=errors), str(path), None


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
    return bool(cells) and all(SEPARATOR_CELL_RE.fullmatch(c) for c in cells)


def parse_markdown_table(
    lines: list[str],
    start: int,
    headers: list[str],
) -> list[dict[str, str]] | None:
    """Stream-parse a Markdown table body starting at the separator line at `start`."""
    table_iter = (s for ln in itertools.islice(lines, start, None) if (s := ln.strip()).startswith("|"))
    sep_line = next(table_iter, None)
    if sep_line is None or not _is_separator_row(_split_md_row(sep_line)):
        return None

    num_cols = len(headers)
    rows: list[dict[str, str]] = []
    for raw in table_iter:
        cells = _split_md_row(raw)
        if len(cells) < num_cols:
            cells.extend([""] * (num_cols - len(cells)))
        rows.append(dict(zip(headers, cells)))
    return rows


def validate_inventory_text(text: str, location: str = "<stdin>") -> list[Finding]:
    """Validate a Requirements Inventory Markdown document from text."""
    findings: list[Finding] = []
    lines = text.splitlines()
    table_start = None
    header_cells: list[str] | None = None
    for idx, ln in enumerate(lines):
        if ln.strip().startswith("|"):
            cells = _split_md_row(ln)
            if "ID" in cells:
                table_start = idx
                header_cells = cells
                break

    if table_start is None or header_cells is None:
        return [
            Finding(
                "missing_table",
                location,
                "Missing Requirements Inventory table with columns: ID | Requirement | Kind | Evidence | Status",
            )
        ]

    preamble = "\n".join(lines[:table_start]).lower()
    if not any(tok in preamble for tok in ("revision", "commit", "head")):
        findings.append(
            Finding(
                "missing_metadata",
                location,
                "Header should record the inspected revision/commit",
            )
        )
    if not any(tok in preamble for tok in ("boundary", "area", "scope")):
        findings.append(
            Finding(
                "missing_metadata",
                location,
                "Header should state the inspected product boundary",
            )
        )

    rows = parse_markdown_table(lines, start=table_start + 1, headers=header_cells)
    if rows is None:
        return [Finding("malformed_table", location, "Requirements Inventory table is malformed")]

    missing_cols = [c for c in INVENTORY_REQUIRED_COLS if c not in header_cells]
    if missing_cols:
        findings.append(
            Finding(
                "missing_columns",
                location,
                f"Missing required column(s): {', '.join(missing_cols)}",
            )
        )
        return findings

    if not rows:
        findings.append(Finding("empty_inventory", location, "Requirements table has zero rows"))

    seen_ids: set[str] = set()
    for idx, row in enumerate(rows, 1):
        rid = row.get("ID", "")
        req = row.get("Requirement", "")
        kind = row.get("Kind", "")
        ev = row.get("Evidence", "")
        status = row.get("Status", "")
        loc = f"{location} :: row {idx} ({rid or 'no-id'})"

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


def validate_inventory(source: Path | str) -> list[Finding]:
    text, loc, missing = read_input_text(source, "Requirements inventory", errors="replace")
    if missing is not None:
        return [missing]
    return validate_inventory_text(text or "", loc)


def _portable_path(path: Path, repo_root: Path) -> str:
    """Return a clean repo-relative POSIX path when inside repo_root, else absolute."""
    resolved = path.resolve()
    try:
        return resolved.relative_to(repo_root).as_posix()
    except ValueError:
        return str(resolved)


def _opt_file(path: Path, repo_root: Path) -> str | None:
    return _portable_path(path, repo_root) if path.is_file() else None


def detect_tools(repo_root: Path, *, home_dir: Path | None = None) -> dict[str, Any]:
    """Locate installed impeccable assets and real browser runtimes deterministically."""
    repo_root = repo_root.resolve()
    home = (home_dir or Path.home()).resolve()

    candidates = (
        repo_root / ".agents" / "skills" / "impeccable",
        repo_root / ".claude" / "skills" / "impeccable",
        repo_root / ".skillshare" / "skills" / "impeccable",
        home / ".agents" / "skills" / "impeccable",
        home / ".claude" / "skills" / "impeccable",
        home / ".config" / "skillshare" / "skills" / "impeccable",
    )
    checked: list[str] = []
    imp_info: dict[str, Any] = {"found": False, "checked_paths": checked}

    for cand in (p for base in candidates for p in (base, base / "impeccable")):
        skill_md = cand / "SKILL.md"
        skill_md_str = _portable_path(skill_md, repo_root)
        checked.append(skill_md_str)
        if skill_md.is_file():
            ref = cand / "reference"
            imp_info = {
                "found": True,
                "root": _portable_path(cand, repo_root),
                "skill_md": skill_md_str,
                "critique_rubric": _opt_file(ref / "critique-rubric.md", repo_root),
                "audit_md": _opt_file(ref / "audit.md", repo_root),
                "audit_native_md": _opt_file(ref / "audit.native.md", repo_root),
                "craft_floor": _opt_file(ref / "craft-floor.md", repo_root),
                "cli": _opt_file(cand / "scripts" / "impeccable", repo_root),
                "checked_paths": checked,
            }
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


def _check_blockers(
    data: dict[str, Any],
    location: str,
    label: str,
    blocking_rows: int = 0,
) -> list[Finding]:
    p0 = int(data.get("p0", 0) or 0)
    p1 = int(data.get("p1", 0) or 0)
    if p0 > 0 or p1 > 0 or blocking_rows > 0:
        detail = f"p0={p0}, p1={p1}" + (f", blocking_rows={blocking_rows}" if blocking_rows else "")
        return [
            Finding(
                "unresolved_blocking_findings",
                location,
                f"Cannot declare {label} with unresolved blockers ({detail})",
            )
        ]
    return []


def validate_verification_report(
    data: dict[str, Any],
    location: str = "<report>",
    *,
    adapter: AdapterSpec | None = None,
) -> list[Finding]:
    """Enforce standalone verification invariants and, when `adapter` is supplied, adapter parity invariants."""
    findings: list[Finding] = []
    mode = str(data.get("mode", "")).strip().lower()
    verdict = str(data.get("verdict", "")).strip()
    verdict_low = verdict.lower()

    allowed_modes = STANDALONE_VERIFY_MODES | (ADAPTER_EXTRA_MODES if adapter is not None else frozenset())
    if mode not in allowed_modes:
        return [
            Finding(
                "invalid_verify_mode",
                location,
                f"Mode '{mode}' must be one of {sorted(allowed_modes)}",
            )
        ]
    if not verdict:
        findings.append(Finding("missing_verdict", location, "Verification report verdict is empty"))

    canvas_prefix = adapter.canvas_verdict_prefix.lower() if adapter else "canvas verified"
    is_canvas_pass = (
        mode == "canvas"
        and canvas_prefix in verdict_low
        and "blocked" not in verdict_low
    )
    is_live_verified = (
        mode in LIVE_BROWSER_MODES
        and not any(
            tok in verdict_low
            for tok in ("pending evidence", "blocked", "not verified", "not design verified", "not delivery verified")
        )
    )

    if mode in IMPECCABLE_REQUIRED_MODES:
        provenance = str(data.get("impeccable_provenance", "")).strip()
        prov_match = IMPECCABLE_PROVENANCE_RE.match(provenance)
        if not prov_match:
            findings.append(
                Finding(
                    "missing_impeccable_provenance",
                    location,
                    f"{mode} verification requires impeccable_provenance "
                    "('loaded <path>' or 'unavailable (<checked paths>)')",
                )
            )
        elif (is_canvas_pass or is_live_verified) and prov_match.group(1):
            scores = data.get("impeccable_scores")
            if not isinstance(scores, dict) or not scores:
                findings.append(
                    Finding(
                        "missing_impeccable_scores",
                        location,
                        "When impeccable is loaded, verification reports must include non-empty "
                        "impeccable_scores (rubric dimension -> numeric score or per-viewport dict)",
                    )
                )

    if mode == "rendered-review":
        if verdict and "ui review checked" not in verdict_low and "pending evidence" not in verdict_low:
            findings.append(
                Finding(
                    "invalid_review_verdict",
                    location,
                    f"Rendered review verdict '{verdict}' must be "
                    "'UI Review Checked (Rendered Screenshots Verified)' or 'Pending Evidence (...)'",
                )
            )
    elif mode in CONVERGED_VERDICT_SPECS:
        if verdict:
            phrase, err_code, canonical = CONVERGED_VERDICT_SPECS[mode]
            if not ((phrase in verdict_low and "converged" in verdict_low) or "blocked" in verdict_low or "pending evidence" in verdict_low):
                findings.append(
                    Finding(
                        err_code,
                        location,
                        f"{mode} verdict '{verdict}' must be '{canonical}', 'Blocked (...)', or 'Pending Evidence (...)'",
                    )
                )
    elif mode == "canvas":
        tool_label = adapter.tool_name if adapter else "Canvas"
        if any(tok in verdict_low for tok in LIVE_CLAIM_TOKENS):
            findings.append(
                Finding(
                    "conflated_canvas_verdict",
                    location,
                    f"Canvas-only verification cannot claim '{verdict}'; "
                    f"use '{tool_label} Verified (Canvas-Only — Code Not Verified)' or 'Blocked'",
                )
            )
        if canvas_prefix in verdict_low and "canvas-only" not in verdict_low:
            findings.append(
                Finding(
                    "ambiguous_canvas_verdict",
                    location,
                    "Canvas verdict must explicitly state 'Canvas-Only' so it is not conflated with code parity",
                )
            )
        if is_canvas_pass:
            findings.extend(_check_blockers(data, location, f"{tool_label} Verified"))
    elif mode == "code-parity":
        if any(tok in verdict_low for tok in LIVE_CLAIM_TOKENS):
            findings.append(
                Finding(
                    "static_claims_live_parity",
                    location,
                    f"Static code-parity cannot claim '{verdict}'; rendered pixels are not verified",
                )
            )

    if is_live_verified:
        evidence_sources = [s.lower() for raw in data.get("evidence_sources", []) if (s := str(raw).strip())]
        non_browser = [s for s in evidence_sources if any(tok in s for tok in NON_BROWSER_EVIDENCE)]
        if len(non_browser) == len(evidence_sources):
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
    if mode != "canvas" and not rows and "pending evidence" not in verdict_low:
        findings.append(
            Finding("empty_report_rows", location, "Verification report must include at least one inspected row")
        )

    is_adapter_parity = mode in ADAPTER_PARITY_MODES and adapter is not None
    valid_buckets = BASE_LEDGER_BUCKETS | (set(adapter.uncovered_buckets) if adapter else set())
    uncovered_buckets = set(adapter.uncovered_buckets) if adapter else set()
    ref_keys = adapter.ref_keys if adapter else ("reference_ref",)
    routing_keywords = adapter.routing_keywords if adapter else ("reconcile", "sync pending")

    blocking_code_rows = 0
    for idx, row in enumerate(rows, 1):
        rloc = f"{location} :: row {idx}"
        bucket = str(row.get("bucket", "")).strip()
        sev = str(row.get("severity", "")).strip().upper()
        is_pending_row = bucket == "Pending Evidence" or str(row.get("status", "")).strip().lower() == "pending evidence"

        if is_adapter_parity:
            if bucket not in valid_buckets:
                findings.append(
                    Finding(
                        "invalid_ledger_bucket",
                        rloc,
                        f"Bucket '{bucket}' must be one of {sorted(valid_buckets)}",
                    )
                )
            ref = next((val for k in ref_keys if (val := str(row.get(k, "") or "").strip())), "")
            if bucket not in uncovered_buckets and not ref:
                findings.append(
                    Finding(
                        "missing_reference_ref",
                        rloc,
                        f"Row requires a verified reference ({' or '.join(ref_keys)})",
                    )
                )
            if bucket in uncovered_buckets:
                route_blob = " ".join(
                    str(row.get(k, "") or "") for k in ("next_job", "disposition", "owner", "route", "notes")
                ).lower()
                if not any(kw in route_blob for kw in routing_keywords):
                    findings.append(
                        Finding(
                            "missing_uncovered_routing",
                            rloc,
                            "Uncovered row must route to Reconcile or record 'sync pending' "
                            "(e.g. next_job='Reconcile', disposition='Implemented — sync pending')",
                        )
                    )
            if bucket in ("Code Drift", "Missing in Code") and sev in ("P0", "P1"):
                blocking_code_rows += 1
        elif mode == "rendered" and sev in ("P0", "P1"):
            blocking_code_rows += 1

        if mode in ("code-parity", "delivery", "rendered-review", "rendered") and not is_pending_row:
            if not str(row.get("code_ref", "")).strip():
                findings.append(
                    Finding(
                        "missing_code_ref",
                        rloc,
                        f"{mode} row requires a verified code_ref (e.g. 'src/path/File.tsx:42')",
                    )
                )
        if is_live_verified and not is_pending_row and not str(row.get("live_screenshot", "")).strip():
            findings.append(
                Finding(
                    "missing_live_screenshot",
                    rloc,
                    f"{mode} row requires a live_screenshot path (or mark verdict 'Pending Evidence')",
                )
            )

    if mode in CONVERGED_VERDICT_SPECS and is_live_verified:
        phrase = CONVERGED_VERDICT_SPECS[mode][0]
        if "converged" in verdict_low or phrase in verdict_low:
            findings.extend(_check_blockers(data, location, "CONVERGED", blocking_rows=blocking_code_rows))
            if data.get("automated_checks_passed") is not True:
                findings.append(
                    Finding(
                        "failed_automated_checks",
                        location,
                        f"{mode} CONVERGED verdict requires automated_checks_passed=true",
                    )
                )

    return findings


def emit(findings: list[Finding], as_json: bool, extra: dict[str, Any] | None = None) -> int:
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
            print("OK: No violations.")
        else:
            print(f"Found {len(findings)} violation(s):")
            for f in findings:
                print(f"- [{f.code}] {f.location}: {f.message}")
    return 0 if not findings else 1


def _cmd_inventory(args: argparse.Namespace) -> int:
    return emit(validate_inventory(args.path), args.json)


def _cmd_detect_tools(args: argparse.Namespace) -> int:
    info = detect_tools(args.repo_root)
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        imp = info["impeccable"]
        print(f"impeccable: {'loaded ' + imp['skill_md'] if imp['found'] else 'unavailable'}")
        browsers = [f"{b['kind']} ({b['path']})" for b in info["browsers"]["available"]]
        print("browsers:", ", ".join(browsers) if browsers else "none found")
    return 0


def _make_verify_handler(adapter: AdapterSpec | None):
    def _handle(args: argparse.Namespace) -> int:
        text, loc, missing = read_input_text(args.path, "Report")
        if missing is not None:
            return emit([missing], args.json)
        return emit(validate_verification_report(json.loads(text or ""), loc, adapter=adapter), args.json)

    return _handle


def add_shared_subparsers(
    sub: argparse._SubParsersAction,
    *,
    adapter: AdapterSpec | None = None,
    verify_aliases: tuple[str, ...] = (),
) -> None:
    """Register tool-agnostic subcommands (`inventory`, `detect-tools`, `verify-check`)."""
    p_inv = sub.add_parser(
        "inventory",
        help="Validate a Requirements Inventory Markdown table (file path or '-' for stdin).",
    )
    p_inv.add_argument("path", help="Path to inventory Markdown file, or '-' to read from stdin.")
    p_inv.add_argument("--json", action="store_true")
    p_inv.set_defaults(func=_cmd_inventory)

    p_dt = sub.add_parser(
        "detect-tools",
        help="Locate installed impeccable skill/CLI and available real browser runtimes.",
    )
    p_dt.add_argument("repo_root", type=Path, nargs="?", default=Path("."))
    p_dt.add_argument("--json", action="store_true")
    p_dt.set_defaults(func=_cmd_detect_tools)

    modes_desc = (
        f"rendered-review, rendered, or {adapter.tool_name} adapter modes (canvas, code-parity, live-parity, delivery)"
        if adapter
        else "rendered-review or rendered verification"
    )
    p_vc = sub.add_parser(
        "verify-check",
        aliases=list(verify_aliases),
        help=f"Validate {modes_desc} report JSON (file or '-').",
    )
    p_vc.add_argument("path", help="Path to report JSON file, or '-' to read from stdin.")
    p_vc.add_argument("--json", action="store_true")
    p_vc.set_defaults(func=_make_verify_handler(adapter))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate me-design requirements inventories, local tools, and rendered verification verdicts."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    add_shared_subparsers(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
