# Step 08 · Hillclimb on the evals
*Phase 3, Build, evaluate & prove in production*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
Improvement must be systematic: fix the most common failure mode, not the most recent case, and prove no regression each time (S1).

## What the FDE does
1. **Set a budget and a stop rule first** (e.g. max N full runs or X € of API cost; stop when criteria are met or two runs bring no gain).
2. Loop:
   1. Run the full golden set, several trials per case (agents are non-deterministic).
   2. Read traces; **cluster failures** by mode.
   3. Patch the top cluster: prompt, tool description, skill, or the ground truth itself when the label is wrong.
   4. Rerun everything; compare with the previous version; check regressions per case.
3. Version every agent release and record which version produced which results.
4. Re-run the model comparison from step 03 on the real eval set; check cost per case and latency, not only accuracy.
5. Touch the held-out set only at the end, once, to check for overfitting.

## Running it with the client
- Weekly 30-minute trace review with SMEs on the top failure clusters. It doubles as expectation management: they see progress and limits.
- Report pass rates per risk tier and critical errors, never one blended number.

## Deliverables
- `engagement/03-build/evals/runs/<version>/results.jsonl` + `summary.json`
- Changelog: version → change → effect

## Exit gate
Acceptance criteria met on the golden set and confirmed on held-out, or stop rule hit and escalated with evidence.

## Pitfalls
- Fixing the latest case; overfitting to individual cases; tuning to the held-out set.
- Uncontrolled cost from repeated full runs: use quick subsets for exploration, full runs for decisions.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
