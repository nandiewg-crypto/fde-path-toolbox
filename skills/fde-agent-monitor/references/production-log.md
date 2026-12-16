# Production log format

One JSON object per case handled by the agent in production, written by the runtime (agent fields), the review queue (override) and the QA sampler (qa).

```json
{"case_id": "P-0042", "date": "2027-04-14", "tier": "tier2", "case_type": "water single peril",
 "input": {"claim_id": "P-0042"},
 "agent": {"decision": "fast_track", "escalated": false, "latency_s": 21.3, "cost_eur": 0.08, "tool_errors": 0, "ce": []},
 "reviewed": true,
 "override": {"decision": "adjuster", "reason": "SOP v4 threshold"},
 "qa": {"sampled": false, "correct": null, "expected": null},
 "agent_release": "1.0", "agent_sop_version": "v3", "sop_version": "v4"}
```

| Field | Meaning |
|---|---|
| `agent.ce` | Critical errors detected by code on this case; human-detected ones are added by the review queue |
| `override` | The user changed the agent's decision; `reason` from the one-click list (keep it short and categorical) |
| `qa` | Sampled quality review by an SME: `correct` and the `expected` decision |
| `agent_sop_version` / `sop_version` | SOP version the agent's instructions follow / SOP version in force that day. A difference means the agent and the SOP are out of step |

Rates use all cases of the window; QA accuracy uses sampled cases only (watch `qa_n_<tier>`). Triggers with an hour window need per-case timestamps and belong in the runtime alerting.
