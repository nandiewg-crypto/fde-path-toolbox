# Criteria, constraints and weights

## Hard constraints (filter before scoring)
Set in `model-matrix.yaml → constraints`. A model failing one is excluded and listed with the reason.
| Constraint | Example |
|---|---|
| allowed_vendors | Client AI policy lists approved vendors |
| required_regions | Data must stay in the EU |
| min_context_tokens | Longest case (documents + history) plus margin |
| required_capabilities | tool_use, vision, structured_output |
| exclude_status | preview, deprecated |

## Scored criteria
| Criterion | Unit | Direction | Source |
|---|---|---|---|
| quality_client_cases | % correct on the pilot sample | higher is better | Pilot run on client cases (decisive) |
| benchmark_signal | 1–5 | higher is better | Tier 2 leaderboards for the task's capability |
| tool_use_reliability | 1–5 | higher is better | Tier 2 agentic benchmarks + pilot traces |
| cost_per_case | € per case | lower is better | Computed: tokens per case × price |
| latency_p50_s | seconds | lower is better | Pilot or independent measurements |
| vendor_terms | 1–5 | higher is better | Procurement / legal (data use, SLA, support) |

## Default weights (adapt with the client, then lock)
quality_client_cases 0.35 · benchmark_signal 0.10 · tool_use_reliability 0.15 · cost_per_case 0.20 · latency_p50_s 0.10 · vendor_terms 0.10

Rules:
- Weights sum to 1 and are **locked** (`weights_locked: {by, date}`) before any score is shown. The script prints a fingerprint of the weights; any later change shows in the report.
- Without pilot results, `quality_client_cases` is missing: the report marks the ranking **provisional (shortlist only)**.
- Normalization: min–max across remaining candidates; cost and latency are inverted.

## Cost per case
cost_per_case = (input_tokens × price_in + output_tokens × price_out) / 1,000,000
monthly_cost = cost_per_case × volume_per_month (ARD §5.1 baseline)
Tokens per case come from the pilot (or a documented estimate, flagged).
