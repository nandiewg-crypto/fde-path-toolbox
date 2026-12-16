# Harness: fde-golive-record

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`). The script compiles and decides the recommendation; the model chases the gaps, drafts the pre-reads and explains the record.
- Claude Code: `fde-golive-record` subagent (`agents/fde-golive-record.md`), pinned to Sonnet.
- Claude apps: select Sonnet 5.5. Codex / ChatGPT / Gemini CLI: any mid-size model.

## Connectors (read-only)
- Knowledge base or GRC tool where governance documents and decisions are kept (to confirm documents were updated, and to publish the record).
- Calendar, to schedule the pre-wire meetings (optional).

## Knowledge (RAG)
1. `02-design/acceptance-criteria.yaml`, `eval-spec.yaml`: the bar and its mapping to evals.
2. Release and held-out `results.json`, `shadow-report.json`, `conformance-report.md`, `deployment.yaml`, filled readiness checklist, `rollout.yaml`.
3. `path/11-go-live-signoff.md` for the meeting format and pitfalls.

## Output
`engagement/04-golive/decision-record.md` (and `golive.yaml`), published where governance keeps decisions.
