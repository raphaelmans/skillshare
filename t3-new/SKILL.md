---
name: t3-new
description: Route a T3 Code assignment from the message and conversation to child subagents or explicitly requested new threads.
---

# T3 new

```text
$t3-new [request]
```

## Route the request

| Invocation | Response |
| --- | --- |
| Bare skill name | Offer up to two copyable next requests based on the active work, each with one reason. With no task context, show one example for a child and one for a new thread. Wait for a selection. |
| Usage question, policy discussion, or human handover | Answer or prepare the handover in this conversation. Treat quoted commands as examples. |
| Assignment | Apply explicit constraints first, including a named kind (`thread`, `threads`, `subagent`, `subagents`) or options such as `[checkout: new worktree]`. Infer the remaining details below and dispatch. |

Resolve references such as “that review” or “same machine” from the active assignment. Carry forward its constraints. If the assignment itself is unclear, ask which work the user means.

- **Ownership.** Keep the current conversation as orchestrator and delegate the assignment to a child by default. Open top-level conversations only when the user asks for them, for example “open a separate chat for each review.” For a new orchestrator, include its role and delegation assignment in the launch message.
- **Destination.** Default to this machine and checkout. Infer a remote destination from where the user asks to run the work or an established destination for that assignment. A machine mentioned as the subject of a review or in an example is not a destination. Resolve a remote project or worktree on the selected machine. Ask for its identity only if the available context leaves multiple plausible targets.
- **History.** Default to a fresh conversation. Give each worker its assignment and the paths, decisions, and constraints it needs. Use a fork when the user wants the full conversation copied into a new thread.

Use T3 Code MCP tools (via `acp-mcp-call` when needed). Use [the routing policy](../t3-orchestration/reference/routing-policy.md) for team sizing/composition and model/reasoning overrides. Pass overrides in `modelSelection` for `t3_thread_launch` and in `target` for `create_threads` or `delegate_task`. For another machine, resolve its `environmentId` with `t3_environment_links` and use it on supported calls.

## Threads

| Request | Action |
| --- | --- |
| One thread, same worktree | Read `t3_worktree_status`. If attached, pass `workspaceStrategy: { type: "existing_worktree", worktreePath }` to `t3_thread_launch`. At the project root, omit the strategy. |
| Several threads, same worktree | Pass all assignments to `create_threads`. Each inherits the current checkout. |
| New worktree | Use `t3_thread_launch` with `workspaceStrategy: { type: "worktree", baseRef, startFromOrigin }`. Honor the requested base. For independent work, use the remote default branch and `startFromOrigin: true` when available. Use a local base for unpublished dependencies or a repository without a remote. |
| Project root | Call `t3_thread_launch` without a workspace strategy. |
| Fork context | Call `t3_thread_transfer` with `action: "fork"`, then send the assignment to the returned thread with `t3_thread_send`. A fork inherits the source checkout. If the requested checkout differs, ask which requirement takes priority. |

Return each thread’s verbatim link with its assignment, model, and checkout. Wait only when asked.

## Subagents

Use the native launcher for local foreground work in the shared checkout when it matches both the resolved model and reasoning level (without inheriting a non-default parent reasoning level) and no special settings or launcher are needed. With Codex, pass `fork_turns: "none"`. Otherwise use `delegate_task`. Set `isolation` to `"shared"` or `"worktree"` according to the requested checkout (or `"worktree"` when isolating conflicting parallel write streams). For a remote worker, set `target.environmentId`.

Resolve `delegate_task` targets from [preloaded providers](../t3-orchestration-providers/reference/providers.md) first; call `orchestrator_capabilities` (at most once per thread, passing `search` for an unlisted model) only if `providers.md` is unconfigured, missing the requested target, or rejected by T3 Code. Follow each delegate’s `next`, and use the native wait mechanism for foreground children. Verify and consolidate all child results in the orchestrating conversation. The `fork` and `project root` overrides require a top-level thread. If requested for a subagent, explain the constraint before changing ownership.
