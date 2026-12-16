# Phase 4 · Go live: Step 11 · Finalize go-live sign-off

## Why
Go-live should be close to mechanical: the go/no-go is decided from evidence already gathered against criteria agreed in Phase 2 (S1). The approvers are confirming a bar they set themselves (S1). Two things usually stall or spoil it: **no single decision owner**, so several stakeholders each hold part of the decision; and **operations not ready**: no named owner, no rollback trigger, no trained team, and in regulated settings governance documents that still describe the old process (S1).

## Goals of the step
- Every criterion signed at step 05 shown with its evidence: offline release gate, held-out check, live shadow result.
- Operations readiness demonstrated, not asserted.
- One recorded decision (go, go with conditions, no-go) by the single decision owner, consistent with the evidence.
- Sign-off by the business sponsor and every required governance stakeholder (S1).

## What the FDE does
1. **Prepare steps 11 and 12 together.** The rollout plan (step 12) supplies the rollback trigger, the training plan and the conditions the decision will reference.
2. **Compile the record** one week before the meeting: criteria × evidence, operations readiness, recommendation. Close every gap you can (missing evidence, open checklist items, untested trigger).
3. **Handle what is not met.** A non-critical criterion can be waived with a written justification approved by risk; a critical error cannot be waived: fix and re-evaluate, or it is a no-go. Write the conditions (phased waves, review level, re-check date).
4. **Pre-wire** risk, compliance and the sponsor individually; send the record 48 hours before.
5. **Run the meeting for the decision**, then record it with its rationale and collect the sign-offs.
6. **Publish** the signed record where governance keeps decisions; update the runbook contacts if owners changed.

## Running it with the client
- **Name the decision owner out loud** at the start of the meeting: the person named in the criteria. Others advise.
- **Same numbers for everyone.** The record is generated from the reports; nobody brings their own slide with different figures.
- **No-go is not failure.** A "no-go with a plan" (what must change, by when, re-check date) is recorded the same way and keeps trust.
- **Regulated settings:** confirm the governance documents (procedures, delegation of authority, model inventory) now describe the agent's role before the meeting, not after.

## Deliverables
| Deliverable | Content | Tool |
|---|---|---|
| `04-golive/production-readiness-checklist.md` | Filled copy of the step 09 checklist | Checklist |
| `04-golive/golive.yaml` | Waivers, conditions, governance documents; then decision, owner, date, rationale, sign-offs | `fde-golive-record` template |
| `04-golive/decision-record.md` | Criteria × evidence, operations readiness, recommendation, decision and signatures | `fde-golive-record` |

## Exit gate
A go, go-with-conditions or no-go decision recorded by the named owner, consistent with the evidence, with final sign-off from the business sponsor and the required governance stakeholders (S1).

## Pitfalls
- **No single decision owner**: a steering committee that "agrees in principle" and nobody decides (S1).
- **Operations not ready**: no named owner, no rollback trigger, untrained team, governance documents describing the old process (S1).
- **Discovering the data in the meeting**: the record arrives the same morning and the meeting becomes a review.
- **Moving the bar**: lowering a threshold at the last minute instead of a justified waiver, or waiving a critical error.
- **A "go" with silent conditions**: conditions said in the room but not written, so nobody enforces them.
- **Evidence from different versions**: release run, held-out check and shadow on different agent specs.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-golive-record`](../skills/fde-golive-record/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Compiles each signed criterion with its offline, held-out and shadow evidence; checks operations readiness (owner, rollback procedure and trigger, on-call, conformance, checklist, training, governance documents); computes **go / go with conditions / no-go**; validates the recorded decision (single owner, consistent with the evidence, critical errors never waived, every approver signed) |
| [`09-production-readiness-checklist.md`](../checklists/09-production-readiness-checklist.md) | Checklist | — | Filled copy kept in `04-golive/` as operations evidence |

Reused: outputs of `fde-eval-harness` (07–08), `fde-shadow-report` (10), `fde-deploy-conformance` (09), `fde-rollout-plan` (12).

Connectors: knowledge base or GRC tool (governance documents, publication of the decision).
