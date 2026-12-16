---
name: paper-design
description: Paper canvas UI workflow when a Paper link or Paper-governed Spec is active: sketches, wireframes, page audits, spec-driven drawing, Paper & Delivery Verification, reconciliation, code parity, and tickets/porting. Without Paper, use me-design.
---

# Paper Design

Paper canvas adapter layered over [me-design](../me-design/SKILL.md) and the repo's issue tracker (`docs/agents/issue-tracker.md`, configured by `/setup-matt-pocock-skills`). Keep all Paper links, requirements inventories, and `Paper sync pending` issues in Paper and the configured tracker (or conversation for spec-free work), with no standalone Paper files in the repository.

Every Job below requires a resolved Paper target (see [Target resolution](#target-resolution--paper-connection)); for tool-free `inventory`, `size-up`, `review`, or `verification` without a Paper link, delegate directly to [me-design](../me-design/SKILL.md). Route each message to one **Job**, connect to Paper first, and end with a report or **Relay**. Standard flow: **Inventory (`me-design`) → Sketch → Design → Design Verification (Paper-Only) → Plan → Build → Implement → Delivery Verification (`me-design` + Paper Parity)**. Spec-bound Jobs (Spec-bound `Plan`, `Reconcile`, `Build`) require `docs/agents/issue-tracker.md` (else direct user to `/setup-matt-pocock-skills`); spec-free Jobs run directly with explicit Paper links.

Run `python3 <skill-dir>/scripts/paper_validate.py` (`pages`, plus delegated `inventory`, `detect-tools`, and `verify-check` [alias `parity-check`]; `pages`, `inventory`, and `verify-check` accept `-` for stdin) to enforce page trees, inventories, tool discovery, and verification verdicts mechanically.

## Router

| Request | Job |
| --- | --- |
| Spec-free draft, wireframe, copy preview, variants, or journey walkthrough | [Sketch](#sketch) |
| Audit live Paper page arrangement or list pages/surfaces (read-only) | [Check-structure](#check-structure) |
| Classify Design Scope, gaps, and Paper owner-page sequence (read-only) | [Size-up](#size-up) |
| Draw/update canonical components & screens, or promote a Sketch (1 shot/batch) | [Design](#design) |
| **Paper-only** 3-axis audit + P0/P1 Paper fix loop on drawn surfaces | [Design Verification](#design-verification) |
| Draw canonical surfaces then immediately run Paper-only Design Verification | [Design-verification](#design-verification-composite) |
| Carry surfaces into Spec/Tickets, link designs, create Design Ticket | [Plan](#plan) |
| Reconcile Spec ↔ Paper drift, or sync a code-first tracker item to Paper | [Reconcile](#reconcile) |
| Read-only feature/Spec parity vs Paper (`code-parity` static or `live-parity` browser) | [Compare](#compare) |
| Verify Paper Approval & ticket coverage, then Relay to implementation | [Build](#build) |
| **Post-implementation** `me-design` verification + Paper `live-parity` + code fixes | [Delivery Verification](#delivery-verification) |

Aliases: `explore`→Sketch; `lint`/`inventory-tree`→Check-structure; `scope`→Size-up; `components`/`screens`→Design; `verify-paper`→Design Verification; `verify-delivery`/`visual-parity`→Delivery Verification; `sync`→Reconcile; `parity`/`code-parity`/`live-parity`→Compare; `implement`→Build; `write-up`→Plan.

Routing rules:
- **No Paper target / code-only work:** `inventory` (recording business requirements from code), tool-free `size-up`, rendered `review`, or standalone `verification` without a Paper link → delegate directly to [me-design](../me-design/SKILL.md) (after `Inventory` in a Paper workflow, offer `Sketch`, `Size-up`, or `Plan`).
- **Verify / parity:** drawn Paper artboards → Design Verification (`Paper Verified (Canvas-Only)` only); read-only Paper parity → Compare; post-implementation live Paper parity + code fixes → Delivery Verification (`Delivery Verified`). Already-drawn surfaces go straight to Design Verification, not Design-verification.
- **Existing product / selected prototype:** establish boundary first ([me-design Redesign coverage](../me-design/SKILL.md#redesign-coverage)). Paper-first → Design/Reconcile; code-first or bounded Spec port → Build (or Plan single-session `/implement` if no Spec); planning-only / no Spec → Plan; audit-only → Compare; post-implementation fixes → Delivery Verification; syncing an implemented tracker item → Reconcile; exploration → Sketch.
- **Resume / Status:** bare `$paper-design` or "continue" resumes the first incomplete Design Batch, pending Verification pass, next Design Ticket step (Plan after `/to-spec` or `/to-tickets`), or settled redesign boundary. For status queries, quote scope, revision, and pending checks (distinguishing `Paper Verified` from `Delivery Verified`); explain conventions without opening Paper.
- **Disambiguation:** code requirements → `me-design` Inventory; Paper tree → Check-structure. If two mutating Jobs fit, ask once naming both (if read-only, pick narrower). Routing grants no Gate; put follow-on words (commit/push/PR/migration) in Relay. Manual page moves/renames/deletes to clear Structure Findings sit outside Jobs (open-spec surfaces may use Reconcile).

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

Gate rules: bare "yes"/"approve"/"go ahead" applies only to the single pending Gate (never an offered next Job). Ask once per Spec/boundary; re-ask only if Spec, Target(s), boundary, owner pages, or sequence change. Design Verification, Delivery Verification, and Plan need no extra Gate (each request authorizes its bounded writes).

## Relay & Implementation Read Contract

`/to-spec`, `/to-tickets`, `/implement`, and `/implement-spec` are user-invoked. Plan owns `/to-spec`, `/to-tickets`, and spec-free single-session `/implement` (once Paper-first decisions settle); Build owns spec-bound `/implement` and `/implement-spec`. Leave target + exact `fileId`/`pageId`/`nodeId`/path, Design Scope, decisions, open questions, verification limits, working baseline, retained criteria, requirements inventory reference (Spec/tracker item or chat table), and [Delivery Verification](#delivery-verification) as pre-merge gate (unless user retains browser QA), then name one command.

### Implementation read contract

Before writing UI code for any ticket/Spec linked to Paper:
1. Extract `get_tokens`, shared shell/navigation, canonical component specs, and exact brand logo/mark assets (repo asset path or predecessor/target Paper node) **once per `fileId`** so parallel UI implementers reuse them.
2. Pass exact `fileId` + `nodeId`/surface paths to every UI implementer/subagent, and require inspecting its linked artboard via `get_screenshot` + `get_jsx(format: "inline-styles")` (`get_computed_styles`/`get_fill_image` as needed) before coding — building directly from Paper rather than prose summaries or old commits, reusing canonical brand logo assets verbatim.

## Paper Rules

For UI-system/brand audits or existing-product redesigns, follow [me-design Core Rules](../me-design/SKILL.md#core-rules) with these Paper overrides: target Paper owns new visuals/tokens, canonical logos may also be extracted verbatim from a predecessor Paper node, unbacked Paper-only actions are Reconcile decisions, and `planned code-first` implementations become an open `Implemented — Paper sync pending` follow-up tracker issue referencing the Spec/surface so closed Specs stay immutable.

### Page arrangement

| Page | Owns |
| --- | --- |
| `<Module> / Components` | Module canonical Component Families (`Component / <Name>` with all states inside) |
| `Shared / Components` | Cross-module canonical Component Families (never a misc bin) |
| `<Module> / <Feature>` | Screen Artboards (`Screen / <Surface> / <Scenario> / <Viewport>`) |
| `Sketch / <Name>` (legacy `Exploration / <Name>`) | One Sketch (Exceptional; owns nothing canonical) |
| `Archive / <Name>` | Retained noncanonical designs (Exceptional) |

Spec-named/ambiguous pages own nothing. Across 1 repo → N Paper files (tracked in Spec `## Design` sections and Tickets), each canonical surface has one owner page in one non-archived file (`Active` accepts new work; `Full` is read/link only — continuation files may carry same-named owner pages for new surfaces without duplicating existing ones; `Archived` is reference only). Keep specs, plans, reports, acceptance criteria, and approvals off Paper canvas and out of Paper comments.

### Target resolution & Paper connection

- **Resolve targets (first match wins):** (1) Paper link(s) in latest message (ask if old/new conflict), (2) targets on explicitly referenced Spec or UI Ticket (follow parent Spec's `## Design`, including linked `Active`/`Full` shared-component or continuation files), (3) recent conversation links for this work, (4) best-effort lookup of open Specs in the configured tracker matching the requested feature/area (skip if unconfigured or ambiguous across Specs; never resolve a new-design request from a closed/archived predecessor-only Spec), (5) ask for the Paper link (or offer [me-design](../me-design/SKILL.md) if no Paper file exists) and stop. Never guess active/recent/selection/`list_files`/bare IDs. Keep `Active`/`Full` predecessors owning modified existing screens/shared components in the read set (flag missing links for `Plan` to record in `## Design`). Never write new pages/artboards to a `Full` file (ask for a continuation link if all linked targets are `Full`).
- **Connect:** call `get_guide({ topic: "paper-mcp-instructions" })` first per session, `open_file` in parallel, pass explicit `fileId` + `pageId` to every call (never mix IDs across files), omit raw node IDs in user prose, and cite verified node links (unresolved = `Pending Evidence`). If disconnected, stop immediately, tell user to open Paper Desktop + reconnect `/mcp`, and ask no approval.

### Seed-First drawing & reading

- **Reading:** `get_tree_summary`, batched `get_jsx(format: "inline-styles")`, `get_computed_styles`/`get_fill_image` as needed, `get_tokens` once per `fileId`; defer `get_screenshot` to visual checks, predecessor seeding, implementation reads, and Verification.
- **Seed-First → Mutate-Second (evolutions & Sketch promotion):** inspect concrete predecessor (`get_screenshot` + JSX/styles) before drawing. Same `fileId`: clone predecessor shell/screen/component (`duplicate_nodes`/`<x-paper-clone>`) and apply **only** requested deltas. Different `fileId`: extract predecessor JSX/styles/tokens/verbatim logo once, seed unchanged shell/logo/baseline verbatim into destination `fileId` leaving source untouched (never duplicate another non-archived file's canonical `Component / <Name>`), screenshot-verify baseline parity once, mutate only deltas, and reuse locally (pass seeded `nodeId`s + logo to parallel writers). Overwriting conflicting shared Paper tokens needs its own ask.
- **Finish:** 1 screenshot per owner page/batch (re-shoot only fixed nodes), call `finish_working_on_nodes` per touched `fileId`. On mid-run capacity limit, finish completed nodes, stop writes to that file, report progress, and ask for a continuation link.

## Jobs

### Sketch
Spec/Gate-free. Read UI system + requirements inventory (from conversation or referenced Spec/tracker issue) if redrawing existing product (note 1-line warning if absent; skip for brand-new features). State Sketch Brief, draw on one `Sketch / <Name>` page (never write canonical pages; vary only what was asked; label variants consistently `A · Current`, `B · New`; every in-scope Visible `Keep` ID appears or is listed open; keep Sketches out of Spec `## Design` canonical links). Offer Design.

### Check-structure
Read-only. Open resolved targets (all non-archived targets linked on the Spec/request if unscoped), walk live paginated trees, classify per [Page arrangement](#page-arrangement), validate via `python3 <skill-dir>/scripts/paper_validate.py pages -`, check single cross-file canonical ownership (withholding competing duplicates), and report **Structure Findings** (or "No Structure Findings" only after full scan) + `Pending Evidence`.

### Size-up
Composes [me-design Size-up](../me-design/SKILL.md#size-up) and adds Paper's **Page Ownership Plan**, **approved-surface reopen asks**, and **stale-surface drift**. Offer Design (needs Scope Approval) or Reconcile without starting either.

### Design
Paper-only under Scope Approval. Load source (Spec / chosen Sketch variant / redesign boundary), UI system, and Size-up report (reuse unchanged in-session report). Wait for Scope Approval, then draw batches (Seed-First, components before screens), report verified surface links, brand/predecessor sources, and Visible `Keep` ID coverage (carrying Nonvisual IDs forward). Offer Design Verification or Plan.

### Design Verification
Paper-only 3-axis audit + bounded P0/P1 Paper fix loop on drawn surfaces (explicit request authorizes fixes on open surfaces without extra Gate). If remote offload is explicitly requested (and not already remote), follow `t3-new` to launch on the requested remote environment with `delegatedFrom` / nested-remote disabled, warn on unpushed edits, wait via `t3_thread_wait(..., untilDelegatedWorkSettled: true)`, and cite the verbatim `link`.
1. **Setup & 3-axis audit:** open targets + predecessors, run `python3 <skill-dir>/scripts/paper_validate.py detect-tools . --json`, load Spec/requirements inventory context, and dispatch read-only auditor(s) separate from drawing:
   - **Axis 1 (Requirements & structure):** check `Keep` rows, Spec stories, states/recovery, cross-route copy, and Check-structure.
   - **Axis 2 (Predecessor & brand cohesion):** side-by-side `get_screenshot` vs predecessor (**unrequested shell/nav/layout/retained-control/canonical-brand-logo change or substitution is `P0`**; missing predecessor shot = `Pending Evidence`).
   - **Axis 3 (`impeccable` Canvas critique):** read `detect-tools`'s `critique_rubric` directly, score fresh screenshots per viewport (WCAG AA contrast, `>=44px` targets, hierarchy, clipping, realistic/stress data); if unavailable, log `impeccable: unavailable (<checked_paths>)` and run fallback critique.
2. **Resolve (max 3 passes):** hold closed Design Tickets, manual page-level Structure Findings, conflicting shared tokens, and Spec-text edits separately (→ Reconcile). Read `craft_floor` before fixing P0/P1 in Paper (1 writer/page); Pass 2+ re-audits only changed axes + sibling consumers. Validate final JSON via `python3 <skill-dir>/scripts/paper_validate.py verify-check -` (`mode: "canvas"`, non-empty `impeccable_scores` when loaded).
3. **Ends with:** **`Paper Verified (Canvas-Only — Code Not Verified)`** (or `Blocked`), `impeccable` provenance + rubric scores, pass-by-pass `P0`/`P1`/`P2` table, surface/predecessor refs + inventory map, and holds. Offer Plan or Reconcile (noting code parity requires Delivery Verification).

### Design-verification (composite)
Composite Job: run [Design](#design) under Scope Approval (covering drawing + bounded verification fixes), then immediately run [Design Verification](#design-verification) reusing open `fileId`s/context (keeping the 3-axis audit independent). End with one consolidated `Paper Verified (Canvas-Only — Code Not Verified)` report.

### Plan
Tracker-only writes (Spec requirement edits go to Reconcile). Preserve existing open Spec identity (closed specs are history only). Take **one** next action and stop: Sketch-only → recommend Design first; no Spec + single-session settled scope → Relay `/implement`; no Spec otherwise → Relay `/to-spec` (carrying verified Paper links and any `R-<n>` requirements inventory); open Spec → write/refresh `## Design` (Paper file targets with `Active`/`Full`/`Archived` status when multi-file, canonical surface links, Design Scope, baseline revision & `R-<n>` inventory, links to any open `Paper sync pending` tracker issues, integrated check instruction), make UI Tickets self-contained (parent Design Section, Design Ticket, `fileId` + surface refs + viewports under `#implementation-read-contract`, retained role-specific criteria, hosts, code-first notes), reuse/create `"Design in Paper"` blocking every UI Ticket (non-UI unblocked), and Relay uncovered work to `/to-tickets <spec>`. Report Design Ticket state; offer Build after sign-off.

### Reconcile
Never modifies code; writes only after **Reconcile Approval**.
- **Path A (Code-to-Paper sync):** for an open `Implemented — Paper sync pending` follow-up tracker issue, open its recorded Paper Target, inspect code entry point, show Reconcile Plan (surface, target/owner page, single tracker issue update), then after approval draw, verify, and resolve only that follow-up tracker issue (keep closed Specs closed).
- **Path B (Spec ↔ Paper):** load Ready Spec + Paper surfaces, classify each Drift Item independently (**Spec to Paper**, **Paper-to-Spec candidate**, **Unresolved**, **Aligned**), show one Reconcile Plan naming each edit boundary separately (Paper per Target, Spec text, tracker items; ask to reopen closed Design Ticket before touching approved surfaces; hold unresolved items while independent batches proceed). After approval, draw (components before screens), apply exact Spec edits, link tracker changes, and report aligned/applied/deferred/unresolved items.

### Compare
Strictly read-only parity check scoping a Spec, inventory, or feature name within resolved Paper target(s) in **`code-parity`** (static source vs Paper JSX/tokens; verdict `Code Parity Checked (Static — Rendered Pixels Not Verified)`) or **`live-parity`** (real browser screenshots via [me-design Review](../me-design/SKILL.md#review)'s browser setup — never Vitest/Jest/jsdom/lint/static; verdict `Live Parity Checked (Rendered Screenshots Verified)` or `Pending Evidence (Browser Unverified)`). Unqualified parity requests prefer `live-parity` when reachable, else `code-parity`. Classify every row into the **4-Bucket Parity Ledger** (`Matched`, `Code Drift`, `Missing in Code`, `Uncovered in Paper` routed to Reconcile / open `Implemented — Paper sync pending` tracker issue, plus `Pending Evidence`), validate via `python3 <skill-dir>/scripts/paper_validate.py verify-check -`, report **Design Alignment** vs **Full Agreement** (static runs keep `Full Agreement` open), and offer Delivery Verification (code fixes) or Reconcile (Paper sync).

### Build
Read-only + Relay (writes no code). Verify Design Ticket is **closed/resolved** (never triage labels), real blockers are satisfied, and every in-scope port has an owner ticket, exact `fileId` + surface refs across all linked Paper files, viewports, retained criteria, baseline, and dependency edges (route missing designs → Design/Reconcile, missing links → Plan, unticketed surfaces → `/to-tickets <spec>`). Report partial ready frontiers separately from blocked modules. Once ready, Relay `/implement <ticket>` or `/implement-spec <spec>` carrying `#implementation-read-contract`, integrated delivery check, and Delivery Verification pre-merge gate.

### Delivery Verification
Composes [me-design Verification](../me-design/SKILL.md#verification) with these Paper-only deltas (never mutate Paper):
- **Setup:** open resolved Paper targets (`get_tokens` once per `fileId`) and map surfaces/routes to Paper viewports before `me-design Verification` Step 1.
- **Axis 2 override:** diff live screenshots side-by-side against Paper `get_screenshot`, emit the **4-Bucket Parity Ledger** (`Matched`, `Code Drift`, `Missing in Code`, `Uncovered in Paper`) with `paper_ref`, and pull Paper `get_jsx`/`get_computed_styles` only for mismatches.
- **Fixes & validation:** fix `Code Drift` and `Missing in Code` using extracted Paper values; preserve `Uncovered in Paper` additions as open `Implemented — Paper sync pending` follow-up tracker issues routed to Reconcile. Validate via `python3 <skill-dir>/scripts/paper_validate.py verify-check -` (`mode: "delivery"`).
- **Verdicts & report additions:** use **`Delivery Verified (CONVERGED)`**, **`Blocked (Open P0/P1)`**, or **`Pending Evidence (Not Delivery Verified)`**, adding the 4-Bucket Parity Ledger, `paper_ref` column, and held `Uncovered in Paper` drift (offer Reconcile) to `me-design`'s report.
