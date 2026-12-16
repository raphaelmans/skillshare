---
name: me-design
description: Tool-agnostic UI design workflow (no Paper/Figma needed): code requirements inventory, redesign scope sizing, UI system/brand audits, read-only rendered UI review, and live browser verification with bounded code fixes.
argument-hint: "[inventory|size-up|review|verification] [target]"
---

# Me Design

Tool-agnostic UI design core operating directly on your codebase, rendered app, and optional issue tracker (`docs/agents/issue-tracker.md`, configured by `/setup-matt-pocock-skills`) — requiring no external canvas tool and writing no standalone design files into the repository. Canvas adapters (such as `paper-design`) compose this core and may override Axis 2, verdict labels, and validator mode.

Route each message to one **Job** below. Run `python3 <skill-dir>/scripts/design_validate.py` (`inventory`, `detect-tools`, `verify-check`; `inventory` and `verify-check` accept `-` for stdin) to enforce inventories, tool/browser discovery, and verification verdicts mechanically.

## Router

| Request | Job |
| --- | --- |
| Record existing business requirements from code | [Inventory](#inventory) |
| Classify redesign scope, gaps, and sequence (read-only) | [Size-up](#size-up) |
| Read-only rendered UI audit (behavior, cohesion, visual quality) | [Review](#review) |
| Live browser verification + `impeccable` + requirements + bounded P0/P1 code fixes | [Verification](#verification) |

Aliases: `reqs`/`requirements`→Inventory; `scope`→Size-up; `audit`/`ui-audit`/`rendered-review`→Review; `verify`/`verify-ui`/`delivery-verification`/`design-loop`→Verification.

Routing rules:
- **Diagnostic vs fixes:** findings-only / audit / "don't edit" → `Review`; live verification / polish / authorized fix loop → `Verification`.
- **External canvas tool:** if the user explicitly asks to draw, sync, or parity-check against a canvas file (e.g. a Paper link), route through that tool's adapter (e.g. `paper-design`). Existing canvas links alone do not activate canvas work for code-first requests.
- **Disambiguation:** extracting existing code behavior → `Inventory`; scoping a redesign or Spec → `Size-up`. If two Jobs fit, prefer the narrower read-only Job or ask once naming both.

## Core Rules

### UI system & brand assets

- Audit each workspace independently (no cross-workspace extrapolation).
- `Configured` reuse order: domain wrappers → installed primitives → compositions → approved registry/custom (unconfigured shadcn is optional/never evidence).
- Resolve canonical brand logo/mark verbatim from repo asset paths (`Pending Evidence` + ask if absent — never invent from prose).
- Split authority: Spec owns behavior in spec-driven work; in redesigns, retained requirements + explicit decisions own behavior while the design system owns visuals/tokens.

### Redesign coverage

- **Baseline & boundary:** reuse `R-<n>` requirements inventory IDs from the Spec/tracker issue or conversation (else inspect the last working revision; existing bugs carry no authority). Trace role-specific criteria (entry, role, action, outcome, visibility, empty/error/recovery, side effects) across every host for shared controls. Clarify ambiguous partial-design visual reach once naming hosts with a recommendation; follow rule changes through shared selectors and independent implementations, stopping where semantics differ.
- **Design-first vs code-first:** default design-first when competing layouts are costly to reverse; code-first when predictable and implementation is requested. Missing controls never retire a capability; uncovered shared components block whole-scope readiness (report partial ready frontiers).
- **Retained delivery check:** compare baseline vs delivery/integrated revision across real navigation, roles, actions, and side effects; regressions block completion until repaired and rechecked; keep behavior vs composition findings separate.

## Jobs

### Inventory
Read-only on code (no Spec or Gate required). Fix boundary (ask once if unclear) + revision; walk every entry point, role, state, recovery path, and side effect (following shared components into in-boundary hosts); produce the Requirements Inventory table (`ID | Requirement | Kind | Evidence | Status`, plus unscanned parts and open questions) and validate it via `python3 <skill-dir>/scripts/design_validate.py inventory -`. Return the inventory in chat, or post/update it on an explicitly referenced Spec/tracker issue via `docs/agents/issue-tracker.md`. Keep `R-<n>` IDs stable; start `Status` as `Keep` (only explicit user decision sets `Change`/`Retire`; removed code → `Absent at <revision>`; code defects → `Open questions`). Offer `Size-up` or `Review` without starting either.

### Size-up
Read-only scope report for a Ready Spec (open issue with Problem Statement, Solution, User Stories), chosen direction, or redesign boundary. Classify upward: **Surface Change → User Flow → User Journey → Product Overhaul**. Lead with open decisions (+ recommendations), separate confirmed / assumed / blocking gaps / enhancements, show Coverage/Impact table (mapping `R-<n>` Visible vs Nonvisual IDs across hosts), sequence (foundations → primary → edge; shared components before screens), and retained-behavior risks. Offer the next action without starting edits.

### Review
Strictly read-only live UI audit (writes no code, tracker edits, or new toggles).
1. **Setup & capture:** run `python3 <skill-dir>/scripts/design_validate.py detect-tools . --json`, load Spec/ticket/inventory requirements (if any), and connect to a supplied live URL or start the app cleanly from repo scripts/project verification guidance (stop any started server before reporting). Capture real browser screenshots across Surface × State × Viewport (responsive web: `1440`, `768`, `390`, plus narrow `320px` / `200%` text where applicable; prefer authorized `preview_*`, else `detect-tools` browsers — even when Playwright is absent from `package.json`; never substitute Vitest/Jest/jsdom/lint/static) and batch `<impeccable-cli> detect --json` per viewport. If browser QA is user-retained or unreachable, stop and report **`Pending Evidence (Browser Unverified)`**.
2. **3-axis independent audit** (read-only auditor(s)):
   - **Axis 1 (Behavior & Requirements):** verify retained `Keep` rows, Spec stories, roles, navigation, recovery, empty/error states, and privacy/redaction rules on the rendered app.
   - **Axis 2 (Visual Cohesion & Stress):** check adjacent-step cohesion, design tokens, terminology, canonical brand logo/mark fidelity (`P0` if wrong/substituted), primary-action space, realistic extreme data (`break-ui` when installed), and cold-load/post-interaction layout shift (`fix-layout-shift` in audit mode when installed).
   - **Axis 3 (`impeccable` Live Critique & Audit):** read `detect-tools`'s `critique_rubric` + `audit_md` (or `audit_native_md`) directly with batched `detect` JSON and score all rubric dimensions + WCAG AA contrast, `>=44px` targets, clipping, overflow, and keyboard focus; if unavailable, log `impeccable: unavailable (<checked_paths>)` and run fallback critique.
   - Cite `file:line` (`code_ref`), viewport, screenshot path, and concrete fix for every finding.
3. **Validate & report:** validate final JSON via `python3 <skill-dir>/scripts/design_validate.py verify-check -` (`mode: "rendered-review"`). Report verdict (**`UI Review Checked (Rendered Screenshots Verified)`** or **`Pending Evidence (Browser Unverified)`**), ranked `P0`/`P1`/`P2` findings, verified surface matrix, `impeccable` provenance + rubric scores, and coverage gaps. Offer [Verification](#verification) to fix `P0`/`P1` findings.

### Verification
Post-implementation live browser verification + `impeccable` + rendered requirements audit + bounded P0/P1 **code-only** fix loop (explicit request authorizes code fixes).
1. **Setup & single-session capture:** run Step 1 of [Review](#review) (if browser QA is user-retained or unreachable, stop and report **`Pending Evidence (Not Design Verified)`**).
2. **3-axis independent audit** (read-only auditor(s) separate from code writers): run Step 2 of [Review](#review).
3. **Fix & delta re-verify (max 3 passes):** read `craft_floor` (when available), fix `P0`/`P1` code defects, reload/re-shoot touched views (plus siblings if shared shell/tokens changed), run full automated suite (`typecheck`, `lint`, tests) once at convergence, stop local server, and validate final JSON via `python3 <skill-dir>/scripts/design_validate.py verify-check -` (`mode: "rendered"` — requiring canonical verdict, real browser `evidence_sources`, `live_screenshot` + `code_ref` on rows, `impeccable_provenance` + `impeccable_scores` when loaded, `0` P0/P1, and `automated_checks_passed: true`).
4. **Ends with:** **`Design Verified (CONVERGED)`**, **`Blocked (Open P0/P1)`**, or **`Pending Evidence (Not Design Verified)`**, git SHA, URL, pass-by-pass table (Axes 1–3), verified surface matrix (`file:line`, screenshot path), `impeccable` provenance + rubric scores, automated checks, and `P2` items.
