# check-agreement

Compare the sources named by the calling Job, row by row, labeling agreement and assigning owners to every Gap. Read-only.

## Rows & axes

Check retained requirements and target surfaces independently for redesigns ([redesign-coverage](redesign-coverage.md)), recording behavior and composition evidence separately. Nonvisual rows compare requirements to code only.

Evaluate only applicable axes: required states/variations; visible content & realistic data shape; actions/navigation/outcomes; conditional visibility, empty & error behavior; component-family reuse & composition; responsive hierarchy per required viewport; tokens/typography/spacing/layout; material component-system reuse; non-visual behavior (code only). Respect user verification limits (e.g. source-only inspection, owner-retained browser QA) and mark uninspected required sources `Pending Evidence`.

## Retained behavior at delivery

Compare the last known working baseline against the delivery revision (or combined integration revision after parallel merges). Trace each retained criterion through real navigation/direct entry, role/state conditions, reachable action, and transition/side effect (watch for handlers orphaned by host changes). Record both revisions and decisive evidence against the inventory row; recheck after subsequent merges.

| Finding | Disposition |
| --- | --- |
| Baseline path unreachable or outcome broken without accepted change | **Regression (Gap)** — implementing owner repairs and rechecks integrated path before completion |
| Accepted replacement or retirement | Cite decision; trace replacement path to agreed outcome |
| Required new behavior absent | **Gap** — track outstanding implementation work |
| Behavior works, layout still differs from approved Paper target | **Implementation gap** — cite target + differing host/state; fix before visual agreement |
| Works in code; Paper representation missing/stale | **Paper drift** — record `Implemented — Paper sync pending` for agreed code-first/accepted update, else report conflict for Reconcile |
| Cannot verify baseline, reachability, or outcome | **Unverified (`Pending Evidence`)** — name missing evidence; keep user-owned QA pending |

## Labels & owners

- **Aligned:** behavior, states, composition, and visual language agree.
- **Close:** behavior/states agree; only equivalent tokens or hierarchy-preserving reflow differ.
- **Gap / Pending Evidence:** keeps parity open for affected scope. Keep behavior and composition findings separate (fix broken actions before labeling remaining diff Paper-only). Custom markup over a Configured component is non-blocking drift unless it breaks behavior, state, accessibility, tokens, or material composition; unconfigured shadcn is never evidence. A mockup action lacking product authority is a decision for Reconcile, never inferred permission.
- **Not applicable:** source cannot represent the row (e.g. nonvisual rule in Paper).

Route: spec/Paper drift → Reconcile; code gaps → Build; unticketed delivery work → `/to-tickets`; new scope on closed Spec → new Spec; deferred code-to-Paper sync → inventory row.
