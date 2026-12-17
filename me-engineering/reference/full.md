# Full pipeline slice (`me-engineering full`)

Use [Setup](../SKILL.md#setup) once. Run each applicable phase through its linked exit gate. Honor the requested stopping point and record any waivers.

## Scope and authority

- **Checkpoint.** Propose the batch after design and spec. Pause before build unless the user already approved it.
- **Autonomous / CPO.** Act as [chief-of-product](../../chief-of-product/SKILL.md). Reconcile feedback at phase boundaries and [select work](../../chief-of-product/BACKLOG.md#select-work-for-execution) before dispatch. Keep reserved decisions with the owner.
- Require explicit authorization for production merge or deployment in either mode.

## Phase handoffs

Use the project's [workstreams](../../chief-of-product/BACKLOG.md#project-workstreams). Leads coordinate modeling, implementation, independent UI review and independent functional verification. Keep authors separate from reviewers. Queue reviews when capacity is limited.

Give each phase a fresh context within team limits. Pass pointers to the selected tickets, exclusions, commitments, dependencies, acceptance criteria, designs, invariants, verification plan, branch and outstanding proof. Carry user limits through every handoff.

Honor model preferences. For native-only work use native agents. For T3 use [its routing policy](../../t3-orchestration/reference/routing-policy.md) and [offload](offload.md) only where permitted. When the user requests specialized models, prefer visual models for design and critique and coding models for engineering and verification.

Check the phase report before advancing. Reuse evidence for the same revision, scope and conditions. Repeat missing or invalidated checks. Return failed acceptance for rework. Send new findings to intake.

## Sequence

| Phase | When to run |
| --- | --- |
| [Discovery and behavior](spec.md#discovery-and-behavior) | Resolve open decisions. Carry rules, transitions and recovery scenarios into planning. |
| [Design](design.md) | For UI changes, settle the design direction. Keep pre-build inspection diagnostic until fixes are authorized. |
| [Spec](spec.md) | Establish the agreed outcome and proof requirements. Locate the [project verifier](verify.md#find-the-project-workflow). Plan for any missing setup once a runnable target exists. |
| [Build](build.md) | After checkpoint approval or CPO selection. Carry only the approved work into implementation. |
| [Independent UI review](design.md#rendered-ui) | For UI changes, review the built interface against the agreed behavior, design and stress scenarios. Reuse current Paper delivery evidence where it covers these checks. |
| [Tear](tear.md) | Apply the [Tear triggers](tear.md#when-to-run) and explain any skip. |
| [Verify](verify.md) | For Keepers, prove selected journeys, handoffs and affected regressions on the integrated commit. Prototypes skip exhaustive live checks and feature-map upkeep. |
| Acceptance | Confirm [code review](../../code-review/SKILL.md) covers the final diff and the CPO has current acceptance evidence. Where a PR is in scope, use [pr](../../pr/SKILL.md) for its body and mark ready only after required checks pass. |
| [Release](release.md) | Only for an explicitly authorized production release. |
| [Retro](../../retro/SKILL.md) | At the end of delivery, use the session evidence to recommend improvements to the engineering environment. Send product findings to CPO intake. Keep proposed process changes separate from the delivered scope. |

## Final report

Mark each phase `Passed`, `Skipped (reason)`, `Waived by user` or `Blocked (reason)` for the selected scope. Link the spec, PR, applicable designs, Tear tests and replays, commit-stamped proof and verification map updates. List remaining work, reserved decisions, missing checks and any pending release authorization.
