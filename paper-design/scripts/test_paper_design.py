#!/usr/bin/env python3
"""Structural integrity and mechanical rule tests for paper-design."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_validate as pv  # noqa: E402

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.M)


def slugify_heading(text: str) -> str:
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug)
    return slug


class TestSkillStructure(unittest.TestCase):
    def test_no_ds_store(self) -> None:
        found = list(SKILL_DIR.rglob(".DS_Store"))
        self.assertEqual(found, [], f"Stray .DS_Store files found: {found}")

    def test_frontmatter_and_openai_yaml(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill_md, r"\A---\nname:\s*paper-design\n")
        self.assertRegex(skill_md, r"\ndescription:\s+\S+")

        oai = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$paper-design", oai)

    def test_all_internal_markdown_links_and_anchors_resolve(self) -> None:
        md_files = [SKILL_DIR / "SKILL.md", *sorted((SKILL_DIR / "references").rglob("*.md"))]
        broken: list[str] = []
        heading_cache: dict[Path, set[str]] = {}

        def headings_for(path: Path) -> set[str]:
            if path not in heading_cache:
                text = path.read_text(encoding="utf-8")
                heading_cache[path] = {slugify_heading(m) for m in HEADING_RE.findall(text)}
            return heading_cache[path]

        for md in md_files:
            text = md.read_text(encoding="utf-8")
            for raw in MD_LINK_RE.findall(text):
                if "://" in raw or raw.startswith("mailto:"):
                    continue
                target_part, _, anchor = raw.partition("#")
                target = md if not target_part else (md.parent / target_part).resolve()
                if not target.exists():
                    broken.append(f"{md.relative_to(SKILL_DIR)} -> {raw} (missing target)")
                    continue
                if anchor and target.is_file():
                    if anchor.lower() not in headings_for(target):
                        broken.append(
                            f"{md.relative_to(SKILL_DIR)} -> {raw} (missing anchor #{anchor})"
                        )
        self.assertEqual(broken, [], "Broken links:\n" + "\n".join(broken))

    def test_router_covers_every_job_and_no_orphan_steps(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        job_files = {p.name for p in (SKILL_DIR / "references" / "jobs").glob("*.md")}
        routed = set(re.findall(r"references/jobs/([a-z0-9-]+\.md)", skill_md))
        self.assertEqual(routed, job_files, "Router links must match references/jobs/*.md exactly")

        all_refs = skill_md + "\n" + "\n".join(
            p.read_text(encoding="utf-8") for p in (SKILL_DIR / "references").rglob("*.md")
        )
        step_dir = SKILL_DIR / "references" / "steps"
        if step_dir.is_dir():
            for step in step_dir.glob("*.md"):
                self.assertIn(
                    step.name, all_refs, f"Orphan step file not referenced anywhere: {step.name}"
                )

    def test_evals_and_pickups_fixture_valid(self) -> None:
        evals = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals["skill_name"], "paper-design")
        self.assertGreaterEqual(len(evals["evals"]), 22)

        fixture_paper = SKILL_DIR / "evals" / "fixtures" / "pickups" / "paper.json"
        _, findings = pv.validate_pages_json([fixture_paper])
        self.assertEqual(findings, [])


class TestPaperValidate(unittest.TestCase):
    def test_page_classification_and_findings(self) -> None:
        self.assertEqual(pv.classify_page_name("Shared / Components"), ("shared-components", None))
        self.assertEqual(pv.classify_page_name("Billing / Components"), ("module-components", None))
        self.assertEqual(pv.classify_page_name("Billing / Invoices"), ("feature", None))
        self.assertEqual(pv.classify_page_name("Sketch / Round 2"), ("sketch", None))
        self.assertEqual(pv.classify_page_name("Exploration / Old"), ("sketch", None))
        self.assertEqual(pv.classify_page_name("Archive / Legacy"), ("archive", None))

        for bad in ("ENG-142 / Checkout", "#142 / Flow", "Draft / Ideas", "Unnamed", "S48 / Reviews"):
            cls, err = pv.classify_page_name(bad)
            self.assertEqual(cls, "invalid", f"Expected invalid for {bad}")
            self.assertIsNotNone(err)

    def test_surface_naming_and_cross_file_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            v1 = d / "v1.json"
            v2 = d / "v2.json"
            v1.write_text(
                json.dumps(
                    {
                        "name": "App V1",
                        "pages": [
                            {
                                "name": "Shared / Components",
                                "nodes": [{"name": "Component / StatusBadge"}],
                            },
                            {
                                "name": "Sketch / Explore",
                                "nodes": [{"name": "Option A"}],
                            },
                        ],
                    }
                )
            )
            v2.write_text(
                json.dumps(
                    {
                        "name": "App V2",
                        "pages": [
                            {
                                "name": "Billing / Invoices",
                                "nodes": [{"name": "Screen / Invoices / Populated / Desktop"}],
                            }
                        ],
                    }
                )
            )
            _, ok_findings = pv.validate_pages_json([v1, v2])
            self.assertEqual(ok_findings, [])

            # Intentional cross-file duplicate canonical component -> must fail
            v2_dup = d / "v2_dup.json"
            v2_dup.write_text(
                json.dumps(
                    {
                        "name": "App V2",
                        "pages": [
                            {
                                "name": "Shared / Components",
                                "nodes": [{"name": "Component / StatusBadge"}],
                            }
                        ],
                    }
                )
            )
            _, dup_findings = pv.validate_pages_json([v1, v2_dup])
            self.assertEqual([f.code for f in dup_findings], ["duplicate_canonical_component"])

    def test_manifest_schema2_and_violations(self) -> None:
        good_s2 = """# Paper Manifest

