# Step 12 · Plan the rollout
*Phase 5, Sustain*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
A safe rollout limits blast radius and brings users along. Training alone is not enough: people need to know what changes in their daily work, and that overriding the agent is expected (S1).

## What the FDE does
1. Choose the rollout mode: full launch, **phased by case type** (start with the case types that performed best in shadow mode), or time-boxed pilot.
2. Plan human review and **how it reduces over time**, with the evidence required for each reduction (agreed with business and risk).
3. Plan **cutover**, including in-flight cases.
4. Write a **rollback trigger** precise enough that on-call staff can act without a meeting (metric, threshold, window, action, who).
5. Plan training and change management: what changes for each role, how to override, how to report a problem.

## Running it with the client
- Co-write the "what changes for me" sheet with team leads, one per role.
- Frame overrides as signal, not failure: every override is a candidate eval case.
- Agree the review-reduction ladder with risk now, not under pressure later.

## Deliverables
- `engagement/05-sustain/rollout-plan.md` (waves, cutover, review ladder, rollback trigger, training plan, comms)

## Exit gate
Plan approved by business, risk and operations; trainings scheduled; rollback trigger tested in a drill.

## Pitfalls
- A rollback trigger that needs a meeting to interpret.
- Reducing human review on intuition rather than agreed evidence.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
