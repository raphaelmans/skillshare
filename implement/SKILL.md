---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

When the spec or ticket links Paper surfaces (UI work), follow the `paper-design` skill's implementation read contract (`SKILL.md#implementation-read-contract`) before writing UI code, passing the exact `fileId` + `nodeId`s to every delegated UI subagent.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, call the Skill tool with "code-review" to review the work.

For UI work linked to Paper surfaces, run the `paper-design` skill's **Delivery Verification** job before reporting ready to merge or deploy.

Commit your work to the current branch.
