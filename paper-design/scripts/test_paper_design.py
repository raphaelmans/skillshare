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
    md_contents: dict[Path, str]

    @classmethod
    def setUpClass(cls) -> None:
        ref_dir = SKILL_DIR / "references"
        extra = sorted(ref_dir.rglob("*.md")) if ref_dir.is_dir() else []
        md_paths = [SKILL_DIR / "SKILL.md", *extra]
        cls.md_contents = {p.resolve(): p.read_text(encoding="utf-8") for p in md_paths}

    def test_no_ds_store(self) -> None:
        found = list(SKILL_DIR.rglob(".DS_Store"))
        self.assertEqual(found, [], f"Stray .DS_Store files found: {found}")

    def test_frontmatter_and_openai_yaml(self) -> None:
        skill_md = self.md_contents[(SKILL_DIR / "SKILL.md").resolve()]
        self.assertRegex(skill_md, r"\A---\nname:\s*paper-design\n")
        self.assertRegex(skill_md, r"\ndescription:\s+\S+")

        oai = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$paper-design", oai)

    def test_all_internal_markdown_links_and_anchors_resolve(self) -> None:
        broken: list[str] = []
        heading_cache: dict[Path, set[str]] = {}

        def headings_for(path: Path) -> set[str]:
            if path not in heading_cache:
                text = self.md_contents.get(path)
                if text is None:
                    text = path.read_text(encoding="utf-8")
                heading_cache[path] = {slugify_heading(m) for m in HEADING_RE.findall(text)}
            return heading_cache[path]

        for md, text in self.md_contents.items():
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

    def test_router_covers_every_job_and_size_budget(self) -> None:
        skill_path = (SKILL_DIR / "SKILL.md").resolve()
        skill_md = self.md_contents[skill_path]
        # Every Router table job anchor resolves to a section in SKILL.md
        routed_anchors = set(re.findall(r"\|\s*\[[^\]]+\]\(#([a-z0-9-]+)\)\s*\|", skill_md))
        headings = {slugify_heading(m) for m in HEADING_RE.findall(skill_md)}
        self.assertGreaterEqual(len(routed_anchors), 13, f"Expected 13 routed jobs, got {routed_anchors}")
        missing = routed_anchors - headings
        self.assertEqual(missing, set(), f"Router anchors missing headings: {missing}")

        # Mechanical context-window budget (prevents multi-file prose sprawl from creeping back)
        total_md_bytes = sum(len(txt.encode("utf-8")) for txt in self.md_contents.values())
        self.assertLessEqual(
            total_md_bytes,
            26_000,
            f"Skill runtime prose grew to {total_md_bytes:,} B (>26,000 B budget)",
        )

    def test_evals_and_pickups_fixture_valid(self) -> None:
        evals = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals["skill_name"], "paper-design")
        cases = evals["evals"]
        self.assertGreaterEqual(len(cases), 27)
        self.assertEqual([c["id"] for c in cases], list(range(1, len(cases) + 1)))
        for c in cases:
            self.assertTrue(c["prompt"].strip())
            self.assertTrue(c["expected_output"].strip())
            self.assertTrue(c["expectations"])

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
                "- App URL: http://127.0.0.1:3000\n"
                "- Start command: bun run dev\n"
                "- Viewports: 1440, 768, 390\n"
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
            self.assertEqual(resolved["config"]["app_url"], "http://127.0.0.1:3000")
            self.assertEqual(resolved["config"]["start_command"], "bun run dev")
            self.assertEqual(resolved["config"]["viewports"], ["1440", "768", "390"])
            self.assertEqual(resolved["sources"], ["docs/agents/paper.md", "docs/agents/paper.local.md"])

            # Invalid runner, missing environment, bad app url, unknown key -> must fail
            (agents_dir / "paper.local.md").unlink()
            (agents_dir / "paper.md").write_text(
                "## Verification\n\n- Runner: remote-t3-thread\n- Worktree: bogus\n- App URL: ftp://bad\n- Bogus key: x\n"
            )
            _, bad_findings = pv.resolve_verification_config(root)
            codes = {f.code for f in bad_findings}
            self.assertTrue(
                {
                    "missing_verification_environment",
                    "invalid_verification_worktree",
                    "invalid_verification_app_url",
                    "unknown_verification_key",
                }.issubset(codes),
                f"Unexpected codes: {codes}",
            )

    def test_detect_tools_finds_repo_and_nested_impeccable(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = root / "repo"
            home = root / "home"
            repo.mkdir()
            home.mkdir()

            # Absent initially
            absent = pv.detect_tools(repo, home_dir=home)
            self.assertFalse(absent["impeccable"]["found"])
            self.assertTrue(absent["impeccable"]["checked_paths"])

            # Nested global impeccable/impeccable/SKILL.md (skillshare layout)
            nested = home / ".config" / "skillshare" / "skills" / "impeccable" / "impeccable"
            (nested / "reference").mkdir(parents=True)
            (nested / "SKILL.md").write_text("---\nname: impeccable\n---\n")
            (nested / "reference" / "critique-rubric.md").write_text("# rubric\n")
            found_nested = pv.detect_tools(repo, home_dir=home)
            self.assertTrue(found_nested["impeccable"]["found"])
            self.assertEqual(found_nested["impeccable"]["root"], str(nested.resolve()))
            self.assertTrue(found_nested["impeccable"]["critique_rubric"].endswith("critique-rubric.md"))

            # Repo-local .agents/skills/impeccable overrides global and returns portable repo-relative paths
            local_imp = repo / ".agents" / "skills" / "impeccable"
            (local_imp / "scripts").mkdir(parents=True)
            (local_imp / "SKILL.md").write_text("---\nname: impeccable\n---\n")
            (local_imp / "scripts" / "impeccable").write_text("#!/bin/sh\n")
            found_local = pv.detect_tools(repo, home_dir=home)
            self.assertEqual(found_local["impeccable"]["root"], ".agents/skills/impeccable")
            self.assertEqual(found_local["impeccable"]["skill_md"], ".agents/skills/impeccable/SKILL.md")
            self.assertTrue(found_local["browsers"]["has_real_browser"])

    def test_parity_report_mechanical_gates(self) -> None:
        # Red: Delivery claiming CONVERGED with jsdom only, missing screenshots, open P1, no impeccable provenance
        bad_delivery = {
            "mode": "delivery",
            "verdict": "Delivery Verified (CONVERGED)",
            "evidence_sources": ["vitest", "jsdom", "lint"],
            "p0": 0,
            "p1": 1,
            "automated_checks_passed": False,
            "rows": [
                {"surface": "Step 1", "bucket": "Code Drift", "severity": "P1", "paper_ref": "f1:n1"},
                {"surface": "Step 2", "bucket": "BogusBucket", "paper_ref": ""},
                {"surface": "Banner", "bucket": "Uncovered in Paper", "paper_ref": "", "code_ref": "src/B.tsx:1", "live_screenshot": "/tmp/b.png"},
            ],
        }
        bad_codes = {f.code for f in pv.validate_parity_report(bad_delivery)}
        self.assertTrue(
            {
                "missing_impeccable_provenance",
                "non_browser_visual_evidence",
                "missing_live_screenshot",
                "invalid_ledger_bucket",
                "missing_paper_ref",
                "missing_code_ref",
                "missing_uncovered_routing",
                "unresolved_blocking_findings",
                "failed_automated_checks",
            }.issubset(bad_codes),
            f"Missing expected violation codes: {bad_codes}",
        )

        # Red: Ad-hoc delivery verdict + loaded impeccable without rubric scores
        vague_delivery = pv.validate_parity_report(
            {
                "mode": "delivery",
                "verdict": "Passed",
                "evidence_sources": ["chromium"],
                "impeccable_provenance": "loaded .agents/skills/impeccable/SKILL.md",
                "p0": 0,
                "p1": 0,
                "automated_checks_passed": True,
                "rows": [{"surface": "Step 1", "bucket": "Matched", "paper_ref": "f1:n1", "code_ref": "src/S.tsx:1", "live_screenshot": "/tmp/s.png"}],
            }
        )
        self.assertEqual(
            {f.code for f in vague_delivery},
            {"invalid_delivery_verdict", "missing_impeccable_scores"},
        )

        # Red: Canvas claiming code/delivery parity, open P1 + missing rubric scores on canvas, empty evidence_sources, & static claiming Full Agreement
        canvas_bad = pv.validate_parity_report(
            {"mode": "canvas", "verdict": "Delivery Verified", "impeccable_provenance": ""}
        )
        self.assertEqual(
            {f.code for f in canvas_bad},
            {"missing_impeccable_provenance", "conflated_canvas_verdict"},
        )
        canvas_blocker = pv.validate_parity_report(
            {
                "mode": "canvas",
                "verdict": "Paper Verified (Canvas-Only — Code Not Verified)",
                "impeccable_provenance": "loaded .agents/skills/impeccable/SKILL.md",
                "p0": 0,
                "p1": 1,
            }
        )
        self.assertEqual(
            {f.code for f in canvas_blocker},
            {"missing_impeccable_scores", "unresolved_blocking_findings"},
        )
        missing_browser = pv.validate_parity_report(
            {
                "mode": "live-parity",
                "verdict": "Live Parity Verified",
                "evidence_sources": ["vitest+jsdom"],
                "rows": [{"surface": "Step 1", "bucket": "Matched", "paper_ref": "f1:n1", "live_screenshot": "/tmp/s.png"}],
            }
        )
        self.assertEqual([f.code for f in missing_browser], ["non_browser_visual_evidence"])
        empty_evidence = pv.validate_parity_report(
            {
                "mode": "live-parity",
                "verdict": "Live Parity Verified",
                "evidence_sources": [],
                "rows": [{"surface": "Step 1", "bucket": "Matched", "paper_ref": "f1:n1", "live_screenshot": "/tmp/s.png"}],
            }
        )
        self.assertEqual([f.code for f in empty_evidence], ["missing_browser_evidence"])
        static_bad = pv.validate_parity_report(
            {
                "mode": "code-parity",
                "verdict": "Full Agreement",
                "rows": [
                    {
                        "surface": "Step 1",
                        "bucket": "Matched",
                        "paper_ref": "f1:n1",
                        "code_ref": "src/Step1.tsx:12",
                    }
                ],
            }
        )
        self.assertEqual([f.code for f in static_bad], ["static_claims_live_parity"])

        # Green: Valid converged Delivery report, valid Canvas report (both loaded & unavailable), valid Pending Evidence report
        good_delivery = {
            "mode": "delivery",
            "verdict": "Delivery Verified (CONVERGED)",
            "evidence_sources": ["chromium"],
            "impeccable_provenance": "loaded .agents/skills/impeccable/reference/critique-rubric.md",
            "impeccable_scores": {"hierarchy": 5, "brand_tokens": 5, "touch_targets": 5, "contrast": 5},
            "p0": 0,
            "p1": 0,
            "automated_checks_passed": True,
            "rows": [
                {
                    "surface": "Step 1 / Desktop",
                    "bucket": "Matched",
                    "paper_ref": "f1:a2JJ",
                    "code_ref": "src/Step1.tsx:12",
                    "live_screenshot": "/tmp/step1-1440.png",
                },
                {
                    "surface": "Legacy helper banner",
                    "bucket": "Uncovered in Paper",
                    "paper_ref": "",
                    "code_ref": "src/Banner.tsx:8",
                    "live_screenshot": "/tmp/banner-1440.png",
                    "next_job": "Reconcile",
                    "disposition": "Implemented — Paper sync pending",
                },
            ],
        }
        self.assertEqual(pv.validate_parity_report(good_delivery), [])

        good_canvas_loaded = {
            "mode": "canvas",
            "verdict": "Paper Verified (Canvas-Only — Code Not Verified)",
            "impeccable_provenance": "loaded .agents/skills/impeccable/reference/critique-rubric.md",
            "impeccable_scores": {"hierarchy": 5, "contrast": 5},
        }
        self.assertEqual(pv.validate_parity_report(good_canvas_loaded), [])

        good_canvas_unavail = {
            "mode": "canvas",
            "verdict": "Paper Verified (Canvas-Only — Code Not Verified)",
            "impeccable_provenance": "unavailable (.agents/skills/impeccable/SKILL.md)",
        }
        self.assertEqual(pv.validate_parity_report(good_canvas_unavail), [])

        good_pending = {
            "mode": "live-parity",
            "verdict": "Pending Evidence (Browser Unverified)",
            "evidence_sources": ["static"],
            "rows": [{"surface": "Step 1", "bucket": "Pending Evidence", "paper_ref": "f1:a2JJ"}],
        }
        self.assertEqual(pv.validate_parity_report(good_pending), [])


if __name__ == "__main__":
    unittest.main()
