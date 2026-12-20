---
name: t3-orchestration
description: Orchestrate T3 Code subagents (1–3 per wave/stream, up to 3-level sub-orchestration), apply model/reasoning overrides, and steer routing around provider usage limits (not for human handover notes).
---

# T3 orchestration

## Invocation

```text
$t3-orchestration [request]
```

For usage-aware model recommendations, consult the [routing policy](reference/routing-policy.md#usage-aware-recommendations) and [preloaded providers](../t3-orchestration-providers/reference/providers.md) (configure or refresh with `$t3-orchestration-providers`). For other requests, follow the [shared request router](../t3-new/SKILL.md#route-the-request).
