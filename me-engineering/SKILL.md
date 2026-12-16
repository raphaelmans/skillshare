---
name: me-engineering
description: "Personal product engineering workflow. Route feedback, discovery, behavior modeling, UX audits, design, planning, implementation, verification and release. Run one slice or coordinate delivery across a project's domains."
argument-hint: "[check|journey|stabilize|design|spec|build|tear|verify|release|offload|full] [target]"
disable-model-invocation: true
---

# Personal engineering workflow

Use this as the entry point. Coordinate scope, sequencing, delegation and evidence. Load only the references the task needs. Keep the underlying skills unchanged.

## Who decides

- [Chief of Product](../chief-of-product/SKILL.md) owns intake, priorities, shared rules and final product acceptance. During delivery, send feedback and new findings to [one backlog](../chief-of-product/BACKLOG.md). Answer questions and honor corrections, overrides and stop requests. Preserve unaffected work.
- [Ask Matt](../ask-matt/SKILL.md) selects the engineering workflow for the agreed outcome. Reuse an existing plan or skill result. Pass product questions back to the CPO for a ruling and resume the current phase.
- The project supplies domains, business rules, tracker, design system, verification skill, seeds and deployment procedure. Derive the team from the work. Carry the user's scope, stopping point, tools and team limits into every handoff.
- In CPO mode, apply [work selection](../chief-of-product/BACKLOG.md#select-work-for-execution) before dispatch, including retries and offload. Being ready and unblocked alone never schedules a ticket.

## Routing

Use a direct handoff for a standalone request. Stop at its requested deliverable.

- **Feedback or priorities** → [CPO intake](../chief-of-product/BACKLOG.md). Reserve Matt's `triage` for raw incoming issues.
- **Discovery or modeling** → [discovery and behavior](reference/spec.md#discovery-and-behavior). Stop before publication for analysis alone.
- **Verification setup or upkeep** → [project verification](reference/verify.md). **Retrospective** → [retro](../retro/SKILL.md).
- **Existing UX** → `journey` for one task, `stabilize` for connected outcomes or `design` for a specific surface. A bare `stabilize <target>` means size-up. For size-up, go straight to the reference and stop before setup or delegation.
- With no argument, present the [menu](reference/routing.md) and stop. Otherwise use the explicit or closest matching slice. Clarify only a material ambiguity in scope.

## Setup

Run once for the selected work.

1. Resolve project guidance once and pass the relevant paths forward. Start with repo instructions and the product mandate. Consult MVP scope, [verification](reference/verify.md#find-the-project-workflow) or deployment guidance only for work that needs them. For tracker work use `docs/agents/issue-tracker.md` and report any supported fallback from project guidance or the git remote.
2. Use **Keeper** with live proof unless the user specifies **Prototype**. Default to **Checkpoint** before build. For `autonomous`, `cpo`, `decide for me` or `until completion`, delegate routine decisions to the CPO. Production merge and release still require explicit authorization.
3. Check [Tear applicability](reference/tear.md#when-to-run) and [availability](reference/tear.md#install). Continue independent planning, audits and verification setup.
4. When Paper governs design, use [paper-design](../paper-design/SKILL.md) (passing any Paper links already in the request or loaded Spec/Ticket). For code-first or no Paper, use [me-design](../me-design/SKILL.md) against the rendered UI and skip Paper reads, edits and parity even on linked tickets. For native-only or no T3, skip T3 lookups, routing and offload.

## Commands

| Command | Scope and stopping point | Reference |
| --- | --- | --- |
| `check [target]` | Audit the conversation for unanswered asks, skipped checks and unsupported claims. Read only. | [Check](reference/check.md) |
| `journey [entry → outcome]` | Audit one implemented task across states and transitions. Return findings before fixes. | [Journey](reference/journey.md) |
| `stabilize [target]` | Scope connected journeys, then audit, draft or deliver only as requested. | [Stabilize](reference/stabilize.md) |
| `design [target]` | Route a Paper job or review rendered behavior, cohesion and visual quality. | [Design](reference/design.md) |
| `spec [target]` | Define the outcome, rules, regressions and verification plan. Stop before coding. | [Spec](reference/spec.md) |
| `build [spec or tickets]` | Implement the approved scope with TDD and review. Report outstanding live proof. | [Build](reference/build.md) |
| `tear [target]` | Check invariants and concurrency against real code. Report replayable failures. | [Tear](reference/tear.md) |
| `verify [target]` | Prove user journeys and maintain the project feature map. | [Verify](reference/verify.md) |
| `release [target]` | Separate merge, migration, deployment and live production evidence. | [Release](reference/release.md) |
| `offload [target]` | Coordinate permitted remote work while keeping the main thread local. | [Offload](reference/offload.md) |
| `full [target]` | Coordinate applicable phases and independent acceptance checks. | [Full](reference/full.md) |

## Invocation

- **Aliases.** `gaps`, `audit`, `status`, `what's missing` → `check` · `journey-audit`, `flow-audit` → `journey` · `ux-stabilization` → `stabilize` · `all`, `deliver`, `ship-keeper`, `e2e` → `full` · `ui-audit`, `design-loop` → `design` · `implement` → `build` · `sim`, `mbt`, `races` → `tear` · `prove`, `qa` → `verify` · `deploy`, `prod` → `release`.
- When remote T3 is permitted, `productivity`, `remote`, `parallel`, `scale-out`, `burst` and `ram` route to `offload`. Parallelism within a named slice keeps that slice.
- Honor explicit waivers such as `skip tear`. Report waived, blocked and unrun checks separately.
- When direct invocation is unavailable, resolve the selected skill's `SKILL.md` from the project, catalog or linked source relative to this skill. Follow it within the agreed boundaries. Report unavailable capabilities and the limits of fallback evidence.
