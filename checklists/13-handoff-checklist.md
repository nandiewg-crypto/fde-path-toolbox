# Step 13 · Handoff checklist

Copy to `engagement/05-sustain/handoff-checklist.md`. The handoff is complete when every item is checked and signed by the receiving team. Goal: people beyond the original build team can run and change the agent (S1).

## Ownership
- [ ] Agent owner named before go-live: use case tech lead ____ and SME lead ____ (S1)
- [ ] Owner listed in deployment.yaml contacts and the runbook
- [ ] Budget for maintenance agreed for the next 12 months (who pays for runs, reviews, changes)

## Operate
- [ ] Receiving team ran the start, stop, deploy and rollback procedures themselves (runbook)
- [ ] On-call rotation includes the receiving team; they acknowledged the rollback trigger
- [ ] Weekly health check scheduled; summary goes to the owner; first three weeks reviewed together
- [ ] Alerts route to the receiving team (thresholds from the signed criteria)

## Evaluate
- [ ] Eval suite (dataset, graders, harness) runs in the client's CI on every change, including model upgrades (S1)
- [ ] Receiving team can add a case to a new dataset version and explain the gate result
- [ ] Sampled QA in place, with SMEs named and time booked

## Change
- [ ] Prompts, tools and model changes go through the company's release process: review, evals, staged rollout (S1)
- [ ] SOP change procedure updated: any SOP change triggers an agent update on the same date; SME decisions flow back into the SOP (S1)
- [ ] Receiving team ran one full release (change → eval → held-out → conformance → staged rollout) without the FDE at the keyboard

## Knowledge
- [ ] ARD, target state, tool catalogue, acceptance criteria, agent spec and runbook are current and stored in the client's knowledge base
- [ ] Monthly agent review in the calendar, with the agenda
- [ ] Reusable pieces (MCP servers, graders, prompts, platform components) catalogued for the next agent
- [ ] Feedback sent to product, platform or vendor teams: recurring failure patterns, missing capabilities

## Sign-off
| Role | Name | Date |
|---|---|---|
| Agent owner (tech lead) | | |
| Agent owner (SME lead) | | |
| Business DRI | | |
| FDE | | |
