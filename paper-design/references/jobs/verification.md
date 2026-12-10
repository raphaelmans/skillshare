# Verification

Run an independent 3-axis audit on already-drawn Paper surfaces (requirements/structure, predecessor & design-system cohesion, screenshot UX critique), fix actionable `P0`/`P1` findings in Paper, and delta re-audit until converged. Writes **only to Paper**; explicit Verification request authorizes bounded fixes on open surfaces without an extra Gate.

## Remote T3 execution (optional)

Before opening local Paper MCP, resolve verification configuration with `python3 scripts/paper_validate.py verification-config . --json` (precedence: prompt override > gitignored `docs/agents/paper.local.md` > `docs/agents/paper.md` `## Verification` > default `local`).

When `Runner: remote-t3-thread` (and this thread is not already the remote verification runner):
1. **Local checkout check:** inspect `t3_worktree_status` and local `HEAD`/branch. Because `t3_thread_launch` never copies uncommitted edits across machines, warn if relevant local commits or edits are unpushed, and pass any unsynced scope/inventory notes inline in the launch brief.
2. **Resolve remote environment:** call `t3_environment_links` and match `Environment` (`environmentId` or machine hint). If unlinked or expired, call `t3_environment_link` with `hint` and stop (never ask for a pairing code in chat).
3. **Resolve remote project & matching worktree:** call `t3_project_list({ environmentId })` to match `Project` (or the current repository). For `Worktree: match-branch` or `existing-worktree`, check existing remote checkouts (`t3_thread_list` + `t3_worktree_list({ environmentId, threadId, query: branch })`): reuse `{ type: "existing_worktree", worktreePath }` if a matching branch checkout exists (or configured `Worktree path`), else launch `{ type: "worktree", baseRef, startFromOrigin }` matching the branch (default `origin/<branch>`, `startFromOrigin: true`). Use `{ type: "root" }` when `Worktree: root`.
4. **Launch & report back to main thread:** call `t3_thread_launch` on `environmentId` + `projectId` with `workspaceStrategy`, `delegatedFrom` pointing to this main thread, configured `modelSelection`/`runtimeMode`, and a self-contained brief telling the remote thread to run `$paper-design` Verification **locally** (explicitly disabling nested remote dispatch) with the Paper Target links, scope/Spec/inventory paths, required viewports, comparator set, and local commit ref.
5. Wait via `t3_thread_wait({ environmentId, threadId, untilDelegatedWorkSettled: true })` (if it returns `next` on timeout, end the turn and resume on wakeup; never poll), read the settled result via `t3_thread_read`, and post the consolidated Verification report in the main thread citing the remote thread's verbatim `link`. Skip Steps 1–4 below in the main thread.

## Steps

1. **Setup:** run [open-paper-file](../steps/open-paper-file.md). In parallel once targets are known, check local checkout freshness once per session (flag if lagging tracking ref; check remote only if manifest/inventory looks stale), run [read-the-ui-system](../steps/read-the-ui-system.md), and load requirements:
   - **Existing behavior:** `docs/agents/design-inventory/<area>.md` and code/verification baseline per [redesign-coverage](../steps/redesign-coverage.md) (ground retained behavior in code, not superseded Paper).
   - **Proposed behavior:** active Spec ([find-the-spec](../steps/find-the-spec.md)) or Sketch Brief, plus any state/transition docs (e.g. statecharts).
2. **Comparator set & structural read:** declare required viewports (from manifest/Spec; cover all configured viewports on vital flows) and comparators before auditing:
   - *In-system extensions:* map each modified screen 1:1 to its open predecessor canonical artboard + inventory/code entry point (if `docs/agents/paper.md` omits the prior link, flag Set-up and mark `Pending Evidence`).
   - *Approved redesigns/rebrands:* trace retained behavior in Axis 1; judge cohesion against the chosen target direction.
   - *Adjacent/shared:* canonical tokens & brand assets, 1–2 adjacent canonical pages for net-new screens, and downstream consumers of modified shared Component Families.
   - Run [read-paper-surfaces](../steps/read-paper-surfaces.md) only for unread in-scope batches/comparators (read comparator JSX/styles only when drift is suspected; defer `get_screenshot` to the visual auditor).
3. **3-axis independent audit:** dispatch read-only auditor subagent(s) separate from drawing (or run inline if no subagent tool exists), passing the `target → fileId` map, exact locators, and token snapshot. Small single-batch scopes can use 1 auditor; multi-batch scopes split 1 structural/requirements auditor (Axis 1 + page-tree/cross-route) from 1 visual auditor per batch (Axes 2 + 3 on one screenshot pass):
   - **Axis 1 (Requirements, states & structure):** apply [redesign-coverage](../steps/redesign-coverage.md) + [check-agreement](../steps/check-agreement.md) across retained `Keep` rows, proposed stories, and state docs (empty/loading/error/recovery/role/handoff). Run [Check-structure](check-structure.md) once (check `get_basic_info` + touched pages vs `docs/agents/paper.md`; full scan only if missing/stale) and check cross-route copy/handoffs.
   - **Axis 2 (Predecessor & system visual cohesion):** side-by-side `get_screenshot` of predecessor vs updated artboards for in-system extensions (**unrequested removal or redesign of shell, navigation, layout, or retained controls is a `P0` regression**; missing predecessor screenshot = `Pending Evidence`), or chosen target direction for redesigns, plus adjacent/shared comparators.
   - **Axis 3 (Visual & UX critique):** critique those same fresh screenshots per viewport with persona/use-case context. Apply `impeccable` (`critique` + visual/accessibility `audit`) when installed; otherwise check hierarchy, color restraint, progressive disclosure, WCAG contrast & touch targets, responsive intent (clipping/overlap/crowding), and realistic/stress data.
   - Record each finding with severity (`P0` blocker / `P1` significant / `P2` polish), [surface reference](../steps/open-paper-file.md#reference-a-specific-surface), axis, owning page/batch, and concrete fix.
4. **Resolve & delta re-audit (max 3 passes):**
   - **Hold out-of-bounds items separately:** closed Design Tickets ([SKILL.md](../../SKILL.md#gates)), manual page-level `Structure Findings`, conflicting shared tokens, and unresolved contradictions or Spec-text edits (route to [Reconcile](reconcile.md)).
   - Apply actionable `P0`/`P1` fixes via [draw](../steps/draw.md) (bundle `P2` cleanups only on already-touched surfaces; max 1 writer per page/batch in parallel).
   - On Pass 2+, re-run only axes with changed inputs (re-shoot predecessor artboards only after Pass 1 predecessor findings or shell/nav/layout/retained-control edits), check sibling consumers of changed shared components/tokens, and reuse Pass 1 evidence for unedited nodes.
   - **Stop** when `0` unresolved `P0`/`P1` remain (excluding holds), all in-scope visible requirements are `Aligned`/`Close` with screenshots, all in-system modified screens have screenshot-verified predecessor fidelity, and sibling surfaces show no regressions — or stop cleanly at Pass 3 reporting remaining blockers.

## Ends with

Pass-by-pass table (Pass 1 → N `P0`/`P1`/`P2` counts, requirements agreement summary, cohesion status, key critique fixes), verified surface + predecessor references with inline inventory mappings, and held/`P2`/delivery-deferred items. Offer [Plan](plan.md) or [Reconcile](reconcile.md) (if Spec text needs updating).
