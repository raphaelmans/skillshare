# Check-structure

Audit live Paper page arrangement and cross-file single canonical ownership, or list observed pages and surfaces. Strictly read-only; needs Paper Target(s), no Spec/tracker/Gate.

## Steps

1. [open-paper-file](../steps/open-paper-file.md) (unscoped Check-structure opens all non-archived targets in `docs/agents/paper.md`).
2. **Map live page trees** across every open target (always inspect live Paper, even when the manifest has hints; follow pagination):
   - Classify each page per [SKILL.md](../../SKILL.md#page-arrangement) (check reserved `Shared / Components`, `<Module> / Components`, `Sketch / <Name>` / legacy `Exploration / <Name>`, and `Archive / <Name>` before `<Module> / <Feature>`). Validate JSON exports/snapshots with `python3 scripts/paper_validate.py pages <file.json...>`.
   - Read candidate canonical component/feature pages deeply enough to establish owner, `Component / <Name>` frame + state labels, and `Screen / <Surface> / <Scenario> / <Viewport>` artboards (use screenshots/styles only for specific ambiguity; Exceptional pages need page-level evidence only; screen instances of canonical components are never separate families).
   - Record observations only (no hypothetical/missing surfaces). Check cross-file single ownership across all inspected + non-archived manifest targets; withhold competing duplicates and report every competing file/page.
   - Report violations as **Structure Findings** (file, page, surface, broken convention, evidence, recommended owner/fix) and unproven ownership as `Pending Evidence`. Say "No Structure Findings" only after full assessment of every page.
3. Run [read-the-ui-system](../steps/read-the-ui-system.md) only if an inventory request asks for workspace mappings.

## Ends with

Report each Paper Target, per-file and total page/canonical-surface counts, classified trees, observed Component Families & Screen Artboards (if inventory requested), Structure Findings grouped by convention (or "No Structure Findings"), and `Pending Evidence`. Changes and authorizes nothing.
