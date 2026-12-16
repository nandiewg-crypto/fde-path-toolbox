---
name: fde-rollout-plan
description: >-
  Builds and checks the rollout plan of an enterprise AI agent (FDE step 12, Sustain): rollout shape (full, phased by case type, time-boxed pilot) with waves that start from the case types ready in production shadow mode, a human-review ladder whose every reduction needs agreed evidence and approval by risk and the business DRI, the cutover including cases in flight, a rollback trigger precise enough for on-call to act without a meeting (metric, threshold not looser than the signed one, window, minimum cases, action, who, drill), and change management per role (what changes, what stays, how to override, how to report). Writes the trigger into the deployment manifest so the runbook and the production monitor use the same one. Use when the user says "rollout plan", "phased rollout", "rollback trigger", "cutover", "plan de déploiement", "conduite du changement", "reduce human review". Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Reads acceptance-criteria.yaml (fde-acceptance-criteria) and shadow-report.json (fde-shadow-report); updates deployment.yaml (fde-deploy-conformance, fde-runbook). Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-rollout-plan.md).
metadata:
  fde-step: "12"
  fde-phase: "sustain"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# Rollout plan (step 12)

Launch safely and bring people along: start where the agent proved itself, reduce human review only on evidence, and make rollback a reflex rather than a meeting.

## Inputs
- `02-design/acceptance-criteria.yaml` (locked): tiers, critical errors, thresholds, HITL roles and reduction rule, approvers.
- `03-build/shadow/shadow-report.json`: readiness by case type (step 10).
- `03-build/deploy/deployment.yaml`: rollback procedure, on-call.
- The ARD's "who is affected" section, for the training roles.

## Procedure
1. **Shape.** Propose full, phased or pilot from the readiness table, with the reasoning. Phased is the default when any case type is not ready: wave 1 = ready case types only; later waves name the evidence they wait for. Exclude a case type explicitly, with a reason, rather than forgetting it.
2. **Review ladder.** Start from the HITL level signed at step 05. Each reduction: minimum weeks, zero critical errors, metric conditions (`qa_accuracy_<tier>`, `override_rate`…), approved by risk and the business DRI. Agree it now, not under pressure later.
3. **Cutover.** Date, what happens to cases in flight, communication.
4. **Rollback trigger.** With on-call and the DRI: conditions on metrics the monitor computes (`critical_errors`, `override_rate`, `escalation_rate`, `latency_p95_s`, `cost_per_case`, `qa_accuracy_<tier>`, `agent_failures`), each with operator, number, window and, for rates, a minimum case count; never looser than the signed threshold; a confirmed critical error always triggers. Then action and who. Run a drill before go-live and record it.
5. **Change management.** Co-write one row per role with the team leads: what changes, what stays, how to override (as expected, every override is a candidate eval case), how to report, training date and trainer.
6. Fill `05-sustain/rollout.yaml` from [the template](assets/rollout.template.yaml) and check:
   ```bash
   python scripts/rollout_check.py 05-sustain/rollout.yaml --criteria 02-design/acceptance-criteria.yaml \
     --shadow 03-build/shadow/shadow-report.json --out 05-sustain/rollout-plan.md --apply-trigger 03-build/deploy/deployment.yaml
   ```
   Fix every ✗. `--apply-trigger` writes the checked trigger into `deployment.yaml`; regenerate the runbook (`fde-runbook`) so its gap closes.
7. Get approvals from business, risk and operations (in `approvals`), then hand the plan to step 11 (operations readiness) and step 13 (monitor).

## Rules
- Wave 1 only contains case types ready in shadow mode; the script enforces it.
- No review reduction on intuition: every level has evidence conditions and named approvers.
- One trigger, in one place (`deployment.yaml`), used by the runbook and the monitor.
- Training is not enough on its own: each role must know what changes in its day and that overriding is expected.
