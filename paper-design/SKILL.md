---
name: paper-design
description: Use for Paper UI sketches, wireframes, page structure/manifest setup, requirements inventory, spec-driven Paper design, Paper Design Verification, post-implementation Delivery Verification (live browser vs Paper), reconciliation, comparing Paper and code, planning specs/tickets, and building or porting UI from approved Paper designs.
---

# Paper Design

Route each message to one **Job** below and end with a report or **Relay**. Run target resolution & Paper connection first in every Job except `Inventory` and metadata-only `Set-up`. Standard flow: **Inventory → Sketch → Design → Design Verification (Paper-Only) → Plan → Build → Implement → Delivery Verification (Rendered Code ↔ Paper)**. Spec-bound Jobs (`Reconcile` Path B, `Build`, Spec-bound `Plan`) read `docs/agents/issue-tracker.md` (if missing, direct user to `/setup-matt-pocock-skills`); all other Jobs can run without a Spec.

Run `python3 scripts/paper_validate.py` (`manifest`, `pages`, `inventory`, `verification-config`, `detect-tools`, `parity-check`, `upgrade-manifest`) to enforce schemas, page trees, tool/browser discovery, and verification verdicts mechanically.

## Router

| Request | Job |
| --- | --- |
| Record existing business requirements from code | [Inventory](#inventory) |
| Spec-free draft, wireframe, copy preview, variants, or journey walkthrough | [Sketch](#sketch) |
| Audit live Paper page arrangement or list pages/surfaces (read-only) | [Check-structure](#check-structure) |
| Create, refresh, add, mark full, or update `docs/agents/paper.md` | [Set-up](#set-up) |
| Classify Design Scope, gaps, and sequence (read-only) | [Size-up](#size-up) |
| Draw/update canonical components & screens, or promote a Sketch (1 shot/batch) | [Design](#design) |
| **Paper-only** 3-axis audit + P0/P1 Paper fix loop on drawn surfaces | [Design Verification](#design-verification) |
| Draw canonical surfaces then immediately run Paper-only Design Verification | [Design-verification](#design-verification-composite) |
| Carry surfaces into Spec/Tickets, link designs, create Design Ticket | [Plan](#plan) |
| Reconcile Spec ↔ Paper drift, or sync a code-first inventory row to Paper | [Reconcile](#reconcile) |
| Read-only feature/Spec parity vs Paper (`code-parity` static or `live-parity` browser) | [Compare](#compare) |
| Verify Paper Approval & ticket coverage, then Relay to implementation | [Build](#build) |
| **Post-implementation** `live-parity` + `impeccable` + requirements audit + code fixes | [Delivery Verification](#delivery-verification) |

Aliases: `explore`→Sketch; `lint`/`inventory-tree`→Check-structure; `init`→Set-up; `scope`→Size-up; `components`/`screens`→Design; `verify-paper`→Design Verification; `verify-delivery`/`visual-parity`→Delivery Verification; `sync`→Reconcile; `parity`/`code-parity`/`live-parity`→Compare; `implement`→Build; `write-up`→Plan.

Routing rules:
- **Verify / parity:** drawn Paper artboards → Design Verification (`Paper Verified (Canvas-Only)` only); read-only parity → Compare; post-implementation live parity + code fixes → Delivery Verification (`Delivery Verified`). Already-drawn surfaces go straight to Design Verification, not Design-verification.
- **Existing product / selected prototype:** establish boundary first ([Redesign coverage](#redesign-coverage)). Paper-first → Design/Reconcile; code-first or bounded Spec port → Build (or Plan single-session `/implement` if no Spec); planning-only / no Spec → Plan; audit-only → Compare; post-implementation fixes → Delivery Verification; syncing implemented inventory row → Reconcile; exploration → Sketch.
- **Resume / Status:** bare `$paper-design` or "continue" resumes the first incomplete Design Batch, pending Verification pass, next Design Ticket step (Plan after `/to-spec` or `/to-tickets`), or settled redesign boundary. For status queries, quote scope, revision, and pending checks (distinguishing `Paper Verified` from `Delivery Verified`); explain conventions without opening Paper.
- **Disambiguation:** code requirements → Inventory; Paper tree → Check-structure. If two mutating Jobs fit, ask once naming both (if read-only, pick narrower). Routing grants no Gate; put follow-on words (commit/push/PR/migration) in Relay. Manual page moves/renames/deletes to clear Structure Findings sit outside Jobs (open-spec surfaces may use Reconcile).

## Gates

A Gate is an explicit user approval covering only the exact writes listed in its displayed report/plan (each edit boundary named separately). Read-only work needs no Gate.

- **Scope Approval:** authorizes Design or Design-verification Paper writes (Design-verification also covers bounded verification fixes on those open surfaces).
- **Reconcile Approval:** authorizes listed Reconcile Plan edits.
- **Paper Approval:** user closes/resolves the Spec's `"Design in Paper"` sub-issue (triage labels like `ready-for-agent` never grant approval; **never close or reopen it yourself**).

| Design Ticket state | Next action |
| --- | --- |
| Spec has no tickets | Plan writes `## Design`, Relays `/to-tickets <spec>` |
| UI tickets lack Design Ticket, links, or coverage | Plan links tickets + creates/updates `"Design in Paper"` blocking every UI Ticket; Relays uncovered work to `/to-tickets <spec>` |
| Design Ticket open | Waits for user review/close; UI tickets wait; report independently ready non-UI work |
| Design Ticket closed | Paper Approval granted; Build checks coverage. Any Job editing approved surfaces names them and asks user to reopen the ticket first |

Gate rules: bare "yes"/"approve"/"go ahead" applies only to the single pending Gate (never an offered next Job). Ask once per Spec/boundary; re-ask only if Spec, Target(s), boundary, owner pages, or sequence change. Inventory, Set-up, Design Verification, Delivery Verification, and Plan need no extra Gate (each request authorizes its bounded writes).

## Relay & Implementation Read Contract

`/to-spec`, `/to-tickets`, `/implement`, and `/implement-spec` are user-invoked. Plan owns `/to-spec`, `/to-tickets`, and spec-free single-session `/implement` (once Paper-first decisions settle); Build owns spec-bound `/implement` and `/implement-spec`. Leave target + exact `fileId`/`pageId`/`nodeId`/path, Design Scope, decisions, open questions, verification limits, working baseline, retained criteria, inventory location, and [Delivery Verification](#delivery-verification) as pre-merge gate (unless user retains browser QA), then name one command.

### Implementation read contract

Before writing UI code for any ticket/Spec linked to Paper:
1. Extract `get_tokens`, shared shell/navigation, canonical component specs, and exact brand logo/mark assets (repo asset path or predecessor/target Paper node) **once per `fileId`** so parallel UI implementers reuse them.
2. Pass exact `fileId` + `nodeId`/surface paths to every UI implementer/subagent, and require inspecting its linked artboard via `get_screenshot` + `get_jsx(format: "inline-styles")` (`get_computed_styles`/`get_fill_image` as needed) before coding — building directly from Paper rather than prose summaries or old commits, reusing canonical brand logo assets verbatim.

## Core Rules

### Page arrangement

| Page | Owns |
| --- | --- |
| `<Module> / Components` | Module canonical Component Families (`Component / <Name>` with all states inside) |
| `Shared / Components` | Cross-module canonical Component Families (never a misc bin) |
| `<Module> / <Feature>` | Screen Artboards (`Screen / <Surface> / <Scenario> / <Viewport>`) |
| `Sketch / <Name>` (legacy `Exploration / <Name>`) | One Sketch (Exceptional; owns nothing canonical) |
| `Archive / <Name>` | Retained noncanonical designs (Exceptional) |

Spec-named/ambiguous pages own nothing. Across 1 repo → N Paper Targets, each canonical surface has one owner page in one non-archived file (`Active` accepts new work; `Full` is read/link only — continuation files may carry same-named owner pages for new surfaces without duplicating existing ones; `Archived` is reference only). Keep specs, plans, reports, acceptance criteria, and approvals off Paper canvas and out of Paper comments.

### Target resolution, connection & UI system

- **Resolve targets (first match wins):** (1) Paper link(s) in latest message (ask if old/new conflict), (2) targets on explicitly referenced inventory/Spec/UI Ticket (follow parent Spec), (3) recent conversation links for this work, (4) valid `docs/agents/paper.md` under one Manifest Root (matching Scope/Pages + shared component files; never resolve a new-design request from a predecessor-only manifest), (5) ask and stop. Never guess active/recent/selection/`list_files`/bare IDs. Keep `Active`/`Full` predecessors owning modified existing screens/shared components in the read set (flag Set-up if missing). Never write new pages/artboards to a `Full` file (ask for continuation link if all are `Full`).
- **Connect:** call `get_guide({ topic: "paper-mcp-instructions" })` first per session, `open_file` in parallel, pass explicit `fileId` + `pageId` to every call (never mix IDs across files), omit raw node IDs in user prose, and cite verified node links (unresolved = `Pending Evidence`). If disconnected, stop immediately, tell user to open Paper Desktop + reconnect `/mcp`, and ask no approval.
- **UI system & brand assets:** audit each workspace independently (no cross-workspace extrapolation; `Configured` reuse order: domain wrappers → installed → compositions → approved registry/custom; unconfigured shadcn is optional/never evidence). Resolve canonical brand logo/mark verbatim from repo asset path or predecessor Paper node (`Pending Evidence` + ask if absent — never guess from prose). Split authority: Spec owns behavior in spec-driven work; in redesigns, retained requirements + decisions own behavior while target Paper owns new visuals/tokens.

### Redesign coverage

- **Baseline & boundary:** reuse `docs/agents/design-inventory/<area>.md` stable IDs (else last working revision; existing bugs carry no authority). Trace role-specific criteria (entry, role, action, outcome, visibility, empty/error/recovery, side effects) across every host for shared controls. Clarify ambiguous partial-design visual reach once naming hosts with a recommendation; follow rule changes through shared selectors and independent implementations, stopping where semantics differ.
- **Paper-first vs code-first:** default Paper-first when competing layouts are costly to reverse; code-first when predictable and implementation is requested (`planned code-first` → becomes `Implemented — Paper sync pending` only after integrated delivery verification confirms reachability, stored in inventory/manifest; visual parity stays open until Reconcile syncs it). Missing controls never retire a capability; unbacked Paper-only actions are Reconcile decisions; uncovered shared components block whole-scope readiness (report partial ready frontiers).
- **Retained delivery check:** compare baseline vs delivery/integrated revision across real navigation, roles, actions, and side effects; regressions block completion until repaired and rechecked; keep behavior vs composition findings separate.

### Seed-First drawing & reading

- **Reading:** `get_tree_summary`, batched `get_jsx(format: "inline-styles")`, `get_computed_styles`/`get_fill_image` as needed, `get_tokens` once per `fileId`; defer `get_screenshot` to visual checks, predecessor seeding, implementation reads, and Verification.
- **Seed-First → Mutate-Second (evolutions & Sketch promotion):** inspect concrete predecessor (`get_screenshot` + JSX/styles) before drawing. Same `fileId`: clone predecessor shell/screen/component (`duplicate_nodes`/`<x-paper-clone>`) and apply **only** requested deltas. Different `fileId`: extract predecessor JSX/styles/tokens/verbatim logo once, seed unchanged shell/logo/baseline verbatim into destination `fileId` leaving source untouched (never duplicate another non-archived file's canonical `Component / <Name>`), screenshot-verify baseline parity once, mutate only deltas, and reuse locally (pass seeded `nodeId`s + logo to parallel writers). Overwriting conflicting shared Paper tokens needs its own ask.
- **Finish:** 1 screenshot per owner page/batch (re-shoot only fixed nodes), call `finish_working_on_nodes` per touched `fileId`. On mid-run capacity limit, finish completed nodes, stop writes to that file, report progress, and ask for a continuation link.

## Jobs

### Inventory
Code-only (no Paper/Spec/Gate). Fix boundary (ask once if unclear) + revision; walk every entry point, role, state, recovery path, and side effect (following shared components into in-boundary hosts); write `docs/agents/design-inventory/<area>.md` and validate via `paper_validate.py inventory`. Keep `R-<n>` IDs stable; start `Status` as `Keep` (only explicit user decision sets `Change`/`Retire`; removed code → `Absent at <revision>`; code defects → `Open questions`). Offer Sketch or Size-up without starting either.

### Sketch
Spec/Gate-free. Read UI system + `design-inventory/<area>.md` if redrawing existing product (note 1-line warning if absent; skip for brand-new features). State Sketch Brief, draw on one `Sketch / <Name>` page (never write canonical pages; vary only what was asked; label variants consistently `A · Current`, `B · New`; every in-scope Visible `Keep` ID appears or is listed open; keep Sketches out of manifest). Offer Design.

### Check-structure
Read-only. Open targets (all non-archived if unscoped), walk live paginated trees, classify per [Page arrangement](#page-arrangement), validate exported JSON via `paper_validate.py pages`, check single cross-file canonical ownership (withholding competing duplicates), and report **Structure Findings** (or "No Structure Findings" only after full scan) + `Pending Evidence`.

### Set-up
Writes only `docs/agents/paper.md` (requires source-1 links to create/add/retarget, single Manifest Root). Validate existing manifest via `paper_validate.py manifest` (use `upgrade-manifest` for Schema 1 → 2; legacy root `PAPER.md` or malformed file → stop unchanged and ask for **Manifest Migration**; unclear link → ask **add** or **replace**; pure status/scope/remove skips Paper scan). Scan live targets via Check-structure, audit mapped workspaces, preserve uninspected targets/`## Paper sync pending`/`## Verification` (remove only on full-scan proof of absence by human name), write `None observed` for empty tables, exclude Structure Findings, and validate with `paper_validate.py manifest` + `verification-config .`.

### Size-up
Read-only scope report for Ready Spec (open issue with Problem Statement, Solution, User Stories), chosen Sketch, or redesign boundary. Classify upward: **Surface Change → User Flow → User Journey → Product Overhaul**. Lead with open decisions (+ recommendations), separate confirmed/assumed/blocking gaps/enhancements, show Coverage/Impact table, Page Ownership Plan, sequence (foundations → primary → edge; components before screens), approved-surface reopen asks, and stale-surface drift. Offer Design (needs Scope Approval) or Reconcile without starting either.

### Design
Paper-only under Scope Approval. Load source (Spec / chosen Sketch variant / redesign boundary), UI system, and Size-up report (reuse unchanged in-session report). Wait for Scope Approval, then draw batches (Seed-First, components before screens), report verified surface links, brand/predecessor sources, and Visible `Keep` ID coverage (carrying Nonvisual IDs forward). Offer Design Verification or Plan.

### Design Verification
Paper-only 3-axis audit + bounded P0/P1 Paper fix loop on drawn surfaces (explicit request authorizes fixes on open surfaces without extra Gate).
1. **Remote T3 option:** run `paper_validate.py verification-config . --json`. If `runner == "remote-t3-thread"` (and not already remote), check `t3_worktree_status` (warn on unpushed edits, inline unsynced notes), launch `t3_thread_launch` on matching remote environment/project/worktree with `delegatedFrom` and nested remote dispatch disabled, wait with `t3_thread_wait(..., untilDelegatedWorkSettled: true)`, read settled result, and post consolidated report citing verbatim `link`.
2. **Local setup & 3-axis audit:** open targets + predecessors, run `paper_validate.py detect-tools . --json`, load requirements/state docs, and dispatch read-only auditor(s) separate from drawing:
   - **Axis 1 (Requirements & structure):** check `Keep` rows, Spec stories, states/recovery, cross-route copy, and Check-structure.
   - **Axis 2 (Predecessor & brand cohesion):** side-by-side `get_screenshot` vs predecessor (**unrequested shell/nav/layout/retained-control/canonical-brand-logo change or substitution is `P0`**; missing predecessor shot = `Pending Evidence`).
   - **Axis 3 (`impeccable` Canvas critique):** read `detect-tools`'s `critique_rubric` directly, score fresh screenshots per viewport (WCAG AA contrast, `>=44px` targets, hierarchy, clipping, realistic/stress data); if unavailable, log `impeccable: unavailable (<checked_paths>)` and run fallback critique.
3. **Resolve (max 3 passes):** hold closed Design Tickets, manual page-level Structure Findings, conflicting shared tokens, and Spec-text edits separately (→ Reconcile). Read `craft_floor` before fixing P0/P1 in Paper (1 writer/page); Pass 2+ re-audits only changed axes + sibling consumers. Validate final JSON via `paper_validate.py parity-check <report.json>` (`mode: "canvas"`, non-empty `impeccable_scores` when loaded).
4. **Ends with:** **`Paper Verified (Canvas-Only — Code Not Verified)`** (or `Blocked`), `impeccable` provenance + rubric scores, pass-by-pass `P0`/`P1`/`P2` table, surface/predecessor refs + inventory map, and holds. Offer Plan or Reconcile (noting code parity requires Delivery Verification).

### Design-verification (composite)
Composite Job: run [Design](#design) under Scope Approval (covering drawing + bounded verification fixes), then immediately run [Design Verification](#design-verification) reusing open `fileId`s/context (keeping Step 2's audit independent). End with one consolidated `Paper Verified (Canvas-Only — Code Not Verified)` report.

### Plan
Tracker-only writes (Spec requirement edits go to Reconcile). Preserve existing open Spec identity (closed specs are history only). Take **one** next action and stop: Sketch-only → recommend Design first; no Spec + single-session settled scope → Relay `/implement`; no Spec otherwise → Relay `/to-spec`; open Spec → write/refresh `## Design` (targets, links, scope, baseline/coverage, integrated check instruction), make UI Tickets self-contained (parent Design Section, Design Ticket, `fileId` + surface refs + viewports under `#implementation-read-contract`, retained role-specific criteria, hosts, code-first notes), reuse/create `"Design in Paper"` blocking every UI Ticket (non-UI unblocked), and Relay uncovered work to `/to-tickets <spec>`. Report Design Ticket state; offer Build after sign-off.

### Reconcile
Never modifies code; writes only after **Reconcile Approval**.
- **Path A (Code-to-Paper sync):** for an `Implemented — Paper sync pending` row, open its recorded Paper Target, inspect code entry point, show Reconcile Plan (surface, target/owner page, single row update), then after approval draw, verify, and resolve only that row (keep closed Specs closed).
- **Path B (Spec ↔ Paper):** load Ready Spec + Paper surfaces, classify each Drift Item independently (**Spec to Paper**, **Paper-to-Spec candidate**, **Unresolved**, **Aligned**), show one Reconcile Plan naming each edit boundary separately (Paper per Target, Spec text, Inventory/tracker; ask to reopen closed Design Ticket before touching approved surfaces; hold unresolved items while independent batches proceed). After approval, draw (components before screens), apply exact Spec edits, link tracker changes, and report aligned/applied/deferred/unresolved items.

### Compare
Strictly read-only parity check across a Spec, inventory, or bare feature name against Paper in **`code-parity`** (static source vs Paper JSX/tokens; verdict `Code Parity Checked (Static — Rendered Pixels Not Verified)`) or **`live-parity`** (real browser screenshots on supplied URL or `verification-config` local server using `detect-tools` browsers — never Vitest/Jest/jsdom/lint/static; verdict `Live Parity Checked (Rendered Screenshots Verified)` or `Pending Evidence (Browser Unverified)`). Unqualified parity requests prefer `live-parity` when reachable, else `code-parity`. Classify every row into the **4-Bucket Parity Ledger** (`Matched`, `Code Drift`, `Missing in Code`, `Uncovered in Paper` routed to Reconcile / `Implemented — Paper sync pending`, plus `Pending Evidence`), validate via `paper_validate.py parity-check`, report **Design Alignment** vs **Full Agreement** (static runs keep `Full Agreement` open), and offer Delivery Verification (code fixes) or Reconcile (Paper sync).

### Build
Writes no code. Verify Design Ticket is **closed/resolved** (never triage labels), real blockers are satisfied, and every in-scope port has an owner ticket, exact `fileId` + surface refs across all files, viewports, retained criteria, baseline, and dependency edges (route missing designs → Design/Reconcile, missing links → Plan, unticketed surfaces → `/to-tickets <spec>`). Report partial ready frontiers separately from blocked modules. Once ready, Relay `/implement <ticket>` or `/implement-spec <spec>` carrying `#implementation-read-contract`, integrated delivery check, and Delivery Verification pre-merge gate.

### Delivery Verification
Post-implementation **mandatory `live-parity`** + `impeccable` + rendered business-requirements audit + bounded P0/P1 **code-only** fix loop (explicit request authorizes code fixes; never mutate Paper — hold `Uncovered in Paper` drift for Reconcile).
1. **Setup & single-session capture:** run `paper_validate.py detect-tools . --json` and `verification-config . --json`, open Paper targets (`get_tokens` once per `fileId`), load requirements/inventory (or map bare feature name to Paper + routes), connect to live URL or start `Start command` cleanly (stop before reporting). Capture real browser screenshots for every Surface × State × Viewport row (prefer authorized `preview_*`, else `detect-tools` browsers — even when Playwright is absent from `package.json`; never substitute Vitest/jsdom/static) and batch `<impeccable-cli> detect --json` per viewport. If browser QA is user-retained or unreachable, stop and report **`Pending Evidence (Not Delivery Verified)`**.
2. **3-axis independent audit** (read-only auditor(s) separate from code writers):
   - **Axis 1 (Business Requirements):** verify retained `Keep` rows, Spec stories, roles, navigation, recovery, and privacy/redaction rules on the rendered app.
   - **Axis 2 (Live Screenshot ↔ Paper Parity):** side-by-side diff vs Paper `get_screenshot` (wrong/substituted brand logo is `P0`), emit **4-Bucket Parity Ledger** (`Matched`, `Code Drift`, `Missing in Code`, `Uncovered in Paper`), pulling exact Paper `get_jsx`/`get_computed_styles` only for mismatches.
   - **Axis 3 (`impeccable` Live Critique & Audit):** read `critique_rubric` + `audit_md` (or `audit_native_md`) directly with batched `detect` JSON and score all rubric dimensions + contrast/CLS/overflow/keyboard.
   - Cite `file:line` (`code_ref`), Paper ref (`paper_ref`), viewport, and concrete fix for every finding.
3. **Fix & delta re-verify (max 3 passes):** preserve `Uncovered in Paper` additions (`Implemented — Paper sync pending`, routed to Reconcile). Read `craft_floor`, fix P0/P1 code drift using extracted Paper values, reload/re-shoot touched views (plus siblings if shared shell/tokens changed), run full automated suite (`typecheck`, `lint`, tests) once at convergence, stop local server, and validate final JSON via `paper_validate.py parity-check <report.json>` (`mode: "delivery"`, requiring canonical verdict, real browser `evidence_sources`, `live_screenshot` + `code_ref` on rows, `impeccable_provenance` + `impeccable_scores`, `Uncovered in Paper` routed to Reconcile, `0` P0/P1, and `automated_checks_passed: true`).
4. **Ends with:** **`Delivery Verified (CONVERGED)`**, **`Blocked (Open P0/P1)`**, or **`Pending Evidence (Not Delivery Verified)`**, git SHA, URL, pass-by-pass table (Axes 1–3), 4-Bucket Parity Ledger + Surface Parity Matrix (`file:line`, Paper ref, screenshot path), `impeccable` provenance + rubric scores, automated checks, held `Uncovered in Paper` drift (offer Reconcile), and `P2` items.
