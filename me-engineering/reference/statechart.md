# Statechart slice (`me-engineering statechart`)

Model stateful or concurrent flows with TLA+ / TLC via the sibling `statechart` skill, and bridge every finding into durable spec criteria, automated regression tests, and live walkthrough checks.

## When to run

- Explicitly invoked via `$me-engineering statechart <target>`.
- Auto-triggered by `spec` or `full` for multi-step flows, optimistic/queued writes, realtime sync, cross-route caching/prefetch, permissions/revocation, or payment/terminal transitions.

## Steps

1. **Inventory the real states & awkward transitions from code + mandate:**
   - Read current implementation and `docs/agents/product-mandate.md` (if present).
   - Explicitly enumerate awkward real-world events that happy-path tests miss:
     - cold URL entry / page reload / tab close & resume,
     - slow network / held response / timeout / offline → reconnect,
     - concurrent writes / double-submit / retry after server commit,
     - chained user actions while an earlier write is in flight,
     - role/permission revocation or branch/state change mid-flow,
     - rollback vs. confirmed terminal closure.
2. **Run the sibling `statechart` skill:**
   - Load the sibling `statechart` skill and run its script in a scratch directory outside the repo.
   - Model **current behavior** (when diagnosing bugs/regressions) and **proposed behavior** (when designing the fix/feature).
   - Write every user/mandate rule as an `INVARIANT` or `PROPERTY`; never weaken a rule to make TLC pass.
   - Produce the Mermaid chart (`chart.mmd`) and TLC report with state/transition counts and numbered counterexample paths.
3. **Verify counterexamples against real code:**
   - For every rule broken in the current-behavior model, trace or replay the numbered path in actual code/tests. If it does not reproduce, assume the model is wrong until proven otherwise.
4. **Close the handoff gap (mandatory bridge):**
   Translate TLC results into three concrete artifacts (do not leave them as prose only):
   - **Spec Acceptance Criteria:** one reader-language rule per invariant + explicit edge-case behavior for every counterexample (upsert into the active spec if one exists).
   - **Regression Test Matrix (for `build`):** exact test case names mapping 1:1 to every broken current-code path and critical proposed transition.
   - **Live Walkthrough Matrix (for `verify`):** exact browser/persona steps to verify the top failure/recovery/reload/revocation paths on the real rendered build.

## Exit gate

- Proposed model passes all checked invariants with **zero unchecked rules** (or explicit model bounds documented).
- Mermaid chart (or bug-path diagram) + state/transition counts reported.
- Numbered **Spec → Regression Test → Live Walkthrough** mapping delivered and ready for `spec`, `build`, or `verify`.
