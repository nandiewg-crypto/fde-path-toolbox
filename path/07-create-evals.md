# Phase 3 · Build, evaluate & prove in production: Step 07 · Create the evals

## Why
Evals define what "good" means, on the client's real cases: they are what the hillclimb optimizes (08), what shadow mode extends (10) and what the go-live decision cites (11). The closer the eval data is to production, the better (S1).

## Goals of the step
- **Golden dataset** of real cases in production proportions, **frozen and versioned**, plus a **held-out set** never used while improving the agent
- **Mocks** serving the same snapshot, behaving like production
- **Gate graders** implementing `eval-spec.yaml` exactly (step 05), plus **4–6 diagnostic graders** chosen per layer from the [eval metrics map](../docs/eval-metrics-map.md)
- **Graders validated**: null baselines fail, LLM judges calibrated against SME labels
- **One-command harness** that runs every case, grades and reports by layer and slice, with every version recorded
- **Sensitive data handling signed** before any data moves

## What the FDE does
1. **Agree sensitive data handling before any data moves** (S1), signed by security and the data owner.
2. **Build the golden dataset**: ideally a snapshot of every production system the agent reads, covering all cases in a period; otherwise sanitized, masked history that keeps the real mess; synthetic data only for first prototypes (S1). Add the SME-approved candidate cases from the step 06 demo. → `fde-golden-dataset`
3. **Freeze inputs as the agent sees them** (no pre-cleaning, no cherry-picking), match production proportions, keep the **rationale** of every label, split the **held-out set**, version and lock (S1). → `fde-golden-dataset`
4. **Feed the mocks** with the same snapshot so they match production.
5. **Turn the criteria into graders**: code checks where answers can be matched, a model score against an SME-drafted rubric for judgment calls with SMEs reviewing a sample, weighted by error cost (S1); critical errors by code or a human only. → `fde-graders`
6. **Pick 4–6 diagnostic metrics** by layer (retrieval, generation, safety, agent behaviour, operations) to see where the agent breaks. → `fde-graders`
7. **Validate the graders**: an empty, an echo and a majority-class agent must fail (S3); judges agree with SMEs on a calibration sample. → `fde-graders`
8. **Run everything with one command**: every case several times through the step 06 runner, graded, reported by layer and slice, with dataset, spec and prompt versions recorded (S1). → `fde-eval-harness`

## Running it with the client
- **SMEs write rubrics, engineers write graders**, and each reviews the other's work.
- **SMEs review outputs rather than invent cases**: their time is better spent labelling and reviewing (S1).
- Show a few graded cases early: SME disagreement with a grader reveals an ambiguous rubric.
- Present results **by slice**: "multi-peril claims fail" is actionable, "96.9%" is not.
- The **data owner and security sign** the data handling note.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Data handling note (signed) | engagement knowledge base | — |
| Frozen golden and held-out sets with manifest and changelog | `engagement/03-build/evals/datasets/<version>/` | fde-golden-dataset |
| Gate and diagnostic graders, judge rubrics | `engagement/03-build/evals/graders.yaml`, `rubrics/` | fde-graders |
| Graders validation (null baselines, calibration) | `graders-report.md` | fde-graders |
| Eval runs (report, results, review sheet, judge decisions, human queue) | `engagement/03-build/evals/runs/<id>/` | fde-eval-harness |

## Exit gate
Data handling signed · dataset frozen with fingerprints, counts meeting the eval spec · every eval of `eval-spec.yaml` has a gate grader · `validate_graders.py` passes (coverage, null baselines, calibration) · a baseline eval run exists with its versions recorded. The gate itself does not need to pass yet: closing the gap is step 08.

## Pitfalls
- **Historical data skewed toward common paths**, rarely recording the reasoning (S1).
- **Synthetic data beyond the first prototypes**: hard to bring to good eval quality (S1).
- **Cleaned or cherry-picked inputs**.
- **Tuning to the eval set** through repeated prompt and skill changes; touching the held-out set while improving (S1).
- **Wrong cases in a small set** distorting comparisons: correct them in a new version with a changelog, never in the frozen one (S1).
- **Pass/fail labels without rationale**: you learn the agent is wrong, not why (S1).
- **Asking SMEs to craft test cases** instead of reviewing outputs (S1).
- **An LLM judge where code can check**, or deciding a critical error alone; an uncalibrated judge.
- **A grader that a do-nothing agent passes**, or a threshold barely above a majority-class agent.
- **Moving data before security agreed**.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-golden-dataset`](../skills/fde-golden-dataset/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Assemble real cases and approved demo candidates; check labels, rationale, counts per tier and critical error, personal data; stratified held-out split; freeze with fingerprints; corrections as new versions |
| [`fde-graders`](../skills/fde-graders/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Declarative gate graders from the eval spec, 4–6 diagnostic graders by layer, judge rubrics; validation by coverage, null baselines and judge calibration |
| [`fde-eval-harness`](../skills/fde-eval-harness/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | One command: frozen-dataset check, N trials per case through the prototype runner, grading, gate against locked thresholds, report by layer and slice, review sheet, judge decisions, human queue; held-out protection |

Connectors (read-only): data platform or case system (snapshots), knowledge base (data handling policy), model APIs for the agent and the judges.
