# verify-paper-surfaces

Run an independent 3-axis audit on drawn Paper surfaces (existing + proposed requirements, predecessor/cross-route cohesion, and screenshot-based visual critique), resolve actionable P0/P1 findings in Paper, and delta re-audit until converged.

- **Reads:** open Paper Target(s) and `target → fileId` map, [read-the-ui-system](read-the-ui-system.md) result, existing and proposed requirements (Spec, Sketch Brief, Requirements Inventory, state/transition docs), and any drawn or predecessor surface evidence already in context
- **May change:** Paper pages, Component Frames, and Screen Artboards in the open destination Paper Target(s) via [draw](draw.md)
- **Gate:** governed by the calling Job in [SKILL.md](../../SKILL.md#gates)

## Comparator set and viewports

Name the comparator set and required viewport matrix (from the Paper Manifest or Spec; cover every configured viewport on vital flows) before auditing:

- **In-system extensions:** map each modified existing screen 1:1 to its open predecessor canonical artboard and Requirements Inventory / code entry point. If `docs/agents/paper.md` omits the prior link, flag Set-up per [open-paper-file](open-paper-file.md) and mark the screen `Pending Evidence` per [check-agreement](check-agreement.md#labels).
- **Approved redesigns or rebrands:** trace retained behavior in Axis 1 and evaluate visual cohesion against the chosen target direction.
- **Adjacent and shared comparators:** canonical design tokens and brand assets (logos, typography, radii, focus rings); 1–2 directly adjacent canonical pages in the same section or journey for net-new screens; and downstream consumers of a shared Component Family when its anatomy or tokens change.

## Structural read

Run [read-paper-surfaces](read-paper-surfaces.md) only for in-scope batches and comparators not already in working context, reading comparator `get_jsx` or `get_computed_styles` only where drift is suspected. Defer `get_screenshot` to the visual auditor below.

## 3-axis independent audit

Dispatch independent read-only auditor subagent(s) separate from any drawing turn (or run inline when no subagent tool is available), passing the resolved `target → fileId` map, exact batch/comparator locators, and token snapshot in each brief. On small single-batch scopes, one read-only auditor can cover all 3 axes; on multi-batch scopes, split one structural/requirements auditor (Axis 1 + file-wide page-tree and cross-route checks) from one visual auditor per batch (combining Axis 2 visual checks with Axis 3 critique so each artboard is shot once):

- **Axis 1 — Requirements, state/transition & structural coverage:** compose [map-redesign-coverage](map-redesign-coverage.md#establish-both-sides) and [check-agreement](check-agreement.md) (`## Rows`, `## Axes`, `## Labels`) across retained Keep requirements, proposed stories, and state/transition docs (covering empty, loading, error, recovery, role/permission, and flow handoff states). Run [map-the-page-tree](map-the-page-tree.md) once (checking `get_basic_info` and touched pages against `docs/agents/paper.md`, falling back to a full scan only when the manifest is missing or stale) and audit cross-route copy/terminology and journey handoffs.
- **Axis 2 — Predecessor & design-system visual cohesion:** check each modified screen against its mapped comparator above — side-by-side `get_screenshot` of predecessor and updated artboards for in-system extensions (where unrequested removal or redesign of shell, navigation, layout, or retained controls is a **`P0` regression**, and missing predecessor screenshots remain `Pending Evidence` per [check-agreement](check-agreement.md#labels)), or the chosen target direction for approved redesigns — plus [check-agreement](check-agreement.md#axes) and [confirm-design-intent](confirm-design-intent.md#establish-the-boundary) on remaining comparators.
- **Axis 3 — Screenshot-based visual & UX critique:** evaluate the same fresh `get_screenshot` captures for each batch and required viewport with explicit persona and use-case context. When the `impeccable` skill is installed, apply its `critique` and visual/accessibility `audit` rubrics; otherwise evaluate information hierarchy, color restraint, progressive disclosure, WCAG contrast and touch targets, responsive intent (clipping, overlap, crowding), and realistic domain/stress data.

Record each finding with **Severity** (`P0` blocker, `P1` significant, `P2` polish), surface reference formatted per [open-paper-file](open-paper-file.md#reference-a-specific-surface), violated axis, owning page/batch, and concrete fix.

## Resolve and delta re-audit

1. **Hold out-of-bounds items** and list them separately: closed Design Tickets ([SKILL.md](../../SKILL.md#gates)), manual page-level `Structure Findings` ([SKILL.md](../../SKILL.md#router)), conflicting shared tokens ([draw](draw.md)), and unresolved business contradictions or Spec-text edits ([Reconcile](../jobs/reconcile.md) / [check-agreement](check-agreement.md#owners)).
2. **Apply actionable `P0` and `P1` fixes** in Paper via [draw](draw.md), bundling `P2` cleanups only on surfaces already touched by a `P0`/`P1` edit. When resolving in parallel, assign at most one writer per page/batch.
3. **Delta re-audit until converged:** on Pass 2+, re-run only the axes whose inputs changed (re-shooting predecessor artboards only for screens with a Pass 1 predecessor finding or edits touching shell, navigation, layout, or retained controls), run a lightweight visual/cohesion check on sibling consumers of modified shared components or tokens, and reuse Pass 1 evidence for unedited nodes per [read-paper-surfaces](read-paper-surfaces.md#reuse).
4. **Convergence criterion:** exit when `0` unresolved `P0` and `0` unresolved `P1` findings remain across all 3 axes (excluding held items), every in-scope visible requirement is `Aligned` or `Close` with screenshot evidence, every modified existing screen in an in-system extension has screenshot-verified predecessor fidelity, and checked sibling surfaces show no new regressions. Cap automatic passes at **3 passes**; if `P0` or `P1` findings remain after pass 3, stop and report the remaining blockers with evidence.

Done when the convergence criterion is met (or the 3-pass cap stops cleanly with blockers reported) and every finding has verified resolution, an explicit hold, or a recorded `P2` disposition.
