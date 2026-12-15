# Continuous product backlog

The founder sets direction. The CPO ranks work across all streams, selects the active plan, resolves dependencies and accepts the integrated outcome. Each lead assigns work within its part of that plan. Stream queues are views of the same issues.

## Classify incoming work

Apply this to founder feedback and agent findings. Split mixed messages so a question gets an answer and a reported defect gets tracked. Respect stop requests, constraints and explicit changes of direction immediately.

| Input | CPO action |
| --- | --- |
| Observation | Capture the symptom, journey and smallest useful investigation. |
| UX suggestion | Identify the need, evaluate the suggested remedy and group it with related work. |
| Feature idea | Assess value, smallest useful scope, dependencies and cost. Challenge weak proposals. |
| Question | Answer it and continue the current plan. |
| Requirement correction or ticket clarification | Revise the affected requirement and acceptance criteria. Revisit only work and evidence invalidated by the change. |
| Domain inconsistency | Trace the rule, affected roles and transitions. Distinguish a model gap from an implementation defect. |
| Bug report | Establish consequence, reach, reproducibility and recovery. Triage a credible critical failure immediately. |
| Explicit priority override | Replan the affected work. Name the displaced commitment and consequence. |

## Prioritize by consequence

Apply the product mandate and map these defaults to existing tracker conventions. Consider evidence, frequency, people affected, urgency, dependencies, commitments, effort and risk. Keep severity distinct from implementation cost.

| Priority | Consequence | Action |
| --- | --- | --- |
| P0 · Critical | Incorrect charges, duplicate transactions, data loss, unauthorized access | Interrupt affected work immediately. Contain or investigate within authority and escalate reserved decisions. |
| P1 · Essential | A blocked core task, invalid transition, inaccessible control or failed publication | Consider first for the active cycle. |
| P2 · Important | Confusing navigation, excessive steps or poor discoverability | Weigh against current commitments. |
| P3 · Refinement | Cosmetic inconsistencies in spacing, borders, typography or motion | Batch with related refinements. |
| P4 · Opportunity | New capability or experiment | Retain for product evaluation. |

A clipped border can be P3. If it hides the only way to confirm a required action, treat it as P1. If it causes the wrong account to be charged, treat it as P0.

Reconcile intake when a vertical slice or independent review finishes, a dependency changes, or the owner changes strategy. Preserve work in progress between checkpoints unless a material dependency, credible higher-impact risk or explicit direction warrants interruption. Explain the trade-off and keep unaffected work moving.

## Maintain one durable record

Use the project's configured tracker, such as GitHub Issues. Start from the active plan, parent and relevant linked issues, comments, blockers and pending findings. On resume refresh changed items and their dependencies. Group observations on the issue that owns the outcome. Search open and closed issues before creating one. Link duplicates to their original and open a bounded issue only for distinct work.

Record the origin, user need and observed problem, journey, stream, owner, dependencies, priority and rationale, acceptance criteria, verification requirements, readiness, active batch if selected, current state and evidence. Mark unknowns explicitly. Keep private material out of the tracker.

Use existing fields, labels or a concise issue section. For deferred work, record why and when to reconsider it. Honor existing authorization to maintain the backlog. For a read-only review, an unpublished draft or a failed write, include pending entries and intended destinations in the handoff. Claim persistence only after checking the write.

Map this lifecycle onto the tracker’s existing states. **Inbox → Triage → Backlog → Ready → In progress → Independent audit → Verified → Done**. Link a **Duplicate** to its original. Revisit **Deferred** work at the recorded checkpoint. Treat a credible P0 as **Critical** immediately. Failed acceptance goes to **Rework** and back through independent audit.

Assess all input here. Use Matt’s [triage](../triage/SKILL.md) only for raw incoming issues, following its verification, tracker roles, brief and disclosure rules. Specs from `to-spec` and tickets from `to-tickets` enter at **Ready**. Never send them back through `triage`.

## Select work for execution

Before any dispatch, the CPO names the active batch and stopping point. For an audit or map, select only the requested investigation. Wayfinder decision tickets stay in the map. For implementation, make four distinct decisions.

| Decision | Rule |
| --- | --- |
| Priority | The CPO ranks the outcome against other commitments by consequence. |
| Readiness | `ready-for-agent` means the work is specified well enough to delegate. Check scope, acceptance criteria, required proof and known dependencies. A ready ticket can still be blocked. |
| Scheduling | The CPO explicitly selects the work for the active plan. Record the exact tickets or bounded direct task, order, lead per stream, exclusions and dependencies in the same tracker. Replan immediately for a P0 within authority. |
| Start | At each dispatch, the lead picks the highest-priority ready item **in its scheduled batch** with all prerequisites met and reserved decisions settled. Confirm capacity and claim one exclusive implementing owner before starting. |

An unblocked P3 border fix marked `ready-for-agent` can stay unscheduled even when a lead is idle. Keep queued work distinct from running work. Recheck eligibility when dependencies clear or reopen. A dependency that requires verification stays open until that evidence exists. If nothing qualifies, report the blocker or finish the batch. Return scope changes to the CPO.

Pass the selection, exclusions and verification dependencies to the [build workflow](../me-engineering/reference/build.md) to choose per-ticket or whole-spec execution. A partial delivery leaves the parent and excluded tickets open.

## Project workstreams

Derive workstreams from the project's mandate, glossary, journeys, code ownership and current issues. Use a single lead for a small change. Split work where outcomes can progress independently. Keep domain names and standing assignments in the project. Each lead pulls the highest-priority eligible work in its queue and reports progress, dependencies, blockers and evidence.

For each shared rule, name one owner, the people or systems affected, when the effect should appear and how to recover. For example, when someone revokes a permission, verify the result in an existing session, a new session and an unaffected account. Derive the expected timing from the project's policy.

## Verify and hand off

Give independent reviewers the integrated candidate, scenarios and evidence for design and functional checks, including the receiving role on each handoff. Return failed acceptance to the same owner with the reproducer and repeat the checks after correction. Route unrelated findings through intake. The CPO accepts verified outcomes under the repo's completion rules. Production release remains separate.

Acknowledge input briefly, grouping related observations. Give the disposition, issue link when persisted, rationale and effect on current work. At handoff, account for every actionable input, including deferred items, unresolved risks and pending writes.
