# Check slice

Read this for `$me-engineering check [target]`. Analyze the conversation so far, report which parts of the playbook it skipped or left unproven, and recommend the slice that closes the most important gap. Read-only: change no files and run no slice.

`check` differs from the no-argument menu: the menu suggests commands from repo signals, while `check` audits what this conversation actually did.

## Scope

Analyze the current conversation from its first message, including any handoff or compaction summary. If the user names another thread and the harness can read it, analyze that thread instead and say so. A `[target]` narrows the analysis to that feature, spec, or PR within the conversation.

## Read the conversation

Extract three things:

1. **What the user asked for.** Every request, constraint, and standard the user stated, including ones made in passing ("make sure it doesn't regress X", "this is a vital flow", "mobile too"). Note waivers verbatim (`prototype`, `skip design`, `spec only`).
2. **What was done.** Skills invoked, commands run, files changed, PRs opened or merged, reports delivered.
3. **What was claimed.** Statements such as "verified", "all green", "deployed", "done".

Then sort each claim: a claim is **proven** when the conversation contains the tool call and output behind it, and **unproven** when it is only asserted, when the output shown does not cover what was claimed (unit tests shown, live behavior claimed), or when later changes touched the same behavior after the proof. When a claim matters to the recommendation and is cheap to confirm, spot-check it against the repo (git log, PR status, a file's presence) and report what you found.

## Map to slice gates

Decide which slices this work required from what was changed and what the user asked, not from what was run. A change to rendered UI requires `design`. A change matching [tear.md](tear.md)'s `## When to run` triggers requires `tear`. The `Keeper` track requires `verify`; anything merged to the default branch requires `release`.

| Slice | The conversation met the gate when it shows |
| --- | --- |
| `design` | An approved design or a 3-axis audit (requirements, cross-route cohesion, visual critique) ending with 0 open P0/P1 |
| `spec` | A published spec with a Preserved Behaviors / Non-Regression list, a track, Tear invariants (when applicable), and named verification journeys, agreed before coding began |
| `build` | Green static checks and unit tests, 2-axis code review findings resolved |
| `tear` | [tear.md](tear.md) exit gate met: real-app Tear tests exercising in-scope invariants with deterministic runs green and caught `tpbt1_…` counterexamples fixed/pinned |
| `verify` | Live proof on the changed journeys (desktop and mobile, plus mandate stress checks) at the final commit, and the `verify-*` feature map updated for changed behavior |
| `release` | Migrations applied, the right app deployed at the merged commit, env/secrets present, production smoke check passed |

Mark each gate **Met** (cite the point in the conversation), **Lacking** (name the specific gap), **Not applicable** (say why), or **Waived** (quote the user).

Also list, outside the gate table:

- **Unanswered asks:** user requests or constraints that nothing in the conversation addressed.
- **Mandate rules touched without a check**, when the repo has a product mandate.
- **Order violations:** coding before the spec was approved, merge before live verification, "live" claimed from a merge.

## Recommend

1. Pick the earliest lacking gate in pipeline order (`design` → `spec` → `build` → `tear` → `verify` → `release`), because later proof built on a missing earlier gate is unreliable. Exception: when code is already merged or live, recommend `verify` or `release` first and list earlier gaps as follow-ups.
2. Give the exact command with its argument, e.g. `$me-engineering tear payment-marking`.
3. If three or more gates are lacking, recommend `$me-engineering full <target>` and say which slices it will skip as already met.
4. If nothing is lacking, say so in one line and recommend nothing.

## Output format

1. **What this conversation set out to do**: one or two lines.
2. **Gate table**: one row per slice with status and the evidence or the specific gap ("live check ran before the last two commits", not "verification incomplete").
3. **Unanswered asks and order violations**: one line each; omit the heading if there are none.
4. **Recommended slice**: one command and a one-line reason.
5. **Other gaps**: remaining lacking gates in order, one line each.
6. Stop and wait for the user to choose.
