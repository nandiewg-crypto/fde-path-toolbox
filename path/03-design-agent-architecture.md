# Step 03 · Design the agent architecture
*Phase 2, Discover & design*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
Automating today's process step by step copies its inefficiencies. This step reimagines the workflow end to end, then decides precisely what the agent does, what stays with people, where review happens and how unhandled cases escalate (S1). It is also where the **LLM choice** and the **agentic pattern** are decided.

## What the FDE does
1. Write the **target-state workflow** at the same level of detail as the current state, so SMEs can compare side by side.
2. For each step, decide: agent / human / human review of agent output / deterministic code.
3. Pick the **pattern**, from simplest to most autonomous: single call → prompt chain → routing → parallelization → orchestrator-workers → evaluator-optimizer → autonomous agent (S4). Use the simplest pattern that meets the acceptance criteria.
4. Define triggers, tools, decision points, escalation paths, and any sub-agent split (only when context or permissions require it).
5. **Choose the model(s)** with a weighted decision matrix: task quality on a pilot sample, latency, cost per case at expected volume, context window, tool-use reliability, data residency and hosting constraints, vendor terms. Consider tiering (a smaller model for routing/extraction, a larger one for judgment). Re-validate on evals in step 08.

## Running it with the client
- Walk SMEs through current vs target state side by side. Ask, for each removed activity, "who does this now, and does anyone downstream rely on it?"
- Check dependent workflows: reports, audits, other teams that consume the output.
- Make the human-review points explicit and owned. Risk and compliance should see them now, not at step 11.
- Present the model choice as a reversible decision with evidence, not as a vendor preference.

## Deliverables
- `engagement/02-design/architecture.md` (target-state workflow, pattern, components, escalation, model choice with matrix)
- `engagement/02-design/model-matrix.yaml`

## Exit gate
SMEs confirm the target state covers everything done today (or explicitly drops it); risk has seen the review points; model shortlist agreed for evaluation.

## Pitfalls
- Silently dropping an activity people do today (e.g. a check that feeds an audit).
- Choosing an autonomous agent where a fixed workflow would do.
- Choosing the model on public benchmarks instead of on the client's own cases.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
