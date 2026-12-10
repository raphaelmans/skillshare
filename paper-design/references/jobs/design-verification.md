# Design-verification

Composite Job: run [Design](design.md) under Scope Approval (covering both drawing and bounded verification fixes on those open surfaces), then immediately run [Verification](verification.md) until blocking findings converge. Writes **only to Paper**.

## Steps

1. Run [Design](design.md) Steps 1–6 (also checking local checkout freshness once per session and loading any state/transition docs alongside requirements), keeping open `target → fileId` map, UI-system result, requirements, tokens, and drawn/predecessor surface evidence in context.
2. Immediately run [Verification](verification.md) (honoring `verification-config`: if `Runner: remote-t3-thread`, dispatch Verification to the configured remote T3 thread in the matching worktree and report back here; otherwise run Verification Steps 2–4 locally reusing Step 1 context while keeping Step 3's audit independent from drawing).

## Ends with

One consolidated report combining [Design](design.md#ends-with)'s surface/inventory summary with [Verification](verification.md#ends-with)'s pass-by-pass table, verified predecessor refs, and holds. Offer [Plan](plan.md) or [Reconcile](reconcile.md).
