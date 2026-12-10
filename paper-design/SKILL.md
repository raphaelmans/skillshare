---
name: paper-design
description: Use for $paper-design, Paper sketches/wireframes/variants, page structure and manifest setup, spec-driven UI design, standalone verification and design-verification loops, reconciliation, and porting an existing product to a new Paper design or rebrand. Covers inventorying existing business requirements, scoping partial designs, sketch promotion, completing missing screens/states, code-to-Paper sync, comparing Paper and code, planning specs/tickets, and building from approved designs.
---

# Paper Design

Route each message to one **Job**, read `references/jobs/<job>.md`, and end with a report or **Relay**. Start every Job with [open-paper-file](references/steps/open-paper-file.md) except Inventory (code-only) and metadata-only Set-up updates. For feature ports or partial designs, establish the boundary via [redesign-coverage](references/steps/redesign-coverage.md) before scoping.

Standard flow: **Inventory → Sketch → Design → Verification → Plan → Build** (Inventory applies when changing an existing product). Jobs requiring a tracker Spec use [find-the-spec](references/steps/find-the-spec.md); Inventory, Sketch, Check-structure, Set-up, Design (from Sketch or redesign boundary), Verification, and Design-verification can run without one.

## Router

| Request | Job |
| --- | --- |
| Record existing business requirements from code | [Inventory](references/jobs/inventory.md) |
| Spec-free draft, wireframe, copy preview, variants, or journey walkthrough | [Sketch](references/jobs/sketch.md) |
| Audit Paper page arrangement or list pages/surfaces (read-only) | [Check-structure](references/jobs/check-structure.md) |
| Create, refresh, add, mark full, or update `docs/agents/paper.md` | [Set-up](references/jobs/set-up.md) |
| Classify Design Scope, gaps, and sequence (read-only) | [Size-up](references/jobs/size-up.md) |
| Draw/update canonical components & screens, or promote a Sketch (light: 1 screenshot/batch) | [Design](references/jobs/design.md) |
| 3-axis audit + P0/P1 fix loop on drawn Paper surfaces | [Verification](references/jobs/verification.md) |
| Draw canonical surfaces then immediately run Verification until converged | [Design-verification](references/jobs/design-verification.md) |
| Carry surfaces into Spec/Tickets, link designs, create Design Ticket | [Plan](references/jobs/plan.md) |
| Reconcile Spec & Paper drift, or sync a code-first inventory row back to Paper | [Reconcile](references/jobs/reconcile.md) |
| Compare requirements, Paper, and code (read-only) | [Compare](references/jobs/compare.md) |
| Verify Paper Approval & ticket coverage, then Relay to implementation | [Build](references/jobs/build.md) |

Aliases: `explore`→Sketch; `lint`/`inventory-tree`→Check-structure; `init`→Set-up; `scope`→Size-up; `components`/`screens`→Design; `verify`→Verification; `sync`→Reconcile; `parity`→Compare; `implement`→Build; `write-up`→Plan.

Routing rules:
- **Existing product + new Paper design:** use [redesign-coverage](references/steps/redesign-coverage.md). Paper-first work → Design or Reconcile; code-first inference → Build or Plan's single-session Relay; planning-only → Plan; audit-only → Compare; syncing an implemented inventory row back to Paper → Reconcile.
- **Selected prototype/hi-fi:** bounded port w/ Spec → Build; no delivery Spec → Plan; missing Paper compositions → Design; exploration → Sketch.
- **Resume:** bare `$paper-design` or "continue" resumes the first incomplete Design Batch (or pending Verification pass), next Design Ticket lifecycle action (Plan after `/to-spec` or `/to-tickets`), or established redesign boundary before a Spec exists. Ask only if ambiguous.
- **Status:** quote an existing report's scope, revision, and pending checks; refresh via Build/Compare for a current verdict. Explain conventions without opening Paper.
- **Two inventories:** code business requirements → Inventory; Paper pages/surfaces → Check-structure.
- **Already-drawn surfaces:** route straight to Verification rather than Design-verification.
- **Ambiguity & boundaries:** if two mutating Jobs both fit, ask one short question naming both (if read-only, pick the narrower). Routing grants no Gate. Put follow-on words (commit/push/PR/migration) into the Relay. Manual page moves/renames/deletes to clear Structure Findings sit outside every Job (open-spec surfaces may go through Reconcile).

