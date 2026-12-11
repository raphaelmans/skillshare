# Build slice (`me-engineering build`)

Implement an approved spec cleanly in an isolated worktree through TDD, static/unit gates, and 2-axis code review — without conflating green unit tests with Tear simulation or live verification.

## Steps

1. **Workspace hygiene & freshness:**
   - Start from an isolated worktree rebased onto `origin/<default-branch>` (fetch first so parallel work on `main` is accounted for). Never build feature work on a dirty main checkout.
   - Verify project-scoped skills/hooks/dependencies are present in the fresh worktree.
2. **Ensure ticket graph exists:**
   - If the spec does not yet have vertical-slice tickets, run the sibling `to-tickets` skill (and `plan-with-verification` Step 4 for `Keeper` tickets so each carries personas, entry points, observable journeys, and affected feature-map entries).
   - Confirm every **Preserved Behavior / Non-Regression** item from the spec is assigned to a ticket.
3. **Execute `implement-spec` (collision-free & zero-parallel-Docker):**
   - Before fanning out parallel workers, map **strictly disjoint file ownership** and **pre-reserved SQL migration timestamp slots** per worker so concurrent lanes never collide on shared files or migrations.
   - **Never run parallel disposable Docker/Supabase stacks across concurrent workers** — keep parallel workers focused on code, types, lint, and unit/pure tests, and run DB-backed integration tests serially on the integration branch after merging. If local RAM/CPU is constrained for multi-wave builds, follow [offload.md](offload.md) to run waves on a linked remote machine.
   - Follow the sibling `implement-spec` skill faithfully: fresh implementer subagent per ready frontier ticket in its own worktree, calling `tdd` per slice, merging onto the single integration branch, and opening a draft PR after the first merge.
   - Communicate via sparse context pointers (spec URL, ticket URL, `docs/agents/product-mandate.md`, Paper references, Tear invariant list) rather than pasting long prose.
4. **Repository static & unit gates:**
   - Run the repo's documented static, architecture, typecheck, lint, and unit-test commands (from `AGENTS.md` / `package.json`). Distinguish any genuinely pre-existing failures on `origin/<default-branch>` with proof; introduce zero new failures.
5. **Two-axis code review & resolution:**
   - Run the sibling `code-review` skill (Standards + Spec in parallel) against the integration branch diff.
   - Resolve every actionable finding in a fresh implementer subagent and re-run the affected checks.
   - Optionally run the sibling `simplify-review` skill when the diff grew complex or touched shared primitives.
6. **Clean up worker worktrees** per `implement-spec` Step 9 while keeping the integration branch / PR intact.

## Exit gate

- All spec tickets implemented on one rebased integration branch / PR.
- Repo static checks, unit tests, and 2-axis `code-review` findings resolved.
- **Honest status boundary:**
  - If the change matches [tear.md](tear.md)'s triggers and Tear has not run yet: report *"Build & code review green — next required gate: `$me-engineering tear <target>`"* (unless inside `full`, which immediately hands off to `tear`).
  - Else if Track is `Prototype`: report PR ready for review.
  - Else (`Keeper`): **do not call the feature verified or merge-ready yet.** Report *"Build & code review green — next required gate: `$me-engineering verify <target>`"* (unless inside `full`, which immediately hands off to `verify`).
