---
name: infisical-run
description: How to run a CLI command, script or one-off query (psql, tsx, curl, a test against prod) with a project secret that lives in Infisical, by injecting it directly with `infisical run`. Use when the person says "infisical -> cli/execute", "use infisical (prod)", "load it from infisical", asks whether Infisical can inject secrets into a CLI like fnox does, asks `infisical run` vs `fnox exec`, or when a command needs DATABASE_URL, AI_GATEWAY_API_KEY or another project/prod key.
---

# Run commands with Infisical secrets

Decided 2026-12-09: **project and prod secrets are injected straight from Infisical
with `infisical run`.** Don't copy them into fnox first. That older route
(Infisical → fnox → exec) made a second copy that went stale on rotation.

| Store | Holds |
|---|---|
| **Infisical** | Per-project secrets, one Infisical project per repo (`.infisical.yaml` links it), envs `dev` and `prod` only (no staging). E.g. `monorepo-cravingsph`, `toolchain`. |
| **fnox (global)** | Personal API keys reused across repos (ElevenLabs, Firecrawl, OpenRouter, Context7…). See the `cross-repo-secrets` skill. |

Don't push a personal key into a repo's Infisical project just because the repo references
its name, and don't seed Infisical values into fnox.

## Run a command

From the repo that has `.infisical.yaml`. Expand variables inside the child shell, never in
the agent's own shell:

```sh
infisical run --env=prod --silent -- sh -c 'psql "$DATABASE_URL" -c "select 1"'
infisical run --env=dev -- pnpm dev
infisical run --env=prod --path=/backend -- <cmd>      # narrow to one folder
infisical run --env=prod --watch -- <cmd>              # restart when secrets change
```

Outside the repo, or with a machine identity, pass `--projectId <id>`.
`infisical run` injects **every** secret in that env/path; there is no `--only`. Narrow with
`--path` when it matters.

Need a personal fnox key and a project secret together? Nest them:
`fnox exec --only FIRECRAWL_API_KEY -- infisical run --env=prod -- <cmd>`.

## Find what's there without printing values

```sh
infisical secrets --env=prod --silent -o json | jq -r '.[] | (.secretKey // .key)'
```

Never print the plain `infisical secrets` table or use `secrets get --plain` to the terminal.
Those show values.

## Gotchas

- Needs a session (`infisical login`, check with `infisical login status`). Offline, `run`
  falls back to its cache of the last fetch.
- Prod `DATABASE_URL` is prod: read-only queries unless the person asked for a write; never
  reuse it for a VM or dev setup.
- Vercel's CLI withholds `sensitive` env vars, so `vercel env pull` can't refill Infisical. Get
  values from the original provider (Supabase dashboard, etc.).
- Non-interactive shells (SSH to Omarchy, cron, a fresh scratch agent) may lack mise shims:
  use `mise exec -- infisical …`.
- CLI 0.45.x: the newer spelling is `infisical secrets-manager run` (`sm run`). If that says
  unknown command, use legacy `infisical run`.
- The person types `infiscal`; read it as `infisical`.
- If a value leaks into output, say so and ask for a rotation in Infisical.
