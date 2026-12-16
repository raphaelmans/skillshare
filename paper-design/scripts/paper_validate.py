#!/usr/bin/env python3
"""Paper-specific mechanical validator composing me-design's shared design_validate.py.

Owns:
  pages <json|-> [<json> ...]      Validate Paper page-tree JSON file(s) or stdin ('-') and cross-file ownership.
  PAPER_ADAPTER                    Paper AdapterSpec for canvas, code-parity, live-parity, and delivery reports.

Delegates to me-design/scripts/design_validate.py:
  inventory <path|->               Validate a Requirements Inventory Markdown table (file path or '-' for stdin).
  detect-tools [root]              Locate installed impeccable assets and real browser runtimes.
  verify-check <report|->          Validate Paper/rendered verification report JSON (alias: parity-check).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


def _find_me_design_scripts() -> Path:
    env_override = os.environ.get("ME_DESIGN_SCRIPTS")
    candidates = [
        *([] if not env_override else [Path(env_override)]),
        Path(__file__).parents[2] / "me-design" / "scripts",
        Path(__file__).resolve().parents[2] / "me-design" / "scripts",
    ]
    for cand in candidates:
        if (cand / "design_validate.py").is_file():
            return cand
    searched = ", ".join(str(c) for c in candidates)
    raise ImportError(
        f"paper_validate.py requires sibling skill 'me-design' (design_validate.py not found in: {searched})"
    )


_me_scripts = str(_find_me_design_scripts())
if _me_scripts not in sys.path:
    sys.path.insert(0, _me_scripts)

import design_validate as dv  # noqa: E402
from design_validate import Finding, emit, read_input_text  # noqa: E402

PAPER_ADAPTER = dv.AdapterSpec(
    tool_name="Paper",
    ref_keys=("paper_ref", "reference_ref"),
    uncovered_buckets=("Uncovered in Paper", "Uncovered in Reference"),
    canvas_verdict_prefix="paper verified",
    routing_keywords=("reconcile", "paper sync pending", "sync pending"),
)

SPEC_SEGMENT_RE = re.compile(
    r"^(?:#\d+|[A-Z]{1,6}-\d+|S\d+|T\d+|SPEC[-_ ]?\d+|PR[-_ ]?\d+)$",
    re.IGNORECASE,
)
AMBIGUOUS_PAGE_RE = re.compile(
    r"^(?:untitled|draft|misc|miscellaneous|scratch|temp|tmp|wip|page\s*\d*)$",
    re.IGNORECASE,
)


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


def validate_pages_data(
    documents: list[tuple[str, dict[str, Any]]],
) -> tuple[dict[str, Any], list[Finding]]:
    """Validate parsed Paper page-tree documents and cross-file single ownership."""
    findings: list[Finding] = []
    summary_files: list[dict[str, Any]] = []
    seen_surfaces: dict[tuple[str, str], tuple[str, str]] = {}

    for fallback_label, data in documents:
        file_label = str(data.get("name") or fallback_label)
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

            kind = "screen" if p_class == "feature" else "component"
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

                key = (kind, nname.lower())
                if key in seen_surfaces:
                    prev_f, prev_p = seen_surfaces[key]
                    findings.append(
                        Finding(
                            f"duplicate_canonical_{kind}",
                            f"{file_label} :: {pname} :: {nname}",
                            f"Competes with canonical owner ({prev_f} :: {prev_p})",
                        )
                    )
                else:
                    seen_surfaces[key] = (file_label, pname)

        summary_files.append({"file": file_label, "pages": page_summaries})

    return {"files": summary_files}, findings


def validate_pages_json(sources: list[Path | str]) -> tuple[dict[str, Any], list[Finding]]:
    """Validate one or more Paper page-tree JSON file paths or stdin ('-')."""
    documents: list[tuple[str, dict[str, Any]]] = []
    missing_findings: list[Finding] = []
    for src in sources:
        text, loc, missing = read_input_text(src, "Paper JSON")
        if missing is not None:
            missing_findings.append(missing)
            continue
        parsed = json.loads(text or "")
        fallback = Path(loc).stem if loc != "<stdin>" else "stdin"
        if isinstance(parsed, list):
            for idx, item in enumerate(parsed, 1):
                documents.append((f"{fallback}[{idx}]", item))
        else:
            documents.append((fallback, parsed))
    summary, findings = validate_pages_data(documents)
    return summary, missing_findings + findings


def validate_parity_report(data: dict[str, Any], location: str = "<report>") -> list[Finding]:
    """Validate a Paper verification/parity report using PAPER_ADAPTER."""
    return dv.validate_verification_report(data, location, adapter=PAPER_ADAPTER)


def _cmd_pages(args: argparse.Namespace) -> int:
    extra, findings = validate_pages_json(args.paths)
    return emit(findings, args.json, extra=extra)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate Paper page trees and delegate shared design checks to me-design."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pages = sub.add_parser("pages", help="Validate Paper page-tree JSON file(s) or stdin ('-').")
    p_pages.add_argument("paths", nargs="+", help="JSON file path(s), or '-' to read a file or file-list from stdin.")
    p_pages.add_argument("--json", action="store_true")
    p_pages.set_defaults(func=_cmd_pages)

    dv.add_shared_subparsers(sub, adapter=PAPER_ADAPTER, verify_aliases=("parity-check",))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
