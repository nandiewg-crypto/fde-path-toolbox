---
name: fde-graders
description: >-
  Writes and validates the graders that score an enterprise AI agent (FDE step 07, Evaluate). Turns each eval of the locked eval specification into a declarative gate grader (code checks on outputs and traces, count of critical-error violations, latency and cost, calibrated LLM judge with an SME rubric, or SME grades), adds 4 to 6 diagnostic graders chosen per layer from the eval metrics map (retrieval, generation, safety, agent behaviour, operations), then validates them: coverage of the spec, null-baseline agents (empty, echo, majority) that must fail, and judge calibration against SME labels with agreement and Cohen's kappa. Use when the user says "graders", "write the graders", "LLM judge", "rubric", "calibrate the judge", "null baseline", "which metrics", or prepares evals. Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires eval-spec.yaml (fde-eval-bridge) and a frozen dataset (fde-golden-dataset). Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-graders.md).
metadata:
  fde-step: "07"
  fde-phase: "build-evaluate"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# Graders (FDE step 07)

Gate graders implement the signed criteria exactly; diagnostic graders show where the agent breaks. Neither is trusted before validation.

## 1. Skeleton from the eval spec
```bash
python scripts/init_graders.py engagement/02-design/eval-spec.yaml --out engagement/03-build/evals/graders.yaml
```
One gate grader per eval, with the type fixed by the spec; thresholds stay in `eval-spec.yaml`.

## 2. Write the gate graders
Use the declarative kinds of [the grader reference](references/grader-reference.md) (no free code): `match` (share of cases where output fields equal or contain the label), `count` (critical-error violations, sliced to the cases where the error could occur), `latency_pXX`, `cost_per_case`, `human` (SME grades from a CSV), `model` (judge with a rubric).
- Paths: `output.<step>.<field>`, `label.<field>`, `case.<field>`, `run.<field>`; compare to the label with `ref`.
- **Critical errors: code or human only.** A model never grades them alone.
- Weight by error cost through the spec (critical errors are hard fails), not by inventing weights here.

## 3. Choose 4–6 diagnostic graders
From the [eval metrics map](../../docs/eval-metrics-map.md) and the commented menu in the skeleton, pick the metrics that match the use case (e.g. a workflow agent: task success, tool-call accuracy, steps per task, leakage, consistency; a document assistant: faithfulness, citation accuracy, completeness, context recall). Give each its `layer` and an informative `target`. They never gate go-live.

## 4. Rubrics for model judges
Write each rubric with the SMEs ([rubric guide](references/rubric-guide.md)): PASS and FAIL conditions, two anchors, the inputs the judge sees. The judge uses the model of the `judge` role (step 03).

## 5. Validate
```bash
python scripts/validate_graders.py engagement/03-build/evals/graders.yaml \
  --dataset engagement/03-build/evals/datasets/v1 --calibration engagement/03-build/evals/calibration.csv \
  --out engagement/03-build/evals/graders-report.md
```
- **Coverage**: every eval of the spec has its grader, types match, no threshold duplicated, rubrics exist.
- **Null baselines**: an empty, an echo and a majority-class agent are graded without calling any model; a gate grader they pass is broken (or its threshold meaningless); scoring within 10 points of a threshold is flagged.
- **Calibration**: `calibration.csv` holds the judge's decisions (`judge-decisions.csv` from a harness run) with an SME verdict per case; agreement and kappa must reach the spec minimum on the spec sample.
Fix and rerun until it passes. Report to the FDE what the null baselines revealed: it often says more about the dataset than about the graders.

See [harness](references/harness.md).
