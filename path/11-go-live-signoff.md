# Step 11 · Finalize go-live sign-off
*Phase 4, Go live*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
Go-live is a decision on evidence against criteria agreed at step 05. Without a single decision owner, the decision stalls (S1).

## What the FDE does
1. Compile the evidence against each acceptance criterion: eval results (golden + held-out), shadow results, smoke test, critical errors observed.
2. Check **operations readiness**: named owner, rollback trigger, trained team, governance documents updated to reflect the new process (S1).
3. Produce the **decision record**: criterion by criterion (met / not met / waived with justification), risks accepted, conditions attached (e.g. human review on tier-1 cases for 30 days).
4. Get the decision recorded by the named decision owner, with sign-off from the business sponsor and governance stakeholders.

## Running it with the client
- Send the decision record 48 hours before the meeting; the meeting is for the decision, not for discovering data.
- Pre-wire risk and compliance individually.
- A "go with conditions" or a "no-go with a plan" is a legitimate outcome. Record it the same way.

## Deliverables
- `engagement/04-golive/decision-record.md` (signed)

## Exit gate
Recorded go / go-with-conditions / no-go by the named owner.

## Pitfalls
- No single owner; governance docs that still describe the old process; ops not ready.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
