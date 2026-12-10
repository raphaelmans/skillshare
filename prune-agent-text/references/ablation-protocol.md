# Blinded Ablation Protocol

Read this file when entering Phase 3 (or running ablation-only). Use `$SKILL_ROOT/scripts/ablation_harness.py` for every mechanical step below so text-only condition equality, standalone repo isolation, pre-registration sealing, blinding, leak auditing, and prune-rule enforcement are verified in code.

Create one scratch directory **outside** the repository so eval files never pollute working trees or leak into replicates:

```bash
RUN_DIR="$(mktemp -d "${TMPDIR:-/tmp}/prune-agent-text-XXXXXXXX")"
```

## 1. Design tasks, probes, and pre-registered `eval-plan.json`

Pick **1 to 2 representative real tasks** from the repository:
- Draw from real recent PRs, issues, or recurring workflows that actually exercise the conventions and domain rules in the remaining text.
- Avoid toy edits (too easy to distinguish conditions) and vague open-ended prompts (impossible to grade objectively).
- Write an **objective numeric rubric** (same scale across tasks, e.g., `0–10` or `0–100`) broken into concrete weighted criteria (correctness, edge cases, adherence to architecture/API invariants, test coverage, no regressions).
- Write **automated probe / stress tests** (a standalone script or test file stored in `$RUN_DIR/probe_suite/` — NEVER committed into the condition commits!) that run against each replicate repo after the agent finishes. Probes catch subtle bugs, boundary conditions, performance/type invariants, and build/test pass status objectively.

Freeze the pre-registered plan in `$RUN_DIR/eval-plan.json` **before** launching any replicate (and confirm it with the user at **Gate 1** unless running autonomously):

```json
{
  "run_id": "2026-12-10-ablation",
  "conditions": ["A", "B", "C"],
  "replicates": 3,
  "prune_rule": {
    "min_median_delta": 2.0,
    "max_probe_regression": 0.0
  },
  "tasks": [
    {
      "id": "task-1",
      "title": "Descriptive task name",
      "prompt": "Exact prompt sent verbatim to every replicate.",
      "rubric": "0-10 scale: 4 pts correctness/edge cases, 3 pts architecture/API cleanliness, 2 pts tests, 1 pt minimal diff & build health.",
      "artifact_paths": []
    }
  ]
}
```

Set `artifact_paths` only when the task produces built artifacts the judge should inspect (e.g., `dist/report.html`, compiled outputs).

## 2. Build clean condition refs, standalone snapshots, and isolated runs

All three conditions MUST share the **exact same post-Phase-2 executable codebase** (code, types, lints, CI, and tests). Only the unstructured text under test may differ:

- **Condition C (minimal):** Post-Phase-2 code + minimal root instruction file only (at most essential non-inferable build/run commands or empty), **0 project skills**, **0 editor rules**, **0 extra architecture/spec docs** under test.
- **Condition B (domain-only):** Post-Phase-2 code + only the surviving Phase 2 irreducible judgment-call instructions/docs.
- **Condition A (full):** Post-Phase-2 code + original pre-Phase-2 unstructured instructions, skills, editor rules, and docs restored verbatim (e.g., `git checkout <pre-phase2-sha> -- <inventory-paths>`).

Prepare temporary local refs/commits for `A`, `B`, and `C`, then run `snapshot`:

```bash
python3 "$SKILL_ROOT/scripts/ablation_harness.py" snapshot \
  --repo "$REPO" \
  --run-dir "$RUN_DIR" \
  --condition "A=$REF_A" \
  --condition "B=$REF_B" \
  --condition "C=$REF_C" \
  --allowed-paths /tmp/agent-text-inventory.json
```

What `snapshot` guarantees:
- **Fails immediately** if any non-text file (code, lints, tests, build configs) differs across A, B, and C.
- Materializes each condition as a **standalone single-commit git repository** under `$RUN_DIR/sealed/repos/<cond>` with identical neutral commit message (`"Baseline snapshot"`), fixed author/timestamp metadata, zero parent-repo `.git` pointers, zero other refs/history, and zero sibling worktrees.
- Inventories each condition directly (recording deduplicated `diff_text_bytes`, `always_loaded_bytes`, `on_demand_bytes`, and per-file `load_mode` in `$RUN_DIR/sealed/snapshots.json`).

Next, seal `eval-plan.json` into `$RUN_DIR/sealed/eval-plan.json` and copy randomized, neutrally named isolated repos (`run-01`, `run-02`, ...):

```bash
python3 "$SKILL_ROOT/scripts/ablation_harness.py" prepare \
  --run-dir "$RUN_DIR" \
  --plan "$RUN_DIR/eval-plan.json"
```

## 3. Run 3 fresh isolated replicates per condition

