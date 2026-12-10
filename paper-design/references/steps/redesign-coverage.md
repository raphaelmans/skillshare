# redesign-coverage

Establish the working baseline, confirm visual reach for partial/port designs, choose Paper-first vs code-first for inferred surfaces, and build the dual inventory for brownfield redesigns. Read-only (updates to inventory rows happen only during authorized delivery/Reconcile steps).

## Establish baseline and boundary

1. **Working baseline:** reuse `docs/agents/design-inventory/<area>.md` and its stable IDs when present (re-inspect only rows whose code changed since its recorded revision). Otherwise capture the last known working revision from HEAD, a release, prior commit, or versioned audit (or mark affected behavior `Pending Evidence` if unrecoverable). For a brand-new flow, identify new requirements and baseline the existing hosts/contracts it touches. Existing defects and incidental styling carry no product authority.
2. **Trace every affected flow & host:** record observable role-specific acceptance criteria (entry point, eligible role, action, outcome, visibility, recovery/return, side effects), including states absent from Paper. For shared controls, trace every host's entry, supported actions, and return behavior (e.g. focus/filters) and carry host-specific findings into scoping and handoffs.
3. **Clarify visual boundary once:** if a partial design leaves visual reach ambiguous, ask **one** concrete question naming the actual hosts/surfaces with a recommended scope before planning or extending inferred designs. Once settled by request, Spec, or answer, extend visual treatment strictly within that boundary (preserve out-of-scope hosts). For cross-feature consistency, follow changed business rules through shared selectors *and* independent implementations, stopping where another feature's semantics differ (e.g. shared primitive used for a different domain meaning). Record which surfaces were supplied vs inferred.

## Paper-first vs code-first & deferred drift

Follow the user's explicit order. Otherwise:
- **Paper first:** when materially different layouts/interactions are plausible and costly to reverse — draw competing compositions in the actual host at the required viewport for review before implementation. Supplied designs remain authoritative.
- **Code first:** when the inferred surface follows predictably from the supplied design + established product patterns and implementation is requested. Carry source design links, baseline criteria, and inventory instructions into the Relay.
- **Drift lifecycle:** starts as *planned code-first*. Only after the [delivery check](check-agreement.md#retained-behavior-at-delivery) confirms reachability on the integrated revision does it become **Implemented — Paper sync pending** (recording revision, entry point, owning/destination Paper Target, and exact difference). Store in `docs/agents/design-inventory/<area>.md` (else coverage record, separate `## Paper sync pending` section of `docs/agents/paper.md`, or Design Section/handover). Implementation may finish while open; visual parity stays pending until synced via Reconcile.

## Dual inventory (brownfield redesign)

For large redesigns, work by module/journey and include the shared shell once:
1. Walk all relevant target Paper files (including paginated results) to inventory Screen Artboards (scenario + viewport), Component Families (material states), and embedded shared shell/navigation. Partial scans leave `Pending Evidence`.
2. Join baseline requirements and target surfaces so each item tracks: **Requirement/surface | Baseline & source decision | Target Paper surface/gap | Code entry point & revision | Work, owner ticket & dependencies**. Use human names + surface links ([open-paper-file](open-paper-file.md#reference-a-specific-surface)), or proposed target/owner page/name for missing nodes.
3. Dispositions:
   - **Retained visible behavior missing from Paper:** add smallest screen/component/state to drawing plan (or code-first row if agreed). Missing controls never retire a capability without an explicit decision.
   - **New composition/rebrand missing from code:** assign implementation work to actual entry points; give every shared layout/nav/token change **one owner** with real blocking edges to consumers.
   - **Nonvisual rule:** carry into Spec/acceptance criteria with code evidence; needs a Paper state only when it has a visible consequence.
   - **Paper-only action** implying new permissions/costs/persistence needs product evidence; isolate unresolved decisions to affected items while independent batches proceed.
4. **Whole-scope readiness:** requires every in-scope port to have an owner ticket, direct reference links (or supplied design + inventory row for code-first), retained criteria, and dependency edges. An uncovered shared component blocks whole-scope readiness; report partial ready frontiers separately.
