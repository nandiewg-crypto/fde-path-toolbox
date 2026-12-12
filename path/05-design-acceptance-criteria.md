# Phase 2 · Discover & design: Step 05 · Design the acceptance criteria

## Why
Agree how the agent will be judged before the build starts, with the people who will sign it off. A moving acceptance bar is a common cause of go-live delays; the bar is a go-live gate, not a ceiling (S1).

## Goals of the step
- **Accuracy targets per risk tier**, and a list of **critical errors** that block go-live whatever the average
- **Human-in-the-loop checkpoints**, **entitlements** and **interaction design** written down
- **Business metrics** against the step 02 baseline, **operational thresholds** for shadow and production
- Criteria **signed by the approvers and locked**; every criterion has a **measurement method** (eval specification)

## What the FDE does
1. **Classify outputs into risk tiers** anchored on real cases, with an accuracy target and a minimum number of eval cases per tier. → `fde-acceptance-criteria`
2. **List the critical errors**: mistakes that stop go-live regardless of the average. Each is detected by **code or a human, never an LLM judge alone**, with an owner and an allowed count (usually 0). → `fde-acceptance-criteria`
3. **Set human-in-the-loop checkpoints, entitlements (what the agent can read, write or never touch), interaction design and business metrics with baselines** (S1). Entitlements come from the step 04 catalogue and become binding. → `fde-acceptance-criteria`
4. **Define operational thresholds** watched in evals, shadow and production: latency p95, cost per case, escalation rate, override rate.
5. **Run the session with risk, compliance and the business**, name **one** go-live decision owner, collect signatures and **lock** the version (fingerprint). → `fde-acceptance-criteria`
6. **Translate each criterion into an eval**: metric, grader type, exact threshold, blocking or hard-fail, dataset requirements; list what is measured later in shadow or production. → `fde-eval-bridge`

## Running it with the client
- Ask risk and compliance: "**what result would make you say no, even once?**" That list is your critical errors.
- Be careful with numeric targets set before real data is available (S1). Fix tiers and critical errors now; allow **one** recalibration of the numbers after the first eval run on real data, recorded and re-signed.
- Measure the **human baseline with the same rubric** as the agent, so the comparison is fair.
- Agree **now** the evidence required to reduce human review, not under go-live pressure.
- Name the **single decision owner** for go-live now, not at step 11.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Acceptance criteria (versioned, signed, locked) | `engagement/02-design/acceptance-criteria.yaml` | fde-acceptance-criteria |
| Approver version | `acceptance-criteria.md` (+ Doc on Claude) | fde-acceptance-criteria |
| Eval specification (contract for step 07) | `engagement/02-design/eval-spec.yaml`, `eval-spec.md` | fde-eval-bridge |

## Exit gate
`criteria_check.py` passes (complete criteria, critical errors detected by code or human, entitlements matching `tools.yaml`, HITL steps in the target state, one decision owner, every approver signed, fingerprint matching the lock, at most one recalibration) · `eval_spec_check.py` passes (every criterion measured with its signed threshold, no model grading a critical error, model graders calibrated, dataset requirements set).

## Pitfalls
- **"95% accuracy" with no definition** of what a correct output is.
- **No critical-error list**: one bad case reopens the whole decision at go-live.
- **Business metrics without a baseline**.
- **A bar that moves after results come in** (S1); more than one recalibration.
- **Targets set before real data** and never revisited, or targets copied from public benchmarks instead of the cost of an error at the client.
- **Unmeasurable criteria** (no dataset, no grader): they become an argument at step 11.
- **An LLM judge deciding critical errors** on its own.
- **Entitlements that differ** from the step 04 tool catalogue.
- **No single decision owner**: the go-live decision stalls (S1).

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-acceptance-criteria`](../skills/fde-acceptance-criteria/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Risk tiers, critical errors, HITL and reduction rules, binding entitlements, interaction, metrics; risk and compliance session guide; signatures, fingerprint lock, one recorded recalibration |
| [`fde-eval-bridge`](../skills/fde-eval-bridge/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | One eval per tier, critical error and offline metric; grader type (code, calibrated model, human) and spec; signed thresholds; dataset requirements; metrics for shadow and production |

Connectors (read-only): knowledge base (risk policies, regulatory obligations, control frameworks), meeting transcripts (criteria session), engagement workspace (ARD, target state, tool catalogue).
