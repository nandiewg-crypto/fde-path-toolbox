# Harness: fde-eval-harness

## Model
Recommended for the skill: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): running, reading and explaining eval results. The agent under test uses the models of its spec; judges use the `judge` role.
- Claude Code: `agents/fde-eval-harness.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors
| Role | Use |
|---|---|
| MCP mock servers (step 04) | Started by the prototype runner; their fixtures must match the dataset snapshot |
| Model APIs | Anthropic, OpenAI or Google for the agent and the judges, keys from the environment |
| CI | Run with `--provider replay --fail-on-gate` on every change of spec, prompts, hooks or graders |

## Knowledge (RAG)
1. Frozen dataset (`manifest.json` fingerprints), `graders.yaml`, `eval-spec.yaml` (thresholds).
2. Agent spec, prompts manifest, hooks.
3. Previous runs in `evals/runs/` (same dataset version) for context.

## Outputs per run
`report.md`, `results.json`, `review.csv`, `judge-decisions.csv`, `human-queue.csv`, optional `traces/`.
