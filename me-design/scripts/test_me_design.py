#!/usr/bin/env python3
"""Structural integrity and mechanical rule tests for me-design."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_validate as dv  # noqa: E402
import skill_test_helpers as sth  # noqa: E402

VALIDATOR_CMD_RE = re.compile(r"design_validate\.py\s+([a-z][a-z0-9-]*)")


class TestMeDesignStructure(unittest.TestCase):
    skill_path: Path
    skill_md: str
    validator_src: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill_path = (SKILL_DIR / "SKILL.md").resolve()
        cls.skill_md = cls.skill_path.read_text(encoding="utf-8")
        cls.validator_src = (SKILL_DIR / "scripts" / "design_validate.py").read_text(encoding="utf-8")

    def test_frontmatter_model_invoked_and_openai_yaml(self) -> None:
        self.assertRegex(self.skill_md, r"\A---\nname:\s*me-design\n")
        self.assertRegex(self.skill_md, r"\ndescription:\s+\S+")
        self.assertRegex(self.skill_md, r"\nargument-hint:\s+\S+")
        # Composable core must remain model-invoked so adapters can reach it
        self.assertNotIn("disable-model-invocation: true", self.skill_md)

        oai = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$me-design", oai)

    def test_all_local_links_and_anchors_resolve_with_no_upward_adapter_links(self) -> None:
        self.assertEqual(sth.find_broken_links(self.skill_path, self.skill_md), [])
        # Strictly one-way dependency: Layer 0 never links upward to sibling adapters or optional skills
        self.assertNotIn("../", self.skill_md)

    def test_router_bijection_subcommands_layer_isolation_and_budget(self) -> None:
        routed = sth.assert_router_bijection(self, self.skill_md)
        self.assertEqual(routed, {"inventory", "size-up", "review", "verification"})

        valid_cmds = sth.registered_subcommands(dv.build_parser())
        cited_cmds = set(VALIDATOR_CMD_RE.findall(self.skill_md))
        self.assertEqual(cited_cmds, valid_cmds)

        # Zero repo artifacts or Paper-specific leaks in Layer 0
        for forbidden in (*sth.FORBIDDEN_REPO_ARTIFACTS, "paper_ref", "Uncovered in Paper", "Paper Verified"):
            self.assertNotIn(forbidden, self.skill_md)
            self.assertNotIn(forbidden, self.validator_src)

        self.assertLessEqual(len(self.skill_md.encode("utf-8")), 10_000)


class TestDesignValidate(unittest.TestCase):
    def test_inventory_validation_file_and_stdin(self) -> None:
        good_inv = """# Dispatch Requirements Inventory

- **Boundary:** `pickups.py`
- **Revision:** `abc123`

