# Phase 5 · Sustain: Step 12 · Plan the rollout

## Why
The goal is to launch the agent safely, with a path to reducing human review as it earns trust (S1). A safe rollout limits the blast radius of what shadow mode did not show, and brings users along. Training alone is not enough: explaining how the agent works often does not change how people work (S1).

## Goals of the step
- A rollout shape chosen from the evidence: all at once, case types first, or a time-boxed pilot (S1). A phased rollout starts with the case types where the agent did best in shadow mode (S1).
- A human-review level at launch and a ladder to reduce it once business and risk agree the evidence supports it (S1).
- A cutover planned before go-live, including cases already in flight (S1).
- A rollback trigger specific enough for the on-call person to act on without a meeting (S1), tested in a drill.
- Users trained on what the agent does and does not do, how to escalate and how to override it, with overriding presented as expected (S1); and for each user group, what gets easier, what changes in their day, what stays with them (S1).

## What the FDE does
1. **Read the readiness table** from shadow mode (step 10) and propose the shape. Phased is the default when any case type is not ready; a not-ready case type waits in a later wave with the evidence it needs, or is excluded with a reason.
2. **Write the review ladder** with risk and the DRI: the level signed at step 05 applies from go-live; each reduction needs a minimum duration, zero critical errors, metric conditions and named approvers.
3. **Plan the cutover** with operations: date, cases in flight, freeze, communication.
4. **Design the rollback trigger** with on-call and the DRI: conditions on metrics the production monitor computes, each with a threshold no looser than the signed one, a window and a minimum case count; a confirmed critical error always triggers. Then the action and who acts. **Run a drill.**
5. **Change management**: co-write a "what changes for me" row per role with the team leads; schedule training; plan the first weeks' communication (including "what we learned from your overrides").
6. **Check the plan, write the trigger into the deployment manifest, regenerate the runbook**, get approvals from business, risk and operations.

## Running it with the client
- **Users and their trainers** own the training; **business and risk** own the review levels; **on-call and the build team** own cutover and rollback (S1).
- **Overrides are signal, not failure.** Every override is a candidate eval case and is reviewed weekly with the team.
- **Agree the review ladder now**, while nobody is under pressure to cut review costs.
- **Rehearse the rollback** with the person who will be on call the first week, not with the FDE.

## Deliverables
| Deliverable | Content | Tool |
|---|---|---|
| `05-sustain/rollout.yaml` → `rollout-plan.md` | Waves, exclusions, review ladder, cutover, rollback trigger with drill, training per role, communication, approvals | `fde-rollout-plan` |
| `03-build/deploy/deployment.yaml` (`rollback.trigger`) | The checked trigger, single source for the runbook and the monitor | `fde-rollout-plan` |
| `03-build/deploy/runbook.md` | Regenerated with the trigger | `fde-runbook` |

## Exit gate
Plan approved by business, risk and operations; wave 1 contains only case types ready in shadow mode; trainings scheduled; rollback trigger in the deployment manifest and tested in a drill. (The source does not define an exit gate for this step (S1); this is the path's.)

## Pitfalls
- **Training as the whole change plan**: people learn how the agent works and keep working as before (S1).
- **A rollback trigger that needs a meeting to interpret**: "if quality drops significantly".
- **A trigger without a minimum case count**: one bad hour rolls back a good agent; or a threshold looser than the signed one.
- **Reducing human review on intuition** or under cost pressure instead of agreed evidence.
- **Forgetting cases in flight** at cutover: two processes handling the same case.
- **A big-bang launch** when shadow mode showed weak case types.
- **Overrides framed as mistakes**: users stop overriding and the agent stops learning.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-rollout-plan`](../skills/fde-rollout-plan/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Rollout shape and waves from shadow readiness (wave 1 = ready case types only), review ladder with evidence and approvers, cutover, **rollback trigger** checked for actionability (metric, threshold not looser than signed, window, minimum cases, action, who, drill) and **written into the deployment manifest**, training and change management per role |

Reused: `fde-runbook` (regenerate with the trigger), `fde-shadow-report` (wave 2 entry evidence).

Connectors: knowledge base (training material), paging tool (on-call rotation), org chart (roles affected).
