# Design slice (`me-engineering design`)

Converge UI surfaces — either in Paper (pre-spec) or on rendered UI (post-build / UI hotfix) — across three axes until zero blocking (`P0`/`P1`) defects remain.

## Choose mode

- **Paper mode:** the target is Paper artboards/pages (or `docs/agents/paper.md` exists and the user asks to design/verify screens before implementation).
- **Rendered-UI mode:** the target is a live route, component, or UI hotfix (including repos without Paper).

If both apply (rendered code drifted from Paper), run Rendered-UI mode first to fix live UX, then offer `$paper-design reconcile` to sync Paper.

---

## Mode A — Paper surfaces

Delegate directly to the sibling `paper-design` skill so there is one source of truth:

- **Not drawn yet:** run `$paper-design design-verification` (its `Design-verification` job).
- **Already drawn:** run `$paper-design verification` (its `Verification` job).

Enforce these non-negotiable guardrails during the run:

1. **Ground existing requirements in code + verification artifacts**, never superseded Paper files. Include any active statechart/transition docs.
2. **Select explicit comparator surfaces:** canonical Design System / tokens, logos, prior canonical pages in the same section/release, and shared component families.
3. **Use visual screenshot inspection (not static metadata alone)** with independent critic → resolver pairs per page/batch (prefer visual-strong models for drawing/critique and code-strong models for requirements inventory, honoring user model requests).
4. **Vital flows cover 4 viewports** (`desktop`, `tablet landscape`, `tablet portrait`, `mobile ~390px`) unless the repo's design system defines a different set.
5. **Re-audit sibling surfaces** touched by shared token/component fixes before declaring convergence.

---

## Mode B — Rendered UI / Hotfixes

Run an independent 3-axis convergence loop against live rendered screenshots:

### Pass structure (repeat until converged; typically 2–3 passes)

1. **Axis 1 — Requirements & Shared-Component Inventory (code-strong auditor):**
   - Trace every route, role/persona, and **downstream consumer** of any touched shared component (enforce composition over duplicating or breaking sibling flows).
   - Compare shipped code + verification map + active spec/statechart against rendered screens (`Covered / Partial / Missing`), explicitly checking empty, loading, error, permission, and recovery states.
2. **Axis 2 — Cross-Route & Design-System Cohesion (auditor):**
   - Compare against canonical design tokens, logos, typography, chrome, copy, and adjacent routes so fixing one screen does not diverge from sibling flows or approved Paper.
3. **Axis 3 — Visual, Persona & Stress Critique (independent visual/UX reviewer):**
   - If `impeccable` is installed in the project/global targets, run its `critique` + `audit` playbooks on live screenshots; otherwise apply a structured rubric (visual hierarchy, WCAG 2.2 AA contrast & 44px touch targets, progressive disclosure, persona ergonomics, copy clarity, zero overlap/clipping).
   - **Never trust `0` static detector findings alone** — always inspect rendered screenshots at desktop + mobile (`390px`) + narrow/stress (`320px`, `200%` text zoom, long content, dense data). Run `fix-layout-shift` and `break` / UI-stress checks when installed.
4. **Resolve & Re-verify:**
   - Fix all verified `P0`/`P1` findings across the target and every affected shared-component consumer.
   - Capture fresh screenshots and re-audit changed surfaces **and sibling consumers** until Pass N reaches `0` P0/P1.

---

## Exit gate

- Pass-by-pass table showing `P0` / `P1` / `P2` counts converging to `0` P0 and `0` P1.
- Explicit list of inspected comparator surfaces / downstream shared-component consumers.
- Explicit list of residual `P2` notes or deferred items (e.g. Paper sync if code-first).
- Offer the next slice: `$me-engineering spec <target>` (Paper mode) or `$me-engineering verify <target>` (Rendered-UI mode).
