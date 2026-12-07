# Spec slice (`me-engineering spec`)

Turn a discussion, approved design, or observed defect into a regression-proof spec before any production code is written.

## Steps

1. **Confirm phase boundary & exploration:**
   - If the user is still thinking out loud ("just spouting things", "still brainstorming"), help pressure-test and sharpen the business outcome first — do not publish a spec until direction is settled.
   - Confirm **Track** (`Keeper` by default; `Prototype` only if stated) in one line.
2. **Load ground truth (parallel exploration):**
   - Read `docs/agents/product-mandate.md` and `mvp.md` (if present). Every product decision in the spec must respect the mandate's priority order and platform quality standards; escalate one-way doors instead of guessing.
   - Inspect **shipped code and the project `verify-*` feature map** (not stale Paper links) for the area being changed, plus every **shared component or sibling route** that touches the same data or UI primitive.
   - Check `git status` / `origin/<default-branch>` so the spec reflects current `main`, not an outdated branch.
3. **Resolve tracker contract (no dead ends):**
   - Read `docs/agents/issue-tracker.md` if present.
   - If missing, fall back cleanly to `VERIFICATION.md` or the git remote (`gh` / `glab`), and note the missing tracker doc in the report instead of blocking spec creation.
4. **Conditional Statechart Gate (before finalizing the spec):**
   - Trigger [statechart.md](statechart.md) automatically whenever the change touches **any** of:
     - multi-step workflows (onboarding, checkout, wizards, drafts/resume),
     - optimistic updates, queued writes, offline/reconnect, or realtime sync,
     - caching/prefetch across routes,
     - auth, roles, permissions, or access revocation,
     - payments, billing, money, or irreversible terminal actions.
   - Carry every modeled invariant and counterexample directly into the spec's User Stories, Implementation Decisions, and Testing Decisions.
5. **Author & publish the spec:**
   - Follow the sibling `to-spec` skill (and `plan-with-verification` for `Keeper` work when `VERIFICATION.md` exists).
   - Include three mandatory sections inside the spec (within `Implementation Decisions`, `Testing Decisions`, or explicit subsections):
     1. **Business Outcome & Mandate Alignment:** who benefits, observable outcome, and any mandate rules or one-way doors settled/reserved.
     2. **Preserved Behaviors / Non-Regression:** exact existing behaviors, shared components, sibling routes, SSR/performance invariants, and BAU flows that must remain intact.
     3. **Verification Plan (Keeper):** affected personas, entry points, observable journeys (happy path + primary failure/empty/recovery paths), statechart edge cases, and affected `verify-*` feature-map files to re-run and update.

## Exit gate

- Spec published (or updated/upserted) with tracker link/number.
- Checklist confirmed in the reply: Mandate checked, Non-Regression list written, Statechart run (or reason skipped), Track (`Keeper`/`Prototype`) + `verify-*` journeys attached.
- **Hard stop before implementation:** do not write application code in this slice. Offer `$me-engineering build <spec>` (or `$me-engineering design <target>` if UI still needs Paper work).
