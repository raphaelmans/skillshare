---
name: me-engineering
description: "Personal end-to-end engineering playbook router: run one slice (design, spec, build, tear, verify, release, offload), check for what is lacking, or full for the phase-gated pipeline."
argument-hint: "[check|design|spec|build|tear|verify|release|offload|full] [target]"
disable-model-invocation: true
---

# Personal Engineering Playbook

Composable engineering slices backed by one phase-gated `full` conductor. Composes your installed skills (`paper-design`, `to-spec`, `to-tickets`, `plan-with-verification`, `tear`, `implement-spec`, `tdd`, `code-review`, `impeccable`, `maintain-verification-skill`, `chief-of-product`, `t3-orchestration`, `t3-orchestrator-mode`, `t3-new`, `dev-ram-review`, and any project `verify-*` skill) without duplicating their internals.

## Core invariants

- **Ground truth comes from shipped code, verification artifacts, and the product mandate** — never stale design links or assumptions.
- **Keep each slice's boundary honest.** `spec` stops before coding; `build` stops before claiming live proof; `release` separates **Merged** from **Live in Production**.
- **Single source of truth.** Load only the slice reference needed for this run; defer to sibling skills for their mechanics.

## Setup

Run once before executing any slice:

1. **Required Tear preflight (hard gate):**
   - Verify both the `tear` CLI (`command -v tear` or `node_modules/.bin/tear`) and the `tear` skill (already loaded in the harness skill catalog, sibling `../tear/SKILL.md`, `.skillshare/skills/tear/SKILL.md`, `.agents/skills/tear/SKILL.md`, `.claude/skills/tear/SKILL.md`, or `node_modules/@anomaly/tear/skills/tear/SKILL.md`) are available.
   - If either is missing:
     - On read-only `check` or no-arg menu: continue read-only and report **`Tear not installed`** as the top prerequisite gap.
     - On any execution slice unless explicitly waived (`skip tear`): read [reference/tear.md](reference/tear.md) (`## Install`) and **hard-stop immediately**, asking the user to install Tear first (do not auto-install).
2. **Detect repo truth (read what exists; never stall on missing optional files):**
   - Mandate & scope: `docs/agents/product-mandate.md`, `mvp.md`
   - Verification & deploy: `VERIFICATION.md`, `DEPLOYMENT.md`, project `verify-*` skill (e.g. `.skillshare/skills/verify-*/SKILL.md`, `.claude/skills/verify-*/SKILL.md`, `.agents/skills/verify-*/SKILL.md`)
   - Design & tracker: `docs/agents/paper.md`, `docs/agents/issue-tracker.md` (if missing, fall back to `VERIFICATION.md` or the git remote's CLI such as `gh` / `glab` and report the fallback)
3. **Resolve defaults (unless overridden in the prompt):**
   - **Track:** `Keeper` (regression-free + live proof) unless the user says `prototype`.
   - **Autonomy:** `Checkpoint` (pause after Design/Spec approval and before production merge/deploy) unless the user says `autonomous`, `cpo`, `decide for me`, or `until completion`.
4. **Route** using the Commands table below.

## Commands

| Command | Phase | Purpose | Reference |
| --- | --- | --- | --- |
| *(no arg)* | Menu | Context-aware recommendation from repo signals; suggests 2–3 next commands without auto-running | [reference/routing.md](reference/routing.md) |
| `check [target]` | Audit | Read-only analysis of the conversation so far: which slice gates it skipped or left unproven, which asks went unanswered, and the slice to run next | [reference/check.md](reference/check.md) |
| `design [target]` | Design | Paper design-verification loop or rendered-UI 3-axis convergence audit (requirements, cohesion, visual critique) | [reference/design.md](reference/design.md) |
| `spec [target]` | Plan | Mandate-aligned spec with preserved non-regressions, Tear invariants/scenarios, and verification journeys | [reference/spec.md](reference/spec.md) |
| `build [spec]` | Build | Rebased worktree, vertical tickets, TDD, static/unit gates, and 2-axis code review | [reference/build.md](reference/build.md) |
| `tear [target]` | Simulate | Real-app deterministic simulation, concurrency races, and PBT via Tear with shrunk `tpbt1_…` replays | [reference/tear.md](reference/tear.md) |
| `verify [target]` | Prove | Live `verify-*` journeys, reload/recovery UX, stress/layout/PWA checks, visual sanity, and same-PR feature-map upkeep | [reference/verify.md](reference/verify.md) |
| `release [target]` | Ship | Production reality check: migrations, deploy target, env/secrets/templates, and live seed-login smoke check | [reference/release.md](reference/release.md) |
| `offload [target]` | Productivity | Offload heavy or concurrent slices/waves to remote threads/delegates when locally resource-limited (keeping the main thread local) | [reference/offload.md](reference/offload.md) |
| `full [target]` | End-to-end | Phase-gated conductor running all applicable slices across fresh subagent boundaries | [reference/full.md](reference/full.md) |

## Routing

- **No argument:** read [reference/routing.md](reference/routing.md) and present the context-aware menu; never auto-run a command.
- **Explicit slice (`check`, `design`, `spec`, `build`, `tear`, `verify`, `release`, `offload`, `full`):** load only that slice's reference file and execute it through its exit gate.
- **Aliases:** `gaps`, `audit`, `status`, `what's missing` → `check`; `all`, `deliver`, `ship-keeper`, `e2e` → `full`; `ui-audit`, `design-loop` → `design`; `implement` → `build`; `sim`, `mbt`, `races` → `tear`; `prove`, `qa` → `verify`; `deploy`, `prod` → `release`; `productivity`, `remote`, `parallel`, `scale-out`, `burst`, `ram` → `offload`.
- **Natural-language request without a slice name:** pick the single matching slice and state which slice you loaded; ask once if two slices with different write scopes both fit.
- **Explicit waivers:** honor user waivers (e.g. `prototype`, `skip design`, `skip tear`, `no rerun verification`, `spec only`) and list every waived check explicitly in the final report.
- **Loading sibling skills:** when a slice calls any sibling skill that the harness cannot invoke directly, read its `<skill-name>/SKILL.md` (or the `tear` path resolved in Setup) and follow its steps faithfully.
