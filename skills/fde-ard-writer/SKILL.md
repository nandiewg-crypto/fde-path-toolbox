---
name: fde-ard-writer
description: >-
  Writes and maintains the Agent Requirement Document (ARD) for an enterprise AI agent (FDE step 02, Discover). Extracts sourced findings from recorded SME and engineer sessions and SOPs (workflow steps, decision rules, exceptions, tacit knowledge, divergences from the SOP, systems, baseline metrics, contradictions, open questions), consolidates them across sessions, fills the 7-section ARD with its baseline, and checks the step 02 exit gate. Use when the user says "write the ARD", "agent requirement document", "analyse this transcript", "extract from this session", "current-state workflow", "baseline", "update the ARD", or shares a discovery transcript or SOP. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-ard-writer.md).
metadata:
  fde-step: "02"
  fde-phase: "discover-design"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# ARD writer (FDE step 02)

Turn discovery sessions into a sourced, living Agent Requirement Document. The ARD states only what the sessions, documents or the FDE support.

## 0. Set up
- Work in `engagement/01-discovery/`. Read `engagement/00-intake/use-cases.yaml` and `triage.json` for the use case, its DRI and step 01 readiness gaps. If the use case is not routed Build, say so and stop.
- If `ard.md` is missing, copy [the ARD template](assets/ard.template.md) and fill the header (use case, DRI, FDE, date).

## 1. Extract (one file per session or document)
For each transcript, notes file or SOP the user provides or points to (meetings or knowledge-base connector, see [harness](references/harness.md)):
1. Check consent: a recording needs `consent_to_record: true`. If unknown, ask before using it.
2. Follow [the extraction guide](references/extraction-guide.md) and write `extractions/<session-id>.yaml` from [the template](assets/extraction.template.yaml).
3. Every item has a `source` (session id + timestamp, or document + section). Roles, not names, except the business DRI.
4. Never resolve a contradiction: record both versions with an owner (default: business DRI) and a due date.

## 2. Consolidate
```bash
python scripts/consolidate.py engagement/01-discovery/extractions
```
Writes `findings.md` and `findings.json` (read by `fde-intent-note`), and flags items without source, recordings without consent, unowned questions, and metrics that differ between sessions. Fix validation issues before writing the ARD.

## 3. Write or update the ARD
Fill the sections from the findings, following [the section guide](references/ard-sections.md):
- §2 tables come from the findings, with their source tags `[S01 03:10]`.
- §5.1 baseline: volume, cycle time, error rate, quality, each with period, method and source. Mark estimates as estimates.
- §1, §3, §6, §7: from step 01 context and what the FDE or DRI states. Leave `TODO` where nothing supports a statement; ask the FDE.
- Copy contradictions and open questions into their tables with owner and due date.
- Add a change-log row for every update, with its trigger.
Show the FDE what changed before saving. Never delete a row the FDE or DRI validated; mark it superseded in the change log.

## 4. Play-back and DRI review
Generate a short play-back of the current-state workflow (§2) for SMEs to correct. Once the business DRI has reviewed v1, set `Status: v1 reviewed` and `DRI review: <name>, <date>`. Only the FDE records the review; never fill it on your own.

## 5. Check the gate
```bash
python scripts/ard_check.py engagement/01-discovery/ard.md
```
Gate 02 passes when the DRI review is recorded, sections 1–3 and 6 have no TODO, the baseline has sourced values, and every open question and contradiction has an owner and a due date.

## 6. Deliver
The Markdown file is the source. **On Claude**, also create or update a Doc with the same content (the Docs artifact type, when available) so the DRI can comment; keep the two in sync and treat comments as input for the next update.

Close with: what changed in the ARD, the gate result, and the three most important open questions or contradictions with owners.
