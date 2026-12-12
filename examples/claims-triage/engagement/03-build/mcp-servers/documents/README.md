# MCP server `documents`: Document store

Owner: IT claims platform team · Auth: service_account via `vault:claims/document-store-reader` · Reuse: none

| Tool | Entitlement | Used by | Backend |
|---|---|---|---|
| `get_claim_attachments` | read | T2, T4 | S3 GET claims/{id}/* + OCR service |

Not exposed (`never`):
- none

```bash
pip install "mcp>=1.0"
python test_server.py        # in-process test on fixtures
python mock_server.py        # mock server for prototype and evals (MOCK_LATENCY_MS, MOCK_ERROR_RATE)
python server.py             # production server, after wiring backend.py
```

Replace `fixtures/*.json` with sanitized recorded production responses before the evals (step 07). Write calls are appended to `AUDIT_LOG`.
