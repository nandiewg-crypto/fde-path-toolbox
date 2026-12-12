# Step 05 · Design the acceptance criteria
*Phase 2, Discover & design*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
A bar that moves after results come in is a common cause of go-live delays (S1). Agree how the agent will be judged before the build, with the people who will sign it off. The bar is a go-live gate, not a ceiling.

## What the FDE does
1. Classify outputs into **risk tiers** and set an accuracy target per tier.
2. List the **critical errors**: mistakes that block go-live regardless of average accuracy (e.g. paying a fraudulent claim, disclosing personal data).
3. Define **human-in-the-loop checkpoints** and when they can be reduced.
4. Write the **entitlements**: what the agent can read, write, or must never touch.
5. Specify the **interaction design**: who sees the output, in which tool, with what explanation.
6. Set **business metrics** against the step 02 baseline (cycle time, cost per case, quality).
7. Define **operational metrics** to watch in shadow and production: latency p95, cost per case, escalation rate, override rate.
8. Collect sign-offs from risk, compliance and the business sponsor, then lock the version.

## Running it with the client
- Ask risk and compliance "what result would make you say no?" That list is your critical errors.
- Avoid setting numeric targets before seeing real data: set the tiers and critical errors now, and allow one recalibration of numeric targets after the first eval run on real data, recorded and re-signed.
- Make the comparison fair: the human baseline is measured with the same rubric as the agent.

## Deliverables
- `engagement/02-design/acceptance-criteria.yaml` (versioned, signed)

## Exit gate
All approvers signed; version locked; any later change goes through a recorded re-sign.

## Pitfalls
- "95% accuracy" with no definition of what counts as correct.
- No critical-error list, so one bad case reopens the whole decision at go-live.
- Business metrics without a baseline.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
