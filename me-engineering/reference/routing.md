# No-argument routing

Read this when `$me-engineering` is invoked with no slice argument. Build a context-aware recommendation from live repo signals and never auto-run a command.

## Inspect signals (read-only)

1. **Git & worktree state:** current branch, dirty files, divergence from `origin/<default-branch>`, open PR if any.
2. **Repo governance:** presence of `docs/agents/product-mandate.md`, `VERIFICATION.md`, `mvp.md`, `DEPLOYMENT.md`, `docs/agents/paper.md`, `docs/agents/issue-tracker.md`, and any project `verify-*` skill.
3. **Active thread context:** open Spec/issue number, drawn Paper surfaces, unverified code changes, recently merged commits awaiting production confirmation, or local RAM/CPU/disk pressure with concurrent tasks ready to fan out.

## Choose the top 2–3 recommendations

Reason over the signals:

- **Unapproved or newly drawn UI / Paper screens, or visual complaint on live UI** → `$me-engineering design <target>` (converge requirements, cross-route cohesion, and visual critique first).
- **Exploratory idea, new feature, or bug without a governing spec** → `$me-engineering spec <target>` (capture mandate, preserved behaviors, Tear invariants if stateful, and journeys before coding).
- **Approved spec/tickets ready to implement** → `$me-engineering build <spec>` (worktree, TDD, 2-axis code review).
- **Stateful, concurrent, optimistic, realtime, auth, or payment logic with subtle races** → `$me-engineering tear <target>` (verify invariants directly against real code with deterministic replays).
- **Code/PR green on unit tests & code review, but missing live browser proof or feature-map upkeep** → `$me-engineering verify <target>`.
- **PR merged to `main`, production behavior not yet confirmed** → `$me-engineering release <target>`.
- **Conversation already has work in progress or shipped and it is unclear which gates were skipped** → `$me-engineering check` (read-only analysis of the conversation that names the slice to run next).
- **Local machine is resource-limited (RAM/CPU/disk) or multiple independent slices/tickets/reviews/checks can run concurrently** → `$me-engineering offload <target>` (partition local-pinned vs remote-concurrent lanes onto a linked machine and consolidate back here).
- **Want the full regression-free pipeline end-to-end** → `$me-engineering full <target>` (or `$me-engineering full autonomous <target>` for CPO mode).

## Output format

1. **Signals observed** (3–4 compact bullets: branch/PR, mandate/verify presence, active spec/UI state).
2. **Recommended next commands** (2–3 concrete commands with exact arguments and a one-line reason for each).
3. **Full slice menu** (compact 1-line-per-slice fallback from `SKILL.md`).
4. Stop and wait for the user to pick a command.
