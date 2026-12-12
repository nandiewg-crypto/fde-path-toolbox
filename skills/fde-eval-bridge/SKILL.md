---
name: fde-eval-bridge
description: >-
  Turns the locked acceptance criteria of an enterprise AI agent into an eval specification for the build phase (FDE step 05 to step 07). Generates one eval per risk tier, per critical error and per offline operational metric, with the grader type (code, model with SME rubric and calibration, or human), the exact threshold from the criteria, blocking and hard-fail flags, and the dataset requirements (cases per tier, cases where each critical error could occur, held-out share, trials per case); lists metrics measured later in shadow or production. Critical errors are graded by code or a human, never by an LLM alone. Use when the user says "criteria to evals", "eval spec", "how will we measure the criteria", "graders", "prepare the evals", or once the criteria are signed. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires locked acceptance-criteria.yaml from fde-acceptance-criteria. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-eval-bridge.md).
metadata:
  fde-step: "05"
  fde-phase: "discover-design"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Criteria → evals bridge (FDE step 05 → 07)

Every signed criterion gets a measurement, and every measurement uses the signed threshold. Step 07 builds what this spec describes.

## 0. Precondition
`engagement/02-design/acceptance-criteria.yaml` is **locked** (gate 05 passed). If not, stop: an eval spec on unsigned criteria will be argued at go-live.

## 1. Generate the skeleton
```bash
python scripts/build_eval_spec.py engagement/02-design/acceptance-criteria.yaml --out engagement/02-design/eval-spec.yaml
```
One eval per tier, critical error and offline operational metric, thresholds copied from the criteria, business and shadow metrics listed under `not_offline`.

## 2. Fill the graders
For each eval, following [grader types](references/grader-types.md):
- Choose the cheapest faithful grader. **Code** whenever the answer is a field, an action or a number; **model** only for judgment on free text; **human** for what neither can decide.
- **Critical errors: code or human only.** Write the exact check: which output field or which tool call in the trace (from `tools.yaml` names), and the forbidden value or action.
- Model graders: write the rubric with the SMEs from the ARD decision rules, with pass and fail anchors, and a calibration (agreement ≥ 0.8 with SME labels on ≥ 20 cases).
- Never change a threshold: it comes from the locked criteria.

## 3. Dataset requirements
Confirm with the FDE: cases per tier (≥ the criteria minimums), cases where each critical error **could** occur (otherwise a zero count proves nothing), held-out share, trials per case. Note the data source and the sensitive data handling to agree with security.

## 4. Check
```bash
python scripts/eval_spec_check.py engagement/02-design/eval-spec.yaml \
  --criteria engagement/02-design/acceptance-criteria.yaml --out engagement/02-design/eval-spec.md
```
It fails on a criterion without eval, a threshold that differs from the criteria, a model grading a critical error, a model grader without rubric or calibration, a TODO spec, missing dataset requirements, or a spec built on another criteria version.

## 5. Hand-off
`eval-spec.yaml` is the contract for step 07 (golden dataset, mocks, graders, harness). After a recorded recalibration of the criteria, regenerate or update the spec: the fingerprint check enforces it. Close with: evals per grader type, critical-error checks, dataset needs, and the check result. See [harness](references/harness.md).
