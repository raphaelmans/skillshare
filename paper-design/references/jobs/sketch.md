# Sketch

Draw spec-free Paper work (drafts, wireframes, copy previews, variants, hi-fi concepts, journey walkthroughs) on a Sketch Page. Needs Paper Target(s); no Spec, tracker config, or Gate.

## Steps

1. [open-paper-file](../steps/open-paper-file.md)
2. [read-the-ui-system](../steps/read-the-ui-system.md) for the owning workspace, if present.
3. If redrawing existing product surfaces, read `docs/agents/design-inventory/<area>.md`. If absent, note in one line that existing behavior is unchecked and Inventory records it, then proceed. (Do not require a legacy baseline or migration inventory for brand-new features.)
4. State the Sketch Brief (surfaces, viewports, fidelity, variations, target page). If a partial reference leaves visual scope unclear, ask once per [redesign-coverage](../steps/redesign-coverage.md#establish-baseline-and-boundary).
5. [draw](../steps/draw.md) on the Sketch Page following the rules below.

## Sketch rules

- **Placement:** create one `Sketch / <Name>` page in the resolved write target (reuse an existing Sketch Page only if the user names it). Linked canonical pages are references to reuse via `draw`; never write canonical pages here. Journey walkthroughs use one labelled left-to-right row per journey/flow.
- **Vary only what was asked:** keep established brand/system/layout fixed unless asked for a new direction (e.g. copy previews change copy only). Keep existing sections/content unless removed by the brief.
- **Variants & fidelity:** label side-by-side variants consistently (`A · Current`, `B · New`) in the same order per viewport. Wireframes stay grey-box with real labels; hi-fi uses the full system. Omit missing real content and list as open items.
- **Inventory coverage:** every in-scope Visible `Keep` row from the area's Requirements Inventory must appear on an artboard or be explicitly listed by ID as an open item; retire nothing. A Sketch stays out of the Paper Manifest and carries no verdict.

## Ends with

Report Paper Target, Sketch Page link, drawn brief, what each artboard/row shows, covered inventory IDs (and open IDs/items), and offer **Design** to promote a chosen direction onto canonical pages.
