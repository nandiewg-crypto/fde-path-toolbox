---
name: fde-acceptance-criteria
description: >-
  Builds the acceptance criteria of an enterprise AI agent before the build (FDE step 05, Design): risk tiers with accuracy targets, critical errors that block go-live (detected by code or a human, never an LLM judge alone), human-in-the-loop checkpoints and their reduction rules, binding entitlements matching the tool catalogue, interaction design, business metrics against the ARD baseline and operational thresholds; prepares the risk and compliance session, collects signatures, locks the version with a fingerprint and allows a single recorded recalibration. Use when the user says "acceptance criteria", "go-live criteria", "critical errors", "risk tiers", "what does good look like", "lock the bar", or prepares sign-off with risk and compliance. Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Uses the ARD, target-state.yaml and tools.yaml from steps 02-04. Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-acceptance-criteria.md).
metadata:
  fde-step: "05"
  fde-phase: "discover-design"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# Acceptance criteria builder (FDE step 05)

Agree how the agent will be judged before it is built, with the people who will sign. The bar is a go-live gate, not a ceiling, and it does not move.

## 0. Inputs
- `engagement/01-discovery/ard.md`: §4 guardrails, §5.1 baseline (copied with source, never re-estimated).
- `engagement/02-design/target-state.yaml`: agent steps, review steps.
- `engagement/02-design/tools.yaml`: entitlements proposed in step 04.
Create `engagement/02-design/acceptance-criteria.yaml` from [the template](assets/acceptance-criteria.template.yaml).

## 1. Draft
Propose, for the FDE to challenge:
- **Risk tiers** anchored on real examples from the ARD, each with a target accuracy and a minimum number of eval cases.
- **Critical errors** from the ARD guardrails, the `never` entitlements and the review points. Each is detected by **code** (a checkable field or forbidden action) or a **human** (SME review), never an LLM judge alone, with an owner and an allowed count (usually 0).
- **HITL** checkpoints from the `human_review` steps, with who reviews and the evidence required to reduce review.
- **Entitlements** copied from `tools.yaml` (read / write / never).
- **Interaction**: where users see the output, what explanation the agent gives, how overrides work and are logged.
- **Business metrics** against the ARD baseline, and **operational thresholds** (latency p95, cost per case, escalation and override rates).
Mark every number set without real data as provisional in a comment.

## 2. Session with risk, compliance and the business
Prepare the 90-minute session with [the session guide](references/risk-session.md): send the draft, run the questions, capture decisions (from the transcript when recorded). Name **one** go-live decision owner.

## 3. Check
```bash
python scripts/criteria_check.py engagement/02-design/acceptance-criteria.yaml \
  --tools engagement/02-design/tools.yaml --target engagement/02-design/target-state.yaml \
  --out engagement/02-design/acceptance-criteria.md
```
Fix content failures first. Signature and lock failures remain until the approvers sign.

## 4. Sign and lock
Share `acceptance-criteria.md` with the approvers. **On Claude**, also create a Doc with the same content (Docs artifact type, when available) for comments. When every approver has signed (name and date recorded by the FDE, never by you), get the fingerprint and lock:
```bash
python scripts/criteria_check.py engagement/02-design/acceptance-criteria.yaml --print-fingerprint
```
Set `lock.fingerprint` and `lock.locked_on`, then rerun the check: gate 05 passes.

## 5. Change after lock
Any content change breaks the fingerprint and fails the gate. **One recalibration** is allowed, after the first eval run on real data: record `{date, reason, previous_fingerprint, new_fingerprint, eval_run}` in `recalibrations`, have every approver re-sign with a date after the recalibration, and update the lock. A second recalibration is refused.

## 6. Hand-off
The locked criteria feed `fde-eval-bridge` (eval specification for step 07) and the go-live decision in step 11. Close with: tiers and targets, critical errors, HITL reduction rules, the decision owner, signatures missing, and the gate result. See [harness](references/harness.md).
