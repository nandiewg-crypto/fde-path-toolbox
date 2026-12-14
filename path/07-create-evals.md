# Step 07 · Create the evals
*Phase 3, Build, evaluate & prove in production*

> **Status: draft.** Text to be reviewed with the step's build session.

> Build two families: **gate evals** from `eval-spec.yaml` (step 05) and 4–6 **diagnostic evals** chosen per layer from the [eval metrics map](../docs/eval-metrics-map.md).

## Why
Evals define what "good" means, on realistic data. They are what the hillclimb optimizes, what shadow mode extends and what the go-live decision cites.

## What the FDE does
1. **Agree sensitive data handling with security before any data moves** (S1). Fallback: sanitized and masked historical data.
2. Build a **golden dataset** from production snapshots, ideally *all* cases over a period, keeping production proportions rather than hand-picked cases (S1).
3. Split off a **held-out set** never used during hillclimbing; freeze and version both (content hash).
4. Serve inputs through **mock MCP servers** that match production behaviour.
5. Turn acceptance criteria into **graders**: code-based checks first (exact fields, tool calls, forbidden actions), model-based scoring against SME rubrics only where judgment is needed. Weight graders by error cost; critical errors are hard fails.
6. Keep the **rationale** with every label (why this is the right answer).
7. **Null-baseline gate** (from S3): run trivial agents (empty answer, copy of the input, generic stub) through the graders. Any case or grader they pass is broken and must be fixed before use.
8. Build a lightweight **review UI** so SMEs can read traces and grade.

## Running it with the client
- SMEs write rubrics, engineers write graders, and they review each other.
- Data owners and security sign the data handling note.
- Show SMEs a few graded cases early: disagreement on grading reveals rubric ambiguity.

## Deliverables
- `engagement/03-build/evals/golden.jsonl`, `heldout.jsonl`, `manifest.json` (hashes, proportions, version)
- `graders.py` (or config), rubrics, data-handling note, null-baseline report

## Exit gate
Sets frozen and versioned; graders pass the null-baseline gate; SMEs agree with grader output on a calibration sample.

## Pitfalls
- Hand-picked cases skewed to common paths; synthetic data beyond the first prototype; cleaned inputs.
- Labels without rationale; changing the eval set mid-comparison; tuning to the eval set (S1).
- LLM-judge for things code can check.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
