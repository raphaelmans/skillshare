---
name: paper-organize
description: Non-destructively reorganize and group Paper files, page lists, dividers, icons, canvas artboards, and root layer order into clean thematic rows with zero overlaps. Use whenever the user asks to organize, reorganize, tidy, clean up, group, arrange, align, add row headers or section banners to, fix overlapping artboards on, reorder pages or add dividers in, or sort the layer tree of Paper design files—even when they describe the symptom ("this Paper file is messy", "group the screens cleanly", "line up these artboards", "sort the pages") without naming this skill. Do not use for drawing new UI designs, modifying existing UI pixels, writing specs/tickets, or code-vs-Paper parity verification (use paper-design for those).
---

# Paper Organize

Reorganize Paper files cleanly and non-destructively so every page list, canvas grid, row header, and layer tree reads like an intentional design board—without breaking any existing `fileId/pageId/nodeId` links held in manifests, design inventories, Specs, or Tickets.

## Non-Destructive Contract

Every mutation in this skill preserves design identity and repo links:

- **Never delete** existing screen artboards or component frames.
- **Never edit** internal UI content or styling inside existing screens or component frames.
- **Never move existing artboards across pages** unless the user explicitly asks to merge or split pages—keeping each artboard on its original `pageId` with its original `nodeId` ensures links in `docs/agents/paper.md`, `docs/agents/design-inventory/*.md`, and issue trackers stay valid.
- **Use identity-preserving tools only:** `update_styles` (`left`, `top`) to reposition existing artboards, `move_nodes` to reorder root children within each page, `arrange_pages` to order pages and dividers, `update_pages` to standardize page titles and icons, and `create_artboard` + `write_html` solely for lightweight row-header banners (`Row <N> — <Title>`).
- **Reuse existing row banners** where a page already has `Row N — ...` headers (reposition with `update_styles`, update text with `set_text_content`, rename with `rename_nodes`) instead of creating duplicates.

## Workflow

### 1. Resolve targets & respect the remote 4-file cap

Resolve target Paper files from (1) explicit Paper URLs/IDs in the user's request, or (2) `docs/agents/paper.md` if present; ask if unclear.

Call `get_guide({ topic: "paper-mcp-instructions" })` once per session before other Paper calls, and always pass explicit `fileId` and `pageId` on every call.

Paper's remote MCP server allows **at most 4 open files at a time** and closes idle files after ~5 minutes without tool calls. When reorganizing multiple files (especially with parallel workers):

- Assign disjoint files—never let two workers mutate the same `fileId`.
- Keep at most 3–4 files actively open at once. Finish a file completely (including `finish_working_on_nodes`) before opening another.
- If `open_file` returns the 4-file limit error, do not retry in a tight loop: wait for an idle file's 5-minute window to expire or defer that file to a sequential pass after an earlier worker finishes.

### 2. Organize the page list (`arrange_pages` + `update_pages`)

Inspect the file's page list via `open_file` / `get_basic_info`. Keep valid 2-segment page names compatible with `paper_validate.py` (`<Module> / Components`, `<Module> / <Feature>`, `Sketch / <Name>`, `Archive / <Name>`):

1. `01 · <Module> / Components` (`icon: "swatches"`)
2. Divider (`{ "type": "divider" }`)
3. Numbered feature pages (`02 · <Module> / <Feature>`, `03 · ...`) in logical user-journey order; add dividers between major functional groups when a file has 6+ feature pages. Use `icon: "arrow"` sparingly on the primary entry or active canonical page, semantic icons (`padlock`, `bar-chart`) only where clearly helpful, and `null` on standard feature pages.
4. Divider → `Sketch / <Name>` pages (`icon: "paper"`), if present.
5. Divider → `Archive / <Name>` pages (`icon: "paper"`), if present.
6. Divider → any legacy empty pages (e.g., `Empty · delete`, `icon: "cross"`) grouped at the very bottom. Paper MCP cannot delete pages, so corralling them below a bottom divider keeps the active workspace clean and lets the user delete them in Paper UI.

Remove stale dividers via `removeDividerIds` in the same `arrange_pages` call that inserts the clean dividers.

### 3. Inspect every non-empty page & measure `height: null` frames

Run `get_basic_info({ fileId, pageId })` on every non-empty page.

Inactive pages frequently report `height: null` for auto-height (`fit-content`) artboards and component frames. Never guess a small fixed height like `844` or `1150`—tall scrollable screens and component sheets regularly reach 2,000–5,700 px and will silently collide with the next row banner if underestimated. For every `height: null` artboard:

