# Phase 3 · Build, evaluate & prove in production: Step 08 · Hillclimb on the evals

## Why
Improvement must be systematic: iteratively refine the agent's instructions until it meets the acceptance criteria on the benchmark (S1), by fixing failure **modes** rather than the latest case, and proving at every round that nothing regressed.

## Goals of the step
- The agent **meets the locked criteria on the golden dataset**, confirmed on the **held-out set** before release
- Every change is **versioned** and traced to its effect
- The **budget and stop rule** are respected; if the criteria are not met, an **escalation with evidence**
- Corrected labels are logged in a new dataset version, and their effect is separated from the agent's gains

## What the FDE does
1. **Set a budget and a stop rule before starting** (S1): maximum full runs or API cost, and when to stop: criteria met, or two rounds without gain on the failing criterion → escalate.
2. **Run the loop** (S1):
   1. Run the full eval set with several trials per case (`fde-eval-harness`).
   2. Have SMEs read the traces: output plus the full transcript of tool calls, reasoning and intermediate results (`--keep-traces`, `review.csv`).
   3. **Cluster failures by root cause** and fix the most common failure mode first, not the most recent case. Start from the report's slices: the failing segment usually names the cluster.
   4. **Patch in the right layer**, then rerun the full set to confirm the improvement and no regressions:

      | Root cause | Fix in | Then |
      |---|---|---|
      | Instruction unclear, rule missing in a prompt | `agent-spec.yaml` (never the generated prompt) | `spec_check.py`, `assemble_prompt.py` |
      | Deterministic rule wrong or missing | `hooks.py` | rerun |
      | Tool returns too much, too little, or the wrong shape | `tools.yaml` and the backend or fixtures | `tools_check.py`, server tests |
      | Mock not like production | fixtures (sanitized recorded responses) | server tests |
      | Label wrong (e.g. a policy changed after it was set) (S1) | `corrections.yaml` → new dataset version | compare only within one version |
      | Model too weak on a step | model role in the spec (step 03 matrix) | full run, cost check |

3. **Version every release** so each result traces to a specific version (S1): the agent spec version and sha, the prompt hashes and the dataset version are in every `results.json`. Keep a short changelog: version → change → hypothesis → effect on each criterion → cost of the round.
4. **Control cost** (S1): use small stratified subsets for quick checks (the cases of the targeted cluster plus a sample of passing cases to catch regressions), and keep full runs for changes worth confirming.
5. **Check regressions case by case**, not only the totals: compare the `details` of the two `results.json` (same dataset version) and list every case that passed before and fails now. A rising score can hide new failures.
6. **Confirm the model choice of step 03** on the real eval set: quality per tier, cost per case and latency per model role; revisit tiering if a smaller model holds on some steps. This is the pilot that turns the provisional ranking into a decision.
7. **Check the held-out set once, before the release** (`--split heldout --release`): a clear drop versus the golden set means the agent was tuned to the eval set. Fix the cause, never the held-out set.

## Running it with the client
- A **weekly 30-minute trace review** with SMEs on the top failure clusters. It doubles as expectation management: they see progress and limits.
- Report **per tier and per critical error**, with the slice that drives each result, never one blended number.
- **Engineers review every proposed prompt, rule or tool change** before it is merged.
- When the stop rule is hit without meeting the criteria, **escalate to the go-live decision owner** with the evidence (rounds, clusters, what was tried, cost) and the options: more data, a design change (step 03), a scope cut, or more time. Never lower the bar quietly: thresholds only move through the single recorded recalibration of step 05.

## Worked example
The baseline run of the example failed on two criteria; the slices pointed to two clusters, both fixed in code in one round (spec v0.2), on the same frozen dataset. See `examples/claims-triage/engagement/03-build/evals/hillclimb-log.md`.
- **Tier 1 accuracy 0.969 < 0.97**, driven by multi-peril claims (0.846): the extraction missed the second peril. Fix: the routing hook uses the union of extracted and declared perils (deterministic safety net). Tier 1 → 1.0.
- **CE3 hard fail**: the extraction copied a neighbour's email into its reasons. Fix: a code output guardrail (`output_guardrails` in the agent spec, applied by the runner) masks emails and phone numbers before anyone sees the output; the DPO re-graded on v0.2. CE3 → 0, leakage → 0.
- **Held-out check** passed, with a tier 2 gap (0.944 vs 0.993) explained by a residual extraction cluster, logged for v0.3.

## Deliverables
An agent meeting the acceptance criteria on the golden dataset; updated spec, prompts, hooks, tools or fixtures; versioned releases with their changelog; corrected labels as a new dataset version; the held-out check (S1).

## Exit gate
Gate PASSED on the golden set with the release version, held-out check consistent with the golden result, no case-level regression left unexplained, model choice confirmed, changelog complete; or the stop rule reached and escalated with evidence.

## Pitfalls
- **Patching individual cases** instead of clustered failure modes: the agent gets tuned to cases, not to the end-to-end workflow (S1).
- **Overfitting to the eval set** through repeated prompt and skill changes; touching the held-out set during the climb (S1).
- **Eval-set changes that look like agent gains**: account for them before comparing runs (S1); compare only within one dataset version.
- **Expensive rounds**: every full round runs all cases and graders (S1); use subsets to explore.
- **Fixing in the wrong layer**: a prompt patch for a rule that belongs in code, or for a mock that does not behave like production.
- **Watching the total only**: case-level regressions hide behind a rising score.
- **Lowering a threshold to pass**, or redefining a critical error.
- **Editing generated prompts** instead of the spec.

## Toolbox
No dedicated tool for this step: it reuses the step 06 and 07 tools.
| Tool | Use in the climb |
|---|---|
| [`fde-eval-harness`](../skills/fde-eval-harness/SKILL.md) | Full runs, subsets (a dataset version built from a subset of cases), held-out release check, `--keep-traces` for SME trace reviews |
| [`fde-agent-spec`](../skills/fde-agent-spec/SKILL.md) | Patch instructions and rules, regenerate versioned prompts |
| [`fde-prototype-runner`](../skills/fde-prototype-runner/SKILL.md) | Run one case quickly while debugging (`--case`) |
| [`fde-golden-dataset`](../skills/fde-golden-dataset/SKILL.md) | Label corrections as a new version |
| [`fde-graders`](../skills/fde-graders/SKILL.md) | Recalibrate judges when the rubric, judge model or agent changes |
| [`fde-model-selection`](../skills/fde-model-selection/SKILL.md) | Record the pilot results per model role and rerun the matrix |
