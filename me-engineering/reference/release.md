# Release slice (`me-engineering release`)

Verify production reality end-to-end. Merging a PR or pushing to `main` never proves a change is live and working for users.

## Permission gate

Production release, merging to `main`, running production migrations, or touching production env/secrets are one-way doors. Confirm explicit user authorization before merging, deploying, or mutating production state (unless the user's prompt already authorized it).

## Steps

1. **Read deployment truth:**
   - Read `DEPLOYMENT.md` and `docs/agents/product-mandate.md` (if present) for the repo's exact release target, monorepo project mapping, migration workflow, and auto-deploy vs. manual-deploy rules.
2. **Pre-release & migration audit:**
   - Check whether the release includes database migrations (`supabase/migrations`, Prisma/Drizzle/SQL migrations, etc.) and confirm whether they have been applied to the target production database (never assume a git push ran migrations).
   - Check required environment variables, secrets, OAuth/Turnstile keys, webhooks, or hosted auth/email templates referenced by the diff.
   - Confirm the target hosting project (e.g. Vercel project in a monorepo) builds the exact app serving the primary domain (and any white-label / companion domains).
3. **Merge & observe deployment:**
   - Merge / push to the release branch when authorized.
   - Wait for and verify the production build reaches `Ready` on the right project/domain (not a stale/wrong project in the monorepo).
4. **Live production smoke check:**
   - Verify the actual live URL(s) — HTTP status, SSR rendering, critical assets/fonts, and real user flows.
   - When the repo provides resettable seed/demo logins and the user wants full production confirmation, exercise the changed critical role-based journey(s) in a real browser on production and clean up any QA records afterward.
   - If a defect appears in production, do not silently patch blindly: capture the symptom/logs, fix cleanly, re-deploy, and re-verify the exact failing production path.

## Exit gate

Report each status separately — never collapse them into "shipped":

- **Merged:** commit SHA / PR link on `origin/<default-branch>`.
- **Migrations & Config:** exact migrations applied + env/template checks confirmed (or exact blockers).
- **Deployed:** verified hosting build + target domain(s) serving the new release.
- **Production Smoke:** exact live URLs and journeys exercised on production + any remaining physical-device or manual QA steps.