1. Check `get_node_info` first; if still `null`,
2. Measure its true aspect ratio via `get_screenshot` (`measuredHeight = round(width * imageHeight / imageWidth)`), or preserve/exceed the existing vertical pitch when screenshot measurement is capped.

### 4. Group into thematic rows & compute exact geometry

Group each page's artboards into logical horizontal rows:

- **Feature pages:** aim for **3–7 artboards per row**, grouped by user-journey step, state family (Happy Path → Editing & Actions → Empty / Loading / Error / Recovery → Stress / Worst-Case), or viewport split (e.g., Mobile `390` ordered left-to-right, Desktop `1440` in its own row or paired consistently).
- **Components pages:** group `Component / <Name>` frames by functional family (Shell & Chrome, Navigation & Controls, Cards & Lists, Sheets & Dialogs, Feedback & Edge States) with `96px` horizontal gaps (`80px` on feature pages).

Use the bundled deterministic planner [`scripts/layout_plan.py`](scripts/layout_plan.py) instead of mental arithmetic:

```bash
python3 <skill-dir>/scripts/layout_plan.py plan /tmp/page-spec.json
```

The planner validates that every original artboard is assigned to exactly one row (no orphans, no duplicates), flags any unmeasured `height: null` nodes, calculates zero-overlap `(left, top)` coordinates (`bannerHeight: 68`, `bannerGap: 32`, `hGap: 80` or `96`, `rowGap: 180`), sizes each row banner to `max(1440, rowContentWidth)`, and emits both the `update_styles` moves and the exact root `move_nodes` reading order.

### 5. Create or update token-aware row banners

Before creating any banner text, call `get_font_family_info` for the file's primary sans and mono families (read from `get_basic_info` `fontFamilies` and `tokens`). Derive banner colors from the file's tokens so the headers harmonize with any brand:

- **Bar fill:** foreground/dark surface token (e.g. `var(--color-foreground)`, fallback `#1C1917`), `height: 68px`, `border-radius: 14px`, `padding-inline: 28px`, artboard background cleared (`transparent`) so the rounded corners sit cleanly on the canvas.
- **Row pill:** brand/primary accent token (e.g. `var(--color-brand-ember)` or `var(--color-primary)`, fallback `#C04100`), white uppercase `ROW N` label (`13px/16px`, weight `600`, mono font).
- **Row title:** white (`#FFFFFF`, `20px/24px`, weight `700`, primary sans font).
- **Right-aligned summary:** muted on-dark token (e.g. `var(--color-on-dark-muted)`, fallback `#D6CFCB`), mono `13px/16px` summarizing viewport mix and artboard count.
- **Layer naming:** name each banner artboard `Row <N> — <Group Title>` and name internal nodes legibly (`Banner / Content`, `Banner / Identity`, `Banner / Badge`, `Banner / Title`, `Banner / Meta`).

### 6. Apply positions, sync layer order, audit & finish

1. Reposition existing artboards and banners with batched `update_styles` (`left`, `top`).
2. Reorder direct children of each page root with `move_nodes` so the layer panel matches exact visual reading order: `Row 1 banner` → `Row 1 artboards (L→R)` → `Row 2 banner` → `Row 2 artboards (L→R)`.
3. Re-read `get_basic_info` on every touched page and run the mechanical overlap & preservation check:
   ```bash
   python3 <skill-dir>/scripts/layout_plan.py audit /tmp/page-after.json
   ```
   Confirm `0` missing original IDs, `0` bounding-box overlaps, and matching layer order on every page.
4. Spot-check at least one row banner per file with `get_screenshot` to verify crisp typography, badge alignment, and clean rounded corners.
5. Call `finish_working_on_nodes({ fileId })` on every touched file.

### 7. Optional manifest sync (only if repo tracks `docs/agents/paper.md`)

When working inside a repository that maintains `docs/agents/paper.md`:

- Update the touched target rows' `Inspected` date and refresh `## Pages` `Notes` with the updated Paper page titles and row/artboard counts while keeping canonical `Page` names intact (never add `Sketch` pages to the manifest).
- Validate with `paper_validate.py manifest docs/agents/paper.md` and `paper_validate.py verification-config .`.

## Reporting

Report concisely without exposing raw Paper node IDs in prose:

- Updated page list (with dividers, icons, and count of any `Empty · delete` pages corralled at the bottom)
- Per-page row summary (row count, preserved artboard count, banner count, overlap audit result: `0 overlaps`)
- Safety confirmation (0 deletions, 0 cross-page moves, 0 internal UI edits, `finish_working_on_nodes` completed)
- Manifest validation result, if `docs/agents/paper.md` was updated.
