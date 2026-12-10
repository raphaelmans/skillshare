# Compare

Check accepted requirements (open/closed Spec, or named redesign baseline), Paper Target(s), and code against each other. Strictly read-only: changes nothing, draws nothing, edits no tracker, relays nothing.

## Steps

1. [open-paper-file](../steps/open-paper-file.md)
2. Read requirements: [find-the-spec](../steps/find-the-spec.md) (Spec) or [redesign-coverage](../steps/redesign-coverage.md) (redesign baseline + target).
3. [read-the-ui-system](../steps/read-the-ui-system.md) for affected workspaces + [read-paper-surfaces](../steps/read-paper-surfaces.md).
4. [check-agreement](../steps/check-agreement.md) across named sources (for delivered ports, apply [retained behavior at delivery](../steps/check-agreement.md#retained-behavior-at-delivery)). Inspect running UI only when authorized and available without modifying code.

## Ends with

Lead with two verdicts:
- **Design Alignment:** requirements and Paper have evidence and every visual row is `Aligned` or `Close` (name baseline if no migration Spec).
- **Full Agreement:** every required source has evidence and all behavior + composition agree. Any regression, implementation gap, Paper drift, or unverified required path (including owner-retained rendered QA) keeps this verdict open.

Follow with gaps by owner, `Pending Evidence`, and non-blocking drift, distinguishing planned, drawn, implemented, and visually verified scope. Stop there.
