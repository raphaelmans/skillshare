---
name: t3-new
description: Start T3 Code threads or subagents for assigned tasks in the current checkout, with optional checkout and context overrides.
---

# T3 new

```text
t3-new <thread|subagent> [checkout] [context] <assignment>
```

Default to the **same worktree** and **fresh context**. Give each fresh worker its assignment and only the paths, decisions, and constraints it needs. Choose a thread when the user asks for a separate conversation. Choose a subagent when the user delegates work for this thread to verify and consolidate.

Use T3 Code MCP tools (via `acp-mcp-call` when needed). Follow `t3-orchestration` for model and effort selection. For another machine, resolve its `environmentId` with `t3_environment_links` and use it on supported calls.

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

Use the native foreground subagent tool for a shared checkout when it supports the resolved model and settings under the current provider. Use `delegate_task` for background work, another provider, explicitly requested settings, or a separate checkout. Set its `isolation` to `"shared"` for the current checkout or `"worktree"` for a new one. Fresh context applies to both (use `fork_turns: "none"` with Codex’s native tool).

Call `orchestrator_capabilities` before the first `delegate_task` in the thread and reuse the catalog. Follow each delegate’s `next`, then verify and consolidate the results. The `fork` and `project root` overrides require a top-level thread. If requested for a subagent, explain the constraint before changing ownership.
