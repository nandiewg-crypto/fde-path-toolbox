---
name: fde-intent-note
description: >-
  Writes the one-page Deployment Intent Note for executive sponsors (FDE step 02, Discover), from the Agent Requirement Document reviewed by the business DRI and the findings extracted from recorded discovery sessions. Covers the problem with its baseline cost, what will be deployed and what stays human, scope, who is affected, success measure, top risks and the decision expected, then checks that every figure is traceable. Use when the user says "deployment intent note", "note d'intention", "intent note", "sponsor note", "one-pager for the sponsor", or wants to summarize discovery for leadership. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+. Requires ard.md and findings.json from the fde-ard-writer skill. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-intent-note.md).
metadata:
  fde-step: "02"
  fde-phase: "discover-design"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Deployment Intent Note (FDE step 02)

One page that gets a sponsor decision, built only from what the business DRI has validated.

## 0. Preconditions
- `engagement/01-discovery/ard.md` exists and **has passed gate 02** (DRI review recorded). Check with `fde-ard-writer`'s `ard_check.py` if installed, or read the `DRI review` field. If it is pending, stop and say the note must wait for the DRI review.
- `engagement/01-discovery/findings.json` exists (from `fde-ard-writer`'s `consolidate.py`).

## 1. Draft
Copy [the template](assets/intent-note.template.md) to `engagement/01-discovery/intent-note.md` and fill each section from the sources listed in [the writing guide](references/writing-guide.md):
- Problem and success measure come from the ARD §1 and §5.1 baseline. Use the ARD's exact figures.
- Pain points and the voice of the teams come from `findings.json`, paraphrased, by role.
- Top risks: pick the three that could stop the project (ARD §7.2, open contradictions, high-impact open questions).
- Decision expected: ask the FDE what the sponsor must decide and by when. Do not invent it.
When the ARD and the findings disagree, follow the ARD and tell the FDE about the gap.

Write in the sponsor's language (French headings in the writing guide).

## 2. Check
```bash
python scripts/note_check.py engagement/01-discovery/intent-note.md \
  --ard engagement/01-discovery/ard.md --findings engagement/01-discovery/findings.json
```
It verifies the DRI review, the seven sections, the one-page limit (450 words), that every figure exists in the ARD or findings, and that the decision has a date. Fix every failure; never add a figure to the ARD just to make the check pass.

## 3. Deliver
The Markdown is the source. **On Claude**, also create a Doc with the same content (the Docs artifact type, when available) so it can be shared and commented. Keep both identical.

Close with: the decision asked, its date, and anything the FDE must confirm before sending.

See [harness](references/harness.md) for model and sources.
