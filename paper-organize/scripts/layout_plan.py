#!/usr/bin/env python3
"""Deterministic row-grid planner and zero-overlap auditor for Paper pages.

Subcommands:
  plan <spec.json>    Compute zero-overlap banner and artboard coordinates plus root layer order.
  audit <after.json>  Verify 0 missing original IDs, 0 bounding-box overlaps, and layer order.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _resolve_height(
    node_id: str,
    raw_height: float | int | None,
    measured_heights: dict[str, float | int],
    default_height: float | int,
) -> tuple[float, bool]:
    """Return (resolved_height, used_fallback)."""
    if node_id in measured_heights and measured_heights[node_id] is not None:
        return float(measured_heights[node_id]), False
    if raw_height is not None:
        return float(raw_height), False
    return float(default_height), True


def _boxes_overlap(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any] | None:
    ax1, ay1 = float(a["x"]), float(a["y"])
    ax2, ay2 = ax1 + float(a["width"]), ay1 + float(a["height"])
    bx1, by1 = float(b["x"]), float(b["y"])
    bx2, by2 = bx1 + float(b["width"]), by1 + float(b["height"])

    ox = min(ax2, bx2) - max(ax1, bx1)
    oy = min(ay2, by2) - max(ay1, by1)
    if ox > 0 and oy > 0:
        return {
            "a": {"id": a["id"], "name": a.get("name", ""), "rect": [ax1, ay1, ax2, ay2]},
            "b": {"id": b["id"], "name": b.get("name", ""), "rect": [bx1, by1, bx2, by2]},
            "overlapWidth": round(ox, 2),
            "overlapHeight": round(oy, 2),
        }
    return None


def find_overlaps(boxes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    overlaps: list[dict[str, Any]] = []
    n = len(boxes)
    for i in range(n):
        for j in range(i + 1, n):
            hit = _boxes_overlap(boxes[i], boxes[j])
            if hit is not None:
                overlaps.append(hit)
    return overlaps


def cmd_plan(spec_path: Path) -> int:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    mode = str(spec.get("mode", "screens")).lower()
    h_gap = float(spec.get("hGap", 96 if mode == "components" else 80))
    banner_height = float(spec.get("bannerHeight", 68))
    banner_gap = float(spec.get("bannerGap", 32))
    row_gap = float(spec.get("rowGap", 180))
    min_banner_width = float(spec.get("minBannerWidth", 1440))
    max_banner_width = spec.get("maxBannerWidth")
    default_height = float(spec.get("defaultUnmeasuredHeight", 2400 if mode == "components" else 1200))
    measured_heights: dict[str, float | int] = spec.get("measuredHeights", {})

    artboards_list = spec.get("artboards", [])
    rows_spec = spec.get("rows", [])

    by_id: dict[str, dict[str, Any]] = {}
    for ab in artboards_list:
        aid = str(ab["id"])
        if aid in by_id:
            print(json.dumps({"error": f"Duplicate artboard id in input: {aid}"}, indent=2))
            return 1
        by_id[aid] = ab

    reused_banner_ids = {
        str(r["bannerId"]) for r in rows_spec if r.get("bannerId")
    }
    expected_content_ids = {aid for aid in by_id if aid not in reused_banner_ids}

    assigned_ids: list[str] = []
    duplicates: list[str] = []
    unknown: list[str] = []
    seen: set[str] = set()

    for r in rows_spec:
        for nid in r.get("nodeIds", []):
            sid = str(nid)
            if sid not in by_id:
                unknown.append(sid)
            elif sid in seen:
                duplicates.append(sid)
            else:
                seen.add(sid)
                assigned_ids.append(sid)

    missing = sorted(expected_content_ids - seen)
    if unknown or duplicates or missing:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "Row assignment mismatch",
                    "unknownIds": unknown,
                    "duplicateIds": duplicates,
                    "unassignedIds": missing,
                },
                indent=2,
            )
        )
        return 1

    row_y = 0.0
    planned_rows: list[dict[str, Any]] = []
    style_updates: list[dict[str, Any]] = []
    layer_order: list[str] = []
    all_boxes: list[dict[str, Any]] = []
    unmeasured_fallbacks: list[str] = []

    canvas_max_x = 0.0
    canvas_max_y = 0.0

    for idx, r in enumerate(rows_spec, start=1):
        title = str(r.get("title", f"Group {idx}"))
        banner_name = f"Row {idx} — {title}"
        banner_id = str(r["bannerId"]) if r.get("bannerId") else f"<NEW_BANNER_ROW_{idx}>"
        node_ids = [str(nid) for nid in r.get("nodeIds", [])]

        x = 0.0
        artboard_y = row_y + banner_height + banner_gap
        max_h = 0.0
        row_items: list[dict[str, Any]] = []

        for nid in node_ids:
            ab = by_id[nid]
            w = float(ab["width"])
            h, used_fallback = _resolve_height(nid, ab.get("height"), measured_heights, default_height)
            if used_fallback:
                unmeasured_fallbacks.append(nid)

            item = {
                "id": nid,
                "name": ab.get("name", ""),
                "left": round(x, 2),
                "top": round(artboard_y, 2),
                "width": round(w, 2),
                "height": round(h, 2),
                "usedFallbackHeight": used_fallback,
            }
            row_items.append(item)
            style_updates.append(
                {"nodeIds": [nid], "styles": {"left": f"{int(round(x))}px", "top": f"{int(round(artboard_y))}px"}}
            )
            all_boxes.append({"id": nid, "name": item["name"], "x": x, "y": artboard_y, "width": w, "height": h})
            max_h = max(max_h, h)
            x += w + h_gap

        content_width = max(0.0, x - h_gap) if row_items else min_banner_width
        banner_width = max(min_banner_width, content_width)
        if max_banner_width is not None:
            banner_width = min(banner_width, float(max_banner_width))

        banner_info = {
            "id": banner_id,
            "reused": bool(r.get("bannerId")),
            "name": banner_name,
            "rowNumber": idx,
            "title": title,
            "meta": str(r.get("meta", f"{len(row_items)} artboards")),
            "left": 0,
            "top": int(round(row_y)),
            "width": int(round(banner_width)),
            "height": int(round(banner_height)),
        }
        if banner_info["reused"]:
            style_updates.append(
                {
                    "nodeIds": [banner_id],
                    "styles": {
                        "left": "0px",
                        "top": f"{banner_info['top']}px",
                        "width": f"{banner_info['width']}px",
                        "height": f"{banner_info['height']}px",
                    },
                }
            )

        all_boxes.append(
            {
                "id": banner_id,
                "name": banner_name,
                "x": 0.0,
                "y": row_y,
                "width": banner_width,
                "height": banner_height,
            }
        )

        layer_order.append(banner_id)
        layer_order.extend(node_ids)

        row_bottom = artboard_y + max_h
        canvas_max_x = max(canvas_max_x, content_width, banner_width)
        canvas_max_y = max(canvas_max_y, row_bottom)

        planned_rows.append(
            {
                "rowNumber": idx,
                "banner": banner_info,
                "artboardCount": len(row_items),
                "artboards": row_items,
            }
        )
        row_y = row_bottom + row_gap

    overlaps = find_overlaps(all_boxes)
    result = {
        "ok": len(overlaps) == 0,
        "mode": mode,
        "rowCount": len(planned_rows),
        "artboardCount": len(assigned_ids),
        "canvasBounds": {"width": int(round(canvas_max_x)), "height": int(round(canvas_max_y))},
        "unmeasuredFallbackIds": unmeasured_fallbacks,
        "overlaps": overlaps,
        "rows": planned_rows,
        "styleUpdates": style_updates,
        "layerOrder": layer_order,
    }
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


def cmd_audit(after_path: Path) -> int:
    data = json.loads(after_path.read_text(encoding="utf-8"))
    artboards = data.get("artboards", [])
    expected_original_ids = [str(i) for i in data.get("expectedOriginalIds", [])]
    expected_layer_order = [str(i) for i in data.get("expectedLayerOrder", [])]
    measured_heights: dict[str, float | int] = data.get("measuredHeights", {})

    present_ids = [str(ab["id"]) for ab in artboards]
    present_set = set(present_ids)
    missing_original = [i for i in expected_original_ids if i not in present_set]

    unmeasured: list[str] = []
    boxes: list[dict[str, Any]] = []
    for ab in artboards:
        aid = str(ab["id"])
        raw_h = ab.get("height")
        if aid in measured_heights and measured_heights[aid] is not None:
            h = float(measured_heights[aid])
        elif raw_h is not None:
            h = float(raw_h)
        else:
            unmeasured.append(aid)
            continue

        x = ab.get("worldX", ab.get("left"))
        y = ab.get("worldY", ab.get("top"))
        w = ab.get("width")
        if x is None or y is None or w is None:
            unmeasured.append(aid)
            continue

        boxes.append({"id": aid, "name": ab.get("name", ""), "x": float(x), "y": float(y), "width": float(w), "height": h})

    overlaps = find_overlaps(boxes)
    layer_order_checked = bool(expected_layer_order)
    layer_order_matches = (present_ids == expected_layer_order) if layer_order_checked else None

    ok = (
        len(missing_original) == 0
        and len(unmeasured) == 0
        and len(overlaps) == 0
        and (layer_order_matches is not False)
    )

    report = {
        "ok": ok,
        "totalNodes": len(artboards),
        "missingOriginalIds": missing_original,
        "unmeasuredIds": unmeasured,
        "overlapCount": len(overlaps),
        "overlaps": overlaps,
        "layerOrderChecked": layer_order_checked,
        "layerOrderMatches": layer_order_matches,
    }
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Paper canvas row planner and overlap auditor.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Compute zero-overlap banner and artboard layout from a spec JSON.")
    p_plan.add_argument("spec", type=Path)

    p_audit = sub.add_parser("audit", help="Audit post-move Paper artboards for preservation, overlaps, and layer order.")
    p_audit.add_argument("after", type=Path)

    args = parser.parse_args()
    if args.command == "plan":
        return cmd_plan(args.spec)
    if args.command == "audit":
        return cmd_audit(args.after)
    return 2


if __name__ == "__main__":
    sys.exit(main())
