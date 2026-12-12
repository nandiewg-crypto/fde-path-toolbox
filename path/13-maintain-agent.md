# Step 13 · Maintain the agent
*Phase 5, Sustain*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
After go-live the agent must stay aligned with the SOP and keep working. The main risk is agent and SOP drifting apart, so the agent works from old and new guidance at once (S1). The other is the handoff gap: nobody budgeted to maintain it (S2).

## What the FDE does
1. **Name an owner before go-live** (tech lead + SME lead).
2. Keep runbooks, evals, prompts and rollback procedures current; route every change through the standard release process.
3. **Observability**: sampled QA on live cases, regression evals on every change *including model upgrades*, drift alerts (quality, escalation rate, override rate, input mix) and cost alerts.
4. Update the agent whenever the SOP changes, and feed SME decisions on new cases back into the SOP.
5. **Handoff**: run the handoff checklist with the receiving team, so they can operate, evaluate and change the agent without the FDE.
6. Capture reusable patterns (tools, graders, prompts, platform pieces) for the next agent.

## Running it with the client
- Monthly agent review: metrics, overrides, SOP changes, model updates.
- The receiving team runs at least one release (change → eval → staged rollout) with the FDE watching before handoff.

## Deliverables
- `engagement/05-sustain/runbook.md`, alert configuration, eval suite in CI, signed handoff checklist

## Exit gate
Owner named; alerts live; regression suite runs on every change; handoff signed.

## Pitfalls
- SOP updated, agent not (or the reverse).
- Silent model upgrades without regression evals.
- An FDE who remains the only person able to change the agent.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
