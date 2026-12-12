# Harness: fde-sme-demo

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): case selection, demo preparation and structuring feedback.
- Claude Code: `agents/fde-sme-demo.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Case / ticketing system | Client case tool, ServiceNow, Jira | Recent real cases for the pool (sanitized before use) |
| Meetings | Claude Meetings, Teams, Zoom | Demo transcript, to complete feedback.csv (with consent) |
| Engagement workspace | `engagement/` | Criteria (tiers, critical errors), ARD, prototype runs |

## Knowledge (RAG)
1. `engagement/02-design/acceptance-criteria.yaml`: tiers and critical errors the demo must cover.
2. `engagement/03-build/runs/<timestamp>/`: traces shown in the demo and agent outputs used as labels.
3. `engagement/01-discovery/ard.md`: to tell existing rules from new ones.
4. Bundled: `assets/demo-script.md`.

## Outputs
`demo-cases.jsonl`, `demo-plan.md`, `feedback.csv` (filled), `candidate-eval-cases.jsonl` (for step 07), `demo-feedback.md` (findings and proposed ARD updates).
