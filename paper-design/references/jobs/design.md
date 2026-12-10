# Design

Draw or update canonical components and screens on their owner pages under Scope Approval. Writes **only to Paper** (never tracker or code) and stops after `draw`'s single per-batch screenshot check; multi-pass auditing belongs to [Verification](verification.md) or [Design-verification](design-verification.md).

## Needs

Paper Target(s), Scope Approval, and one source: a **Ready Spec**, a **chosen Sketch** (user names Sketch Page + variant; if multiple variants remain unnamed, ask which), or an evidenced **redesign boundary** (no open migration Spec required).

## Steps

1. [open-paper-file](../steps/open-paper-file.md)
2. Read source:
   - **Spec:** [find-the-spec](../steps/find-the-spec.md).
   - **Sketch:** [read-paper-surfaces](../steps/read-paper-surfaces.md) on the chosen variant + `docs/agents/design-inventory/<area>.md` if present.
   - **Redesign:** [redesign-coverage](../steps/redesign-coverage.md) using baseline evidence, closed specs, and target design.
3. [read-the-ui-system](../steps/read-the-ui-system.md) for affected workspaces.
4. [assess-design-scope](../steps/assess-design-scope.md) (reuse an unchanged report already shown in this conversation). List concrete Paper-first edits with destination Paper Target, owner page, and canonical name (for Sketch promotion, list each read node's destination target/page/canonical name + missing states required by inventory or component contract) and identify code-first surfaces for delivery handoff.
5. Wait for **Scope Approval** ([SKILL.md](../../SKILL.md#gates)). For Sketch promotion, require approval only after reading the chosen nodes (if contents/ownership are unresolved, report gaps first) and note that Plan can be requested afterward for Spec/Tickets.
6. [draw](../steps/draw.md) each approved batch, components before consuming screens. For redesigns, confirm nodes against retained requirements + target composition and replace proposed nodes in coverage with real links.

## Ends with

Report Paper Target(s), source/boundary, completed batches, verified surface links ([open-paper-file](../steps/open-paper-file.md#reference-a-specific-surface)), coverage, and open work. When a Requirements Inventory exists, map each in-scope Visible `Keep` ID to its verified canonical reference (listing uncovered IDs + missing states) and carry Nonvisual IDs forward as delivery criteria. Offer [Verification](verification.md) or [Plan](plan.md).
