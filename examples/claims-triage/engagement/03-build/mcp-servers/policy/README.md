# MCP server `policy`: Policy admin

Owner: Policy admin team · Auth: service_account via `env:POLICY_API_TOKEN` · Reuse: api

| Tool | Entitlement | Used by | Backend |
|---|---|---|---|
| `check_coverage` | read | T1 | SOAP PolicyService.GetPolicyStatus |

Not exposed (`never`):
- none

```bash
pip install "mcp>=1.0"
python test_server.py        # in-process test on fixtures
python mock_server.py        # mock server for prototype and evals (MOCK_LATENCY_MS, MOCK_ERROR_RATE)
python server.py             # production server, after wiring backend.py
```

Replace `fixtures/*.json` with sanitized recorded production responses before the evals (step 07). Write calls are appended to `AUDIT_LOG`.
