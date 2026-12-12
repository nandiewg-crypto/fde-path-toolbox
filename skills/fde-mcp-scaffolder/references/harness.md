# Harness: fde-mcp-scaffolder

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): code generation and wiring from a fixed contract.
- Claude Code: `agents/fde-mcp-scaffolder.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors
| Role | Examples | Use |
|---|---|---|
| Code repository | GitHub, GitLab | Where the servers live; open a branch or PR only when the FDE asks |
| API documentation | Developer portal, OpenAPI files | Wiring `backend.py` |
| Pre-production API (read) | Client sandbox | Recording fixtures, only after security agreed the data handling |

## Knowledge (RAG)
1. `engagement/02-design/tools.yaml`: the contract; the scaffolder never adds a tool that is not in it.
2. API specs per system, cited with version.
3. Bundled: `fixtures.md`.

## Outputs
`engagement/03-build/mcp-servers/<server>/` with code, mocks, fixtures and tests. Nothing is deployed by this skill.
