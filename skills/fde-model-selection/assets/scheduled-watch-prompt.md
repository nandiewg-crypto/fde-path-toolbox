# Weekly LLM watch: prompt for a scheduled task

Paste this as the prompt of a weekly scheduled task (for example Monday 08:40). It needs web access and the repository or engagement folder.

---

Run the `fde-model-selection` skill in **watch mode** for the engagement at `<path>/engagement/02-design/`.

1. Copy `models.yaml` to `models.previous.yaml`.
2. Refresh every model in `models.yaml` from live sources (tier 1 for prices, context, status, regions; tier 2 for benchmark signals), updating `retrieved_at`. Add any new generally available model from the vendors already in the catalogue or in `constraints.allowed_vendors`.
3. Run `python scripts/catalogue_diff.py models.previous.yaml models.yaml --out watch-report.md`.
4. If the diff shows a new model that passes the constraints, a price change above 10%, a deprecation or end-of-life date, or a status change, re-run `python scripts/model_matrix.py model-matrix.yaml models.yaml` and add the ranking change to the report.
5. Send me the report summary: what changed, whether the current choice is still the best, and what I should decide. Do not change `model-matrix.yaml` weights or the chosen model.
