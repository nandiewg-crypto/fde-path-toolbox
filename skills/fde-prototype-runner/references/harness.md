# Harness: fde-prototype-runner

## Model
Recommended for the skill itself: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): wiring, running and debugging the prototype. The models **inside** the prototype are those of `agent-spec.yaml → models` (step 03).
- Claude Code: `agents/fde-prototype-runner.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors
| Role | Use |
|---|---|
| MCP mock servers (step 04) | Started locally over stdio from `engagement/03-build/mcp-servers/<server>/mock_server.py` |
| Model APIs | Anthropic, OpenAI or Google, with keys from the environment; never production client systems |

## Knowledge (RAG)
1. `engagement/03-build/agent-spec.yaml`, `prompts/`, `hooks.py`: what runs.
2. `engagement/03-build/demo-cases.jsonl`: sanitized real cases (from `fde-sme-demo`).
3. Bundled: `providers.md`.

## Outputs
`engagement/03-build/runs/<timestamp>/`: `summary.md` (with the not-yet-production banner, spec and prompt hashes, provider, models), one JSON and one Markdown trace per case.
