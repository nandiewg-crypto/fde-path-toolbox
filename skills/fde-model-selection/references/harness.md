# Harness: fde-model-selection

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): web research and structured catalogue filling.
- Claude Code: `agents/fde-model-selection.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model with web search enabled.

## Connectors
| Role | Examples | Use |
|---|---|---|
| Web search + fetch | Built-in web search / fetch of the host | Live catalogue refresh (sources.md tiers) |
| Knowledge base | Confluence, Notion, SharePoint | Client AI policy: approved vendors, residency, procurement terms |
| Engagement workspace | `engagement/` | ARD §5.1 volume, architecture constraints |

## Knowledge (RAG)
1. `engagement/02-design/models.yaml`: the catalogue; every value has `source` and `retrieved_at`. Refreshed, never trusted from memory.
2. `engagement/02-design/model-matrix.yaml`: constraints, locked weights, scores, pilot results.
3. `engagement/01-discovery/ard.md`: volume (cost at scale), context needs (attachments), residency (§6).
4. Bundled: `sources.md`, `criteria.md`.

## Scheduled watch
`assets/scheduled-watch-prompt.md` is a ready prompt for a weekly scheduled task (Claude scheduled tasks, or any scheduler running an agent with web access). It refreshes the catalogue and reports what changed with `scripts/catalogue_diff.py`.
