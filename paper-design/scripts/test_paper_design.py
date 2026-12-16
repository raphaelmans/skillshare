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
import skill_test_helpers as sth  # noqa: E402

VALIDATOR_CMD_RE = re.compile(r"paper_validate\.py\s+([a-z][a-z0-9-]*)")


class TestSkillStructure(unittest.TestCase):
    skill_path: Path
    skill_md: str
    evals_text: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill_path = (SKILL_DIR / "SKILL.md").resolve()
        cls.skill_md = cls.skill_path.read_text(encoding="utf-8")
        cls.evals_text = (SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8")

    def test_no_ds_store_or_legacy_references_dir(self) -> None:
        self.assertEqual(list(SKILL_DIR.rglob(".DS_Store")), [])
        self.assertFalse((SKILL_DIR / "references").exists())

    def test_frontmatter_and_openai_yaml(self) -> None:
        self.assertRegex(self.skill_md, r"\A---\nname:\s*paper-design\n")
        self.assertRegex(self.skill_md, r"\ndescription:\s+\S+")

        oai = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$paper-design", oai)

    def test_all_local_links_and_anchors_resolve(self) -> None:
        self.assertEqual(sth.find_broken_links(self.skill_path, self.skill_md), [])

    def test_router_bijection_subcommands_composition_and_budget(self) -> None:
        sth.assert_router_bijection(self, self.skill_md)

        valid_cmds = sth.registered_subcommands(pv.build_parser())
        cited_cmds = set(VALIDATOR_CMD_RE.findall(self.skill_md)) | set(VALIDATOR_CMD_RE.findall(self.evals_text))
        self.assertTrue(cited_cmds, "Expected SKILL.md to reference paper_validate.py subcommands")
        self.assertEqual(cited_cmds - valid_cmds, set())

        for label, blob in (("SKILL.md", self.skill_md), ("evals.json", self.evals_text)):
            for forbidden in sth.FORBIDDEN_REPO_ARTIFACTS:
                self.assertNotIn(forbidden, blob, f"Removed repo-artifact '{forbidden}' found in {label}")

        self.assertIn("../me-design/SKILL.md", self.skill_md)
        self.assertLessEqual(len(self.skill_md.encode("utf-8")), 26_000)

    def test_evals_and_pickups_fixture_valid(self) -> None:
        evals = json.loads(self.evals_text)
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

    def test_surface_naming_cross_file_duplicates_and_stdin(self) -> None:
        v1_doc = {
            "name": "App V1",
            "pages": [
                {"name": "Shared / Components", "nodes": [{"name": "Component / StatusBadge"}]},
                {"name": "Sketch / Explore", "nodes": [{"name": "Option A"}]},
            ],
        }
        v2_doc = {
            "name": "App V2",
            "pages": [
                {"name": "Billing / Invoices", "nodes": [{"name": "Screen / Invoices / Populated / Desktop"}]}
            ],
        }
        v2_dup_doc = {
            "name": "App V2",
            "pages": [{"name": "Shared / Components", "nodes": [{"name": "Component / StatusBadge"}]}],
        }

        rc, out = sth.run_cli_json(pv.main, ["pages", "-", "--json"], json.dumps([v1_doc, v2_doc]))
        self.assertEqual(rc, 0)
        self.assertTrue(out["ok"])

        rc_dup, out_dup = sth.run_cli_json(pv.main, ["pages", "-", "--json"], json.dumps([v1_doc, v2_dup_doc]))
        self.assertEqual(rc_dup, 1)
        self.assertEqual([f["code"] for f in out_dup["findings"]], ["duplicate_canonical_component"])

        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            v1 = d / "v1.json"
            v2 = d / "v2.json"
            v1.write_text(json.dumps(v1_doc))
            v2.write_text(json.dumps(v2_doc))
            _, ok_findings = pv.validate_pages_json([v1, v2])
            self.assertEqual(ok_findings, [])

            v2_dup = d / "v2_dup.json"
            v2_dup.write_text(json.dumps(v2_dup_doc))
            _, dup_findings = pv.validate_pages_json([v1, v2_dup])
            self.assertEqual([f.code for f in dup_findings], ["duplicate_canonical_component"])

    def test_delegated_me_design_cli_smoke(self) -> None:
        inv = (
            "# Area\n\n- Boundary: `app.py`\n- Revision: `r1`\n\n"
            "| ID | Requirement | Kind | Evidence | Status |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| R-1 | View items | Visible | `app.py` | Keep |\n"
        )
        rc_inv, out_inv = sth.run_cli_json(pv.main, ["inventory", "-", "--json"], inv)
        self.assertEqual(rc_inv, 0)
        self.assertTrue(out_inv["ok"])

        with tempfile.TemporaryDirectory() as td:
            rc_dt, out_dt = sth.run_cli_json(pv.main, ["detect-tools", td, "--json"])
            self.assertEqual(rc_dt, 0)
            self.assertIn("impeccable", out_dt)
            self.assertIn("browsers", out_dt)

    def test_paper_adapter_verification_gates_and_cli_aliases(self) -> None:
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
                "missing_reference_ref",
                "missing_code_ref",
                "missing_uncovered_routing",
                "unresolved_blocking_findings",
                "failed_automated_checks",
            }.issubset(bad_codes),
            f"Missing expected violation codes: {bad_codes}",
        )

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
        for cmd in ("verify-check", "parity-check"):
            rc, out = sth.run_cli_json(pv.main, [cmd, "-", "--json"], json.dumps(good_delivery))
            self.assertEqual(rc, 0)
            self.assertTrue(out["ok"])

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