Schema: 2

## Paper Targets

| Target | File | URL | File ID hint | Scope | Status | Inspected |
| --- | --- | --- | --- | --- | --- | --- |
| v1 | App V1 | https://paper.example/f/v1 | f1 | Shared, Auth | Full | 2026-12-01 |
| v2 | App V2 | https://paper.example/f/v2 | f2 | Billing | Active | 2026-12-10 |

## Pages

| Target | Type | Page | Page ID hint |
| --- | --- | --- | --- |
| v1 | Shared Component Page | Shared / Components | p1 |
| v2 | Feature Page | Billing / Invoices | p2 |
| v2 | Sketch Page | Sketch / Round 2 | p3 |

## Component Families

| Target | Owner page | Component family | States or variations | Node ID hint | Workspace | Repository paths | Verified commit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | Shared / Components | StatusBadge | Default, Error | n1 | web | src/ui/badge.tsx | abc123 |

## Screen Artboards

| Target | Owner page | Artboard | Scenario | Viewport | Node ID hint | Workspace | Repository paths | Verified commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v2 | Billing / Invoices | Screen / Invoices / Populated / Desktop | Populated | Desktop | n2 | web | src/billing/page.tsx | abc123 |

## UI System Context

| Workspace | Classification | Configuration and component roots | Verified commit |
| --- | --- | --- | --- |
| web | Configured | components.json; src/ui | abc123 |
"""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            p = d / "docs" / "agents" / "paper.md"
            p.parent.mkdir(parents=True)
            p.write_text(good_s2)
            self.assertEqual(pv.validate_manifest(p), [])

            # Archived predecessor holding old StatusBadge is allowed; Active duplicate is not
            with_archived = good_s2.replace(
                "| v2 | App V2 | https://paper.example/f/v2 | f2 | Billing | Active | 2026-12-10 |",
                "| v2 | App V2 | https://paper.example/f/v2 | f2 | Billing | Active | 2026-12-10 |\n"
                "| v0 | App V0 | https://paper.example/f/v0 | f0 | Legacy | Archived | 2026-10-01 |",
            ).replace(
                "| v1 | Shared / Components | StatusBadge | Default, Error | n1 | web | src/ui/badge.tsx | abc123 |",
                "| v1 | Shared / Components | StatusBadge | Default, Error | n1 | web | src/ui/badge.tsx | abc123 |\n"
                "| v0 | Shared / Components | StatusBadge | Default | n0 | web | src/ui/badge.tsx | old |",
            )
            p.write_text(with_archived)
            self.assertEqual(pv.validate_manifest(p), [])

            with_active_dup = with_archived.replace("| v0 | Shared / Components | StatusBadge |", "| v2 | Shared / Components | StatusBadge |")
            p.write_text(with_active_dup)
            self.assertEqual([f.code for f in pv.validate_manifest(p)], ["duplicate_canonical_component"])

            # Legacy root PAPER.md + Planning Convention + bad status + Sketch in canonical table
            legacy = d / "PAPER.md"
            bad = good_s2.replace("| Active |", "| Live |") + "\n## Planning Convention\nOpenSpec\n"
            bad = bad.replace(
                "| v1 | Shared / Components | StatusBadge |",
                "| v1 | Sketch / Round 2 | StatusBadge |",
            )
            legacy.write_text(bad)
            codes = {f.code for f in pv.validate_manifest(legacy)}
            self.assertTrue(
                {
                    "legacy_manifest_path",
                    "legacy_planning_convention",
                    "invalid_target_status",
                    "invalid_component_owner",
                }.issubset(codes),
                f"Missing expected violation codes: {codes}",
            )

    def test_upgrade_schema1_to_schema2_preserves_entries(self) -> None:
        s1 = """# Paper Manifest

Schema: 1

## Paper Target

- File: App V1
- URL: https://paper.example/f/app-v1
- File ID hint: f1
- Inspected: 2026-12-01

## Pages

| Type | Page | Page ID hint |
| --- | --- | --- |
| Shared Component Page | Shared / Components | p1 |
| Feature Page | Auth / Login | p2 |

