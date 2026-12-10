# find-the-spec

Read `docs/agents/issue-tracker.md`, resolve one Spec and its Tickets, and report their state. Read-only.

## Tracker & resolution

1. If `docs/agents/issue-tracker.md` is missing for a Job requiring a Spec, stop and direct the user to `/setup-matt-pocock-skills`. Load the Spec after opening Paper (except focused target lookup in [open-paper-file](open-paper-file.md)).
2. Resolve by priority:
   - Explicit issue reference by type. For a **UI Ticket**, preserve it as the requested slice, load its dependencies, and follow its parent relation to the Spec, Design Ticket, and coverage record (check Spec readiness on the parent).
   - One unambiguous Spec from recent conversation.
   - Otherwise ask, naming plausible candidates.
3. Paper page names reflect current product ownership and never identify a Spec.
4. For redesigns, distinguish the open migration Spec from earlier closed discrepancy Specs (which serve as baseline evidence only; new delivery work needs an open or new Spec). When multiple Specs/modules are named, preserve the overall boundary and resolve ownership per Spec, including shared work.

## Load and report

- Read the full Spec body, comments, sub-issue Tickets, and blocking edges.
- **Ready Spec:** open issue with Problem Statement, Solution, and User Stories specific enough to size up. In read-only Compare, report vague/missing requirements as evidence gaps; on an open Spec, propose text edits via the Job's Gate.
- A closed Spec is baseline/audit evidence only (except code-to-Paper inventory sync in [Reconcile](../jobs/reconcile.md)).
- Report Design Ticket state per the lifecycle table in [SKILL.md](../../SKILL.md#gates) and whether `## Design` exists. Reuse loaded data in-session; re-read before any tracker write or after user edits.
