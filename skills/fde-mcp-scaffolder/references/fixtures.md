# Fixtures: making mocks behave like production

`fixtures/<tool>.json` is a list of cases:

```json
[
  {"args": {"claim_id": "C-1042"}, "response": {"claim_id": "C-1042", "policy_id": "P-88", "event_date": "2026-11-03", "perils": ["water"], "amount": 820, "attachment_ids": ["A1", "A2"]}},
  {"args": {"claim_id": "C-0000"}, "error": "claim not found"},
  {"default": true, "response": {"status": "not_found"}}
]
```

The mock returns the first case whose `args` match exactly the arguments given (optional arguments left empty are ignored), raises `error` cases, and falls back to the `default` case.

## Rules
- **Record, don't invent**: capture real responses from the production or pre-production API for the cases in the golden dataset (step 07). Synthetic fixtures are acceptable only for the first prototype.
- **Sanitize** before committing: mask names, addresses, policy numbers; keep formats, lengths and edge values. Agree the handling with security first.
- **Cover the unhappy paths**: not found, partial data, timeouts, malformed documents, rate limits. Agents fail there first.
- **Keep production proportions** across the fixture set (common and rare cases as in reality).
- **Latency and errors**: set `MOCK_LATENCY_MS` and `MOCK_ERROR_RATE` from observed production values when running evals, so timeouts and retries are exercised.
- **Version fixtures with the eval set**: a fixture change is an eval change (step 07 freezing rules).
