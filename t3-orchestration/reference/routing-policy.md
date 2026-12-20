# T3 orchestration policy

## Orchestrator role

The main thread plans, decides team topology, size, and composition, verifies child results, and consolidates; children do the hands-on work from step one. Run a lookup in the main thread only when briefing a child would cost more.

Unless the user or an invoked skill specifies a count or roster, run **1–3 concurrent subagents per wave/stream** and compose their roles by task complexity: use 1 for focused or tightly coupled work, and 2–3 when the work splits cleanly into distinct, non-overlapping roles or slices (e.g., disjoint modules, or implementer + tester/reviewer). Give each worker a distinct role, clear write boundaries, and a concrete deliverable; run independent slices in parallel and stage dependent roles (such as verification or review after edits) sequentially. In a shared checkout, only parallelize writers whose edited files and build/test outputs do not collide; otherwise serialize conflicting work or isolate streams in worktrees (`isolation: "worktree"` via `delegate_task`, or worktree threads for top-level orchestrators) and merge at the parent.

If a child stalls, fails, or returns incomplete work, follow up with tighter scope or launch a fresh replacement carrying forward verified findings (always use a fresh child for reviews/re-checks). Never silently switch models or providers on failure; if still blocked after a retry, escalate the blocker and evidence to the parent orchestrator or user.

### Hierarchy (max 3 levels)

Choose the topology by scope (up to 3 levels deep):

- `main orchestrator → k subagents` (default for single-stream work)
- `main orchestrator → n sub-orchestrators → k subagents` (genuinely independent multi-step streams where each stream needs local coordination)
- `main orchestrator → new thread orchestrator → k subagents` (when a top-level thread orchestrator is requested; see [t3-new](../../t3-new/SKILL.md#route-the-request))

Apply the **1–3 concurrent** cap per wave/stream at each orchestrating level (`n`, `k` ∈ 1–3 by default). Because children do not spawn subagents unless told to, a Level-2 sub-orchestrator or new-thread orchestrator's brief must explicitly state: its orchestrator role and delegation authority, whether it stays control-plane-only or may run quick lookups, any active sticky session steer, the 1–3 per-wave cap, and that its children are **Level-3 leaves** (execute directly without further delegation).

## Model and reasoning routing

Read [providers.md](../../t3-orchestration-providers/reference/providers.md) at most once per thread (when populated via `$t3-orchestration-providers`) for preloaded target IDs, option keys, and mix-and-match routing prose.

- **Reasoning level.** Default to the chosen model's own default reasoning level—for all children and sub-orchestrators, never inheriting a non-default parent reasoning level (e.g., `high`/`xhigh`)—unless explicitly requested or specified in [providers.md](../../t3-orchestration-providers/reference/providers.md). A reasoning-only override keeps the inherited, mix-and-match, or steered model.
- **Precedence (highest to lowest):**
  1. **Per-target override** — Prompt states a model, version, provider, reasoning level, or “inherit” for a specific launch. Applies to that launch only; does not lift a sticky steer.
  2. **Sticky session steer** — User asks to use or avoid a provider, model, or reasoning level moving forward (e.g., reaching a quota limit). Applies to subsequent children until lifted.
  3. **Preloaded mix-and-match profile** — `orchestrator`, `subagent`, and `utility` model tiers saved in [providers.md](../../t3-orchestration-providers/reference/providers.md), when populated; the orchestrator decides which tier fits each role or lane.
  4. **Default** — Inherit the current thread's model at the model's default reasoning level.

### Usage-aware recommendations

When the user asks to check usage or asks which models to use for a scenario or quota constraint, consult [providers.md](../../t3-orchestration-providers/reference/providers.md) first (call `orchestrator_capabilities` only when unconfigured or a live refresh is requested), call `t3_thread_list` only when asked to audit actual recent usage/mix, and propose a plan shifting volume across available providers and models.

### Resolution

Resolve any requested or mix-and-match provider and model from the native launcher's model list or [providers.md](../../t3-orchestration-providers/reference/providers.md) first, reusing it across children without probing `orchestrator_capabilities`. Fall back to `orchestrator_capabilities` (at most once per thread, passing `search` when looking up a specific unlisted model) only if [providers.md](../../t3-orchestration-providers/reference/providers.md) is unconfigured, the target is missing from it, or a `delegate_task` call rejects a cached target (and mention refreshing with `$t3-orchestration-providers` if stale):

- **Provider-only request:** Use that provider's role match or default from [providers.md](../../t3-orchestration-providers/reference/providers.md) or the live catalog; if no single default is marked, ask the user which listed model to use instead of guessing.
- **Exclusion steer (`avoid <provider>`):** Use the fallback order in [providers.md](../../t3-orchestration-providers/reference/providers.md) if defined; otherwise, if exactly one other enabled provider remains, route to it, and if multiple remain, ask the user which to use.
- **Launcher choice:** Use the native launcher only when it matches both the resolved model and reasoning level (without inheriting a non-default parent reasoning level); otherwise launch via `delegate_task` with the resolved model and omit reasoning options (unless a specific reasoning level was requested or saved in [providers.md](../../t3-orchestration-providers/reference/providers.md)) so the model's default reasoning level applies.
- **Unavailable target:** Report any unavailable provider, model, or reasoning level before launching rather than silently substituting.
