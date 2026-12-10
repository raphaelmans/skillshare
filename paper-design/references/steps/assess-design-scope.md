# assess-design-scope

Classify the smallest Design Scope covering the change, surface decisions, and plan owner pages and batches. Read-only; its report is what Scope Approval approves.

## Design Scope ladder (classify upward)

Start lowest and escalate only when user-visible impact requires it:
1. **Surface Change:** localized edit to a screen, Component Family, state, variation, or responsive layout without adding a flow.
2. **User Flow:** ordered user actions/decisions from trigger to outcome within a journey.
3. **User Journey:** end-to-end experience pursuing a distinct goal across one or more flows.
4. **Product Overhaul:** coordinated change across multiple journeys, major product areas, or shared navigation/foundations.

For a redesign, scope from the confirmed boundary + [redesign-coverage](redesign-coverage.md). A discrepancy ticket covers only its own slice.

## Analyze & plan

- Separate confirmed requirements, assumptions, blocking gaps (unresolved behavior, navigation, permissions, data, required states, flow, or composition), and optional enhancements (exclude unless Spec adds them). Distinguish supplied designs, Paper-first drawing work, and code-first inferences. Propose exact Spec-text edits for Spec gaps and name Reconcile to apply them.
- Show an Impact table (Surface Change) or Coverage table (higher scopes) with only applicable columns: story/ID, visual/non-visual, flow/journey, existing vs new, screens/families, states/recovery, dependencies, UI-system reuse, status.
- **Page Ownership Plan:** destination Paper Target ([open-paper-file](open-paper-file.md#resolve-the-write-target)) and canonical owner page per family/artboard per [SKILL.md](../../SKILL.md#page-arrangement). Sketch/Archive pages are sources to copy from, never owners.
- **Sequence:** shared foundations → primary journeys/happy paths → branches/exceptions/edge cases; components before consuming screens.
- **Approved surfaces:** if edits touch a signed-off design, name affected surfaces and ask user to reopen its closed Design Ticket first.
- **Possible drift:** flag existing families, artboards, flows, or viewports that may now be stale; offer Reconcile.

Lead the report with open decisions (each with a recommended answer), size it to scope, and include each workspace's UI-system classification.
