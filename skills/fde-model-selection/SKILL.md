---
name: fde-model-selection
description: >-
  Helps a forward deployed engineer choose the LLM(s) for an enterprise agent (FDE step 03, Design). Reads live on the web the current model landscape (official pricing, context windows, regions, deprecations, independent benchmarks), keeps a sourced and dated model catalogue, filters candidates by client constraints, helps the FDE and client set and lock criteria weights, computes cost per case at real volume, ranks models with a weighted matrix, and requires a pilot on the client's own cases before a final choice. Also runs a weekly LLM watch. Use when the user says "which model", "choose the LLM", "model selection", "compare models", "benchmark LLMs", "veille LLM", "LLM watch", or "is our model still the best". Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Needs web search and fetch. Python 3.10+ with PyYAML. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-model-selection.md).
metadata:
  fde-step: "03"
  fde-phase: "discover-design"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Model selection matrix (FDE step 03)

Benchmarks build the shortlist; the client's cases decide. Every value is live, sourced and dated.

## 0. Context
Read `engagement/01-discovery/ard.md` (volume in §5.1, attachments and context needs in §2, residency in §6) and `engagement/02-design/target-state.yaml` if it exists (which steps need a model, and for what capability). Create `engagement/02-design/model-matrix.yaml` from [the template](assets/model-matrix.template.yaml) and `models.yaml` from [the catalogue template](assets/models.template.yaml) if missing.

## 1. Constraints first (with the FDE)
Ask for the hard constraints and fill `constraints`: approved vendors (client AI policy, fetch it through the knowledge-base connector if available), required regions, minimum context, required capabilities (tool use, vision for attachments, structured output), excluded statuses. See [criteria](references/criteria.md).

## 2. Live watch: refresh the catalogue
Search and fetch **live**, following the source tiers in [sources](references/sources.md):
- Tier 1 vendor pages for price, context, regions, status, end-of-life.
- Tier 2 independent leaderboards for the capability that matters to this use case (tool use, long documents, reasoning, extraction).
Write every value with its `url` and `retrieved_at`. **Never fill a value from memory**; unknown stays `null`. Tell the user which sources you used.

## 3. Weights, locked before scores
Propose the default weights from [criteria](references/criteria.md), explain each in one line, and let the FDE adjust them with the client. Record `weights_locked: {by, date}`. Do not show any score before the weights are locked.

## 4. Score and rank
```bash
python scripts/model_matrix.py engagement/02-design/model-matrix.yaml engagement/02-design/models.yaml \
  --out engagement/02-design/model-selection.md --json engagement/02-design/model-selection.json
```
The script excludes models failing a constraint, computes cost per case and per month at the ARD volume, normalizes and ranks, and flags stale values. Without pilot results the ranking is **PROVISIONAL**.

## 5. Pilot on client cases, then decide
Propose a pilot plan: 2–3 shortlisted models, 30–100 real (sanitized) cases covering the main case types and exceptions from the ARD, the same prompt and tools, accuracy judged by SMEs. Record results in `pilot.results` (accuracy, latency, tokens per case) and rerun the script. Recommend a model (and a tiering if useful: small model to route or extract, large model for judgment), stating what would change the choice. The FDE and the client decide; final confirmation comes from the evals in step 08.

## 6. Weekly watch
To stay alert, set up a weekly scheduled task with [the watch prompt](assets/scheduled-watch-prompt.md). In watch mode, refresh the catalogue, run `scripts/catalogue_diff.py`, rerun the matrix if something material changed, and report. Never change locked weights or the chosen model in watch mode.

Close with: the ranking (provisional or pilot-based), excluded models and why, freshness warnings, the recommendation and the next decision. See [harness](references/harness.md).
