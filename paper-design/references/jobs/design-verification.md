# Design-verification

Audit Paper designs across existing and proposed requirements, cross-route cohesion, and visual UX critique, resolving verified P0/P1 findings in Paper until they converge. Its only writes are in Paper.

## Triggers

- "Run design-verification on these screens", "verify these Paper designs before Plan"
- "Run the design playbook"
- "Audit business requirements inventory, design-system cohesion across routes, and visual critique, then resolve findings"
- Following Design: "run design-verification"

## Needs

Paper Target(s) and an identifiable scope: a Ready Spec, a chosen Sketch or redesign boundary, or named Paper pages/batches.

## Steps

1. Resolve targets with [open-paper-file](../steps/open-paper-file.md). In parallel once targets are known, run [read-the-ui-system](../steps/read-the-ui-system.md) for each affected workspace and load requirements:
   - **Existing behavior:** use an up-to-date `docs/agents/design-inventory/<area>.md` (code unchanged since its recorded revision) as the baseline. Inspect shipped code and verification artifacts when no inventory exists, for `Unscanned` areas, or for rows whose code changed since the recorded revision — grounding retained behavior in code and verification evidence rather than superseded Paper.
   - **Proposed behavior:** read the active Spec via [find-the-spec](../steps/find-the-spec.md) (when present) or Sketch Brief, plus any state or transition docs (such as statecharts).
2. Name the **bounded comparator set** and viewport matrix before auditing:
   - Canonical design tokens and brand assets (logos, typography, radii, focus rings).
   - 1–2 directly adjacent canonical Paper pages in the same section or journey.
   - Downstream consumers of a shared Component Family only when its anatomy or tokens change.
   - Required viewports from the Paper Manifest or Spec (for vital flows, cover every configured viewport).
3. Run [read-paper-surfaces](../steps/read-paper-surfaces.md) structurally (`get_tree_summary`, `get_tokens`) to map in-scope batches and comparators, inspecting `get_jsx` or `get_computed_styles` on comparators only where drift is suspected. Defer `get_screenshot` to Axis 3 so each batch/viewport is shot once.
4. **Run the 3-axis independent audit.** Use read-only auditors separate from any drawing pass, splitting axes or batches in parallel when subagents are available:
   - **Axis 1 — Requirements & state/transition coverage (existing + proposed):** compose [map-redesign-coverage](../steps/map-redesign-coverage.md) (for retained behavior) and [check-agreement](../steps/check-agreement.md) (`## Rows`, `## Axes`, `## Labels`) across existing Keep requirements, proposed stories, and state/transition docs (covering empty, loading, error, recovery, role/permission, and flow handoff states).
   - **Axis 2 — Cross-route & design-system cohesion:** audit in-scope pages against the comparator set using [check-agreement](../steps/check-agreement.md#axes) (tokens, typography, component reuse, responsive hierarchy), [confirm-design-intent](../steps/confirm-design-intent.md#establish-the-boundary) (shared controls across producers and consumers), and [map-the-page-tree](../steps/map-the-page-tree.md) (page arrangement and single-ownership `Structure Findings`), plus cross-route brand assets, chrome/navigation, copy/terminology, and journey handoffs.
   - **Axis 3 — Screenshot-based visual & UX critique:** capture fresh `get_screenshot` evidence for each in-scope batch and required viewport, and evaluate it with explicit persona and use-case context. When the `impeccable` skill is installed, apply its `critique` and visual/accessibility `audit` rubrics; otherwise evaluate information hierarchy, color restraint, progressive disclosure, WCAG contrast and touch targets, responsive intent (clipping, overlap, crowding), and realistic domain/stress data.
   - Record each finding with **Severity** (`P0` blocker, `P1` significant, `P2` polish), surface reference formatted per [open-paper-file](../steps/open-paper-file.md#reference-a-specific-surface) (keeping raw IDs internal per [open-paper-file](../steps/open-paper-file.md#connect-and-open)), violated axis, owning page/batch, and concrete fix.
5. **Resolve verified findings in Paper.**
   - **Hold out-of-bounds items** and list them separately: surfaces behind a closed Design Ticket ([SKILL.md](../../SKILL.md#gates)), page-level `Structure Findings` (manual-only per [SKILL.md](../../SKILL.md#router)), conflicting shared Paper tokens ([draw](../steps/draw.md)), and unresolved code-vs-spec contradictions or Spec-text edits (route to [Reconcile](reconcile.md)).
   - Apply actionable `P0` and `P1` fixes in Paper via [draw](../steps/draw.md) (relying on `draw`'s [Review and finish](../steps/draw.md#review-and-finish) to re-shoot edited nodes and call `finish_working_on_nodes`). Restrict opportunistic `P2` cleanups to surfaces already being edited for a `P0` or `P1` finding. When resolving in parallel, assign at most one writer per page/batch.
6. **Delta re-audit until converged.**
   - On Pass 2+, re-run only the axes whose inputs changed (e.g., Axis 2/3 for visual or token edits; Axis 1 when copy, controls, or states changed), run a lightweight visual/cohesion regression check on sibling surfaces consuming modified shared components or tokens, and carry forward Pass 1 verified evidence for unedited nodes.
   - **Convergence criterion:** exit when `0` unresolved `P0` and `0` unresolved `P1` findings remain across all 3 axes (excluding user-held items), every in-scope visible requirement is `Aligned` or `Close` with screenshot evidence, and checked sibling surfaces show no new regressions.
   - Cap automatic passes at **3 passes**. If `P0` or `P1` findings remain after pass 3, stop and report the remaining blockers with evidence.

## Ends with

A verification report in the conversation with:

- **Pass-by-pass table:** Pass 1 → Pass N counts (`P0`, `P1`, `P2`), requirements agreement summary (`Aligned`/`Close`/`Gap`/`Pending Evidence`), cohesion status, and key visual critique resolutions.
- **Verified Paper references** formatted per [open-paper-file](../steps/open-paper-file.md#reference-a-specific-surface) and reported Requirements Inventory coverage mappings (without editing repository files).
- **Held items and residual `P2` notes:** findings blocked on a Gate, manual structure fix, or user choice, plus deferred rendered-UI and runtime browser checks owned by delivery.

Offer [Plan](plan.md) to lock these verified surfaces into the Spec, UI Tickets, and Design Ticket, or [Reconcile](reconcile.md) if Spec text must change to match verified Paper decisions.

Done when the convergence criterion is met (or the 3-pass cap stops cleanly with blockers reported) and every finding has verified resolution, an explicit hold, or a recorded `P2` disposition.
