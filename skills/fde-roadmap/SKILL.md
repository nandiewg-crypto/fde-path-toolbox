---
name: fde-roadmap
description: >-
  Builds the step 01 AI use-case roadmap as an interactive Kanban (FDE path, Prioritize phase). Columns Build, Delay, Redirect (quick wins) and Backlog; each card opens a pop-up with the use case name, description, scores and the reason for its status. Drafts a short, sourced status reason per use case, then renders a self-contained HTML page, published as an artifact on Claude. Use when the user says "FDE roadmap", "use-case roadmap", "Kanban of the use cases", "show the triage board", "roadmap des cas d'usage", or after agent-shaping when the portfolio must be shared with sponsors. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires triage.json from the fde-agent-shaping skill. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-roadmap.md).
metadata:
  fde-step: "01"
  fde-phase: "prioritize"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# FDE roadmap: use-case Kanban (step 01)

Turn the triage results into a board sponsors can read in two minutes.

## Inputs
- `engagement/00-intake/triage.json` from `fde-agent-shaping` (`scripts/score_and_route.py`). If missing or older than `use-cases.yaml`, ask the user to rerun it, or run it yourself if the agent-shaping skill is installed. **Statuses always come from this file; never assign or change a status yourself.**
- `engagement/00-intake/use-cases.yaml` for descriptions and to store the reasons you draft.

## Procedure
1. **Draft the status reasons.** For each use case, write `status_reason` in `use-cases.yaml`: 1–2 plain-language sentences for a sponsor, built only from `reasons`, `blockers` and the recommendation in `triage.json`. Tone by column, from [the writing guide](references/status-reasons.md):
   - Build: why it is worth building now and what is next.
   - Delay: the blocker and what unblocks it (owner, date if known).
   - Redirect (quick win): which cheaper option fits and why it is faster.
   - Backlog: why not now and what would bring it back.
   Show the drafted reasons to the user before rendering; keep their edits.
2. **Render:**
   ```bash
   python scripts/build_kanban.py engagement/00-intake/triage.json --cases engagement/00-intake/use-cases.yaml \
     --out engagement/00-intake/roadmap.html --title "<Client> · AI use-case roadmap" --lang fr
   ```
3. **Deliver.** On Claude, publish `roadmap.html` as an artifact (hand-built HTML page) so it can be shared by link; elsewhere, hand over the file. Republish to the same artifact on each update.
4. Reply with one line per column (count and the top card) and the step 01 goal status shown on the board.

## Rules
- No new facts: a reason may only restate what triage.json and use-cases.yaml contain.
- Keep personal names out of reasons; use roles. Names appear only in the DRI field.
- The board shows statuses; decisions on recommendations stay with the business owners.

See [harness](references/harness.md) for connectors and model.
