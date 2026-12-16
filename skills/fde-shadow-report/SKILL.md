---
name: fde-shadow-report
description: >-
  Turns production shadow mode of an enterprise AI agent into go-live evidence (FDE step 10, Prove in production). The agent runs on live cases beside the current process and its outputs are never acted on. Prepares a blind grading sheet so SMEs grade the agent and the current process on the same rubric without knowing which is which, then reports agreement and Cohen's kappa, accuracy of both against the SME-adjudicated decision, blind pass rates and win/tie/loss, critical errors, integration errors, latency, cost per case, escalation and override rates against the locked acceptance criteria, readiness by case type for the phased rollout, and exports every agent error as a candidate eval case. Use when the user says "shadow mode", "shadow report", "compare agent and handlers on live cases", "blind grading", "mode shadow", "scorecard shadow", or prepares the go-live evidence. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Reads the locked acceptance-criteria.yaml (fde-acceptance-criteria) and a shadow log written by the production stack. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-shadow-report.md).
metadata:
  fde-step: "10"
  fde-phase: "build-evaluate-prove"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Shadow report: live evidence, agent vs current process (step 10)

Shadow mode answers the go-live question on real traffic: is the agent at least as good as the current process, on which case types, at what cost and latency, and does it hold up in the real integrations?

## Inputs
- `engagement/02-design/acceptance-criteria.yaml` (locked): tier targets, critical errors, operational thresholds. Never change a threshold here.
- `engagement/03-build/shadow/shadow-log.jsonl`, one live case per line, written by the production stack. Format in [the log reference](references/shadow-log.md). Each disagreement between agent and current process needs the SME's adjudicated decision (`final`).

## Procedure
1. **Agree the protocol before the first live case** with the DRI and risk: duration, minimum cases per tier and per case type, who adjudicates, who grades blind, the weekly scorecard date. Write it in `shadow/protocol.md` ([template](assets/protocol.template.md)).
2. **Weekly blind sheet:**
   ```bash
   python scripts/shadow_report.py blind-sheet --log shadow-log.jsonl --sample 120 --seed <n> --out grading-sheet.csv --key blind-key.json
   ```
   Give the SMEs `grading-sheet.csv` only (outputs A and B per case, `pass`/`fail` per side). Keep `blind-key.json` away from them. Rotate graders.
3. **Report:**
   ```bash
   python scripts/shadow_report.py report --log shadow-log.jsonl --criteria ../../02-design/acceptance-criteria.yaml \
     --grades grading-sheet.csv --key blind-key.json --out shadow-report.md --json shadow-report.json --candidates candidate-eval-cases.jsonl
   ```
   Exit 1 means the evidence is incomplete (sample below the minimum, disagreements not adjudicated, rows not graded): fix that before reading the numbers.
4. **Read it with the team**, in this order: critical errors; integration errors (cases with no decision, tool errors: these never show in a test environment); accuracy against the criteria; the blind comparison; readiness by case type. Explain each ❌ in one sentence with its cause.
5. **Feed the loop:** add `candidate-eval-cases.jsonl` to the next dataset version (`fde-golden-dataset`) and keep hillclimbing (step 08). A divergence that reveals an unwritten rule goes back to the ARD as a finding.
6. **Weekly scorecard to the sponsor:** the headline line, the criteria table and the readiness table. No surprises at step 11.

## Rules
- Shadow outputs are never acted on. If anyone acts on them, it is a pilot: stop and agree it with risk.
- The numbers come from the script. Do not recompute, round up or drop cases.
- Grade both sides on the same rubric, blind. An agent graded harder or softer than the handlers invalidates the comparison.
- Human-detected critical errors (e.g. personal data) are confirmed from the SME grades and comments, not assumed zero.
- `shadow-report.json` is read by `fde-golive-record` (step 11) and `fde-rollout-plan` (step 12).
