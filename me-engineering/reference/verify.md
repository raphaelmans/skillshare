# Verify slice (`me-engineering verify`)

Prove that the built app actually works and stayed regression-free on real rendered surfaces — then update the project's verification map in the same cycle so it never rots behind shipped behavior.

## Steps

1. **Preflight & resource routing:**
   - Inspect `VERIFICATION.md` and locate the project-local `verify-*` skill (e.g. `.skillshare/skills/verify-*/`, `.claude/skills/verify-*/`, `.agents/skills/verify-*/`).
   - Check local disk/RAM/runtime preflight (for example, `VERIFICATION.md`'s minimum free-space threshold or Docker/browser health). If the local machine is constrained and a linked remote environment (e.g. `omarchy`) is available, follow [offload.md](offload.md) to push the branch and run heavy live browser verification remotely instead of skipping live checks.
   - **Companion & browser discipline:** if a default shared DB companion reports migration history drift, leave it untouched and provision **one** isolated disposable `--test` companion. Drive live feature checks **serially** against that single companion and close idle browser sessions between feature groups to avoid memory creep.
2. **Run live journeys (routine + regression + recovery UX):**
   - Follow the project's `verify-*` skill and `VERIFICATION.md` proof protocol on the actual built/rendered app.
   - Exercise:
     - **Every journey named in the spec / Keeper tickets** across all affected personas (including cross-persona handoffs where Persona A acts and Persona B sees the result).
     - **Affected regression journeys** from the feature map and every downstream consumer of any touched shared component.
     - **Live UX edge cases** (cold URL entry, reload/resume, empty/last-item states, role/access UX, and user-visible error/recovery screens; concurrency, retry, and network-fault races belong in `$me-engineering tear`).
     - **Responsive & mandate quality checklists** as applicable: desktop + mobile (`~390px`), narrow/stress (`320px`, `200%` text zoom, long content, dense lists), layout-shift (`fix-layout-shift`), UI stress (`break` / ordering stress checklist), and PWA/offline checklist.
     - **Visual sanity check** on changed screens (never relying on `0` static detector hits alone; invoke `$me-engineering design` Rendered-UI mode if visual defects appear).
3. **Fix & re-verify loop:**
   - Any failing journey, visual overlap, layout shift, or broken state transition is fixed on the branch and **re-run end-to-end on the rebuilt app** (re-verify only passing unaffected journeys if scope is strictly isolated; always re-verify every failed or touched path).
4. **Same-PR verification skill upkeep (prevent same-URL drift):**
   - Whenever user-visible behavior, copy, states, selectors, or entry points changed — **even on an existing URL that route-coverage tests would pass** — update the affected `verify-*` feature-map files in the same PR.
   - For release-wide audits or suspected multi-feature drift, run the sibling `maintain-verification-skill` (parallel source wave + full live pass).
5. **Clean teardown & commit-stamped proof:**
   - Tear down browser sessions, the verification dev server, and any disposable `--test` companion cleanly before finishing so no orphaned containers or ports linger.
   - Record the commit SHA, executed journeys, viewports/personas tested, pass/fail counts, updated feature-map files, and any explicitly unrun physical-device / external-provider checks on the PR or spec issue.

## Exit gate

- Every in-scope Keeper journey, affected regression journey, and live UX edge case passes on the current commit SHA.
- Project `verify-*` feature map updated in the same PR for any changed user-visible behavior.
- Zero open `P0`/`P1` defects; any remaining manual/device checks explicitly listed (never hidden).
- Offer `$me-engineering release <target>` when the user wants to ship to production.
