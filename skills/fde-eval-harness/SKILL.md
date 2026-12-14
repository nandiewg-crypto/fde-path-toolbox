---
name: fde-eval-harness
description: >-
  Runs the evals of an enterprise AI agent in one command (FDE step 07, reused in step 08). Checks the golden dataset is frozen, runs every case several times through the step 06 prototype runner (same spec, prompts, hooks and MCP mocks), grades with the validated gate and diagnostic graders, decides the gate against the locked thresholds (passed, failed, or pending human grades), and reports by layer and by slice (tier, case type) with every version recorded (dataset, spec, prompts, provider, models). Protects the held-out set (release flag, usage log) and exports a review sheet for SMEs, judge decisions for calibration and a queue of pending human grades. Use when the user says "run the evals", "eval harness", "score the agent", "how good is it", "gate status", "check the held-out set". Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML and the MCP Python SDK. Uses the sibling skills fde-prototype-runner (runner) and fde-graders (grader engine); override with --runner and --graders-lib. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-eval-harness.md).
metadata:
  fde-step: "07"
  fde-phase: "build-evaluate"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Eval harness (FDE step 07)

One command runs every case, grades the results and reports a score, so every change can be judged on evidence.

## 0. Preconditions
A frozen dataset (`fde-golden-dataset`), validated graders (`fde-graders`), the prototype (`fde-agent-spec`, `fde-prototype-runner`, mocks).

## 1. Run
```bash
python scripts/run_evals.py --dataset engagement/03-build/evals/datasets/v1 \
  --graders engagement/03-build/evals/graders.yaml --spec engagement/03-build/agent-spec.yaml \
  --prompts engagement/03-build/prompts --servers engagement/03-build/mcp-servers --hooks engagement/03-build/hooks.py \
  --provider anthropic --human-grades engagement/03-build/evals/human-grades.csv \
  --out engagement/03-build/evals/runs --label "baseline"
```
- Trials per case come from the eval spec (default 3). `--provider replay` runs without model keys.
- The dataset fingerprints are checked; a modified dataset is refused.
- `--split heldout` requires `--release` and is logged: use it only before a release, never while improving the agent.
- `--keep-traces` copies every case trace into the run folder; `--fail-on-gate` exits 1 unless the gate passes (CI).

## 2. Read the report
`runs/<id>/report.md`: gate status, gate evals against thresholds, diagnostics by layer, **slices** (the segment that fails is usually the story), failures to review. Explain results to the FDE in that order: gate → which criterion → which slice → which layer → example cases.

## 3. Close the loops
- **Human grades**: `human-queue.csv` lists the cases waiting for an SME grade; fill `value` (violation count or 1/0), `grader`, `rationale` into `human-grades.csv` and rerun. The gate stays PENDING until then.
- **Judge calibration**: give `judge-decisions.csv` to an SME to fill `sme_pass`, save it as `calibration.csv`, run `validate_graders.py`.
- **SME review**: `review.csv` (feedback format of `fde-sme-demo`) lists failed cases; SME verdicts go through `feedback_to_cases.py` and become candidates for the **next** dataset version, never edits of the frozen one.

## 4. Record
Keep each run folder: `results.json` holds the dataset version and fingerprints, agent spec sha, prompt hashes, provider and models. Step 08 compares runs only on the same dataset version. Close with: gate status, failing criteria and their slices, diagnostic highlights, pending grades, and the next action. See [harness](references/harness.md).
