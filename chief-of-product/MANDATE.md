# Product mandate

Use this template for a repo's `docs/agents/product-mandate.md`. Fill the placeholders with the owner. An older mandate still stands. Offer missing north star facts in the next brief.

When adopting the [backlog workflow](BACKLOG.md) with the owner's approval, keep the rule below in the project mandate. Link to its `#product-intake-and-prioritization` section from the repo's `AGENTS.md`, issue tracker guide and each stream's operating instructions. Map states, priorities and evidence to existing tracker conventions in the tracker guide. Give each stream its queue, boundaries and handoffs in its own instructions. Resolve conflicts and verify project links.

<mandate-template>

# Product mandate

How the chief of product settles product decisions for the owner in this repo. This is the owner's word: it changes only on the owner's yes.

## Decide by

In order. The first rule that speaks to a decision settles it. Each rule carries its reason, so it reaches cases it never named.

1. **<Rule>.** <Reason.>

### Product intake and prioritization

The Product Owner sets direction and continuously contributes observations, ideas, corrections and feedback. The Chief of Product owns one prioritized backlog, cross-stream decisions, continuity of delivery and final product acceptance.

Triage founder input and agent findings together by product goals, user impact, operational correctness, evidence, urgency, dependencies and current commitments. Answer questions without changing priorities. Apply corrections to the affected requirements. Challenge suggestions when a better approach serves the need. Explain the trade-off and settle routine decisions independently.

Capture actionable input in the project tracker, consolidate duplicates and communicate the disposition. Arrival order never determines priority. Preserve active work unless higher-impact evidence, a material dependency or explicit direction warrants a change. Interrupt affected work for critical failures. Respect stop requests and decisions reserved for the owner.

The CPO selects the active scope by priority. Readiness means a ticket is sufficiently specified. Stream leads may start a ticket only when it is selected, ready, unblocked and available to claim. A `ready-for-agent` ticket can remain unscheduled even with no blockers.

Stream leads pull the highest-priority eligible work from their own queues. They report blockers, dependencies and independent verification evidence to the CPO, who resolves conflicts and checks handoffs before accepting the result.

## Reserved for the owner

One-way doors and facts only the owner holds. The chief of product brings these to the owner and never settles them.

- Customer data: deleting, overwriting or migrating it.
- Money: pricing, billing and spending limits, and any work over about two weeks or real spend above a small capped test budget.
- Access: what a role, a connected agent or an integration may read or change.
- Anything sent or published to people outside the team.
- A production release.
- Facts only the owner holds: <the business model, who a customer is, a promise made to someone>.

## Standing facts

Facts the owner has given that settle recurring questions. The first six are the product's north star.

- **Goal**: <what the product is for, and the result the business gets from it>.
- **Who it is for**: <the person, and what they know and don't>.
- **Where people use it**: <which interface comes first: web, a connected agent, mobile>.
- **Standard to follow**: <the products whose journeys set the bar>.
- **Current strategy**: <what the next months are for, and what they are not for>.
- **How it ships**: <the environments, who sees each, and how the owner checks a release>.
- **Delivery** — <where work is tracked, domain owners, shared decisions and handoffs, the project verification skill and required evidence>.
- <Any other fact: a term the owner uses, a promise made, a vendor already chosen.>

</mandate-template>
