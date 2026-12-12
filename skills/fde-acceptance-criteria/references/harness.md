# Harness: fde-acceptance-criteria

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`): risk tiers and critical errors need judgment on consequences.
- Claude Code: `agents/fde-acceptance-criteria.md` subagent, pinned to Opus.
- Claude apps: select Opus 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: the host's strongest reasoning model.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Knowledge base | Confluence, Notion, SharePoint | Risk policies, regulatory obligations, internal control frameworks, existing quality KPIs |
| Meetings | Claude Meetings, Teams, Zoom | Transcript of the criteria session (risk, compliance, business) |
| Engagement workspace | `engagement/` | ARD (§4 guardrails, §5.1 baseline), target-state.yaml (HITL steps), tools.yaml (entitlements) |

## Knowledge (RAG)
1. `engagement/01-discovery/ard.md`: baseline and guardrails. Baselines are copied with their source, never re-estimated.
2. `engagement/02-design/target-state.yaml` and `tools.yaml`: HITL steps and entitlements must match.
3. Risk and compliance policies fetched from the knowledge base, cited.
4. Bundled: `risk-session.md`.

## Outputs
`acceptance-criteria.yaml` (source, locked by fingerprint), `acceptance-criteria.md` for approvers, and on Claude a Doc with the same content for signatures and comments.
