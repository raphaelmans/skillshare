"""Shared structural and CLI test helpers for me-design and its canvas adapters."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import unittest
from pathlib import Path
from typing import Callable
from unittest import mock

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.M)
FORBIDDEN_REPO_ARTIFACTS = (
    "docs/agents/paper.md",
    "paper.local.md",
    "PAPER.md",
    "design-inventory/",
)


def slugify_heading(text: str) -> str:
    return re.sub(r"[^\w -]", "", text.strip().lower()).replace(" ", "-")


def run_cli_json(
    main_fn: Callable[[list[str]], int],
    argv: list[str],
    stdin_text: str | None = None,
) -> tuple[int, dict]:
    buf = io.StringIO()
    with contextlib.ExitStack() as stack:
        if stdin_text is not None:
            stack.enter_context(mock.patch("sys.stdin", io.StringIO(stdin_text)))
        stack.enter_context(contextlib.redirect_stdout(buf))
        rc = main_fn(argv)
    return rc, json.loads(buf.getvalue())


def registered_subcommands(parser: argparse.ArgumentParser) -> set[str]:
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return set(action.choices.keys())
    return set()


def find_broken_links(skill_path: Path, skill_md: str) -> list[str]:
    heading_cache: dict[Path, set[str]] = {
        skill_path.resolve(): {slugify_heading(m) for m in HEADING_RE.findall(skill_md)}
    }
    broken: list[str] = []

    def headings_for(path: Path) -> set[str]:
        resolved = path.resolve()
        if resolved not in heading_cache:
            text = resolved.read_text(encoding="utf-8")
            heading_cache[resolved] = {slugify_heading(m) for m in HEADING_RE.findall(text)}
        return heading_cache[resolved]

    for raw in MD_LINK_RE.findall(skill_md):
        if "://" in raw or raw.startswith("mailto:"):
            continue
        target_part, _, anchor = raw.partition("#")
        target = skill_path if not target_part else (skill_path.parent / target_part).resolve()
        if not target.exists():
            broken.append(f"{skill_path.name} -> {raw} (missing target)")
            continue
        if anchor and target.is_file():
            if anchor.lower() not in headings_for(target):
                broken.append(f"{skill_path.name} -> {raw} (missing anchor #{anchor})")
    return broken


def assert_router_bijection(case: unittest.TestCase, skill_md: str) -> set[str]:
    routed_anchors = set(re.findall(r"\|\s*\[[^\]]+\]\(#([a-z0-9-]+)\)\s*\|", skill_md))
    _, sep, jobs_body = skill_md.partition("\n## Jobs\n")
    case.assertTrue(sep, "SKILL.md must contain a '## Jobs' section")
    job_headings = {slugify_heading(m) for m in re.findall(r"^###\s+(.+?)\s*$", jobs_body, re.M)}
    case.assertEqual(
        routed_anchors,
        job_headings,
        f"Router anchors and ## Jobs headings diverge: "
        f"only_in_router={routed_anchors - job_headings}, only_in_jobs={job_headings - routed_anchors}",
    )
    return routed_anchors
