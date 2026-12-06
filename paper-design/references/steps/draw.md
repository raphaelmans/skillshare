# draw

Draw or update Component Frames and Screen Artboards in Paper, in the product's font and tokens, and review them by screenshot.

- **Reads:** the approved scope report, Reconcile Plan, verified Design-verification findings, or Sketch Brief; canonical frames and artboards; the [read-the-ui-system](read-the-ui-system.md) result; and the Spec or redesign coverage
- **May change:** Paper pages, Component Frames, Screen Artboards in the approved destination Paper Target(s)
- **Gate:** Scope Approval (Design), Reconcile Approval (Reconcile), none for Design-verification (open surfaces) or a Sketch on its own Sketch Page. Overwriting conflicting shared Paper tokens needs its own ask.

## Before the first node

1. Follow the loaded Paper guide for typography, row alignment, clipping, and finishing.
2. Name the product font families and tokens in the report and use them from the first node, so nothing is drawn in a default and corrected later. Tokens are per Paper file: inspect `get_tokens` on the destination `fileId`, and when a continuation file lacks the product's tokens from an earlier file or repository, apply the resolved product tokens without overwriting conflicting tokens without approval.
3. Reuse or create the approved owner pages in the resolved destination file, named by the Page arrangement table in [SKILL.md](../../SKILL.md). Get the owner page ID from `create_page` or `get_basic_info` on that destination `fileId`. Pass that `fileId` and `pageId` explicitly to page-scoped operations such as `create_artboard`. For node-scoped edits, use a parent node verified on that page and the matching `fileId`; never mix `pageId` or `nodeId` across files. Reopening an already open file leaves its active page unchanged.
4. **Predecessor fidelity (existing screens):** before drawing or extending an existing product screen in a continuation or new-release Paper Target, resolve its predecessor canonical artboard from `docs/agents/paper.md` (across all `Active` and `Full` targets; if the manifest omits the prior design link for an existing product, note the gap and ask once before drawing). Inspect that predecessor artboard with both `get_screenshot` and `get_jsx`, then evolve from its actual chrome, header, navigation, tabs, and retained controls rather than redrawing from memory.
5. **Reuse or copy a node:** Paper cloning (`duplicate_nodes`, `<x-paper-clone>`) only works within one `fileId`.
   - **Same `fileId`:** clone or duplicate the source node directly.
   - **Different `fileId`:** read the source node's exact JSX, computed styles, and tokens once (reusing [read-paper-surfaces](read-paper-surfaces.md) evidence), recreate it faithfully in the destination `fileId` leaving the source file untouched, and clone that destination-file instance into any additional screens in the same file.
6. When promoting a design from a legacy spec-named page or a Sketch Page, apply step 5 to copy or recreate it once onto its owner page and treat the result as canonical.

## Components

- One Component Frame per new or changed product Component Family, holding every required state and variation with short labels such as `Default` or `Disabled`.
- Map each family to existing wrappers or primitives where available. Use the visual authority established in [read-the-ui-system](read-the-ui-system.md), including a selected partial design within its confirmed boundary. Preserve supported behavior and accessibility contracts when the target changes a wrapper's anatomy.
- Unchanged primitives get no frame. Draw states evidenced by the Spec, the component contract or retained business behavior. Show role-based visibility on the relevant screen.
- Draw the canonical state first, duplicate it for each variation, apply only the differences, then reorder into reading order. Give overlay, dialog, and menu states a container tall enough to show them whole.

## Screens

- When a partial design supplies the visual foundation for a surrounding flow, draw it in its actual host. Use the host's real content, required actions, and material transitions from entry through return. Identify the supplied reference and the inferred composition in the report.
- One Screen Artboard per materially distinct scenario at each viewport the Spec, product or target design requires. Scenarios that render the same composition share one artboard.
- Reuse canonical component nodes in screens via step 5 (clone within the same file; across files, recreate once without duplicating the canonical Component Frame unless approved, then clone locally) and adjust their content and state. For a redesign, draw shared shell and navigation from the target, then reuse those nodes across the screens that consume them.
- Responsive screens keep intent and hierarchy rather than scaling.
- Use real domain content from the Spec, fixtures, or the Sketch Brief. Non-visual requirements stay off the canvas.

Leave Paper comment threads untouched; they are never a channel for requirements or findings.

## Review and finish

- Keep satisfactory existing work and make targeted edits.
- Take one screenshot per owner page or batch and check: required states present once, shared anatomy, content and actions per scenario, spacing, typography, contrast, alignment, and reuse of canonical nodes. Re-shoot only the nodes you fixed.
- After a flow or batch: check screen-to-screen continuity (User Flow), entry-to-outcome (User Journey), or cross-journey consistency (Product Overhaul).
- Call `finish_working_on_nodes` once per batch (per `fileId` touched).
- **If a file hits a size or capacity limit mid-run:** call `finish_working_on_nodes` on completed nodes, stop cleanly before further writes to that file, report what finished and what remains, and ask for a continuation Paper Target link or approval to continue remaining batches in another registered `Active` file.

Done when: every approved family has one canonical frame with its required states, every required scenario and viewport has an artboard built from canonical nodes, and the screenshots pass review.
