# Choosing graders

Prefer the cheapest grader that measures the criterion faithfully.

| Grader | Use for | Spec must state | Watch out |
|---|---|---|---|
| **code** | Exact fields (routing value, amounts, IDs), forbidden actions (tool calls), format and schema, latency and cost | The field or trace event checked and the expected value or rule | Check the agent's actions in the trace, not only its final text |
| **model** (LLM judge) | Judgment on free text where code can't decide (quality of a justification, completeness of a summary) | An SME rubric with pass/fail anchors, and a calibration: agreement with SME labels ≥ 0.8 on ≥ 20 cases before use | Never alone on critical errors; re-calibrate when the rubric or model changes |
| **human** (SME) | Critical errors that code can't detect, final calibration, ambiguous cases | Who grades, on which sample, with which rubric | Expensive: target it at critical-error cases and disagreements |

## From criterion to eval
| Criterion type | Metric | Grader | Threshold |
|---|---|---|---|
| Risk tier accuracy | Share correct on the tier's cases | code if ground truth is a field; model with rubric if judgment | `>=` tier target |
| Critical error | Count of occurrences on cases where it could happen | code or human only | `<=` max allowed (usually 0), hard fail |
| Operational (eval) | p95 latency, cost per case from traces | code | `<=` threshold |
| Business / shadow metrics | Measured live, not offline | — | Listed in `not_offline` for steps 10 and 13 |

## Dataset requirements (handed to step 07)
- Minimum cases per tier from the criteria; production proportions otherwise.
- For each critical error, cases where it **could** occur (e.g. claims with fraud signals), so a zero count means something.
- Held-out share (default 20%) never used during hillclimbing.
- Several trials per case (default 3).
