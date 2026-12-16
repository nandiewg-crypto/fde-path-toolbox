# Harness: fde-shadow-report

## Model
Recommended: **Claude Sonnet 5.5** (`claude-sonnet-5-5`). The script computes everything; the model runs the protocol, explains the results and writes the scorecard.
- Claude Code: `fde-shadow-report` subagent (`agents/fde-shadow-report.md`), pinned to Sonnet.
- Claude apps: select Sonnet 5.5. Codex / ChatGPT / Gemini CLI: any mid-size model.

## Connectors (read-only)
- The production log store or trace store where the shadow log is written (export to `shadow-log.jsonl`).
- The case system, read-only, only to let SMEs open a case for adjudication. Never write.
- Optional: the team's spreadsheet tool for the blind sheet (share the sheet, never the key).

## Knowledge (RAG)
1. `02-design/acceptance-criteria.yaml` (locked): authoritative thresholds.
2. `references/shadow-log.md` (log format), `assets/protocol.template.md`.
3. `01-discovery/ard.md` to recognise divergences that are new findings.
4. The latest eval run (`evals/runs/*/results.json`) to compare offline and live slices.

## Output
`03-build/shadow/protocol.md`, `grading-sheet.csv` (to SMEs), `blind-key.json` (FDE only), `shadow-report.md` and `.json`, `candidate-eval-cases.jsonl`.
