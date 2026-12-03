---
name: t3-new
description: Spawn a new T3 Code top-level thread (`thread`) or delegated child worker(s) (`subagent`/`subagents`) in the current worktree (or checkout), using `t3-orchestration` model and effort routing. Use when the user invokes `t3-new` or asks to open/spin off a new thread or subagent(s) here or in the same worktree.
---

# T3 new

Spawn either independent top-level **thread(s)** or delegated **subagent(s)** bound to the current checkout (worktree or project root).

Use T3 Code MCP tools—not the `t3` CLI (`t3 thread start` only targets the project root or creates a *new* worktree; it cannot bind an existing worktree or spawn subagents). If MCP tools are absent, use the `acp-mcp-call` fallback.

## Shared setup

1. **Pick the kind.**
   - **`thread` / `threads`**: Independent peer thread(s) in the sidebar. You hand back their `link` and do not wait; they do not report back here.
   - **`subagent` / `subagents`**: Delegated child worker(s) owned by this thread. They execute the work and report back here for verification and consolidation.
   - If the user didn't specify which, default to `thread` when they want a separate conversation to drive themselves, and `subagent` when this thread should track and consolidate the result.
2. **Resolve model and effort.** Read and follow `t3-orchestration` (precedence, Tier × Provider, effort cap, and resolution via `orchestrator_capabilities`). Omit model/option overrides when the resolved choice matches the current thread.
3. **Compose a self-contained prompt.** Both top-level threads and subagents start with empty conversation history. Carry over the assigned message plus essential context from this thread—file paths, error output, decisions, constraints, or branch state—so they can act immediately.

## Branch: `thread` / `threads`

1. Call `t3_worktree_status` to check whether this thread is attached to a worktree (`attached`, `path`, `branch`).
2. Launch in the same checkout:
   - **Single thread:** Call `t3_thread_launch` with a concise `title`, `message`, and resolved `modelSelection` (if different from current). When `attached` is `true`, pass `workspaceStrategy: { type: "existing_worktree", worktreePath: "<path>" }` (omitting `workspaceStrategy` targets the project root, not your worktree). When `attached` is `false`, omit `workspaceStrategy`.
   - **Multiple threads:** Call `create_threads` (inherits project, branch, and worktree automatically), passing `target` per thread when model/options differ from current.
   - **Full history needed:** If the user asked to carry over the full conversation history instead of starting fresh, call `t3_thread_transfer` (`action: "fork"`) and then `t3_thread_send`.
3. Reply with each new thread's `link` verbatim and a one-line summary of its task, model, and checkout/branch. Return immediately without waiting unless asked.

## Branch: `subagent` / `subagents`

1. Choose launcher:
   - Use the native subagent tool only when the child uses your provider, an offered model, no extra settings, and runs in the foreground.
   - Otherwise call `delegate_task` (after calling `orchestrator_capabilities` once in this thread), with `isolation: "shared"` (same worktree/checkout) unless the user asked for a separate checkout (`isolation: "worktree"`).
2. Assign one child per independent task (up to 5 in parallel unless specified otherwise), passing the resolved `target` (`providerInstanceId`, `model`, `options`).
3. Follow each running delegate's `next` without polling; when children finish, verify and consolidate their results in this thread.
