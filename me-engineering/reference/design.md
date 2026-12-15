# Design (`$me-engineering design`)

Choose the smallest review that answers the request. Carry scope, evidence requirements and permission to fix through every handoff.

## Paper

Use [paper-design](../../paper-design/SKILL.md) for Paper work. Its router owns the job, gates, tools, read contract and evidence. Use Compare for read-only parity. Keep Paper verification, rendered delivery verification and reconciliation distinct. Return the selected job's verdict and unresolved holds.

## Rendered UI

For code-first work, use the actual implementation. Existing Paper links alone do not activate Paper work. Have an independent reviewer assess three aspects.

1. **Behavior.** Compare the selected requirements, affected roles, shared consumers and recovery states with rendered evidence.
2. **Cohesion.** Check adjacent steps, design tokens, terminology, grouping, progressive disclosure and the space available for the primary action.
3. **Visual quality.** Use [Impeccable](../../impeccable/impeccable/SKILL.md) `critique` and `audit`, [break-ui](../../emilkowalski/break-ui/SKILL.md) for realistic extreme data and [fix-layout-shift](../../fix-layout-shift/SKILL.md) for cold loads and movement after interaction. Inspect actual captures on supported devices. For responsive web, include desktop, tablet, phone (~390px) and narrow layouts (320px, 200% text). Check clipping, contrast, tap targets and keyboard focus. Report unavailable tools and manual coverage separately. A clean detector result alone gives no visual proof.

For findings only, use diagnostic steps, existing fixtures and layout-shift audit mode. Skip edits and new toggles. Stop with evidence, severity, recommendations and gaps. For authorized fixes, return in-scope defects to the implementing owner. Recheck changed surfaces and siblings independently on the rebuilt candidate. Report pass counts and open findings. Convergence requires zero in-scope P0/P1 defects. Route unrelated findings through intake.
