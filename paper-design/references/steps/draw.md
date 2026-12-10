# draw

Draw or update Component Frames and Screen Artboards in the approved destination Paper Target(s) under the calling Job's Gate ([SKILL.md](../../SKILL.md#gates)). Overwriting conflicting shared Paper tokens needs its own ask.

## Setup & cross-file rules

1. **Product font & tokens first:** name resolved fonts/tokens in the report and apply them from the first node. Tokens are per `fileId` — inspect `get_tokens` on the destination file; if a continuation file lacks product tokens, apply resolved tokens without overwriting conflicts unapproved.
2. **Explicit `fileId` & `pageId`:** reuse/create approved canonical owner pages in the destination file, obtain `pageId` via `create_page` or `get_basic_info` on that `fileId`, and pass both `fileId` and `pageId` (or verified parent `nodeId`) to every write. Never mix IDs across files; reopening an already-open file leaves its active page unchanged.
3. **Predecessor fidelity (in-system evolution):** before evolving an existing screen in a continuation target, inspect its open predecessor canonical artboard once (`get_screenshot` + [read-paper-surfaces](read-paper-surfaces.md)) and preserve its shell, navigation, and retained controls; re-inspect only if later edits touch them.
4. **Reuse or copy nodes:** Paper cloning (`duplicate_nodes`, `<x-paper-clone>`) works **only within one `fileId`**:
   - **Same `fileId`:** clone/duplicate directly.
   - **Different `fileId`:** read source `get_jsx`, `get_computed_styles`, and `get_tokens` once, recreate faithfully in the destination `fileId` leaving the source file untouched (never duplicating the canonical Component Frame in the destination file), then clone that local instance into further screens in the same file. Apply the same rule when promoting a Sketch or legacy page onto canonical owner pages.

## Components & screens

- **Components:** one `Component / <Name>` frame per new/changed product Component Family with labeled required states (e.g. `Default`, `Disabled`); omit unchanged primitives. Draw canonical state first, duplicate for variations, keep overlay/dialog/menu containers tall enough to avoid clipping. Preserve accessibility/behavior contracts when changing wrapper anatomy.
- **Screens:** one `Screen / <Surface> / <Scenario> / <Viewport>` artboard per materially distinct scenario and required viewport (share one artboard when composition is identical). Draw shared shell/navigation once and reuse via rule 4. For partial designs in a surrounding flow, draw in the actual host with real domain content, role-based visibility, actions, and return transitions (identify supplied vs inferred in report). Keep non-visual requirements off canvas and leave Paper comment threads untouched.

## Review, finish & capacity limits

- Take **one** screenshot per owner page/batch (checking states, shared anatomy, content/actions, spacing, typography, contrast, alignment, canonical reuse); re-shoot only fixed nodes. Check flow/journey/cross-journey continuity at the required scope.
- Call `finish_working_on_nodes` once per batch per touched `fileId`.
- **Mid-run size/capacity limit:** call `finish_working_on_nodes` on completed nodes, stop writes to that file immediately, report completed vs remaining batches, and ask for a continuation link or approval to continue in another `Active` file.
