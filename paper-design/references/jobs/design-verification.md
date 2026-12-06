# Design-verification

Draw canonical components and screens under Scope Approval, then immediately verify and polish them until blocking findings converge. Its only writes are in Paper.

## Triggers

- "$paper-design design-verification", "run design-verification"
- "Design and verify #142 in Paper", "run the design playbook on this flow"
- "Go ahead with design-verification" while a Size-up report awaits Scope Approval

## Needs

Same as [Design](design.md).

## Steps

1. Check local checkout freshness once per session (flag if the branch lags its tracking ref; check remote only when manifest or inventory entries appear stale or missing) and run [open-paper-file](../steps/open-paper-file.md).
2. Read the requirements source per [Design](design.md#steps) Step 2 (plus any state or transition docs) and run [read-the-ui-system](../steps/read-the-ui-system.md) for each affected workspace.
3. Run [assess-design-scope](../steps/assess-design-scope.md) and wait for **Scope Approval** ([SKILL.md](../../SKILL.md#gates)).
4. Run [draw](../steps/draw.md) for each approved batch, components before consuming screens, keeping the open targets, UI-system result, requirements, tokens, and drawn/predecessor surface map in context.
5. Run [verify-paper-surfaces](../steps/verify-paper-surfaces.md) across the drawn surfaces, reusing the targets, UI-system result, requirements, and surface evidence already in context while keeping Step 3's audit independent from drawing.

## Ends with

One consolidated report combining the drawn surface summary from [Design](design.md#ends-with) with the pass-by-pass verification table, verified references (including inspected predecessors), inline coverage mappings, and held items from [Verification](verification.md#ends-with).

Offer [Plan](plan.md) to carry these verified surfaces and criteria into the Spec, UI Tickets, and Design Ticket, or [Reconcile](reconcile.md) if Spec text must change to match verified Paper decisions.
