# Where to look, and how much to trust it

Always fetch live; never fill the catalogue from memory. Record `source` (URL) and `retrieved_at` (date) for every value.

| Tier | Source type | Use for | Trust |
|---|---|---|---|
| 1 | Vendor official pages: pricing, model cards, context window, rate limits, deprecation schedules, regions | Price per million tokens, context, availability, regions, end-of-life dates | Authoritative for facts about the vendor's own offer |
| 2 | Independent evaluations with published method (arena-style human preference leaderboards, independent quality/speed/price benchmarks, task-specific public benchmarks for coding, agents, tool use, long context) | Shortlisting signal per capability | Good signal, not a decision; check date, method and whether the model was evaluated by a third party |
| 3 | Vendor-reported benchmark scores in launch posts | Indication only | Low: self-reported, setups differ, possible contamination |
| 4 | Blogs, social media, forums | Early warning of issues (outages, regressions) | Lead to verify, never a value in the catalogue |

## What to collect per model
- Vendor, model ID, release date, status (GA / preview / deprecated + end-of-life date)
- Price input / output per million tokens (and cached input if relevant), currency, date
- Context window, max output
- Hosting options: vendor API, cloud marketplaces, regions available (residency)
- Capabilities needed by the use case: tool use, vision (attachments), structured output, batch
- Benchmark signals relevant to the task (1–5 per capability, with the leaderboard and date)
- Known limits: rate limits, data retention terms

## Rules
- A value older than 30 days is flagged stale by the script; refresh before a decision.
- Conflicting values: keep the tier 1 value, note the other in `notes`.
- Do not compare benchmark numbers across different evaluation setups.
- Preview models are not candidates for production unless the client accepts the risk in writing.
