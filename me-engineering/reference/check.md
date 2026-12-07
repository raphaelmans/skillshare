# Check slice

Read this for `$me-engineering check [target]`. Audit the target against every slice's exit gate, report what is lacking, and recommend the slice that closes the most important gap. Read-only: change no files, run no slice, and start no browser session.

`check` differs from the no-argument menu: the menu suggests commands from repo signals, while `check` looks for proof that each gate was met for one target.

## Resolve the target

Use the named target (feature, spec/issue, PR, branch, route). With no target, use the current branch and its open PR; if the branch is the default branch with a clean tree, use the most recent merged PR and say so.

## Collect evidence per gate

For each slice, look for evidence that its exit gate was met. Accept only evidence you can point to (file, commit, PR comment, issue, test name, verification report). An agent's earlier claim in chat is not evidence.

| Slice | Gate is met when | Where to look |
| --- | --- | --- |
| `design` | UI change has an approved design or a 3-axis audit (requirements, cross-route cohesion, visual critique) with 0 open P0/P1 | Paper manifest (`docs/agents/paper.md`), design links in the spec, audit report in the PR or issue |
| `spec` | Published spec has a Preserved Behaviors / Non-Regression list, Keeper or Prototype track, and named `verify-*` journeys | Issue tracker, spec files, PR description |
| `statechart` | Stateful or vital flow has a checked model, and every counterexample maps to a named regression test | Spec acceptance criteria, `.tla`/model files, test names |
| `build` | Static checks and tests are green, statechart regression tests exist, and 2-axis code review findings are resolved | CI status, test files in the diff, review comments |
| `verify` | Commit-stamped live proof covers the changed journeys on desktop and mobile plus mandate stress checks, and the `verify-*` feature map reflects the changed behavior | Verification report, `verify-*` skill diff in the same PR, `VERIFICATION.md` |
| `release` | Migrations applied, the right app deployed at the merged commit, env/secrets present, and a production smoke check passed | `DEPLOYMENT.md`, migration files against the deployed state, deploy status, smoke report |

Mark each gate as one of:

- **Met**: evidence found; cite it.
- **Lacking**: required and no evidence, or evidence predates later changes to the same behavior (stale).
- **Not applicable**: state why (no UI change, no stateful flow, not merged yet, `prototype` track).
- **Waived**: the user waived it; quote the waiver.

Decide applicability from the diff and the spec, not from what was run. A change that touches multi-step flows, optimistic or realtime state, caching, permissions, or payments requires `statechart`. A change that touches rendered UI requires `design`. Read the product mandate when present and flag any mandate rule the change touches without evidence it was checked.

## Recommend

1. Pick the earliest lacking gate in pipeline order (`design` → `spec` → `statechart` → `build` → `verify` → `release`), because later proof built on a missing earlier gate is unreliable. Exception: when code is already merged or live, recommend `verify` or `release` first and list the earlier gaps as follow-ups.
2. Give the exact command with its argument, e.g. `$me-engineering statechart payment-marking`.
3. If three or more gates are lacking, recommend `$me-engineering full <target>` instead and say which slices it will skip as already met.
4. If nothing is lacking, say so in one line and recommend nothing.

## Output format

1. **Target**: what was checked, at which commit or PR.
2. **Gate table**: one row per slice with status and the evidence or the specific gap (for example "no regression test for the concurrent-write counterexample", not "tests incomplete").
3. **Recommended slice**: one command and a one-line reason.
4. **Other gaps**: remaining lacking gates in order, one line each.
5. Stop and wait for the user to choose.
