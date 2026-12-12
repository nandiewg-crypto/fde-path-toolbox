# Harness: fde-agent-spec

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`): turning SOP, ARD and criteria into a coherent, testable spec needs judgment.
- Claude Code: `agents/fde-agent-spec.md` subagent, pinned to Opus.
- Claude apps: select Opus 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: the host's strongest reasoning model.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Knowledge base | Confluence, Notion, SharePoint | SOP, policy wording, product rules used as knowledge files |
| Engagement workspace | `engagement/` | ARD, target-state.yaml, tools.yaml, acceptance-criteria.yaml, eval-spec.yaml, model selection |

## Knowledge (RAG)
1. Upstream engagement files (authoritative, in this order): acceptance criteria (locked) → target state → tool catalogue → ARD.
2. SOP and policies fetched from the knowledge base, saved as versioned knowledge files with their source.
3. Bundled: `spec-guide.md`.
Conflicts between the ARD and the SOP: the ARD (DRI-reviewed) wins; flag the gap.

## Outputs
`engagement/03-build/agent-spec.yaml` (source), `engagement/03-build/prompts/<step>.md` and `manifest.json` (generated).
