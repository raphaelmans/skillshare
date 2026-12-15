# Run a map

Use the [CPO](SKILL.md) map route for an effort with fog. `wayfinder` owns the map, its tickets and operations. The CPO settles delegated decisions. Observe the owner's stopping point throughout. A clear map can support a build when the owner has authorized delivery.

Apply these CPO decisions when [Wayfinder](../wayfinder/SKILL.md) asks for owner input. A clear map has no open tickets and nothing left under **Not yet specified**.

**Reached from a map's Notes** in a `/wayfinder` session the owner started, not one a chief-of-product session dispatched: work that session's one ticket as wayfinder says, answering as the CPO by step 2's rules. Write the map, the glossary and the ADRs yourself, and put any reserved question to the owner, who is there.

## 1. Chart with the owner

Follow wayfinder's **Chart the map**, with four changes.

- The live grilling covers what only the owner can say: the destination, who it is for, where scope ends, and any reserved decision already in view. Fanning out across the rest of the space is your legwork.
- Before the owner confirms the Destination, give your **case**: the need, the benefit to the business, the smallest version worth building, and the strongest reason to leave it unbuilt. Recommend one of build, build the smallest, or drop.
- Record in **Notes** that each session consults `chief-of-product` and state the authorized stopping point. Include the MVP reference when it applies. Record a keeper request when the owner makes one.
- Leave the selected research tickets to step 2.

Given an existing map, update those Notes and go to step 2. If charting surfaces no fog, use the **Concern** route in `SKILL.md` with this conversation as the source.

Done when the owner has confirmed the Destination with the need written in it, the Notes carry those lines, and the tickets are created and wired.

## 2. Settle the frontier

For an authorized map investigation, [select the current frontier](BACKLOG.md#select-work-for-execution) of decision tickets and their review. Give each selected ticket its own subagent with a fresh context window. Respect available capacity and the owner's coordination limits. An agent that writes files works in its own worktree. Tell each one it is dispatched by this skill, and hand it context pointers to the map, its ticket, the mandate and this skill.

Each subagent follows wayfinder's **Work through the map** to claim its ticket, resolve by type, comment, close and wire new tickets. Apply these CPO rules where wayfinder waits for the human. Leave one-way doors and facts only the owner holds open as **Reserved** before taking any dependent action.

- **Grilling**: draft the round in the `grilling` format, facts looked up, a recommended answer on every question. A comment on the ticket that opens with **Owner decision** is binding: build on it and leave it unasked. Answer every other question from the written sources. Where two of them disagree, the question is reserved. Where none speaks, your recommendation stands as a **default settlement**. Report the glossary terms and ADRs the answers call for, and write none.
- **Prototype**: build the artifact, choose among its variants the same way, and link it.
- **Task**: do it where an agent can. A step only a human can take is reserved.

A resolution comment opens with **CPO settlement** and gives: what is built, in the glossary's words; what is deliberately left out; and the rule it rests on, quoted from its source, or **default settlement**. A ticket holding a reserved question stays open and assigned, and its comment opens with **Reserved**: what is settled so far, then each question that waits, with a recommended answer.

Subagents report; you alone write the map body, so concurrent tickets cannot overwrite each other. From each report: append the context pointer to **Decisions so far**, its kind in front (`Owner decision:` when the owner answered any part of the ticket, else `CPO settlement:`); clear graduated fog; record out-of-scope rulings; update the tickets the answer invalidates. Hold the glossary terms and ADRs it proposes until step 3. When a subagent ends without a report, unassign its ticket and dispatch it again. Fog that waits on no ticket is yours to turn into tickets.

Done when every open ticket is reserved or blocked by a reserved one, and any fog left names the reserved ticket it waits on.

## 3. Review the settlements

Dispatch one reviewer subagent with a fresh context window and pointers to the map and the written sources. It reads every ticket closed since the last review, takes each **Owner decision** as given, and reports each CPO settlement that:

- settled a one-way door, or guessed a fact only the owner holds;
- contradicts a written source, or settles a question on which two of them disagree;
- contradicts another settlement;
- rests on no source and is not marked as a default settlement;
- leaves the map's need untrue for a person who starts from one of the journey's entry points.

A settlement that only lacks its default-settlement mark gets the mark in place. Of two settlements that contradict each other, reopen the later one. For every other finding, reopen the ticket, strike its line from **Decisions so far** and undo what its report changed on the map. Mark it **Reserved** when the finding is a one-way door, an owner's fact or a disagreement between sources, or when this is the ticket's second finding; otherwise unassign it with the finding as a comment, so step 2 settles it again.

Write the glossary terms and ADRs the surviving settlements proposed and commit them to the branch the build will start from when authorized. Otherwise include the proposed changes in the handoff.

Done when every new settlement has been read and every finding is reopened.

## 4. Sit down with the owner

When anything is reserved, run one `grilling` sitting over the reserved questions on the map, most consequential first, and let it run its rounds until the owner confirms. MVP scope leaves the mandate's reservations intact. Mark each question one-way or two-way, so a bulk yes is read as covering the two-way ones and each one-way door gets its own answer. Comment each answer on its ticket as an **Owner decision**, then unassign the ticket so step 2 finishes it. Reconcile conflicting sources with the answer. Only amend the mandate with the owner's approval.

Repeat steps 2 to 4 until the map is clear.

## 5. Plan and build

For map-only requests, stop at a clear map. Otherwise use [planning](../me-engineering/reference/spec.md#choose-one-planning-route) through the requested stage. On this route choose prototype unless the owner or Notes specify keeper. When both publishing steps are authorized and `VERIFICATION.md` exists, default to `plan-with-verification` outside MVP scope. Under MVP scope use it only by explicit request.

For authorized delivery, [select work](BACKLOG.md#select-work-for-execution) and follow [build](../me-engineering/reference/build.md) on one integration branch. Leave any PR unmerged.

## 6. Check, preview, brief

Apply [Gap check](SKILL.md#gap-check) and [release boundaries](SKILL.md#release). For an authorized isolated preview, follow the project's deployment instructions and verify the journey there. Give the owner the [brief](SKILL.md#brief) with evidence or blockers. Post it on the map only when authorized.

## 7. Take the tweaks

Follow [Take the tweaks](SKILL.md#take-the-tweaks) through acceptance. Only a new or revised map decision warrants a `wayfinder:grilling` ticket. Reuse existing tickets where possible. Record a confirmed owner decision as the resolution, then close and index it, naming the settlement it replaces. Return authorized build changes to step 5.
