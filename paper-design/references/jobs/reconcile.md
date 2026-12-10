# Reconcile

Resolve disagreements between a Spec and Paper (per Drift Item), or sync an implemented code-first inventory row back to Paper. Never modifies code; applies edits only after **Reconcile Approval**.

## Path A: Code-to-Paper inventory sync

For an `Implemented — Paper sync pending` row (works post-delivery or on closed/spec-free ports):
1. [open-paper-file](../steps/open-paper-file.md) using the recorded Paper Target (never the active page). Read the inventory row, inspect current code at the named entry point, and check the originating reference + accepted behavior.
2. Show the Reconcile Plan naming the inferred surface, resolved destination Paper Target + verified owner page, and the single inventory row update (resolve conflicts with approved designs/decisions first).
3. After Reconcile Approval: [draw](../steps/draw.md) the surface, compare resulting nodes with implemented behavior and composition, and resolve **only that same inventory row** with real links (preserve `Pending Evidence` for unverified axes; keep any closed Spec closed, limiting bookkeeping to that row if its Design Section is the inventory).

## Path B: Spec ↔ Paper reconciliation

1. [open-paper-file](../steps/open-paper-file.md), [find-the-spec](../steps/find-the-spec.md) (open Ready Spec; plus [redesign-coverage](../steps/redesign-coverage.md) for redesigns), [read-the-ui-system](../steps/read-the-ui-system.md), [assess-design-scope](../steps/assess-design-scope.md).
2. [read-paper-surfaces](../steps/read-paper-surfaces.md) (reuse unchanged Compare evidence) + [check-agreement](../steps/check-agreement.md) between Spec and Paper.
3. **Classify each Drift Item independently** (one run may mix directions):
   - **Spec to Paper:** Spec story/rule/decision missing, stale, or contradicted in Paper.
   - **Paper-to-Spec candidate:** intentional Paper composition/behavior absent from Spec (proposal until approved).
   - **Unresolved:** explicit conflict, unclear provenance, or unbacked business change → ask user.
   - **Aligned:** equivalent; leave alone.
   *(In redesigns, confirmed existing requirements inform Spec + missing Paper states; target owns new visuals. Trace changed rules through shared selectors AND independent implementations, assigning shared fixes to one owner while preserving distinct semantics of unrelated consumers.)*
4. **Show one Reconcile Plan** listing each Drift Item (evidence, direction, exact nodes/Spec text, dependency order, owner + consumers for shared changes, Page Ownership Plan) with **each edit boundary named separately**:
   - Paper edits (per destination Paper Target)
   - Spec text edits
   - Inventory / tracker edits (coverage rows, Design Section, UI ticket criteria/links, Design Ticket)
   If editing a signed-off design, name affected surfaces and ask user to reopen its closed Design Ticket first. Hold unresolved items/dependents while independent batches proceed. Wait for **Reconcile Approval**.
5. **Apply:** `draw` Spec-to-Paper items (components before screens); edit exact approved Spec text (rerun `assess-design-scope` if stories changed); run [link-design](../steps/link-design.md) only for listed tracker edits; rerun affected agreement rows replacing proposed surfaces with real links.

## Ends with

Report aligned, applied, deferred, and unresolved items (separating missing delivery tickets from completed Paper edits). Follow-ups: unticketed delivery work → `/to-tickets <spec>` then Plan; lagging code → Build.
