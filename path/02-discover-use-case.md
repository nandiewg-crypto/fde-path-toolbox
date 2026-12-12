# Step 02 · Discover the use case
*Phase 2, Discover & design*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
The real process is rarely the documented one. Knowledge is outdated, undocumented or held by people with no time to share it, and risks found late (the week before go-live) are the most expensive (S1). Discovery captures how the work is actually done and sets the baseline every later claim is measured against.

## What the FDE does
1. Open the **Agent Requirement Document (ARD)** on day one and keep it living. Seven sections: business problem; current-state workflow; proposed scope; guardrails and human review; evaluation and success criteria; security and governance; roles, risks and timeline (S1).
2. Run deep-dive sessions with SMEs and engineers; observe the workflow end to end on real cases, including exceptions.
3. Record **baseline metrics**: volume, cycle time, error rate, quality. Without a baseline, "the agent is better" is unprovable.
4. Record sessions (with consent) and use the model to extract steps, decision rules, exceptions and contradictions from transcripts.
5. Produce the **Deployment Intent Note**: a one-page summary of the ARD for sponsors (problem, scope, what changes for whom, success measure, risks, decision needed).

## Running it with the client
- Shadow the work, don't just interview about it: "show me the last three cases you handled" beats "describe your process".
- Ask for exceptions explicitly: "when does this go wrong?", "what do you escalate?", "what do new joiners get wrong?"
- Identify the business DRI (accountable) versus the SMEs (knowledgeable). Get 2 hours per week of SME time committed for the whole engagement.
- Start the security review and access requests this week, in parallel.
- Play back the current-state workflow to SMEs in writing; their corrections are the most valuable output of the step.

## Deliverables
- `engagement/01-discovery/ard.md` (v1, then living)
- `engagement/01-discovery/baseline.yaml`
- `engagement/01-discovery/intent-note.md`
- Session notes and open-questions log

## Exit gate
ARD v1 complete on sections 1–3 and 6, reviewed by the business DRI; baseline recorded; open questions owned and dated.

## Pitfalls
- Treating the SOP as the truth. Compare it to observed practice and log every divergence.
- Discovery done by interview only, with no observation of real cases.
- Waiting for the ARD to be "finished" before starting access and security work.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
