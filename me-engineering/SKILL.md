---
name: me-engineering
description: "Personal end-to-end engineering playbook router: run one slice (design, spec, statechart, build, verify, release), check for what is lacking, or full for the phase-gated pipeline."
argument-hint: "[check|design|spec|statechart|build|verify|release|full] [target]"
disable-model-invocation: true
---

# Personal Engineering Playbook

Composable engineering slices backed by one phase-gated `full` conductor. Composes your installed skills (`paper-design`, `to-spec`, `to-tickets`, `plan-with-verification`, `statechart`, `implement-spec`, `tdd`, `code-review`, `impeccable`, `maintain-verification-skill`, `chief-of-product`, and any project `verify-*` skill) without duplicating their internals.

## Core invariants

- **Ground truth comes from shipped code, verification artifacts, and the product mandate** — never stale design links or assumptions.
- **Keep each slice's boundary honest.** `spec` stops before coding; `build` stops before claiming live proof; `release` separates **Merged** from **Live in Production**.
- **Single source of truth.** Load only the slice reference needed for this run; defer to sibling skills for their mechanics.

## Setup

Run once before executing any slice:

1. **Detect repo truth (read what exists; never stall on missing optional files):**
   - Mandate & scope: `docs/agents/product-mandate.md`, `mvp.md`
   - Verification & deploy: `VERIFICATION.md`, `DEPLOYMENT.md`, project `verify-*` skill (e.g. `.skillshare/skills/verify-*/SKILL.md`, `.claude/skills/verify-*/SKILL.md`, `.agents/skills/verify-*/SKILL.md`)
   - Design & tracker: `docs/agents/paper.md`, `docs/agents/issue-tracker.md` (if missing, fall back to `VERIFICATION.md` or the git remote's CLI such as `gh` / `glab` and report the fallback)
2. **Resolve defaults (unless overridden in the prompt):**
   - **Track:** `Keeper` (regression-free + live proof) unless the user says `prototype`.
   - **Autonomy:** `Checkpoint` (pause after Design/Spec approval and before production merge/deploy) unless the user says `autonomous`, `cpo`, `decide for me`, or `until completion`.
3. **Route** using the Commands table below.

## Commands

| Command | Phase | Purpose | Reference |
| --- | --- | --- | --- |
| *(no arg)* | Menu | Context-aware recommendation from repo signals; suggests 2–3 next commands without auto-running | [reference/routing.md](reference/routing.md) |
| `check [target]` | Audit | Read-only analysis of the conversation so far: which slice gates it skipped or left unproven, which asks went unanswered, and the slice to run next | [reference/check.md](reference/check.md) |
| `design [target]` | Design | Paper design-verification loop or rendered-UI 3-axis convergence audit (requirements, cohesion, visual critique) | [reference/design.md](reference/design.md) |
| `spec [target]` | Plan | Mandate-aligned spec with preserved non-regressions, conditional `/statechart` invariants, and verification journeys | [reference/spec.md](reference/spec.md) |
| `statechart [target]` | Model | TLA+ / TLC statechart check wired into spec acceptance criteria, regression tests, and live walkthrough steps | [reference/statechart.md](reference/statechart.md) |
| `build [spec]` | Build | Rebased worktree, vertical tickets, TDD (including statechart counterexamples), and 2-axis code review | [reference/build.md](reference/build.md) |
| `verify [target]` | Prove | Live `verify-*` journeys, stress/layout/PWA checks, live statechart edge cases, and same-PR feature-map upkeep | [reference/verify.md](reference/verify.md) |
| `release [target]` | Ship | Production reality check: migrations, deploy target, env/secrets/templates, and live seed-login smoke check | [reference/release.md](reference/release.md) |
| `full [target]` | End-to-end | Phase-gated conductor running all applicable slices across fresh subagent boundaries | [reference/full.md](reference/full.md) |

## Routing

- **No argument:** read [reference/routing.md](reference/routing.md) and present the context-aware menu; never auto-run a command.
- **Explicit slice (`check`, `design`, `spec`, `statechart`, `build`, `verify`, `release`, `full`):** load only that slice's reference file and execute it through its exit gate.
- **Aliases:** `gaps`, `audit`, `status`, `what's missing` → `check`; `all`, `deliver`, `ship-keeper`, `e2e` → `full`; `ui-audit`, `design-loop` → `design`; `model`, `transitions` → `statechart`; `implement` → `build`; `prove`, `qa` → `verify`; `deploy`, `prod` → `release`.
- **Natural-language request without a slice name:** pick the single matching slice and state which slice you loaded; ask once if two slices with different write scopes both fit.
- **Explicit waivers:** honor user waivers (e.g. `prototype`, `skip design`, `no rerun verification`, `spec only`) and list every waived check explicitly in the final report.
- **Loading sibling user-invoked skills:** when a slice calls a user-invoked sibling skill (`to-spec`, `to-tickets`, `plan-with-verification`, `statechart`, `implement-spec`, `maintain-verification-skill`), read its `SKILL.md` from the sibling `<skill-name>/SKILL.md` directory next to this skill's root folder (or wherever the harness lists it) if the harness cannot invoke it directly, and follow its steps faithfully.
