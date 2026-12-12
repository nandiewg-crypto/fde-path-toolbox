# Harness: fde-mcp-designer

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`): tool boundaries, descriptions and entitlements need careful design judgment.
- Claude Code: `agents/fde-mcp-designer.md` subagent, pinned to Opus.
- Claude apps: select Opus 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: the host's strongest reasoning model.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| API documentation | Developer portal, OpenAPI/Swagger files, Confluence API pages | Endpoints, fields, auth, rate limits per system |
| Code repositories | GitHub, GitLab | Existing clients, internal SDKs, existing MCP servers |
| Knowledge base | Confluence, Notion, SharePoint | IAM standards, network and security policies |
| Engagement workspace | `engagement/` | target-state.yaml (steps and tools), ARD §2.6 systems and §6 security |

## Knowledge (RAG)
1. `engagement/02-design/target-state.yaml`: the tools each step needs. Authoritative scope: no tool without a step.
2. `engagement/01-discovery/ard.md` §2.6 (systems, access, owners) and §6 (security).
3. API specs fetched from the connectors, cited with version and date.
4. Bundled: `tool-design.md`.

## Outputs
`engagement/02-design/tools.yaml` (contract read by fde-mcp-scaffolder), `tools-report.md`, and the tool section of `platform.md`.
