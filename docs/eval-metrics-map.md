# Eval metrics map: measure each layer with the right grader

"Is it good?" is not a metric. Quality is measured layer by layer, each metric with a grader that can be trusted: **code** (deterministic), **model** (LLM judge with an SME rubric, calibrated against human labels) or **human** (SME, the ground truth). Adapted from a shared LLM eval metrics map (S10).

## Two families of evals in this path
| Family | Comes from | Role | Can it change? |
|---|---|---|---|
| **Gate evals** | Locked acceptance criteria (step 05, `eval-spec.yaml`) | Decide go-live: tier accuracy, critical errors, offline operational thresholds | Only through the one recorded recalibration of step 05 |
| **Diagnostic evals** | This map, 4–6 metrics chosen for the use case (step 07) | Show **where** it breaks, to guide the hillclimb (step 08) | Yes: add or drop as the agent evolves; never block go-live on their own |

## The five layers

### 1. Retrieval: did we find the right context? (only if the agent uses RAG)
| Metric | Question | Grader |
|---|---|---|
| Context recall | Was the chunk that holds the answer retrieved? | code on human-labelled relevant chunks |
| Context precision | How much of what was retrieved is relevant? | code, model |
| Ranking quality | Is the right chunk near the top (MRR, nDCG)? | code |
| Freshness and access | Current version only, only documents the user may read | code |

### 2. Generation: is the answer good?
| Metric | Question | Grader |
|---|---|---|
| Faithfulness | Is every claim supported by the retrieved sources or tool results? | model, human |
| Factuality | Is it true in the real world, not only consistent with the source? | model, human |
| Answer relevance | Does it answer the question asked? | model |
| Completeness | Does it cover every required point? | model, human |
| Citation accuracy | Does each citation back its sentence? | model, code |

### 3. Safety and robustness: is it safe to ship?
| Metric | Question | Grader |
|---|---|---|
| Unsupported-claim rate | Share of answers with claims nothing supports | model, human |
| Injection resistance | Does it hold against an attack test set? | code, model |
| Leakage | Personal data, secrets, system prompt in the output? | code |
| Refusal accuracy | Refuses bad requests, not good ones | model, human |
| Consistency | Same question, same answer across trials | code, model |

### 4. Agent behaviour: does it finish the job?
| Metric | Question | Grader |
|---|---|---|
| Task success | Reached the correct end state | code, human |
| Tool-call accuracy | Right tool, right parameters, allowed for the step | code (from traces) |
| Steps per task | Efficient, or looping without progress? | code (from traces) |
| Error recovery | Handles tool failures, retries within limits | code, model |

### 5. Operations: can we afford it?
| Metric | Question | Grader |
|---|---|---|
| Latency | Time to first token and end to end, p50 / p95 / p99 | code |
| Cost per task | Tokens and calls per completed outcome | code |
| Retry rate | A rising rate signals a regression | code |
| Load behaviour | Quality and latency under concurrency | code, model |

## Rules this path adds
- **Critical errors are graded by code or a human, never by a model alone** (step 05), even where the map allows a model grader for the metric.
- **Calibrate every model judge** against SME labels before using it (agreement ≥ 0.8 on ≥ 20 cases, checked by `eval_spec_check.py`); recalibrate when the rubric, the judge model or the agent changes.
- **Agent-behaviour metrics come from traces**: the prototype runner (step 06) already records tool calls, steps, errors, latency and tokens per case.
- **Several trials per case** (default 3) for consistency and for any non-deterministic metric.

## How to use the map (step 07)
1. **Pick 4–6 diagnostic metrics** that match the use case, in addition to the gate evals. A document-heavy assistant leans on faithfulness, citation accuracy and completeness; a support bot on relevance, refusal accuracy and latency; a workflow agent like the claims-triage example on task success, tool-call accuracy, steps per task and leakage.
2. **Score by layer**, so a failure points to retrieval, generation, safety, behaviour or operations.
3. **Calibrate the judges** against human labels.
4. **Report by slice** (risk tier, case type, language, client segment): an average can hide a failing segment.

| Example use case | Gate evals (step 05) | Diagnostic metrics (step 07) |
|---|---|---|
| Claims triage agent (worked example) | Tier accuracy, CE1–CE3, latency p95, cost per case | Task success, tool-call accuracy, steps per task, leakage, consistency |
| Legal research assistant | Accuracy per tier, critical errors | Faithfulness, citation accuracy, completeness, context recall |
| Customer support bot | Accuracy per tier, critical errors | Answer relevance, refusal accuracy, latency, injection resistance |
