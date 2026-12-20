# T3 preloaded providers and model mix

Last updated: 2026-12-21 (refresh with `$t3-orchestration-providers`)

## Mix-and-match routing

The orchestrator decides which tier fits each role or lane at dispatch time, and chooses `medium` (standard) or `high` (harder/complex) reasoning within the tier's listed pool (preferring earlier entries unless balancing across providers or steering around quota):

- **Orchestrator model:** `antigravity` / `gemini-4-neon` (`thought_level`: `medium` or `high`), `codex` / `gpt-6.3-astra` (`reasoningEffort`: `medium` or `high`), or `antigravity` / `claude-opus-5-5` (`thought_level`: `medium` or `high`).
- **Subagent model:** `codex` / `gpt-6.3-astra` (`reasoningEffort`: `medium` or `high`), or `antigravity` / `gemini-helium` (`thought_level`: `medium` or `high`).
- **Utility model:** `antigravity` / `gemini-helium` (`thought_level`: `medium` or `high`), or `codex` / `gpt-6-luna` (`reasoningEffort`: `medium` or `high`).
- **Reasoning pass-through:** Because `gpt-6.3-astra` defaults to `low` in T3 Code's catalog, pass `reasoningEffort` (`"medium"` or `"high"`) explicitly in `target.options` when launching it. Similarly, pass `thought_level` or `reasoningEffort` whenever picking a level different from the model's catalog default below.

## Preloaded targets

| Tiers | `providerInstanceId` | `driverKind` | `model` | Preferred reasoning | Catalog reasoning (`id`: default; values) | Other options |
| --- | --- | --- | --- | --- | --- | --- |
| orchestrator | `antigravity` | `antigravity` | `gemini-4-neon` | `medium`, `high` | `thought_level`: `high`; `low`, `medium`, `high`, `xhigh` | — |
| orchestrator, subagent | `codex` | `codex` | `gpt-6.3-astra` | `medium`, `high` | `reasoningEffort`: `low`; `low`, `medium`, `high`, `xhigh`, `max`, `ultra`, `persistent` | `serviceTier` (`default`, `priority`), `cyberAccessProgram` (`standard`) |
| orchestrator | `antigravity` | `antigravity` | `claude-opus-5-5` | `medium`, `high` | `thought_level`: `medium`; `low`, `medium`, `high` | — |
| subagent, utility | `antigravity` | `antigravity` | `gemini-helium` | `medium`, `high` | `thought_level`: `high`; `low`, `medium`, `high`, `xhigh` | — |
| utility | `codex` | `codex` | `gpt-6-luna` | `medium`, `high` | `reasoningEffort`: `medium`; `low`, `medium`, `high`, `xhigh`, `max` | `serviceTier` (`default`, `priority`), `cyberAccessProgram` (`standard`) |

## Unavailable or excluded

Disabled in T3 Code: `claudeAgent`, `cursor`, `fx`, `kiro`, `muse`, `pi`. Enabled but not preloaded: `opencode` (query `orchestrator_capabilities` with `search` only if explicitly requested).
