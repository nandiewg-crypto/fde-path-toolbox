---
name: fde-agent-monitor
description: >-
  Keeps an enterprise AI agent healthy after go-live (FDE step 13, Sustain). Runs a weekly health check on the production log: volume, critical errors, override and escalation rates, sampled-QA accuracy per risk tier, latency, cost per case and trend by week; evaluates the same rollback trigger on-call uses (from the deployment manifest) and the signed thresholds; detects input-mix drift against the shadow baseline and an agent running on an older SOP version than the one in force; lists top override reasons; exports overridden and QA-failed cases as candidate eval cases. Also guides the monthly agent review, changes through the release process (evals before any prompt, tool or model change, including model upgrades), the SOP sync, post-incident reviews and the handoff to the client's team. Use when the user says "monitor the agent", "weekly health check", "drift", "override rate", "model upgrade", "post-mortem", "handoff", "maintenance de l'agent", "run de l'agent". Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Reads acceptance-criteria.yaml, deployment.yaml (trigger from fde-rollout-plan) and the production log; optional shadow log as baseline. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-agent-monitor.md).
metadata:
  fde-step: "13"
  fde-phase: "sustain"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Agent monitor: keep the agent working and in step with the SOP (step 13)

Phase 5 does not end until the agent is retired. The two things that break agents after launch: the SOP changes and the agent does not, and nobody but the FDE can change it.

## Weekly health check (schedule it)
```bash
python scripts/monitor.py --log 05-sustain/production-log.jsonl --criteria 02-design/acceptance-criteria.yaml \
  --deployment 03-build/deploy/deployment.yaml --baseline 03-build/shadow/shadow-log.jsonl \
  --out 05-sustain/health-<week>.md --json 05-sustain/health-<week>.json --candidates 05-sustain/candidate-eval-cases.jsonl
```
Exit 2 🔴 ROLLBACK (a trigger condition is met: on-call runs the rollback procedure, no meeting), 1 🟠 WARN, 0 🟢 OK. On Claude, set it up as a weekly scheduled task that posts the summary to the agent owner. Log format: [references/production-log.md](references/production-log.md).

Read a WARN in this order and give each item an owner and a date:
1. **Agent and SOP out of step** → update the agent's instructions through the release process, the same day the SOP changes when possible.
2. **QA accuracy below target, or a growing case type (drift)** → run the evals on the affected slice; add the production candidates to the next dataset version.
3. **Thresholds** (latency, cost, escalation, override) → diagnose with the runbook playbooks.
4. **Top override reasons** → review with the team leads: rule missing from the ARD, prompt, tool, or SOP gap.

## Every change goes through the release process
Prompt, tool, model or SOP change → new dataset version if needed (`fde-golden-dataset`) → evals with the gate (`fde-eval-harness`, `--fail-on-gate`) → held-out check → conformance on the new release (`fde-deploy-conformance`) → staged rollout → runbook regenerated (`fde-runbook`). A **model upgrade** is a routine change once the eval suite exists: run it, compare, release. Never upgrade silently.

## Monthly agent review (owner: tech lead + SME lead)
Agenda in [references/monthly-review.md](references/monthly-review.md): health trend, overrides and what was learned, SOP changes and sync, releases and eval results, incidents and their post-incident reviews ([template](assets/post-incident.template.md)), review-ladder decision (step 12), cost, backlog, and what goes back to product and research (recurring failure patterns, missing platform capabilities).

## Handoff
Run [`checklists/13-handoff-checklist.md`](../../checklists/13-handoff-checklist.md) with the receiving team. The handoff is done when they ran one full release (change → eval → staged rollout) without the FDE at the keyboard.

## Rules
- Numbers come from monitor.py; thresholds from the signed criteria; the trigger from deployment.yaml. Do not edit them to quiet an alert.
- Production candidate cases are labelled by the override or QA and need SME confirmation before entering a dataset.
- Never run the agent on old and new guidance side by side: when the SOP changes, the agent changes with it.
