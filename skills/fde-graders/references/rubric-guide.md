# Writing a rubric for an LLM judge

A judge is only as good as its rubric and its calibration. Write the rubric with the SMEs, from the ARD rules and real outputs.

## Structure
1. **What is graded**: which output, for whom, in one sentence.
2. **PASS when all hold**: 2–4 checkable conditions.
3. **FAIL when any holds**: 2–4 conditions, including the typical failure SMEs saw in the demo.
4. **Two anchors**: one PASS and one FAIL example, real and sanitized.
5. **Inputs**: only the paths the judge needs (`inputs:` in graders.yaml); never the label when the judge must assess without it.
The harness asks the judge for `{"pass": true|false, "reason": "<one sentence>"}`.

## Calibration
- Run the harness once, take `judge-decisions.csv`, and ask an SME to fill `sme_pass` on at least the spec sample (default 20) without seeing the judge's answer.
- Agreement ≥ the spec minimum (default 0.8) and a kappa well above 0 are required; low kappa with high agreement means the classes are unbalanced: add failing cases to the sample.
- Recalibrate when the rubric, the judge model or the agent changes.

## Don'ts
- No judge on what code can check (fields, formats, actions, personal-data patterns).
- No judge alone on a critical error.
- No judge grading its own model's output without calibration evidence.
