# Tear (`$me-engineering tear`)

Use the [Tear skill](../../tear/SKILL.md) for test design, choice of host, commands, shrinking and replay. Carry the selected rules and reachable scenarios from [discovery and behavior](spec.md#discovery-and-behavior) into checks against the application.

## When to run

Run for an explicit Tear request or to test stateful, concurrent or protocol changes. Include multi-step workflows, queued or optimistic writes, retries, offline recovery, synchronization, caching across screens, permission changes, payments and terminal states. Use property tests for a rule across inputs. Ordinary examples stay in the project's existing tests.

In `check`, assess existing proof only. In delivery, require applicable Tear proof before acceptance. Keep bounded model results and live user evidence separate.

## Install

Check for the CLI on PATH or in the project's toolchain and the skill in the catalog, sibling sources or `node_modules/@anomaly/tear/skills/tear/SKILL.md`. If missing, report **Tear not installed** and the matching [installation guidance](../../tear/SKILL.md#install). Hold affected implementation and required runs until available or explicitly waived. Do not auto-install.

## Handoff and proof

- Name each invariant. Tie it to real actions, expected effects and recovery. Include relevant ordering risks such as concurrent claims, a lost reply followed by retry, a delayed result after cancellation or a permission change during a session.
- Reuse the project's runnable tests. Exercise real code and isolate external services at their boundaries. Keep database locking and isolation checks in database-backed suites when the host cannot reproduce them.
- Follow Tear's failure and replay procedure. During diagnosis, report the reproducer. During authorized delivery, send failed acceptance to the implementer for a regression test and fix, then independently replay the failure and repeat the affected batch. Route new product gaps to intake.

Report the revision, tests, commands, run counts, named rules, failures, pinned `tpbt1_…` replays and gaps. Pass only with current deterministic evidence covering every required rule. Keep local failure artifacts out of commits.
