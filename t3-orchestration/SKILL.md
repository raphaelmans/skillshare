---
name: t3-orchestration
description: Orchestrate T3 Code subagents, choose orchestrator/subagent models and reasoning effort, and steer routing around provider usage limits (not for human handover notes).
---

# T3 orchestration

## When to orchestrate

Launch subagents when the user delegates execution of named work or asks for subagents or an orchestrator—not for human handover notes, policy discussion, or naming a person to take over.

## Orchestrator role

The main thread plans, verifies child results, and consolidates; children do the hands-on work from step one. Run a lookup in the main thread only when briefing a child would cost more. Assign one child per independent task and run up to 5 in parallel unless the user specifies otherwise.

## Model and effort routing

- **Orchestrator.** Default to the latest **Neon** at `high` effort when launching or configuring an orchestrator thread.
- **Effort cap.** Cap all default and escalated reasoning effort at `high`—and cap **Fable** at `medium`—unless the user explicitly requests higher.
- **Precedence (highest to lowest):**
  1. **Per-child override** — User names a model, version, effort, or “match the main thread” for a child. Applies to that child only; does not lift a sticky steer.
  2. **Sticky session steer** — User asks to use or avoid a provider/model moving forward (e.g., reaching a quota limit). Applies to all subsequent children until lifted, mapping each task through the Tier × Provider table while keeping its effort.
  3. **Per-child provider request** — User names a provider for one child. Routes through the Tier × Provider table (or **Standard · `medium`** if no task tier fits).
  4. **Default routing** — Pick the matching row below. Start at the lowest tier that fits; escalate one tier (or raise effort) only when blocked after an evidence-backed attempt or when scope/risk spans subsystems, passing prior findings forward.
- **Image generation.** When a child generates images, use the latest **Astra** with ChatGPT's native image generation, returning 3 variations per batch unless told otherwise.

### Tier × Provider

All family names resolve to the latest available model in that family.

| Tier | Gemini (`antigravity`) | OpenAI (`codex`) | Claude (`claudeAgent`) |
| --- | --- | --- | --- |
| **Light** | Hydrogen | Luna | Haiku |
| **Standard** | Carbon / Neon | Sol | Sonnet / Opus |
| **Heavy** | Neon | Astra | Fable |

### Default task routing

| Role / task | Use for | Tier & effort | Default provider (note) |
| --- | --- | --- | --- |
| `quick` / `verifier` | Mechanical edits, merges, ops sweeps, finding/repro checks | Light · `low` | Gemini (Hydrogen) |
| `explorer` / `librarian` | Quick codebase scans, external docs & source checks | Light · `low`–`medium` | Gemini (Hydrogen); deep audits use Codex (Sol · `high`) |
| `writing` | Docs, skills, ADRs, playbooks, KB capture | Standard · `low` | Gemini (Carbon) |
| `implementation` / `visual` | Feature work, bug fixes, UI styling, Paper sketches | Standard · `medium` | Gemini (Neon); heavy Paper flows can escalate to Claude (Opus) |
| `reviewer` | Code, PR, standards, and spec review | Standard · `medium` | Gemini (Neon); security/arch escalates to Heavy (Astra · `high` or Fable · `medium`) |
| `qa` | Tests, browser journeys, live acceptance | Standard · `medium` | Codex (Sol); multi-journey E2E uses `high` |
| `planner` | Specs, architecture plans, ticket breakdown | Heavy · `high` | Gemini (Neon); high-ambiguity plans escalate to Claude (Fable · `medium`) |
| `deep-high` | Hard debugging, cross-boundary contracts, unresolved trade-offs | Heavy · `high` | Codex (Astra) |

### Usage-aware recommendations

When the user asks to check usage or asks which models to use for a scenario or quota constraint, reuse the known provider catalog (call `orchestrator_capabilities` only if enabled providers aren't yet known), call `t3_thread_list` only when asked to audit actual recent usage/mix, and propose a per-role plan using the Tier × Provider table to shift volume off constrained providers.

### Resolution

Resolve family names dynamically via the native launcher's model list or `orchestrator_capabilities` and reuse that catalog across children. Inherit when both model and effort match the parent; report any unavailable model or effort before launching.
