---
name: fde-sme-demo
description: >-
  Prepares and exploits the SME demo of an enterprise AI agent prototype (FDE step 06, Build). Selects sanitized real cases covering every risk tier, an exception, a hard case and each critical error where it could occur, orders them into a demo plan, provides a 60-minute demo script built to find mistakes rather than collect approval, and turns every SME reaction (verdict, expected answer, rationale) into labelled candidate eval cases for the golden dataset and into proposed ARD updates for rules nobody had written down. Use when the user says "SME demo", "prepare the demo", "which cases to demo", "capture feedback", "demo feedback", or after a prototype run. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Uses acceptance-criteria.yaml (step 05) and prototype runs from fde-prototype-runner. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-sme-demo.md).
metadata:
  fde-step: "06"
  fde-phase: "build-evaluate"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# SME demo kit (FDE step 06)

A demo exists to produce errors, labels and missing rules. Every reaction ends up as an eval case or an ARD update.

## 1. Build the case pool
With the FDE, gather 20–50 recent **real** cases from the case system (connectors in [harness](references/harness.md)), **sanitized** (masked names, addresses, IDs; formats kept), each with `id`, `tier`, `case_type`, `tags` (`standard`, `exception`, `hard`, `critical_error_prone:<CE id>`) and `input`, in `engagement/03-build/case-pool.jsonl`. Agree the data handling with security first. Never invent cases.

## 2. Select the demo cases
```bash
python scripts/select_demo_cases.py engagement/03-build/case-pool.jsonl \
  --criteria engagement/02-design/acceptance-criteria.yaml --n 8 \
  --out engagement/03-build/demo-cases.jsonl --plan engagement/03-build/demo-plan.md
```
The plan covers every tier, an exception, a hard case and each critical error where it could occur, standard case first. Gaps (e.g. no case for CE2) mean the pool needs more cases. Then run the prototype on `demo-cases.jsonl` with `fde-prototype-runner`.

## 3. Run the demo
Use [the demo script](assets/demo-script.md): show the input before the output, walk the trace step by step, ask "what's wrong?". Capture one row per reaction in `feedback.csv` ([template](assets/feedback.template.csv)): verdict (ok, partial, wrong, missing), what the SME expected, rationale in their words, ARD reference if the rule exists, severity. If the demo is recorded (with consent), complete the CSV from the transcript.

## 4. Turn feedback into eval cases and ARD updates
```bash
python scripts/feedback_to_cases.py engagement/03-build/feedback.csv --run engagement/03-build/runs/<timestamp> \
  --cases engagement/03-build/demo-cases.jsonl --out engagement/03-build/candidate-eval-cases.jsonl \
  --report engagement/03-build/demo-feedback.md
```
Every reaction becomes a labelled candidate case (agent output, SME label, rationale, source) for step 07's golden dataset. Rationales without an ARD reference become **proposed ARD updates**: hand them to `fde-ard-writer` for the DRI to confirm; never change the ARD or the criteria directly.

## 5. Close
Report: findings by step, critical findings, proposed ARD updates with who confirms them, candidate eval cases, and what to fix before the next demo (spec, hooks, fixtures). Gate 06: SMEs have seen the agent on real cases, feedback logged, agent spec v1 agreed.
