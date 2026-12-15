# Offload

Keep the main conversation local. For [T3 orchestration](../../t3-orchestration/SKILL.md), use [T3 routing](../../t3-new/SKILL.md) for remote selection, launch, worktree strategy and waiting. Default to children. Open new threads or move this one only on explicit request. Honor native-only and no-T3 constraints.

## Before dispatch

1. Check the linked machine's reachability and access first. For missing access use the T3 linking flow. Resolve remote project, capabilities, local pressure and overlapping assignments in parallel. Limit thread inspection to the same repo. Use [dev-ram-review](../../dev-ram-review/SKILL.md) for local resource triage.
2. Keep local-only tools, interactive sessions and unpublished edits local. For work already running, preserve the diff and verify an authorized remote copy before cancelling a worker or removing its checkout. Clean up only confirmed disposable resources from this work.
3. Before each dispatch apply [work selection](../../chief-of-product/BACKLOG.md#select-work-for-execution) in CPO mode, the selected slice's prerequisites and waivers, and [parallel ownership](build.md#parallel-work). Hold blocked assignments and continue independent ones.
4. Confirm the base and exact remote commit. Use the remote default branch for independent work. For branch-dependent work, push only when authorized. A remote worker cannot see local patch files. Pass the branch, `expected_sha`, scope, evidence requirements, relevant references and return instructions. Require the worker to verify the SHA and toolchain before starting.

## Consolidate

Use an isolated worktree per writer. Keep shared checkouts read-only and clean. Follow each delegate's next action and continue local tasks. Wait for a remote thread only when its result is needed. Confirm the returned commits, portable paths and slice exit gates before integration.

Report local pressure and cleanup, remote target, and each assignment's location, branch, SHA, model, link, status and evidence. Include work kept local, blockers and the next command.