## Component Families

| Owner page | Component family | States or variations | Node ID hint | Workspace | Repository paths | Verified commit |
| --- | --- | --- | --- | --- | --- | --- |
| Shared / Components | StatusBadge | Default | n1 | web | src/badge.tsx | abc |

## Screen Artboards

None observed

## UI System Context

| Workspace | Classification | Configuration and component roots | Verified commit |
| --- | --- | --- | --- |
| web | Configured | components.json | abc |
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "docs" / "agents" / "paper.md"
            p.parent.mkdir(parents=True)
            p.write_text(s1)
            self.assertEqual(pv.validate_manifest(p), [])

            upgraded = pv.upgrade_schema1_to_schema2(
                p,
                existing_label="v1",
                existing_status="Full",
                existing_scope="Shared, Auth",
                add_targets=[
                    {
                        "Target": "v2",
                        "File": "App V2",
                        "URL": "https://paper.example/f/app-v2",
                        "File ID hint": "f2",
                        "Scope": "Billing",
                        "Status": "Active",
                        "Inspected": "2026-12-10",
                    }
                ],
            )
            p.write_text(upgraded)
            self.assertEqual(pv.validate_manifest(p), [])
            self.assertIn("| v1 | Shared / Components | StatusBadge |", upgraded)
            self.assertIn("| v2 | App V2 | https://paper.example/f/app-v2 |", upgraded)

    def test_requirements_inventory_validation(self) -> None:
        good_inv = """# Dispatch Requirements Inventory

- **Boundary:** `pickups.py`
- **Revision:** `abc123`
- **Inspected:** 2026-12-10

| ID | Requirement | Kind | Evidence | Status |
| --- | --- | --- | --- | --- |
| R-1 | Viewer sees waiting pickups | Visible | `open_desk` in `pickups.py` | Keep |
| R-2 | Collection records audit event on success | Nonvisual | `collect` in `pickups.py` | Keep |
| R-3 | Old export button removed | Visible | `pickups.py` | Absent at abc123 |
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dispatch.md"
            p.write_text(good_inv)
            self.assertEqual(pv.validate_inventory(p), [])

            bad_inv = (
                good_inv.replace("R-2", "R-1")
                .replace("R-3", "DSP-3")
                .replace("Nonvisual", "Hidden")
                .replace("| Keep |", "| Dropped |")
            )
            p.write_text(bad_inv)
            codes = {f.code for f in pv.validate_inventory(p)}
            self.assertTrue(
                {"duplicate_id", "invalid_id_format", "invalid_kind", "invalid_status"}.issubset(
                    codes
                )
            )

    def test_verification_config_resolution_and_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            agents_dir = root / "docs" / "agents"
            agents_dir.mkdir(parents=True)

            # Default when unconfigured
            resolved, findings = pv.resolve_verification_config(root)
            self.assertEqual(findings, [])
            self.assertEqual(resolved["config"]["runner"], "local")

            # Repo manifest sets remote-t3-thread; paper.local.md overrides environment & model
            (agents_dir / "paper.md").write_text(
                "# Paper Manifest\n\nSchema: 2\n\n## Verification\n\n"
                "- Runner: remote-t3-thread\n"
                "- Environment: mac-studio\n"
                "- Worktree: match-branch\n"
                "- Start from origin: true\n"
            )
            (agents_dir / "paper.local.md").write_text(
                "## Verification\n\n"
                "- Environment: macbook-pro\n"
                "- Model: codex/gpt-6.2-sol\n"
                "- Effort: high\n"
                "- Runtime mode: full-access\n"
            )
            resolved, findings = pv.resolve_verification_config(root)
            self.assertEqual(findings, [])
            self.assertEqual(resolved["config"]["runner"], "remote-t3-thread")
            self.assertEqual(resolved["config"]["environment"], "macbook-pro")
            self.assertEqual(resolved["config"]["worktree"], "match-branch")
            self.assertEqual(resolved["config"]["model"], "codex/gpt-6.2-sol")
            self.assertEqual(resolved["config"]["runtime_mode"], "full-access")
            self.assertEqual(resolved["sources"], ["docs/agents/paper.md", "docs/agents/paper.local.md"])

            # Invalid runner, missing environment, unknown key -> must fail
            (agents_dir / "paper.local.md").unlink()
            (agents_dir / "paper.md").write_text(
                "## Verification\n\n- Runner: remote-t3-thread\n- Worktree: bogus\n- Bogus key: x\n"
            )
            _, bad_findings = pv.resolve_verification_config(root)
            codes = {f.code for f in bad_findings}
            self.assertTrue(
                {
                    "missing_verification_environment",
                    "invalid_verification_worktree",
                    "unknown_verification_key",
                }.issubset(codes),
                f"Unexpected codes: {codes}",
            )


if __name__ == "__main__":
    unittest.main()
