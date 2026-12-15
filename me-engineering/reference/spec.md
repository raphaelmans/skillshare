# Spec slice (`me-engineering spec`)

**Unpublished draft.** Use the [to-spec](../../to-spec/SKILL.md) template and, if requested, the [to-tickets](../../to-tickets/SKILL.md) template. Use available evidence and the sections below. Name gaps and stop in the reply. Skip tracker setup, publication and assignments.

For publication, settle the outcome and confirm the track from [Setup](../SKILL.md#setup). Check the mandate, MVP scope, current branch against its base, shipped code, shared consumers and the project's `verify-*` map. Use supplied context or permitted tools to identify overlaps with adjacent work and agree on exclusions.

## Discovery and behavior

Skip discovery when the outcome and rules are clear. Check project evidence first. In CPO mode, settle reversible choices within the mandate and escalate reserved decisions. Use [domain-modeling](../../domain-modeling/SKILL.md) for disputed terms or rules, [grill-with-docs](../../grill-with-docs/SKILL.md) for unresolved design questions and [wayfinder](../../wayfinder/SKILL.md) for uncertainty spanning sessions when decision tickets are authorized. For drafts, keep open questions in the reply and make no writes.

When transitions are unclear, use [stately](../../stately/SKILL.md) to trace implicit states, events, guards and effects through code and tests. Choose [statechart](../../statechart/SKILL.md) for standalone bounded TLA+ checks when alternate event orders could change a decision. Reuse current models and avoid duplicate checks. Leave archived models out of runs. Honor limits on hosted saves and installs. If tools are unavailable, sketch transitions and label gaps.

Map each rule, failure and recovery path to acceptance criteria, applicable [Tear](tear.md) scenarios against real code and [live user journeys](verify.md). Separate source inferences, bounded model results, test runs and live observations. Reproduce counterexamples through real entry points before reporting product defects.

## Choose one planning route

Reuse existing specs and tickets. Publish through the tracker or fallback from Setup. In CPO mode, [chief-of-product](../../chief-of-product/SKILL.md) settles delegated check-ins. Honor explicit review checkpoints.

- **Spec only.** Use `to-spec` once. Stop before ticketing.
- **Spec and tickets.** For Keepers with `VERIFICATION.md`, use [plan-with-verification](../../plan-with-verification/SKILL.md). It already calls both planning skills. Otherwise use `to-spec` then `to-tickets`. Run only the missing steps.

Preserve blocking links across batches. In CPO mode, keep priority, `ready-for-agent` status and [selection for execution](../../chief-of-product/BACKLOG.md#select-work-for-execution) separate. Approval of a breakdown alone never starts implementation.

## Include in the spec

- **Business Outcome & Mandate Alignment.** Name the beneficiary, observable outcome, mandate rules and reserved decisions.
- **Preserved Behaviors / Non-Regression.** Identify existing flows, shared components, sibling routes and SSR/performance requirements that must survive.
- **Testing Decisions.** When [Tear](tear.md#when-to-run) applies, name the invariants and concurrency or fault scenarios. For Keepers, include a **Verification Plan** with personas, entry points, success, failure, empty and recovery paths and affected feature-map entries.

## Exit gate

Return the draft or tracker link with the track, mandate check, preserved behaviors, Tear coverage or reason for omission, and applicable verification journeys. Stop before application code or implementation dispatch.
