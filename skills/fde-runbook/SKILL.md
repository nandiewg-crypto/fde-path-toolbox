---
name: fde-runbook
description: >-
  Generates the operations runbook of an enterprise AI agent for the client's ops team (FDE step 09, maintained in step 13). From the deployment manifest, tool catalogue, agent spec and signed acceptance criteria, writes the overview with every component and its owner, daily checks, alerts with the signed operational thresholds and critical errors, start, stop and deploy order, rollback procedure and trigger, diagnostic playbooks per MCP server and per symptom, change management (evals before any change, including model upgrades) and contacts, then flags what is missing. Use when the user says "runbook", "ops documentation", "how do we operate the agent", "rollback procedure", "on-call guide", or prepares go-live or hand-over. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Uses deployment.yaml (fde-deploy-conformance template), tools.yaml, agent-spec.yaml and acceptance-criteria.yaml. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-runbook.md).
metadata:
  fde-step: "09"
  fde-phase: "build-evaluate"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Runbook generator (FDE step 09 → 13)

The ops team must be able to run, stop, roll back and diagnose the agent without the FDE. The runbook is generated from the sources, so it stays true when they change.

## 1. Complete the deployment manifest
With IT ops and the agent owner, fill in `deployment.yaml` (template in `fde-deploy-conformance`): an owner and `ops` commands (`start`, `stop`, `health`, `logs`) for the runtime, every MCP server and every component (guardrails, HITL queue, observability), the alert destination and on-call, rollback procedure and previous release, contacts. Ask for real commands; never invent them. See [the runbook guide](references/runbook-guide.md).

## 2. Generate
```bash
python scripts/generate_runbook.py --deployment engagement/03-build/deploy/deployment.yaml \
  --tools engagement/02-design/tools.yaml --spec engagement/03-build/agent-spec.yaml \
  --criteria engagement/02-design/acceptance-criteria.yaml \
  --conformance engagement/03-build/deploy/conformance-report.md --out engagement/03-build/deploy/runbook.md
```
Fails (exit 1) while a mandatory item is missing; the rollback trigger can stay open until step 12 and is listed as a gap.

## 3. Review with ops
Walk through the runbook with the on-call team: run one start/stop cycle and one diagnostic playbook together. Missing or wrong commands go back into `deployment.yaml`; regenerate. **On Claude**, also create or update a Doc with the same content (Docs artifact type, when available) for comments; the Markdown stays the source.

## 4. Keep it alive
Regenerate after every change of deployment, tools, spec or criteria, after step 12 (rollback trigger), and at hand-over in step 13. Close with: completeness status, gaps and their owners, and the date of the ops walkthrough. See [harness](references/harness.md).
