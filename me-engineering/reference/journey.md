# Journey audit (`$me-engineering journey`)

Review one implemented task from entry to outcome. Use the mandate and business rules to judge the running product. A screenshot gives a starting point. Defer Paper work unless requested.

**Size-up only.** Name the actor, goal, entry points, downstream boundary, alternate routes, exclusions, candidate states and evidence plan. Label assumptions and stop before setup or delegation.

## Trace the task

- Map routes, capabilities, policies and statechart guards to realistic scenarios. Distinguish allowed actions, denial, temporary unavailability and invalid configurations. Test invalid inputs at their rejection boundary. Combine cases only when the controls, copy, permissions and outcomes agree.
- Follow consequential transitions in both directions. Include alternate entry points, saved progress, cancellation, recovery and legitimate exits without submission. Use other roles to set up relevant states. When their tasks also need review, use [stabilize](stabilize.md).
- For each case record the actor, seed, action, expected and observed outcome, build, viewport and evidence. Mark untested, blocked and unreachable cases explicitly.

## Observe the running product

Follow the [project verification and seed rules](verify.md#find-the-project-workflow). Use separate actor sessions, disposable fixtures and test services.

Drive the actual interface locally. For paired verification, repeat supported paths in the demo and report each host separately. Capture decision points, loading, denial, back navigation, reload, retry and terminal states. On supported devices, check short screens and enlarged text. Confirm sticky controls leave usable space, focus and selection stay visible, and repeated taps still hit the intended action after updates.

## Report and stop

Use the [rendered review](design.md#rendered-ui) in diagnostic mode. Trace each cue to its actual destination before proposing to keep, shorten, move, conditionally reveal or remove it. Preserve consent, financial commitments, alternative paths and recovery.

Rank findings by user impact with reproduction steps, annotated evidence, proposed copy or layout, safeguards and coverage gaps. Clean up resources from this run. Default to findings only. Pass authorized corrections to the existing delivery workflow.
