# Harness: fde-target-state

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`): redesigning a process and finding what is missing needs strong reasoning.
- Claude Code: `agents/fde-target-state.md` subagent, pinned to Opus.
- Claude apps: select Opus 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: the host's strongest reasoning model.

## Connectors (read-only)
| Role | Examples | Use |
|---|---|---|
| Knowledge base | Confluence, Notion, SharePoint | Dependent processes, reports and audits that consume the output |
| Engagement workspace | `engagement/` | ARD, findings, triage, model selection |
| Whiteboard (Claude) | Whiteboard artifact type | Co-design board of the target workflow |

## Knowledge (RAG)
1. `engagement/01-discovery/ard.md`: current state (§2), scope and dependent workflows (§3), guardrails (§4), open contradictions. Authoritative.
2. `engagement/01-discovery/findings.json`: detail behind each current step (exceptions, tacit knowledge).
3. `engagement/02-design/model-selection.md` if it exists: model roles for agent steps.
4. Bundled: `patterns.md`.

## Outputs
`target-state.yaml` (source), `architecture.md` (generated: side by side, Mermaid, pattern rationale) and on Claude a Whiteboard built from the same YAML.