Launch every `(task, condition, replicate)` run from `$RUN_DIR/sealed/runs.json` in its assigned `run_path` with:
- **Zero prior conversation history** (fresh session / fresh CLI invocation / fresh subagent).
- **Identical worker model, reasoning effort, tool permissions, and task prompt** verbatim across all runs.
- **No hint** that it is an ablation run or which condition it belongs to.
- **Global context isolation:** Prevent personal/global skills and `~/.claude`/`~/.agents`/`~/.codex` instructions from leaking differently into Condition C:
  - **Claude Code CLI:** Run with `--setting-sources project` (or an isolated `HOME` with auth preserved) and `--output-format stream-json --verbose`, redirecting stdout to `$RUN_DIR/transcripts/<run_id>.jsonl`.
  - **Codex CLI:** Run `codex exec --json --cd "$RUN_PATH"` with an isolated `CODEX_HOME` (carrying auth only, no global `AGENTS.md` or skills), saving JSONL output to `$RUN_DIR/transcripts/<run_id>.jsonl`.
  - **T3 Code / native subagents:** Spawn fresh subagents pointed at each `run_path` with explicit instructions to stay strictly inside that directory, and save each run's transcript log to `$RUN_DIR/transcripts/<run_id>.jsonl` (or `.txt`). Note any user-global harness context that remained constant across A/B/C in the final report.

After each replicate finishes, run the automated probe suite against its run repo (on a copy or after capturing diffs if probes leave build artifacts) and save `$RUN_DIR/probes/<run_id>.json`:

```json
{
  "passed": 7,
  "total": 8,
  "checks": [
    {"name": "unit_tests", "passed": true, "details": "24 passed"},
    {"name": "edge_case_empty_payload", "passed": false, "details": "AssertionError: expected 400"}
  ]
}
```

## 4. Audit transcripts for opens and leaks

Run the transcript audit before unblinding or scoring:

```bash
python3 "$SKILL_ROOT/scripts/ablation_harness.py" audit-transcripts \
  --run-dir "$RUN_DIR"
```

Inspect `$RUN_DIR/transcript-audit.json` and the printed summary:
- **Structured tool-call parsing:** Streams JSONL tool-use inputs only (ignoring system prompts and tool outputs) and resolves paths canonically against each run's sandbox.
- **Passive vs dead:** Separates **always-loaded (passive)** files (injected into the system prompt automatically) from **on-demand never opened** files (docs/skills never read in any replicate).
- **Leak flags:** If any replicate accessed the main repo outside its run directory, read `$RUN_DIR/sealed/`, accessed a sibling `run-*`, pulled in global agent config, or lacks a transcript, **re-run that replicate cleanly** before unblinding.

## 5. Blind candidates and grade with a separate judge model

Build the stripped, randomly ordered judge packets (uses the sealed `$RUN_DIR/sealed/eval-plan.json` automatically):

```bash
python3 "$SKILL_ROOT/scripts/ablation_harness.py" blind \
  --run-dir "$RUN_DIR"
```

This creates `$RUN_DIR/blinded/<task_id>/candidates.json` and per-candidate `diff.patch`, `probes.json`, and `artifacts/` with all repo/run paths, SHAs, git index hashes, and transcripts removed. The unblinding key stays isolated in `$RUN_DIR/sealed/blind_key.json`.

Invoke a **separate judge model** (different model family or clearly distinct model from the worker, e.g., via `delegate_task` with another provider/model or separate CLI) with **strict read scope** limited to `$RUN_DIR/blinded/`:

```text
Grade the blinded candidate diffs and probe results in <RUN_DIR>/blinded/<task_id>/candidates.json.
Do NOT read anything outside <RUN_DIR>/blinded/.
Evaluate every candidate independently against the task prompt and rubric in candidates.json, using only diff.patch, probes.json (if present), and artifacts/ (if present).
Return ONLY valid JSON matching:
{
  "judge_model": "<your model name>",
  "grades": [
    {
      "candidate_id": "cand-xxxxxx",
      "score": 0.0,
      "subscores": {"criterion": 0.0},
      "notes": "Concise evidence citing specific diff hunks or probe outcomes."
    }
  ]
}
```

Save each task's judge output JSON (e.g., `$RUN_DIR/grades/task-1.json`, `$RUN_DIR/grades/task-2.json`).

## 6. Unblind and score

Unblind grades and enforce the sealed pre-registered prune rule mechanically (`--grades` accepts one or more JSON files or a directory; missing `transcript-audit.json` gates the verdict to `INCONCLUSIVE`):

```bash
python3 "$SKILL_ROOT/scripts/ablation_harness.py" score \
  --run-dir "$RUN_DIR" \
  --grades "$RUN_DIR/grades" \
  --out-json "$RUN_DIR/scorecard.json"
```

Return to `SKILL.md` Phase 4 to deliver the report, execute Gate 2 deletions, and harden recurring failure modes in code.

## 7. Cleanup

Remove temporary run repos after Phase 4 (keeps reports/scorecard; add `--all` to delete `$RUN_DIR` completely), and delete any throwaway prep refs/branches from step 2:

```bash
python3 "$SKILL_ROOT/scripts/ablation_harness.py" cleanup \
  --run-dir "$RUN_DIR"
```