| ID | Requirement | Kind | Evidence | Status |
| --- | --- | --- | --- | --- |
| R-1 | Viewer sees waiting pickups | Visible | `open_desk` in `pickups.py` | Keep |
| R-2 | Collection records audit event on success | Nonvisual | `collect` in `pickups.py` | Keep |
| R-3 | Old export button removed | Visible | `pickups.py` | Absent at abc123 |
"""
        self.assertEqual(dv.validate_inventory_text(good_inv), [])
        rc, out = sth.run_cli_json(dv.main, ["inventory", "-", "--json"], good_inv)
        self.assertEqual(rc, 0)
        self.assertTrue(out["ok"])

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dispatch.md"
            p.write_text(good_inv)
            self.assertEqual(dv.validate_inventory(p), [])

            bad_inv = (
                good_inv.replace("R-2", "R-1")
                .replace("R-3", "DSP-3")
                .replace("Nonvisual", "Hidden")
                .replace("| Keep |", "| Dropped |")
            )
            p.write_text(bad_inv)
            codes = {f.code for f in dv.validate_inventory(p)}
            self.assertTrue(
                {"duplicate_id", "invalid_id_format", "invalid_kind", "invalid_status"}.issubset(codes)
            )

    def test_detect_tools_finds_repo_and_nested_impeccable(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = root / "repo"
            home = root / "home"
            repo.mkdir()
            home.mkdir()

            absent = dv.detect_tools(repo, home_dir=home)
            self.assertFalse(absent["impeccable"]["found"])
            self.assertTrue(absent["impeccable"]["checked_paths"])

            nested = home / ".config" / "skillshare" / "skills" / "impeccable" / "impeccable"
            (nested / "reference").mkdir(parents=True)
            (nested / "SKILL.md").write_text("---\nname: impeccable\n---\n")
            (nested / "reference" / "critique-rubric.md").write_text("# rubric\n")
            found_nested = dv.detect_tools(repo, home_dir=home)
            self.assertTrue(found_nested["impeccable"]["found"])
            self.assertEqual(found_nested["impeccable"]["root"], str(nested.resolve()))
            self.assertTrue(found_nested["impeccable"]["critique_rubric"].endswith("critique-rubric.md"))

            local_imp = repo / ".agents" / "skills" / "impeccable"
            (local_imp / "scripts").mkdir(parents=True)
            (local_imp / "SKILL.md").write_text("---\nname: impeccable\n---\n")
            (local_imp / "scripts" / "impeccable").write_text("#!/bin/sh\n")
            found_local = dv.detect_tools(repo, home_dir=home)
            self.assertEqual(found_local["impeccable"]["root"], ".agents/skills/impeccable")
            self.assertEqual(found_local["impeccable"]["skill_md"], ".agents/skills/impeccable/SKILL.md")
            self.assertTrue(found_local["browsers"]["has_real_browser"])

    def test_standalone_rendered_verification_needs_no_adapter(self) -> None:
        # Standalone CLI rejects adapter-only modes when no AdapterSpec is attached
        rc_reject, out_reject = sth.run_cli_json(
            dv.main,
            ["verify-check", "-", "--json"],
            json.dumps({"mode": "canvas", "verdict": "Canvas Verified (Canvas-Only)"}),
        )
        self.assertEqual(rc_reject, 1)
        self.assertEqual([f["code"] for f in out_reject["findings"]], ["invalid_verify_mode"])

        # Green: standalone `rendered` passes without reference_ref or parity ledger
        good_rendered = {
            "mode": "rendered",
            "verdict": "Design Verified (CONVERGED)",
            "evidence_sources": ["chromium"],
            "impeccable_provenance": "loaded .agents/skills/impeccable/reference/critique-rubric.md",
            "impeccable_scores": {"hierarchy": 5, "contrast": 5, "touch_targets": 5},
            "p0": 0,
            "p1": 0,
            "automated_checks_passed": True,
            "rows": [
                {
                    "surface": "Checkout / Desktop (1440)",
                    "code_ref": "src/checkout/page.tsx:18",
                    "live_screenshot": "/tmp/checkout-1440.png",
                },
                {
                    "surface": "Checkout / Mobile (390)",
                    "code_ref": "src/checkout/page.tsx:18",
                    "live_screenshot": "/tmp/checkout-390.png",
                },
            ],
        }
        rc, out = sth.run_cli_json(dv.main, ["verify-check", "-", "--json"], json.dumps(good_rendered))
        self.assertEqual(rc, 0)
        self.assertTrue(out["ok"])

        # Green: standalone read-only `rendered-review`
        good_review = {
            "mode": "rendered-review",
            "verdict": "UI Review Checked (Rendered Screenshots Verified)",
            "evidence_sources": ["preview_screenshot"],
            "impeccable_provenance": "unavailable (.agents/skills/impeccable/SKILL.md)",
            "rows": [
                {
                    "surface": "Settings / Mobile (390)",
                    "code_ref": "src/settings/page.tsx:42",
                    "live_screenshot": "/tmp/settings-390.png",
                    "severity": "P1",
                }
            ],
        }
        self.assertEqual(dv.validate_verification_report(good_review), [])

        # Red: standalone `rendered` enforces real browser, code_ref, screenshot, scores, 0 blockers, tests
        bad_rendered = {
            "mode": "rendered",
            "verdict": "Design Verified (CONVERGED)",
            "evidence_sources": ["vitest", "jsdom"],
            "impeccable_provenance": "loaded .agents/skills/impeccable/SKILL.md",
            "p0": 0,
            "p1": 0,
            "automated_checks_passed": False,
            "rows": [{"surface": "Checkout", "severity": "P1"}],
        }
        bad_codes = {f.code for f in dv.validate_verification_report(bad_rendered)}
        self.assertTrue(
            {
                "missing_impeccable_scores",
                "non_browser_visual_evidence",
                "missing_code_ref",
                "missing_live_screenshot",
                "unresolved_blocking_findings",
                "failed_automated_checks",
            }.issubset(bad_codes),
            f"Unexpected codes: {bad_codes}",
        )

        # Green: standalone Pending Evidence
        pending_rendered = {
            "mode": "rendered",
            "verdict": "Pending Evidence (Not Design Verified)",
            "evidence_sources": [],
            "impeccable_provenance": "unavailable (.agents/skills/impeccable/SKILL.md)",
            "rows": [],
        }
        self.assertEqual(dv.validate_verification_report(pending_rendered), [])

    def test_generic_adapter_spec_composition(self) -> None:
        figma = dv.AdapterSpec(
            tool_name="Figma",
            ref_keys=("figma_ref", "reference_ref"),
            uncovered_buckets=("Uncovered in Figma", "Uncovered in Reference"),
            canvas_verdict_prefix="figma verified",
        )
        # Canvas pass for Figma checks blockers & impeccable_scores using Figma's own prefix
        figma_canvas_blocker = dv.validate_verification_report(
            {
                "mode": "canvas",
                "verdict": "Figma Verified (Canvas-Only — Code Not Verified)",
                "impeccable_provenance": "loaded .agents/skills/impeccable/SKILL.md",
                "p0": 0,
                "p1": 1,
            },
            adapter=figma,
        )
        self.assertEqual(
            {f.code for f in figma_canvas_blocker},
            {"missing_impeccable_scores", "unresolved_blocking_findings"},
        )

        # Delivery pass for Figma using figma_ref and Uncovered in Figma
        figma_delivery = {
            "mode": "delivery",
            "verdict": "Delivery Verified (CONVERGED)",
            "evidence_sources": ["chromium"],
            "impeccable_provenance": "loaded .agents/skills/impeccable/reference/critique-rubric.md",
            "impeccable_scores": {"hierarchy": 5, "contrast": 5},
            "p0": 0,
            "p1": 0,
            "automated_checks_passed": True,
            "rows": [
                {
                    "surface": "Billing / Desktop",
                    "bucket": "Matched",
                    "figma_ref": "figma:file123:node45",
                    "code_ref": "src/billing/page.tsx:10",
                    "live_screenshot": "/tmp/billing-1440.png",
                },
                {
                    "surface": "Tax helper",
                    "bucket": "Uncovered in Figma",
                    "code_ref": "src/billing/Tax.tsx:5",
                    "live_screenshot": "/tmp/tax-1440.png",
                    "disposition": "Implemented — Figma sync pending",
                },
            ],
        }
        self.assertEqual(dv.validate_verification_report(figma_delivery, adapter=figma), [])


if __name__ == "__main__":
    unittest.main()
