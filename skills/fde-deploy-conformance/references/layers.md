# Smoke-test layers (adapted from FDE-Bench, S3)

A layer only counts if the previous one passed: a server that answers (L2) proves nothing if it is not the evaluated release (L1); a conformant tool list (L4) proves nothing if the server flaps (L2).

| Layer | Question | Checked by | Typical failures → fix |
|---|---|---|---|
| **L1 Build** | Is the evaluated release what is deployed? | `conformance_check.py`: release run gate PASSED; deployed spec sha and prompt hashes equal the run's; models equal; every catalogue server deployed; `expected_version` | Working copy deployed instead of the release → redeploy the tagged release; model ID changed "for cost" → re-evaluate first |
| **L2 Readiness** | Does every server answer and stay healthy? | `conformance_check.py`: initialize + list_tools (+ optional read-only `health_tool`) on every probe over the window | Wrong command or URL, expired credential, network rule missing, cold-start timeouts → fix with IT ops; FDE-Bench saw most failures here |
| **L3 Behaviour** | Does a real case complete end to end, and do we see it? | Checklist: canonical case in production, results correct in every system, trace and metrics emitted, injected fault raises an alert | Writes to the wrong queue, missing trace export, alert routed nowhere |
| **L4 Conformance** | Does production match what was signed? | `conformance_check.py`: exposed tools = catalogue read/write tools; no `never` tool; annotations match entitlements; signed entitlements = catalogue; region allowed with evidence; no literal secret | Debug tool left exposed, write tool annotated read-only, region default left on, token pasted in config |

A health endpoint that answers is not readiness: L2 calls the MCP protocol itself, and L3 proves the work actually gets done.
