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
   - When active sibling threads are working on adjacent features in the same repo, inspect them (`t3_thread_list` / `t3_thread_read`) and lock an explicit **IN-SCOPE vs OUT-OF-SCOPE** boundary so parallel specs do not overlap or duplicate fixes.
3. **Resolve tracker contract (no dead ends):**
   - Read `docs/agents/issue-tracker.md` if present.
   - If missing, fall back cleanly to `VERIFICATION.md` or the git remote (`gh` / `glab`), and note the missing tracker doc in the report instead of blocking spec creation.
4. **State & Concurrency Invariants (for Tear):**
   - Whenever the change matches [tear.md](tear.md)'s `## When to run` triggers, list the **named invariants** and relevant **awkward concurrency/fault scenarios** from [tear.md](tear.md) in `Testing Decisions` so `$me-engineering tear` verifies them directly against the real implementation.
5. **Author & publish the spec:**
   - Follow the sibling `to-spec` skill (and `plan-with-verification` for `Keeper` work when `VERIFICATION.md` exists).
   - Include three mandatory sections inside the spec (within `Implementation Decisions`, `Testing Decisions`, or explicit subsections):
     1. **Business Outcome & Mandate Alignment:** who benefits, observable outcome, and any mandate rules or one-way doors settled/reserved.
     2. **Preserved Behaviors / Non-Regression:** exact existing behaviors, shared components, sibling routes, SSR/performance invariants, and BAU flows that must remain intact.
     3. **Verification Plan (Keeper):** affected personas, entry points, observable journeys (happy path + primary failure/empty/recovery paths), and affected `verify-*` feature-map files to re-run and update.

## Exit gate

- Spec published (or updated/upserted) with tracker link/number.
- Checklist confirmed in the reply: Mandate checked, Non-Regression list written, Tear invariants listed (or reason not applicable), Track (`Keeper`/`Prototype`) + `verify-*` journeys attached.
- **Hard stop before implementation:** do not write application code in this slice. Offer `$me-engineering build <spec>` (or `$me-engineering design <target>` if UI still needs Paper work).
