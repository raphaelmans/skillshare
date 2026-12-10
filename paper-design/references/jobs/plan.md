# Plan

Carry designed Paper surfaces into a Spec and Tickets that link them. Plan writes **only to the tracker** (authorized by asking for Plan on a Spec); `/to-spec`, `/to-tickets`, and `/implement` remain user-invoked Relays. Spec requirement edits go through [Reconcile](reconcile.md).

## Steps

1. [open-paper-file](../steps/open-paper-file.md)
2. [find-the-spec](../steps/find-the-spec.md) when a Spec is named, just published, or links these surfaces (preserve an existing open Spec's identity; never create a duplicate Spec; closed specs supply history only).
3. [redesign-coverage](../steps/redesign-coverage.md) for ports/partial designs/redesigns.
4. [read-paper-surfaces](../steps/read-paper-surfaces.md) for scoped surfaces + [read-the-ui-system](../steps/read-the-ui-system.md) for owning workspace.
5. Take **one** next action and stop (so "continue" after `/to-spec` or `/to-tickets` picks up the next row from real tracker state):

| State | Action |
| --- | --- |
| Surfaces live only on a Sketch Page | Recommend [Design](design.md) first so canonical pages hold the nodes (if user insists on continuing, warn canonical pages will lack them) |
| No Spec, user wants code, fits **one fresh session** (single component/screen w/ known behavior; Paper-first decisions settled) | Relay `/implement` with surface refs, baseline criteria, code-first inferences, and [integrated delivery check](../steps/check-agreement.md#retained-behavior-at-delivery) + inventory instructions |
| No Spec otherwise (multi-session, new flow/data, parallel tickets, or tickets requested w/o Spec) | Relay `/to-spec` (tickets always come from a Spec) |
| Open Spec exists | Run [link-design](../steps/link-design.md) for whatever Design Section, UI Ticket links, or Design Ticket lacks; follow Design Ticket lifecycle ([SKILL.md](../../SKILL.md#gates)) |

When a required Paper-first design is missing, name [Design](design.md) before any code Relay.

## Ends with

- **Relay:** leave Paper file link(s), exact [surface references](../steps/open-paper-file.md#reference-a-specific-surface) (disambiguating duplicate frame names via parent paths; mark unresolved identity `Pending Evidence`), states, real copy, components, UI-system classification, covered inventory IDs, and open questions, then name exactly one command:
  - `/to-spec`: for ports, include publishable Further Notes (target, scope, baseline, verification limits, coverage record/link).
  - `/to-tickets <spec>`: identify existing ticket owners so only unowned work is created; provide **ticket-ready text per slice** (baseline revision/inventory IDs, role, entry point, action, outcome, exact Paper refs, verification limits, actual blockers including pending design sign-off). On the next `Plan` run after `/to-tickets` publishes, `Plan` (never the user or `/to-tickets`) reads the published tickets, links their actual ticket IDs and verified surfaces, and creates the open `"Design in Paper"` Design Ticket blocking every UI Ticket.
  - `/implement`: single-session spec-free scope once Paper-first decisions settle.
- **After `link-design`:** report written refs and Design Ticket state (triage labels never grant Paper Approval). If open, name screens to review + ticket to close, then offer **Build** after sign-off; if closed, offer **Build**.
