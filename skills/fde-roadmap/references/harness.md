# Harness: fde-roadmap

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`). The task is summarizing and rendering, not deep reasoning; Sonnet is faster and cheaper.
- Claude Code: use the `fde-roadmap` subagent (`agents/fde-roadmap.md`), pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: runs on the host model; any mid-size model is enough.

## Connectors
None required: the skill reads the engagement files produced by agent-shaping. Optional, read-only: the knowledge base page where the roadmap is referenced (to link the board).

## Knowledge (RAG)
1. `engagement/00-intake/triage.json` (statuses, scores, reasons): authoritative.
2. `engagement/00-intake/use-cases.yaml` (descriptions, drafted `status_reason`).
3. `references/status-reasons.md` (writing guide).

## Output
`engagement/00-intake/roadmap.html`: self-contained, no external resources, works offline, light and dark mode. Published as an artifact on Claude.
