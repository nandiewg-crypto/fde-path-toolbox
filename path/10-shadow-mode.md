# Step 10 · Run in production shadow mode
*Phase 3, Build, evaluate & prove in production*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
Shadow mode tests the agent on live work without acting on its output (S1). It produces the strongest go-live evidence: same live cases, same rubric, agent vs current process.

## What the FDE does
1. Run the agent alongside the current process on live cases; its output is recorded, never executed.
2. SMEs grade **both** the agent and the human output on the same rubric, ideally blind.
3. Measure cost and latency per case on real traffic.
4. Add every agent error to the golden dataset and keep hillclimbing (versioned).
5. Analyse by case type: where the agent is better, equal, worse. This feeds the phased rollout (step 12).
6. Treat process divergences as discovery findings: update the ARD (the loop back of S2).

## Running it with the client
- Agree the sample size and duration upfront (enough cases per risk tier to be meaningful).
- Blind grading where possible; otherwise rotate graders.
- Share a weekly shadow scorecard with the sponsor: no surprises at step 11.

## Deliverables
- `engagement/03-build/shadow/grades.csv` and `shadow-report.md` (agreement, win/tie/loss, per tier and case type, critical errors, cost, latency)

## Exit gate
Evidence pack complete for the decision owner.

## Pitfalls
- Starting shadow mode late; integration issues that only appear live (S1).
- Grading the agent more harshly (or leniently) than the human.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
