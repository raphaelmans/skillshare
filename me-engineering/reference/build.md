# Build

## Confirm scope

Prepare an isolated worktree on the agreed integration or current default branch. Fetch the base when a remote exists. Check project skills, hooks and dependencies. Preserve existing work.

Reuse existing tickets and blocking links. For an unsliced multi-session spec, use [to-tickets](../../to-tickets/SKILL.md) once within publishing scope. Check preserved behaviors. For missing Keeper details use [plan-with-verification](../../plan-with-verification/SKILL.md) Step 4 when `VERIFICATION.md` exists. Otherwise record real actors, commands or entry points, effects and regressions.

When Paper governs the UI, use the [Paper Build handoff](../../paper-design/SKILL.md#build). Pending approval blocks affected tickets. Pass any code-first or no-Paper instruction to every implementer.

## Choose the implementation route

Recheck [CPO selection](../../chief-of-product/BACKLOG.md#select-work-for-execution) before each CPO assignment, including retries and newly unblocked work. Unfinished excluded prerequisites still block dependents.

- Use [implement](../../implement/SKILL.md) for a bounded task or in a fresh context per eligible ticket for a subset.
- Use [implement-spec](../../implement-spec/SKILL.md) only for a fully selected spec when automatic dispatch and closure are authorized and can honor all required checks. Otherwise use the per-ticket route.
- If scope narrows, pause assignments, preserve work and correct PR closing references before resuming per ticket. Leave excluded tickets and any partially delivered parent open and out of closing references.

When a prerequisite needs verified acceptance, run independent checks as soon as it integrates. Hold dependents until they pass. Report a blocker if the stage excludes verification. Recheck affected paths on the final candidate.

## Parallel work

Pass scope, exclusions, user limits, agreed [TDD](../../tdd/SKILL.md) boundaries and required evidence to workers. Give parallel writers isolated worktrees, disjoint files and unique migration timestamps where applicable. Serialize disposable stacks, database tests and browser checks on the integrated branch. Use [offload](offload.md) for resource pressure where permitted.

## Exit gate

Run the repo's static, architecture, type, lint and unit checks. Prove pre-existing failures against the base. Give [code-review](../../code-review/SKILL.md) the base, acceptance criteria, preserved behaviors and exclusions. Reuse the implementation review if it covers the integrated diff. Use `simplify-review` for complex changes when useful.

Pass when the selected work is integrated on one branch, checks show no new failures and in-scope review findings are resolved. Clean up completed worker worktrees. Report integrated, blocked, outstanding and excluded scope. Standalone builds stop here with the next required check. Defer PR readiness and ticket closure until proof and acceptance are complete.
