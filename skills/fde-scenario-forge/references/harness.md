# Harness: fde-scenario-forge

## Model
Recommended: **Claude Opus 5.5** (`claude-opus-5-5`). The model invents a long, coherent world: rules that the data, the SOP and several transcripts must agree on (or disagree on, on purpose), and flaws hidden fairly. Smaller models drift between files.
- Claude Code: use the `fde-scenario-forge` subagent (`agents/fde-scenario-forge.md`), pinned to Opus.
- Claude apps: select Opus 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: use the provider's strongest reasoning model.

## Connectors
None. The scenario is invented: do not read client systems, past engagements, meeting notes or mailboxes to build it, even "anonymised". Web search is allowed only for generic sector knowledge (how a returns desk usually works), never for a real company.

## Knowledge (RAG)
1. `references/traps.md`: trap types, how to plant them, minimums by difficulty.
2. `references/pack-format.md`: layout, world.yaml data DSL, expected.yaml checks.
3. `assets/world.template.yaml`, `assets/expected.template.yaml`.
4. The input formats of the tools the scenario feeds: `fde-agent-shaping/assets/use-cases.template.yaml`, the step 02 transcript format (`[mm:ss] Role: text`).
5. `references/real-names-blocklist.txt`: extend it with your own clients and employer.

## Instructions
- Deterministic parts come from scripts: data from `forge_data.py`, validation and seal from `scenario_check.py`, scores from `score_run.py`.
- The answer key is sealed before hand-over and never shown to the player before scoring.
- Roles, not real people's names; emails on example.com only.

## Output
`scenarios/<slug>/pack/` (playable) and `scenarios/<slug>/answer-key/` (sealed). After a run: `score.md`.