## Gates

A Gate is an explicit user approval covering only the exact writes listed in its displayed report/plan (each edit boundary named separately). Read-only work needs no Gate.

- **Scope Approval:** lets Design or Design-verification make the listed Paper writes (Design-verification also covers bounded verification fixes on those open surfaces).
- **Reconcile Approval:** lets Reconcile make the edits named in its displayed Reconcile Plan.
- **Paper Approval:** user closes/resolves the Spec's Design Ticket in the tracker.

| Design Ticket state | Next action |
| --- | --- |
| Spec has no tickets | Plan writes Design Section, Relays `/to-tickets <spec>` |
| UI tickets lack Design Ticket, surface links, or coverage | Plan runs [link-design](references/steps/link-design.md); Relays uncovered work to `/to-tickets <spec>` |
| Design Ticket open | Waits for user review/close; UI tickets wait; report independently ready non-UI work from real dependency graph |
| Design Ticket closed | Paper Approval granted; Build checks coverage. Any Job changing approved surfaces names them and asks user to reopen the ticket first |

Gate rules:
- Bare "yes"/"approve"/"go ahead" applies only to the single pending Gate — never to an offered next Job (user must request the Job). A message routed to Design/Design-verification counts as Scope Approval only when it explicitly approves the shown report.
- Ask each Gate once per Spec (or per spec-free boundary + Paper Target(s)). Inventory, Set-up, Verification, and Plan need no Gate: each request authorizes the bounded writes named in its Job file.
- Re-ask only if Spec, Paper Target(s)/destination file, boundary, owner pages, or sequence change. Approved edits and reconnects do not re-ask.

## Relay

`/to-spec`, `/to-tickets`, `/implement`, and `/implement-spec` are user-invoked. End the Job by leaving target + surface references, Design Scope, answered decisions, open questions, verification limits, and inventory/coverage location in the conversation, then naming the exact command.

- **Plan** owns `/to-spec`, `/to-tickets`, and spec-free single-session `/implement` (once Paper-first decisions settle).
- **Build** owns spec-bound `/implement` and `/implement-spec`.
- Every port Relay carries the working baseline, retained acceptance criteria, [integrated behavior check](references/steps/check-agreement.md#retained-behavior-at-delivery), and inventory location for results or deferred Paper sync.

## Invariants

### Page arrangement

Pages reflect enduring product ownership in human names, never specs:

| Page | Owns |
| --- | --- |
| `<Module> / Components` | Module's canonical Component Families (`Component / <Name>` frame with all states inside) |
| `Shared / Components` | Cross-module canonical Component Families (never a misc bin) |
| `<Module> / <Feature>` | Screen Artboards (`Screen / <Surface> / <Scenario> / <Viewport>`) |
| `Sketch / <Name>` (legacy `Exploration / <Name>`) | One Sketch (Exceptional; owns nothing canonical) |
| `Archive / <Name>` | Retained noncanonical designs (Exceptional) |

Spec-named pages, unnamed drafts, and ambiguous collections own nothing. Across multiple Paper Targets (1 repo → N files), each canonical family or artboard still has one owner page in one non-archived file; a continuation file may carry a same-named owner page for new surfaces once an earlier file is `Full`, without duplicating existing families/artboards.

### Composition only & mechanical checks

Keep specs, acceptance criteria, plans, reports, and approvals off the Paper canvas and out of Paper comment threads. Keep existing requirements, surface coverage, and deferred Paper sync in `docs/agents/design-inventory/<area>.md`.

Use `scripts/paper_validate.py` (`manifest`, `pages`, `inventory`, `verification-config`, `upgrade-manifest`) to validate manifests, page trees, inventories, and verification config mechanically.
