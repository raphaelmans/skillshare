---
name: t3-orchestration-providers
description: Preload T3 Code's live provider and model catalog, pick mix-and-match model routing, and write the shared providers.md reference for t3-orchestration* skills.
disable-model-invocation: true
---

# T3 orchestration providers

```text
$t3-orchestration-providers [optional: refresh | roles | models | notes]
```

Preload the user's chosen T3 Code providers, exact model IDs, option keys, and mix-and-match routing into [providers.md](reference/providers.md) so `t3-orchestration`, `t3-orchestrator-mode`, and `t3-new` can resolve targets without repeatedly querying `orchestrator_capabilities`.

## Procedure

### 1. Load the live catalog and current profile

1. Call `orchestrator_capabilities` (pass `refresh: true` when refreshing or when the user says models changed).
2. Read [providers.md](reference/providers.md) if populated so edits build on existing choices unless the user asks to start fresh.
3. If the user names a model not in the shortlist (check `omittedModels`), call `orchestrator_capabilities` with `search` to verify its exact `providerInstanceId`, `driverKind`, `model` ID, and `options`.

### 2. Choose providers and mix-and-match routing

Skip asking for anything the user already specified in their prompt. Present the enabled providers and their shortlisted models as a compact **matrix** (key, provider, model ID, favorite, reasoning option + default/values, omitted count; note disabled providers in one line below), paired with a 3-tier selection matrix (the orchestrator decides at runtime which tier fits each role/lane):

| Tier | Primary (`key [@ reasoning]`) | Fallback / alt |
| --- | --- | --- |
| **Orchestrator model** | | |
| **Subagent model** | | |
| **Utility model** | | |

Collect:

1. **Tier assignments:** Which model (and optional reasoning override, else catalog default) fills **orchestrator**, **subagent**, and **utility**, plus any optional fallback.
2. **Extra preloaded models (optional):** Any additional models to include in the preloaded catalog (plus any omitted models to search) for ad-hoc per-target overrides.

Use `ask_question` for discrete selections when helpful; ask in plain text for custom model searches or extra notes.

### 3. Write [providers.md](reference/providers.md)

Overwrite [providers.md](reference/providers.md) with compact, token-efficient Markdown containing only the user's chosen models and 3-tier routing prose:

```markdown
# T3 preloaded providers and model mix

Last updated: YYYY-MM-DD (refresh with `$t3-orchestration-providers`)

## Mix-and-match routing

The orchestrator decides which tier fits each role or lane at dispatch time:

- **Orchestrator model:** `<providerInstanceId>` / `<model>` (reasoning: default or explicit). Fallback: ...
- **Subagent model:** `<providerInstanceId>` / `<model>` (reasoning: default or explicit). Fallback: ...
- **Utility model:** `<providerInstanceId>` / `<model>` (reasoning: default or explicit). Fallback: ...
- **Standing rules (optional):** <any quota, fallback, or cross-provider preference.>

## Preloaded targets

| Tier / alias | `providerInstanceId` | `driverKind` | `model` | Reasoning option (`id`: default; values) | Other options |
| --- | --- | --- | --- | --- | --- |
| ... | ... | ... | ... | ... | ... |

## Unavailable or excluded

<One line listing disabled or intentionally avoided providers.>
```

Completion criteria:
- Every `providerInstanceId`, `driverKind`, `model`, and option `id`/`value` in [providers.md](reference/providers.md) comes verbatim from a live `orchestrator_capabilities` response in this run.
- Only selected models are listed (never dump full omitted catalogs).
- The mix-and-match prose is unambiguous enough for `t3-orchestration*` and `t3-new` to choose targets without asking follow-up questions.

### 4. Report

Confirm [providers.md](reference/providers.md) is updated, summarize the active mix-and-match rules, and remind the user to re-run `$t3-orchestration-providers` whenever they enable/disable providers or want to change the mix.
