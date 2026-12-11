# Full pipeline slice (`me-engineering full`)

The "everything at once" conductor: runs all applicable slices (`design` → `spec` → `build` → `tear` → `verify` → `release`) in order, enforcing **hard subagent/phase boundaries** so later stages never tempt the agent to rush earlier ones.

## Modes & flags

- **Autonomy:**
  - **Checkpoint (default):** pauses for user approval at two natural gates — **(Gate 1)** after Design/Spec is settled (before `build`), and **(Gate 2)** before merging/deploying to production (`release`).
  - **Autonomous / CPO** (when user says `autonomous`, `cpo`, `decide for me`, or `until completion`): applies `docs/agents/product-mandate.md` and the sibling `chief-of-product` skill to settle routine product/UX decisions automatically and runs straight through `verify` to a proof-backed ready PR — pausing **only** on mandate one-way doors (customer data, money, access, external publishing, production release).
- **Track:** `Keeper` by default; pass `prototype` to skip exhaustive live proof and feature-map upkeep.
- **Scope auto-trimming:**
  - Skip `design` automatically for backend-only / infra / non-UI changes.
  - Skip `tear` automatically only when the change does not match [tear.md](tear.md)'s `## When to run` triggers (state why skipped).
  - Run `release` only when the user asks to merge/ship/deploy to production (never silently release).

## Phase isolation rules (anti-premature-completion)

1. **Never run all slices inline in one context window.** Dispatch each slice as its own phase / fresh subagent (using `t3-orchestration` / `delegate_task` or native subagents as appropriate), passing only **context pointers**:
   - `docs/agents/product-mandate.md` and `VERIFICATION.md` paths,
   - active spec/ticket URLs, Paper references, Tear invariant list,
   - worktree/integration branch name,
   - the single slice reference file (`reference/<slice>.md`) to execute.
2. **Enforce binary gate checks between phases.** Read the completed slice's report and verify its exit gate passed before unlocking the next slice. If a gate fails, loop inside that slice rather than advancing.
3. **Model & machine routing (honor explicit user overrides first):**
   - Visual/Paper drawing & visual critique → visual-strong model (e.g. Gemini Neon).
   - Code inventory, Tear tests, TDD build, code review, live verification → code-strong model (e.g. GPT Sol / Codex).
   - Heavy live browser verification, parallel ticket builds, or concurrent reviews/checks when local disk/RAM/CPU is constrained → follow [offload.md](offload.md) to fan out onto a linked remote environment (e.g. `omarchy`) and consolidate results back here.

## Sequence

```text
1. Setup & Scope  ──► Decide active slices, Track (Keeper/Prototype), Autonomy (Checkpoint/CPO)
        │
        ▼ (if UI changes)
2. design         ──► reference/design.md (Paper design-verification or Rendered-UI 3-axis loop)
        │             Gate: 0 P0/P1 across requirements, cohesion, visual critique
        ▼
3. spec           ──► reference/spec.md (mandate + non-regression + Tear invariants + journeys)
                      Gate: Spec published + invariants & journeys captured
        │
        ├── [Gate 1: User approval in Checkpoint mode; auto-continue in CPO mode unless one-way door]
        ▼
4. build          ──► reference/build.md (rebased worktree + tickets + TDD + 2-axis code-review)
        │             Gate: Static checks + unit tests + code-review green
        ▼ (if stateful/concurrent per reference/tear.md)
5. tear           ──► reference/tear.md (real-app Tear simulation, races, PBT, shrunk replays)
        │             Gate: In-scope Tear invariants & deterministic batches green
        ▼
6. verify         ──► reference/verify.md (live verify-* + stress/CLS/PWA + recovery UX + map upkeep)
        │             Gate: Commit-stamped live proof + updated feature map + 0 P0/P1 regressions
        │
        ├── [Gate 2: Explicit user authorization before production merge/deploy]
        ▼ (only if user asked to ship/release)
7. release        ──► reference/release.md (migrations + deploy target + env/templates + prod smoke)
                      Gate: Merged, Deployed, Migrations, and Prod Smoke verified separately
```

## Final report

Return one compact dashboard covering every slice:
- **Slice status table:** `design`, `spec`, `build`, `tear`, `verify`, `release` — each marked `Passed`, `Skipped (reason)`, `Waived by user`, or `Blocked (reason)`.
- **Artifacts produced:** spec/PR links, Paper references, Tear test files & `tpbt1_…` replays (if any), commit-stamped verification proof, updated `verify-*` files.
- **Open gates / remaining items:** any one-way doors, manual/device checks, or `release` awaiting user authorization.
