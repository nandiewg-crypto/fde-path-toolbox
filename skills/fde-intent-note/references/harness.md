# Harness: fde-intent-note

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): concise synthesis from already validated material.
- Claude Code: `agents/fde-intent-note.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors
None required: the note is built from engagement files. Optional, read-only: the sponsor's strategy page (knowledge base) to align the wording of the problem with the company's AI ambition and pace (step 01 prerequisite).

## Knowledge (RAG)
1. `engagement/01-discovery/ard.md`: must have passed gate 02 (DRI review recorded). Authoritative.
2. `engagement/01-discovery/findings.json`: session findings from `fde-ard-writer`, for detail and quotes of pain points.
3. `engagement/00-intake/use-cases.yaml`: sponsor, DRI, recommended option from step 01.
4. `references/writing-guide.md`.
When the ARD and the findings disagree, the ARD wins (the DRI reviewed it); flag the gap to the FDE.

## Outputs
`engagement/01-discovery/intent-note.md`, and on Claude a Doc with the same content.
