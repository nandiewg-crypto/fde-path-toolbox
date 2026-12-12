# Model selection: UC-01 Claims intake triage

Weights locked by COO and Head of Claims Operations on 2026-12-21 · fingerprint `90f5c6c1ce35` · volume 4120 cases/month · tokens per case 12000 in / 1500 out (estimate from 10 sample claims, to replace with pilot)

> Decision basis: pilot on 80 client cases.

| Rank | Model | Score | Pilot accuracy | Benchmark | Tool use | Cost/case | Cost/month | Latency p50 | Terms | Missing |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | vendor-a-large | **0.7** | 0.93 | 5 | 5 | 0.0940 EUR | 387 EUR | 8.5 s | 4 | — |
| 2 | vendor-a-medium | **0.681** | 0.90 | 4 | 4 | 0.0366 EUR | 151 EUR | 3.8 s | 4 | — |
| 3 | vendor-b-medium | **0.3** | 0.84 | 4 | 3 | 0.0316 EUR | 130 EUR | 3.2 s | 3 | — |

## Excluded by constraints
- vendor-c-small: region eu unavailable; missing vision
- vendor-b-next: region eu unavailable; status preview

## Data freshness
- ⚠️ vendor-a-medium: benchmark_signal is 81 days old, refresh before deciding

## Weights
| Criterion | Weight |
|---|---|
| quality_client_cases | 0.35 |
| benchmark_signal | 0.10 |
| tool_use_reliability | 0.15 |
| cost_per_case | 0.20 |
| latency_p50_s | 0.10 |
| vendor_terms | 0.10 |
