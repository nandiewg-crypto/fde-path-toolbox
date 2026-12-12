# Harness: fde-eval-bridge

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): translating signed criteria into precise eval specifications.
- Claude Code: `agents/fde-eval-bridge.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors
None required. Optional, read-only: the case system's data dictionary (to name the fields code graders check), the observability store (trace event names for tool calls, latency and cost).

## Knowledge (RAG)
1. `engagement/02-design/acceptance-criteria.yaml`: locked; the only source of thresholds.
2. `engagement/02-design/target-state.yaml` and `tools.yaml`: outputs and tool calls the graders inspect.
3. `engagement/01-discovery/ard.md`: SME rubric material (decision rules, exceptions).
4. Bundled: `grader-types.md`.

## Outputs
`engagement/02-design/eval-spec.yaml` (contract for step 07) and `eval-spec.md`.
