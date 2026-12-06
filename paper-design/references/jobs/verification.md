# Verification

Audit drawn Paper designs across existing and proposed requirements, cross-route and predecessor cohesion, and visual UX critique, resolving verified P0/P1 findings in Paper until they converge. Its only writes are in Paper.

## Triggers

- "Run verification on these Paper screens", "$paper-design verification", "verify these Paper designs before Plan"
- "Audit business requirements inventory, design-system cohesion across routes, and visual critique, then resolve findings"
- Following Design: "run verification"

## Needs

Paper Target(s) with drawn artboards to verify and an identifiable scope: a Ready Spec, a chosen Sketch or redesign boundary, or named Paper pages/batches.

## Steps

1. Run [open-paper-file](../steps/open-paper-file.md). In parallel once targets are known, check local checkout freshness once per session (flag if the branch lags its tracking ref; check remote only when manifest or inventory entries appear stale or missing), run [read-the-ui-system](../steps/read-the-ui-system.md) for each affected workspace, and load requirements:
   - **Existing behavior:** reuse the area's Requirements Inventory (`docs/agents/design-inventory/<area>.md`) and code/verification fallback rules per [confirm-design-intent](../steps/confirm-design-intent.md#establish-the-boundary) and [map-redesign-coverage](../steps/map-redesign-coverage.md#establish-both-sides), grounding retained behavior in code and verification evidence rather than superseded Paper.
   - **Proposed behavior:** read the active Spec via [find-the-spec](../steps/find-the-spec.md) (when present) or Sketch Brief, plus any state or transition docs (such as statecharts).
2. Run [verify-paper-surfaces](../steps/verify-paper-surfaces.md).

## Ends with

A verification report in the conversation with:

- **Pass-by-pass table:** Pass 1 → Pass N counts (`P0`, `P1`, `P2`), requirements agreement summary (`Aligned`/`Close`/`Gap`/`Pending Evidence`), predecessor/cohesion status, and key visual critique resolutions.
- **Verified Paper references** formatted per [open-paper-file](../steps/open-paper-file.md#reference-a-specific-surface) (naming both verified surfaces and their inspected predecessor surfaces) and inline Requirements Inventory coverage mappings.
- **Held items and residual `P2` notes:** findings blocked on a Gate, manual structure fix, missing manifest predecessor link, or user choice, plus deferred rendered-UI and runtime browser checks owned by delivery.

Offer [Plan](plan.md) to lock these verified surfaces into the Spec, UI Tickets, and Design Ticket, or [Reconcile](reconcile.md) if Spec text must change to match verified Paper decisions.
