# Build

Confirm Paper Approval and ticket-to-design coverage, then Relay to `/implement` or `/implement-spec`. Writes **no code**.

## Steps

1. [open-paper-file](../steps/open-paper-file.md) (open every Paper Target referenced by the Spec/Ticket, keeping separate `fileId`s).
2. [find-the-spec](../steps/find-the-spec.md) (load all tickets, blocking edges, and Design Ticket state).
3. [redesign-coverage](../steps/redesign-coverage.md) for ports/redesigns (a single-ticket request checks its slice, confirmed hosts, and visual boundary without re-asking settled scope).
4. **Check readiness & Design Ticket lifecycle** ([SKILL.md](../../SKILL.md#gates)):
   - A UI Ticket can start only when its Design Ticket is **closed/resolved** (triage labels like `ready-for-agent` never grant Paper Approval) and its real blockers are satisfied.
   - Do coverage checks before asking for sign-off. Route missing Paper-first designs → Design/Reconcile; missing links/Design Ticket → Plan; unticketed surfaces (including unowned shared components) → `/to-tickets <spec>`. An agreed code-first inference with supplied reference, outcome, and inventory row does not block readiness.
   - Report independently ready non-UI tickets or covered specs separately from blocked modules; declare whole-scope readiness only when the entire boundary has owners, links, retained criteria, and dependency paths.
5. [read-paper-surfaces](../steps/read-paper-surfaces.md) + [check-agreement](../steps/check-agreement.md) comparing ticket statements/criteria against linked Paper surfaces.

## Preflight & Ends with

- Verify each port ticket carries retained acceptance criteria, working baseline, exact [surface references](../steps/open-paper-file.md#reference-a-specific-surface) across all involved Paper files, and owner verification limits (flag missing criteria before declaring ready). Ask small wording/visual questions in one batch with recommendations; route real Spec/Paper gaps to Reconcile.
- Once ready, **Relay**:
  - Single ticket: `/implement <ticket>` (scoped strictly to that ticket).
  - Whole spec: `/implement-spec <spec>` (only when full in-scope coverage + dependency graph is complete; otherwise report partial ready frontier).
- Carry direct Paper file + surface links, retained vs new criteria, visual boundary, verification limits (never claim rendered parity if source-only/owner QA), answered decisions, [integrated delivery check](../steps/check-agreement.md#retained-behavior-at-delivery) (including shared hosts & roles), and inventory location.
