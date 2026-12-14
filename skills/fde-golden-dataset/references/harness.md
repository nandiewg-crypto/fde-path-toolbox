# Harness: fde-golden-dataset

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`): assembling, labelling with SMEs and checking data.
- Claude Code: `agents/fde-golden-dataset.md` subagent, pinned to Sonnet.
- Claude apps: select Sonnet 5.5 before invoking the skill.
- Codex / ChatGPT / Gemini CLI: host model.

## Connectors (read-only)
| Role | Examples | What to fetch |
|---|---|---|
| Data platform | Snowflake, BigQuery, Databricks | Snapshots of the source systems over a period (queries agreed with the data owner) |
| Case / ticketing system | Client case tool, ServiceNow, Jira | Historical cases and their outcomes (the labels) |
| Knowledge base | Confluence, Notion | Data handling policy, the signed handling note |

## Knowledge (RAG)
1. `engagement/02-design/eval-spec.yaml`: required counts and held-out share.
2. `engagement/03-build/candidate-eval-cases.jsonl` (step 06), approved by SMEs.
3. ARD decision rules, to write label rationales SMEs recognize.
4. Bundled: `data-guide.md`.

## Outputs
`engagement/03-build/evals/datasets/<version>/` (`golden.jsonl`, `heldout.jsonl`, `manifest.json`); never edited after freezing.
