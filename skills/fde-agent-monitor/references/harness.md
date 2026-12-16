# Harness: fde-agent-monitor

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`). The script computes the health; the model summarises it for the owner, chases actions and prepares the monthly review.
- Claude Code: `fde-agent-monitor` subagent (`agents/fde-agent-monitor.md`), pinned to Sonnet.
- Claude apps: select Sonnet 5.5; schedule the weekly check as a scheduled task. Codex / ChatGPT / Gemini CLI: any mid-size model.

## Connectors (read-only)
- Production log or trace store (export the week to `production-log.jsonl`).
- Review queue and QA tool (overrides, sampled grades).
- Document management where the SOP lives (current version and effective date).
- Team chat channel of the agent owner, to post the weekly summary (write only to that channel, with the owner's agreement).

## Knowledge (RAG)
1. `02-design/acceptance-criteria.yaml`, `03-build/deploy/deployment.yaml` (trigger), `03-build/deploy/runbook.md` (playbooks).
2. `05-sustain/rollout.yaml` (review ladder), previous `health-*.md`.
3. `references/production-log.md`, `references/monthly-review.md`, `assets/post-incident.template.md`, `checklists/13-handoff-checklist.md`.

## Output
`05-sustain/health-<week>.md` and `.json`, `candidate-eval-cases.jsonl`, monthly review minutes, post-incident reviews.
