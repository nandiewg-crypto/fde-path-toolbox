# Harness: fde-runbook

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): assembling procedures from existing sources.
- Claude Code: `agents/fde-runbook.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Knowledge base | Confluence, Notion | Existing ops standards, incident process, on-call rota |
| Ticketing / paging | ServiceNow, Jira, PagerDuty | Escalation policies and channels (names only) |
| Platform repository | GitHub, GitLab | Real deploy, start and stop commands |

## Knowledge (RAG)
1. `deployment.yaml` (owners, commands, rollback, alerts, contacts).
2. `tools.yaml` (servers, backends, secret references), `agent-spec.yaml` (models, role), `acceptance-criteria.yaml` (thresholds, critical errors, HITL, never actions).
3. Latest `conformance-report.md`.
4. Bundled: `runbook-guide.md`.

## Outputs
`engagement/03-build/deploy/runbook.md` (generated) and, on Claude, a Doc with the same content.
