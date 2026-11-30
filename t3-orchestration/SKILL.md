---
name: t3-orchestration
description: Use in T3 Code when asked to hand off, hand over, delegate, or orchestrate work, to run subagents or parallel agents, or when selecting a subagent's model and reasoning effort.
---

# T3 orchestration

## When to orchestrate

Launch subagents when the user hands off execution of named work (“hand this over,” “offload the investigation”) or asks for subagents or an orchestrator. Follow the stated action or recipient when the user asks for handover notes, discusses policy, or names a person to take over.

## Orchestrator role

The main thread is the orchestrator: it plans, checks child results, and consolidates. Children do the hands-on work from the first step, including exploration, research, code review, implementation, and tests. The orchestrator runs a lookup itself only when briefing a child would cost more. For “hand over the investigation and give me a fix plan,” the child investigates and the main thread writes the plan.

Give each independent assignment one child, and ask it for findings, diffs, or check results. Run children in parallel, up to 5 at a time unless the user gives another number.

## Child model and reasoning effort

- **Model.** Honor the user's explicit choice for the child, including Astra, Fable, an exact version, or “match the main thread.” Otherwise choose one tier below the frontier model: the latest **Sol** for OpenAI or the latest **Opus** for Claude. Use the requested child provider or, by default, the main thread's model family.
- **Reasoning effort.** Use **medium** unless the user specifies another effort for that child.
- **Image generation.** When a child generates images, use the latest **Astra** with ChatGPT's native image generation, and have it return three variations per batch unless the user gives another count.

For example, from a Fable thread, “use Fable for the reviewer and high effort for the tester” gives Fable at medium for the reviewer and the latest Opus at high for the tester.

Resolve “latest” using the native launcher's model list or the thread's `orchestrator_capabilities` result. Reuse that catalog across children. Follow T3's routing rules for the selected settings. Inherit when both model and effort match. Otherwise pass the settings through the launcher's current tool contract. Report an unavailable model or effort before launching that child.
