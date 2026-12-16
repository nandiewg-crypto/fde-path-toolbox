---
name: fde-golive-record
description: >-
  Prepares and validates the go-live decision record of an enterprise AI agent (FDE step 11, Go live). Puts every criterion signed at step 05 (risk tiers, critical errors, operational thresholds) side by side with its evidence from the offline release gate, the held-out check and production shadow mode; checks operations readiness (named agent owner, rollback procedure and actionable trigger, on-call, deployment conformance, production readiness checklist, training, governance documents updated); computes the recommendation (go, go with conditions, no-go) so the decision is close to mechanical; then validates the recorded decision: one decision owner, consistent with the evidence, critical errors never waived, signed by the sponsor and every governance approver. Use when the user says "go-live decision", "go/no-go", "sign-off pack", "decision record", "dossier de mise en production", "go live", or prepares the steering meeting before launch. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Reads the outputs of fde-acceptance-criteria, fde-eval-bridge, fde-eval-harness, fde-shadow-report, fde-deploy-conformance, fde-rollout-plan and the production readiness checklist. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-golive-record.md).
metadata:
  fde-step: "11"
  fde-phase: "go-live"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Go-live decision record (step 11)

The approvers confirm a bar they set themselves at step 05. Your job is to make that confirmation quick and unarguable: every criterion with its evidence, operations shown ready, one owner who decides.

## Inputs (all produced earlier on the path)
- `02-design/acceptance-criteria.yaml` (locked) and `02-design/eval-spec.yaml`
- Release run and held-out check `03-build/evals/runs/<id>/results.json` (step 07–08; the release named in `deploy/deployment.yaml`)
- `03-build/shadow/shadow-report.json` (step 10)
- `03-build/deploy/conformance-report.md` and `deployment.yaml` (step 09), with the rollback trigger written by `fde-rollout-plan` (step 12, prepared in parallel)
- `04-golive/production-readiness-checklist.md`: the filled copy of `checklists/09-production-readiness-checklist.md`
- `05-sustain/rollout.yaml` (training plan)
- `04-golive/golive.yaml` from [the template](assets/golive.template.yaml): waivers, conditions, governance documents, then the decision and sign-offs

## Procedure
1. **Draft run, one week before the meeting** (decision fields empty):
   ```bash
   python scripts/golive_check.py --criteria ../02-design/acceptance-criteria.yaml --eval-spec ../02-design/eval-spec.yaml \
     --release-run evals/runs/<release>/results.json --heldout-run evals/runs/<heldout>/results.json \
     --shadow shadow/shadow-report.json --conformance deploy/conformance-report.md \
     --checklist ../04-golive/production-readiness-checklist.md --deployment deploy/deployment.yaml \
     --rollout ../05-sustain/rollout.yaml --decision ../04-golive/golive.yaml --out ../04-golive/decision-record.md
   ```
   (run from `engagement/03-build`). Close every ❌ you can: missing evidence, open checklist items, no trigger, no trained team.
2. **Waivers and conditions.** A non-critical criterion not met can be waived only with a written justification approved by risk; record it in `golive.yaml`. Critical errors are never waived: fix, re-evaluate, or no-go. Conditions (phased rollout, review level, date to re-check) make the outcome "go with conditions".
3. **Pre-wire.** Send `decision-record.md` 48 hours before the meeting; meet risk and compliance individually beforehand. The meeting is for deciding, not for discovering data.
4. **Record.** After the meeting, fill `decision`, `decided_by` (the single owner named in the criteria), `date`, `rationale`, `signoffs`, and rerun. Exit 0 means the decision is recorded by the right person, consistent with the evidence and fully signed.
5. **Publish** the record where governance keeps decisions; on Claude, as a Docs artifact for comments.

## Rules
- The recommendation comes from the script. You may explain it, never override it; a decision that contradicts the evidence fails the check.
- One decision owner. A committee advises; the person named in the criteria decides.
- "Go with conditions" and "no-go with a plan" are legitimate outcomes; record them the same way.
- Do not edit thresholds, results or reports to make the record pass.
