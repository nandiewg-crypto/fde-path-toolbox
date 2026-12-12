# Harness: fde-ard-writer

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`).
- Claude Code: `agents/fde-ard-writer.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model; prefer one with a long context window for transcripts.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Meeting transcripts | Claude Meetings, Teams, Zoom, Google Meet | Transcripts of the sessions the FDE names (with consent recorded) |
| Knowledge base | Confluence, Notion, SharePoint, Drive | SOP, process maps, policies, incident reports |
| Case / ticketing system | ServiceNow, Jira, client case tool | Real cases to anchor the workflow (sample, read-only) |
| BI / data | Snowflake, BigQuery, dashboards | Baseline figures (volume, cycle time, error rate) |
| Work tracking | Jira, Linear | Access requests and security review tickets (status only) |

## Knowledge (RAG)
1. `engagement/01-discovery/extractions/*.yaml`: the sourced evidence base. The ARD only states what is here or what the FDE says.
2. `engagement/01-discovery/ard.md`: the living document; read before every update to avoid overwriting decisions.
3. `engagement/00-intake/use-cases.yaml` and `triage.json`: the step 01 context (problem, DRI, readiness gaps).
4. Bundled references: `extraction-guide.md`, `ard-sections.md`.

Freshness: an SOP fetched from a connector is cited with its version or last-modified date. When a new session contradicts the ARD, the ARD is not silently changed: the contradiction goes to the table and the change log records the update once settled.

## Outputs
Extractions (YAML), `findings.md` (consolidated), `ard.md`, and on Claude a Doc with the same content. Never written to client systems.
