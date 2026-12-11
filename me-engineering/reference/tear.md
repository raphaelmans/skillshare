# Tear slice (`me-engineering tear`)

Verify stateful, concurrent, and protocol behavior directly against the **real application code** using the `tear` skill resolved in `SKILL.md` Setup (deferring Tear DSL, host APIs, file conventions, and CLI flags to that skill).

## Install

When `SKILL.md` Setup hard-stops because `tear` is missing, present the command matching the repo's stack (never auto-install):

- **JS/TS:** `bun add -d @anomaly/tear` (or `npm install -D @anomaly/tear` — ships both the `tear` binary and `node_modules/@anomaly/tear/skills/tear/SKILL.md`)
- **Rust:** `cargo install --locked --git https://github.com/anomalyco/tear tear-cli`
- **Swift:** add `https://github.com/anomalyco/tear` (`TearHost`/`TearPBT`) + `tear` CLI
- **Global skill:** sync `anomalyco/tear`'s `skills/tear` via Skillshare or `npx skills add anomalyco/tear --skill tear -g`

## When to run

- Explicitly invoked via `$me-engineering tear <target>`.
- Required after `build` (and in `full` / `check`) whenever a change touches multi-step workflows, optimistic or queued writes, offline/reconnect, realtime sync, cross-route caching/prefetch, auth/roles/revocation, or payments/terminal transitions.

## Steps

1. **Choose the narrowest real-code seam (per the `tear` skill):**
   - **Pure domain logic** (contracts, parsers, pricing, rollover math, scrubbers) → property-based tests inside the repo's unit test runner.
   - **Single app, capability, or UI component** → local or browser host driving the real code directly.
   - **Multi-process client + server, network faults, or virtual clock** → deterministic system with stand-in external services (LLMs, email/outbox, payments, maps).
   - **Database lock boundary:** where Tear has no wire-level SQL statement proxy for the repo's database engine, drive capability/service/browser/network/clock seams in Tear and keep SQL row-lock / isolation-level races in DB-backed integration tests.
2. **Model realistic user actions & invariants (Strict Realism Rule):**
   - Ground every action, concurrency round, and stand-in service failure in behaviors real users, clients, or external boundaries can trigger.
   - Explicitly cover realistic awkward paths happy-path tests miss:
     - lost reply + retry / duplicate submit / credential or token rotation mid-flight,
     - concurrent writes and overlapping rounds,
     - held/slow responses, timeouts, error/rate-limit replies, and offline → reconnect,
     - clock/day rollover,
     - role or permission revocation mid-session,
     - rollback vs. confirmed terminal state.
   - Keep test-side oracle state minimal (only facts the real app cannot report) and assert invariants at quiet.
3. **Prove red → green & pin regressions:**
   - Verify invariants fail on the real bug (when diagnosing an existing defect) or on a planted fault when not already observed failing red-first during TDD.
   - Run the repo's configured deterministic Tear batch (or the `tear` skill's default fixed-seed batch), fix any failing `tpbt1_…` counterexamples, and pin regression-worthy replays.
   - Keep `.tear-failures/` gitignored; commit only the Tear tests and pinned regressions.

## Exit gate

- Real-app Tear test(s) committed and passing deterministic batch runs.
- Every in-scope invariant from the spec (or bug report) verified as a named assertion.
- Report lists test files, run counts, invariants verified, any fixed/pinned `tpbt1_…` replays, and any out-of-seam DB lock coverage deferred to DB-backed integration tests.
