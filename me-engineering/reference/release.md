# Release (`$me-engineering release`)

Use the project's release instructions and applicable deployment tooling. For a readiness review, report evidence and blockers and stop before writes.

## Authorization

Check the user's existing authorization for this change before merging to the release branch, publishing artifacts, deploying, migrating production data, changing configuration or writing to a live system. Hold unapproved actions. A passing build or preview grants no production authority.

## Checks

1. Resolve the approved candidate, target, distribution channel and required checks from `DEPLOYMENT.md`, the mandate and project configuration. Match the artifact to the reviewed revision.
2. Verify required migrations, environment settings, integrations and templates for the actual target. Report missing configuration without exposing secrets.
3. For authorized delivery, follow the project's merge and release procedure. Confirm the target serves or distributes the expected revision. Check migration results separately.
4. Use the project's smoke check on the delivered product. For a web app, check the right project and domains, rendered responses, assets and changed journeys. For a package or CLI, verify the distributed version from a clean consumer environment. Use approved test accounts and clean up only records created by this run.
5. Capture failures and escalate by impact. Confirm scope for follow-up fixes and redeployment, then repeat the affected checks on the new revision.

## Exit gate

Report **Merged**, **Migrations and configuration**, **Deployed or published** and **Production smoke** separately. Give revision, artifact, target, proof and remaining manual checks. Mark inapplicable steps, missing evidence and any authorizations still needed.
