# link-design

Write the Spec's `## Design` section, UI Ticket surface links & retained criteria, and the "Design in Paper" Design Ticket via operations in `docs/agents/issue-tracker.md`. Authorized by a Plan request on the Spec or Reconcile Approval for listed tracker edits.

## Design Section

Write/refresh one `## Design` section on the Spec (leave the rest of the body intact):
- Paper Target link(s) (with label/role), canonical surface links ([open-paper-file](open-paper-file.md#reference-a-specific-surface)), and Design Scope level.
- For redesigns/ports: named boundary, working baseline revision, coverage record (or durable link) with requirement IDs (grouped by module if large; update proposed surfaces in place once drawn/ticketed), and completion instruction to trace every retained criterion on the combined integrated revision, record evidence by inventory row, and restore regressions before reporting complete.

## UI Ticket links

Make every UI Ticket self-contained for a fresh implementer:
- Name parent Design Section, Design Ticket (check blockers), exact [surface references](open-paper-file.md#reference-a-specific-surface) to open before coding, confirmed hosts, required effects, related in-scope features, shared component owner, and observable outcome.
- For code-first surfaces: mark the inferred portion, link supplied reference, and specify where to record drift on completion.
- Put retained behaviors directly in acceptance criteria as observable role-specific journeys with baseline revision + inventory/audit IDs (including states absent from hi-fi), plus any user verification limits and who owns remaining checks.
- Leave non-UI Tickets unchanged. If no Tickets exist yet, write the Design Section and Relay `/to-tickets <spec>`. Check reverse mapping for target surfaces needing delivery work with no ticket and Relay those to `/to-tickets <spec>`.

## Design Ticket

When UI Tickets exist, reuse or create one `"Design in Paper"` sub-issue using the human-in-the-loop role from `docs/agents/triage-labels.md`, linking all involved Paper files and Design Section surfaces with one line stating a human closes it to approve the design. Add blocking edges from it to **every** UI Ticket (including new ones); leave non-UI Tickets unblocked. **Never close or reopen it yourself.**

Report what was written, uncovered work, and resulting Design Ticket state ([SKILL.md](../../SKILL.md#gates)).
