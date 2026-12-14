# Harness: fde-deploy-conformance

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): running the check and explaining findings; the verdict is computed by the script.
- Claude Code: `agents/fde-deploy-conformance.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors
| Role | Use |
|---|---|
| Production MCP servers | Read-only protocol calls: initialize, list_tools, the optional read-only health tool. Never call a write tool. |
| CI/CD or deployment tool | Where the deployed spec and prompts come from (the release artifact) |
| Cloud console / security review | Region and residency evidence (link recorded in deployment.yaml) |

## Knowledge (RAG)
1. Release run `results.json` (versions evaluated) and its held-out check.
2. `tools.yaml`, `acceptance-criteria.yaml` (signed entitlements), ARD §6 (residency).
3. `deployment.yaml` (written with IT ops).
4. Bundled: `layers.md`.

## Outputs
`engagement/03-build/deploy/conformance-report.md` (timestamped), part of the go-live evidence pack.
