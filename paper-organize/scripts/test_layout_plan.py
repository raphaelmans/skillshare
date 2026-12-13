#!/usr/bin/env python3
"""Unit tests for paper-organize/scripts/layout_plan.py."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import layout_plan


def run_cli(subcommand: str, payload: dict) -> tuple[int, dict]:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
        json.dump(payload, tf)
        path = Path(tf.name)
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = layout_plan.cmd_plan(path) if subcommand == "plan" else layout_plan.cmd_audit(path)
        return code, json.loads(buf.getvalue())
    finally:
        path.unlink(missing_ok=True)


class LayoutPlanTests(unittest.TestCase):
    def test_plan_computes_zero_overlap_grid_and_layer_order(self) -> None:
        spec = {
            "mode": "screens",
            "measuredHeights": {"a3": 1400},
            "artboards": [
                {"id": "b1", "name": "Row 1 — Old", "width": 1440, "height": 68},
                {"id": "a1", "name": "Screen / A / 1 / Mobile (390)", "width": 390, "height": 844},
                {"id": "a2", "name": "Screen / A / 2 / Mobile (390)", "width": 390, "height": 844},
                {"id": "a3", "name": "Screen / B / 1 / Desktop (1440)", "width": 1440, "height": None},
            ],
            "rows": [
                {"title": "Primary Flow", "bannerId": "b1", "nodeIds": ["a1", "a2"]},
                {"title": "Desktop Reference", "bannerId": None, "nodeIds": ["a3"]},
            ],
        }
        code, out = run_cli("plan", spec)
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["overlaps"], [])
        self.assertEqual(out["unmeasuredFallbackIds"], [])
        self.assertEqual(out["layerOrder"], ["b1", "a1", "a2", "<NEW_BANNER_ROW_2>", "a3"])
        self.assertEqual(out["rows"][0]["banner"]["top"], 0)
        self.assertEqual(out["rows"][0]["artboards"][0]["left"], 0)
        self.assertEqual(out["rows"][0]["artboards"][0]["top"], 100)
        self.assertEqual(out["rows"][0]["artboards"][1]["left"], 470)
        # Row 2 starts at 100 + 844 + 180 = 1124
        self.assertEqual(out["rows"][1]["banner"]["top"], 1124)
        self.assertEqual(out["rows"][1]["artboards"][0]["top"], 1224)

    def test_plan_rejects_unassigned_artboard(self) -> None:
        spec = {
            "artboards": [
                {"id": "a1", "name": "S1", "width": 390, "height": 844},
                {"id": "a2", "name": "S2", "width": 390, "height": 844},
            ],
            "rows": [{"title": "Only One", "nodeIds": ["a1"]}],
        }
        code, out = run_cli("plan", spec)
        self.assertEqual(code, 1)
        self.assertFalse(out["ok"])
        self.assertEqual(out["unassignedIds"], ["a2"])

    def test_audit_passes_clean_layout_and_catches_overlap(self) -> None:
        clean = {
            "expectedOriginalIds": ["a1", "a2"],
            "expectedLayerOrder": ["b1", "a1", "a2"],
            "artboards": [
                {"id": "b1", "name": "Row 1", "worldX": 0, "worldY": 0, "width": 1440, "height": 68},
                {"id": "a1", "name": "A1", "worldX": 0, "worldY": 100, "width": 390, "height": 844},
                {"id": "a2", "name": "A2", "worldX": 470, "worldY": 100, "width": 390, "height": 844},
            ],
        }
        code, out = run_cli("audit", clean)
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["overlapCount"], 0)
        self.assertTrue(out["layerOrderMatches"])

        colliding = {
            "expectedOriginalIds": ["a1", "a2"],
            "artboards": [
                {"id": "a1", "name": "A1", "worldX": 0, "worldY": 100, "width": 390, "height": 844},
                {"id": "a2", "name": "A2", "worldX": 350, "worldY": 100, "width": 390, "height": 844},
            ],
        }
        code2, out2 = run_cli("audit", colliding)
        self.assertEqual(code2, 1)
        self.assertFalse(out2["ok"])
        self.assertEqual(out2["overlapCount"], 1)
        self.assertEqual(out2["overlaps"][0]["overlapWidth"], 40.0)

    def test_audit_flags_missing_and_unmeasured(self) -> None:
        bad = {
            "expectedOriginalIds": ["a1", "a2"],
            "artboards": [
                {"id": "a1", "name": "A1", "worldX": 0, "worldY": 100, "width": 390, "height": None},
            ],
        }
        code, out = run_cli("audit", bad)
        self.assertEqual(code, 1)
        self.assertEqual(out["missingOriginalIds"], ["a2"])
        self.assertEqual(out["unmeasuredIds"], ["a1"])


if __name__ == "__main__":
    unittest.main()
