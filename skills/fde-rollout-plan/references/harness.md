# Harness: fde-rollout-plan

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`). Choosing the rollout shape, the review ladder and a trigger that is neither trigger-happy nor blind is a judgment call with risk, operations and the business; the script then checks it.
- Claude Code: `fde-rollout-plan` subagent (`agents/fde-rollout-plan.md`), pinned to Opus.
- Claude apps: select Opus 5.5. Codex / ChatGPT / Gemini CLI: the provider's strongest reasoning model.

## Connectors (read-only)
- Knowledge base (training material, team structure, change calendar), HR or org chart for the roles affected.
- Paging tool, to confirm the on-call rotation named in the trigger.

## Knowledge (RAG)
1. `02-design/acceptance-criteria.yaml`, `03-build/shadow/shadow-report.json`, `03-build/deploy/deployment.yaml`.
2. `01-discovery/ard.md` (who is affected), `01-discovery/intent-note.md` (what was promised).
3. `path/12-plan-rollout.md` (pitfalls).

## Output
`05-sustain/rollout.yaml`, `05-sustain/rollout-plan.md`; the trigger in `03-build/deploy/deployment.yaml`.
