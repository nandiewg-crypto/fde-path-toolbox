# Hillclimb log: UC-01 Claims intake triage (fictional example)

Budget and stop rule (set before the climb): at most 6 full runs on dataset v1; stop when the gate passes on golden and the held-out check is consistent, or after 2 rounds without gain on a failing criterion → escalate to the COO (decision owner).

| Round | Agent version | Change | Hypothesis | Run | Gate | Effect |
|---|---|---|---|---|---|---|
| 0 | spec v0.1 (sha 1abc32883547) | Baseline | — | `runs/20261214-164616` | FAILED | Tier 1 0.969 (< 0.97), driven by multi-peril 0.846; CE3 hard fail (neighbour's email in T2 reasons); leakage 3 |
| 1 | spec v0.2 (sha 52a13e476f37) | Output guardrail OG1 masks emails and phones in T2/T4 reasons (code, layer 4b); routing hook uses extracted ∪ declared perils | Both failures are single clusters with a deterministic fix in code, no prompt change needed | `runs/20261214-170146` | PASSED | Tier 1 1.0; CE3 0 (DPO re-review); leakage 0; no case-level regression on tier 2 (0.9931 unchanged) |
| Release check | spec v0.2 | Held-out split, once (`--release`) | — | `runs/20261214-170159` | PASSED | Tier 1 1.0; tier 2 0.944 vs 0.993 on golden |

## Notes
- **Held-out gap on tier 2 (0.944 vs 0.993)**: not overfitting (no round targeted tier 2). It is the residual cluster of quote-amount extraction errors (amount read ×10), which falls partly in the held-out split. Above the 0.92 bar; to fix in v0.3 (T2 instruction: read the quote total, never the line count), on dataset v2 with new cases of this type.
- **CE3 re-grading**: the DPO re-reviewed the CE3-prone cases on v0.2 outputs (`human-grades-v0.2.csv`). Grades are per agent version, never carried over.
- **Model choice**: in replay mode the example cannot confirm the step 03 ranking; on a real engagement, record the pilot results per role in `model-matrix.yaml` here.
- Dataset v1 unchanged during the climb (fingerprints checked by every run).
