# Harness: fde-agent-shaping

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`). The challenge needs strong reasoning to push back on weak arguments.
- Claude Code: use the `agent-shaping` subagent (`agents/agent-shaping.md`), pinned to Opus.
- Claude apps: select Opus 5.5 in the model picker before invoking the skill.
- Codex / ChatGPT / Gemini CLI: the skill runs on the host model; use the most capable reasoning model available.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Work tracking | Jira, Linear | The use-case ticket or epic, comments, linked business case |
| Knowledge base | Confluence, Notion, SharePoint, Drive | Use-case brief, SOP, existing tools inventory (for existing_product), AI portfolio |
| Data / BI | Snowflake, BigQuery, dashboards | Volume and error figures (only if the user points to a query or dashboard) |
| Conversations | Slack, Teams, meeting transcripts | Only channels or meetings the user names |

## Knowledge (RAG)
1. `engagement/00-intake/use-cases.yaml`: source of truth; read before asking anything already answered.
2. Client sources above; every fact stored in `facts:` carries its source.
3. Bundled references: `options-catalogue.md`, `scoring.md`.
Conflicting figures are stored side by side with their sources and raised to the FDE, never averaged.

## Outputs
- `use-cases.yaml` updated (options, scores, recommendation)
- `exec-summary-<UC>.pptx` (all platforms) and, on Claude, a Slides artifact with the same content
- `triage-report.md` from `score_and_route.py`
