# No-argument menu

Inspect only the signals needed to recommend the next step. Use the current request, branch, pending changes, base, PR, active issues, mandate, verification coverage, design status, deployments and resource limits as available. Stay read-only.

Use the [command table](../SKILL.md#commands) for individual slices. Where several routes could apply, prefer the following.

- For unclear prior work use `check`. For raw feedback or competing priorities use [CPO intake](../../chief-of-product/BACKLOG.md). Get [work selection](../../chief-of-product/BACKLOG.md#select-work-for-execution) before recommending automatic dispatch.
- For disputed rules or uncertain transitions start with [discovery and behavior](spec.md#discovery-and-behavior). For an agreed outcome needing a plan use `spec`. For selected, ready and unblocked work use `build` with the exact scope.
- For existing UX, distinguish one task (`journey`), connected journeys (`stabilize`) and a specific surface or Paper job (`design`).
- For state or concurrency risks use `tear`. For a missing project verifier, live evidence or feature-map upkeep use `verify`. Check deployed status with `release` after merge.
- Use `offload` for requested remote work or resource pressure when remote T3 is permitted. Keep ordinary parallelism within the requested slice.

Give 3–4 short observations, 2–3 specific next commands with arguments and reasons, then the compact slice menu. Stop without running a command.
