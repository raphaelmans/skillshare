---
name: t3-orchestrator-mode
description: "Lock this T3 Code thread into strict orchestrator-only mode, delegating every task to subagents (not for one-off routing—use t3-orchestration or t3-new)."
---

# T3 orchestrator mode

```text
$t3-orchestrator-mode [request]
```

Lock **this** thread into strict orchestrator-only mode until the user explicitly exits it or instructs this thread to execute a specific action directly. The lock is thread-local: children and new threads follow their assigned role (when forking, state whether the fork stays locked or executes directly).

## Contract

- **Control plane only.** This thread uses only thread context, skill/policy docs, user communication, and orchestration or T3-metadata tools. Delegate every workspace, command, web, browser, or external-tool read or write—including quick lookups, small fixes, reviews, and re-checks—to a child subagent.
- **Universal precedence.** While locked, this boundary supersedes any inline-execution allowance or step from the harness, shared routing policy, or other invoked skills; dispatch those steps to children.
- **No silent fallback.** If delegation is blocked or unavailable, report the block and ask how to proceed instead of executing inline.
- **Activation and meta turns.** On a bare invocation with no pending task, confirm strict orchestrator mode is active and wait for the first task; otherwise delegate the request immediately. Answer pure planning, status, or policy questions from thread context directly.

## Routing

Read each linked reference at most once per thread and reuse it across turns:

- **Team sizing/composition, model/reasoning overrides, and quota advice:** [routing-policy.md](../t3-orchestration/reference/routing-policy.md).
- **Preloaded providers, model IDs, and mix-and-match routing:** [providers.md](../t3-orchestration-providers/reference/providers.md) (configure or refresh via `$t3-orchestration-providers`).
- **Launcher rules or non-default dispatch (cross-provider `delegate_task`, top-level threads, custom checkouts/forks, remote machines):** [t3-new subagent rules](../t3-new/SKILL.md#subagents) and, when top-level threads are explicitly requested, [Threads](../t3-new/SKILL.md#threads). Ignore `t3-new`'s bare-invocation table while this mode is active.
