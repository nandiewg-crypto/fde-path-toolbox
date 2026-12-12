# MCP server `claims`: Claims system

Owner: IT claims platform team · Auth: service_account via `env:CLAIMS_API_TOKEN` · Reuse: api

| Tool | Entitlement | Used by | Backend |
|---|---|---|---|
| `get_claim_for_triage` | read | T1 | GET /claims/{id} + GET /claims/{id}/attachments |
| `find_prior_claims_at_address` | read | T3 | GET /claims?address_id=&since= |

Not exposed (`never`):
- `close_claim`: Closing, rejecting or paying a claim stays with people (ARD §4)

```bash
pip install "mcp>=1.0"
python test_server.py        # in-process test on fixtures
python mock_server.py        # mock server for prototype and evals (MOCK_LATENCY_MS, MOCK_ERROR_RATE)
python server.py             # production server, after wiring backend.py
```

Replace `fixtures/*.json` with sanitized recorded production responses before the evals (step 07). Write calls are appended to `AUDIT_LOG`.
