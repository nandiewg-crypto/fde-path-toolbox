# Providers

| Provider | SDK | Key (environment) | Model IDs come from |
|---|---|---|---|
| `anthropic` | `anthropic` (Messages API, tool use) | `ANTHROPIC_API_KEY` | `models` in agent-spec.yaml (step 03 roles) |
| `openai` | `openai` (Chat Completions, function tools) | `OPENAI_API_KEY` | same |
| `gemini` | `google-genai` (generate_content, function declarations, automatic calling off) | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | same |
| `replay` | none | none | Replays `replay.<step>` of each case; tool calls still run on the mocks |

Install only what you use: `pip install anthropic`, `pip install openai`, `pip install google-genai`.

## Notes
- Tool names are sent as `server__tool` (dots are not accepted by every API) and mapped back.
- Each agent step only sees its own tools (from the spec); calling another tool is impossible by construction.
- The model must answer with one JSON object holding the step's `output_schema` fields plus `escalate` and `reasons`; missing fields stop the case as `invalid output` (visible in the demo, and a sign the prompt or schema needs work).
- `tests/test_providers.py` checks the three adapters offline against real SDK response objects.
- Model IDs are never hard-coded in the runner: change them in the spec.

## Replay mode
Use it for CI, for an offline demo, or to replay a recorded run: add to a case
`"replay": {"<step>": {"tool_calls": [{"tool": "server.tool", "args": {...}}], "output": {...}}}`.
A replayed tool call outside the step's allowed tools fails, as it would for a model.
