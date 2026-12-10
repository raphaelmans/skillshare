---
name: prune-agent-text
description: Audit unstructured agent-facing text in a repo (AGENTS.md, CLAUDE.md, skills, cursor rules, architecture/spec docs), replace mechanically enforceable prose with code, types, lints, or tests, and run a blinded ablation eval to delete instructions that do not earn their context window. Use when pruning, ablating, or empirically testing repo instructions, rules, or skills; not for authoring new skills or grading past chat logs.
---

# Prune Agent Text

Treat unstructured agent-facing prose as a liability until proven valuable. Replace every mechanically enforceable rule with executable code, types, lints, or tests, then prove empirically via blinded ablation which remaining instructions earn their context window.

Let `SKILL_ROOT` be the directory containing this `SKILL.md`.

## Operating modes and gates

Match the user's requested scope:
- **Full workflow (default):** Phases 1 → 2 → 3 → 4.
- **Audit-only:** Run Phase 1 and deliver the classified inventory plus an enforcement/deletion plan; make no repo edits.
- **Ablation-only:** Skip Phases 1–2 and read [references/ablation-protocol.md](references/ablation-protocol.md) directly.

Unless the user explicitly asked to run end-to-end autonomously, pause at two gates:
1. **Gate 1 (before Phase 3 replicate runs):** Confirm the pre-registered eval plan (tasks, rubric, probe tests, conditions A/B/C, prune threshold, worker + judge models) because 9–18 fresh runs spend real time and tokens and pre-registration must freeze before any run starts.
2. **Gate 2 (before Phase 4 final deletions):** Confirm the delete list from the scorecard before removing surviving docs/skills or committing.

Work on a clean branch or dedicated worktree so the pre-prune tree remains easy to reference as Condition A.

## Phase 1: Inventory and classify every claim

Run one inventory pass from the target repository root (prints Markdown and saves JSON for Phase 3):

```bash
python3 "$SKILL_ROOT/scripts/inventory_agent_text.py" . --format markdown --json-out /tmp/agent-text-inventory.json
```

The script measures exact byte sizes, deduplicates symlinks and identical copies, and splits **always-loaded** bytes (root instructions, `alwaysApply` rules, discoverable skill frontmatter) from **on-demand** bytes (skill bodies, linked docs, glob-scoped rules). Add `--include-readme` when `README.md` doubles as agent guidance.

Read every discovered file and classify **each distinct claim or rule** into one of three buckets:

| Bucket | Test | Action |
|---|---|---|
| **Restates code, types, config, or CLI help** | Directory trees, script tables duplicating `package.json`/`Makefile`, type shapes already in source, framework basics the model already knows, or exact duplicates | **Delete** in Phase 2 |
| **Mechanically enforceable** | Naming, banned APIs, import boundaries, file layout, schema/invariant rules, invalid states, formatting, doc-code drift, or unwired CI checks | **Enforce first** in Phase 2, then delete prose |
| **Irreducible judgment call** | Non-default taste, product/business tradeoffs, unwritten external gotchas, or high-value pointers to non-obvious ground truth that code cannot express | **Candidate** for Condition B; must survive Phase 3 ablation |

**Done when:** Every file from the inventory has exact byte sizes and every substantive claim is classified into one of the three buckets with its concrete target mechanism (for enforceable claims).

## Phase 2: Enforce first, then prune

Save the pre-prune commit SHA (or create a tag/branch ref) before editing so Condition A can restore the exact pre-prune text on top of the post-Phase-2 codebase.

1. **Inspect existing guardrails first.** Read CI workflows, linter/formatter configs, typechecker configs, and root test/check scripts. Wire any existing unwired checks before inventing new tooling.
2. **Convert every mechanically enforceable claim into code/tooling:**
   - Syntax, banned APIs, import boundaries, naming → repo linter rule (ESLint, Biome, Ruff, Clippy, Semgrep, ast-grep, etc.).
   - Invalid states, stringly-typed values, call ordering → tighter types, discriminated unions, branded types, runtime schemas, or typed API wrappers.
   - Structural/repo contracts (file placement, frontmatter, required exports, cross-file invariants) → fast structural unit test in the repo's existing test runner.
3. **Verify each new check goes red, then green.** Confirm the new lint/type/test catches an intentional violation, then passes cleanly on the repo and runs in the repo's main check/CI command.
4. **Delete dead prose and shrink root instructions.** Remove every claim that restates code or is now enforced. Shrink `AGENTS.md`/`CLAUDE.md` to concise irreducible judgment calls and sharp pointers; deduplicate symlink/copy pairs (`CLAUDE.md` ↔ `AGENTS.md`).

**Done when:** All mechanically enforceable claims are live in CI/lints/types/tests, the full check suite passes green, and the repo holds the pruned **Condition B** text set.

## Phase 3: Blinded ablation eval

Before keeping any remaining instructions, skills, or docs from Phase 2, prove empirically that they earn their context window. Read [references/ablation-protocol.md](references/ablation-protocol.md) and follow it end-to-end (pausing at Gate 1 before launching replicates across Conditions A/B/C on the identical post-Phase-2 codebase).

## Phase 4: Report, prune, and harden

1. Unblind and apply the pre-registered prune rule mechanically with `ablation_harness.py score` (see [references/ablation-protocol.md](references/ablation-protocol.md#6-unblind-and-score)).
2. Report:
   - The full scorecard (medians, replicate ranges, probe pass rates, byte sizes, pairwise deltas, and pre-registered verdict).
   - Which files were **opened via tool calls**, **always-loaded (passive)**, vs **on-demand never opened** across replicates.
   - Specific diff/probe evidence showing where extra text **helped** vs **hurt** (or added tokens with zero gain).
   - Every recurring failure mode observed across replicates and the exact list of files to delete.
3. **Delete everything that fails the pre-registered prune rule** (plus any on-demand docs/skills never opened across replicates) after Gate 2 confirmation (unless autonomous). Do not override the rule with post-hoc rationalizations.
4. **Harden recurring failures in code, not prose.** Turn any failure mode that appeared repeatedly across replicates into a new test, type constraint, or lint rule — never a new paragraph of instructions.
5. Run `ablation_harness.py cleanup` (and remove any throwaway prep refs) and confirm the repo's check suite passes cleanly.
