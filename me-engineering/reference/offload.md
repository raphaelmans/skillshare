# Offload slice (`me-engineering offload`)

Offload heavy or concurrent engineering work to a linked remote machine (e.g. `omarchy`) when the local machine is resource-limited (RAM, CPU, disk, Docker/browser load) or when independent tasks/waves can run in parallel, then verify and consolidate results in the main thread.

**Main-thread invariant:** `offload` keeps **this main thread on the local machine** as your control plane and launches remote threads (`t3_thread_launch`) or remote child delegates (`delegate_task`). Use `t3_thread_handoff` only if the user explicitly asks to move this thread itself.

Defers model/effort tiers to `t3-orchestration`, launch mechanics to `t3-new`, strict orchestrator pinning to `t3-orchestrator-mode`, and local process triage to `dev-ram-review` without duplicating their internals.

## Steps

1. **Preflight remote reachability, local pressure & sibling threads:**
   - Fail fast on remote availability first: call `t3_environment_links` to verify the remote machine is `reachable` and check its `access`. If unlinked or expired, call `t3_environment_link` with `hint` and stop (if link tools are absent, direct the user to `Settings → Labs → Linked environments`).
   - Then run remaining preflight checks in parallel: `orchestrator_capabilities({ environmentId })`, `t3_project_list({ environmentId })`, local disk check (`df -h .`; defer RAM/process triage to sibling `dev-ram-review`), and a bounded `t3_thread_list` (reading only matching active sibling threads on the same repo to lock an explicit disjoint IN-SCOPE vs OUT-OF-SCOPE boundary).

2. **Mid-flight rescue & local cleanup (when offloading already-running work):**
   If local parallel workers or disposable containers are already running when the user hits resource limits:
   - **Rescue WIP before cancelling or deleting worktrees:** collect/commit/push in-flight worktree diffs onto a clean remote branch (e.g. `wip/<branch>-offload` or the feature branch when authorized) before cancelling workers or removing worktrees so zero work is lost. Never rely on local untracked `.t3-handoff-patches/` when launching separate remote threads (`t3_thread_launch` and `delegate_task` fetch git refs, not local untracked files).
   - **Reclaim local resources immediately:** stop and remove orphaned disposable test Docker containers (e.g. `*-test-*` Supabase/Postgres stacks) and close idle browser sessions so the local machine breathes right away.

3. **Partition work into concurrent lanes & prevent collisions:**

   | Lane | Criteria | Action |
   | --- | --- | --- |
   | **Keep local** | Requires local-only apps/MCPs (local Paper Desktop MCP, macOS simulator/Xcode, interactive user preview tabs) or dirty local edits not ready to push | Run locally; never silently move to remote |
   | **Offload concurrently** | Independent or pushed workloads that eat RAM/CPU/disk or parallelize cleanly: multi-wave `build` tickets, `tear` deterministic suites, live Docker/browser `verify`, heavy test/build/typecheck suites, 2-axis `code-review`, multi-replicate evals, deep audits | Dispatch on the remote machine |
   | **Hold on frontier** | Blocked on an unfinished upstream lane (`verify` waiting on `build` merge; `release` waiting on user authorization) | Queue on the dependency graph; dispatch after blockers settle |

   Before fanning out parallel write lanes (local or remote), enforce [build.md](build.md) Step 3's disjoint ownership, pre-reserved migration slots, and zero-parallel-Docker/DB/browser rule (running DB-backed integration tests and live browser [verify.md](verify.md) serially in one post-merge lane).

4. **Enforce git sync & cross-OS portability:**
   - Check `git status --short` and ahead/behind against `origin/<branch>`.
     - **Independent / default-branch lanes** launch immediately from `origin/<default-branch>` (`startFromOrigin: true`).
     - **Branch-dependent lanes** require the exact commit on `origin/<branch>` first (push when authorized, or ask once before dispatching so the remote never runs against stale code).
   - Stamp every remote brief with `expected_sha` and branch, instructing the worker to confirm `git rev-parse HEAD` matches and that `tear` is available (when running `build` / `tear` lanes) before starting, stopping on mismatch.
   - **Cross-OS portability rule (Linux `omarchy` ↔ macOS):** instruct every remote worker to never write hardcoded `/home/<user>` or `/Users/<user>` machine paths into committed docs/scripts (use `$HOME`, `${VAR:-$HOME/...}`, or repo-relative paths) and to keep shell snippets POSIX/`zsh`-safe (never assign `status=` — read-only in `zsh`; use `rc=` instead).

5. **Dispatch with the right remote T3 primitive:**
   - **Remote wave / multi-step orchestrator or explicit separate threads (`t3_thread_launch`):** use when offloading a multi-wave build/verify stream or when the user asks to create new remote threads (also used by `paper-design`'s `Runner: remote-t3-thread`):
     - Reuse the thread inventory from Step 1 + `t3_worktree_list({ environmentId, threadId, query: branch })` to reuse `{ type: "existing_worktree", worktreePath }`, or launch `{ type: "worktree", baseRef: "origin/<branch>", startFromOrigin: true }`.
     - Pass `delegatedFrom` pointing back to this main thread, set `modelSelection` / `runtimeMode` from remote capabilities, and give a sparse-pointer brief (`expected_sha`, disjoint ownership + migration slots, zero-parallel-Docker rule, cross-OS portability rule, `reference/<slice>.md`, pointers to specs/PRs/`VERIFICATION.md`, and instruction to push results to its branch and return a concise report).
     - Wait via `t3_thread_wait(..., untilDelegatedWorkSettled: true)` only when the main thread needs the result immediately; otherwise return verbatim thread link(s) so you stay unblocked locally.
   - **Bounded concurrent child lanes (`delegate_task`):** use for focused parallel tasks orchestrated directly by this thread (`target: { environmentId, projectId, providerInstanceId, model, options }`), setting `isolation: "worktree"` for writers/builders and `isolation: "shared"` only for strictly read-only lanes on a clean checkout.

6. **Wait reactively, audit portability, and consolidate:**
   - Follow each delegate's `next` (never poll). Continue local lanes or end the turn to wait.
   - When remote lanes complete, verify reported commit SHAs and slice exit gates, pull/integrate pushed branches, spot-check returned diffs for leaked `/home/` or `/Users/` paths (re-running package install locally if native binaries differ across OSes), and advance held frontier lanes.

## Exit gate

Deliver one compact **Offload Dashboard** in the main thread:

- **Target & headroom:** local pressure / Docker cleanup summary (if run) + remote environment (`label`, `environmentId`, `projectId`).
- **Lane table:** `Lane | Task / Slice | Location | Branch / SHA | Model | Verbatim Thread Link | Status & Result`.
- **Kept local & held frontier:** why local lanes stayed local and which held tasks unlock next.
- **Next step:** concrete command to integrate remote branches, advance the next pipeline slice (`build`, `verify`, `release`), or clean local RAM (`$dev-ram-review`).
