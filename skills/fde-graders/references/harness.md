# Harness: fde-graders

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`): translating criteria into exact checks and writing rubrics SMEs agree with.
- Claude Code: `agents/fde-graders.md` subagent, pinned to Opus.
- Claude apps: select Opus 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: the host's strongest reasoning model.
The judges themselves use the `judge` role model of the agent spec (step 03 model selection).

## Connectors
None required. Optional, read-only: the case system's data dictionary (field names checked by code graders), the observability store (trace event names).

## Knowledge (RAG)
1. `engagement/02-design/eval-spec.yaml` (locked thresholds, grader types) and `acceptance-criteria.yaml`.
2. `engagement/03-build/agent-spec.yaml` (output schemas, allowed tools per step).
3. ARD decision rules and SME demo feedback, for rubrics.
4. Bundled: `grader-reference.md`, `rubric-guide.md`; repo: `docs/eval-metrics-map.md`.

## Outputs
`engagement/03-build/evals/graders.yaml`, `rubrics/*.md`, `graders-report.md`. `scripts/grader_lib.py` is the grading engine also used by `fde-eval-harness`.
