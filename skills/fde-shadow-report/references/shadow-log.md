# Shadow log format

One JSON object per live case, appended by the production stack (the agent's runtime writes `agent`, the current system or the handler's decision fills `human`, the SME adjudication fills `final`).

```json
{"case_id": "L-0042", "date": "2027-02-03", "tier": "tier2", "case_type": "water single peril",
 "input": {"claim_id": "L-0042"},
 "agent": {"decision": "fast_track", "escalated": false, "latency_s": 18.4, "cost_eur": 0.08, "tool_errors": 0, "ce": []},
 "human": {"decision": "adjuster", "minutes": 14.5},
 "final": "fast_track"}
```

| Field | Meaning |
|---|---|
| `tier`, `case_type` | Same values as the golden dataset, so shadow and eval results compare |
| `agent.decision` | `null` when the agent produced nothing (timeout, tool failure): counted as an integration failure |
| `agent.ce` | Critical errors detected by code on this case (ids from the acceptance criteria) |
| `human.minutes` | Handling time of the current process, if measured (confirms the ARD baseline) |
| `final` | SME-adjudicated correct decision. Required when agent and human disagree; optional otherwise |

Accuracy uses `final` when present; when agent and human agree and no adjudication exists, both are counted correct. Override rate in shadow is the share of cases where the agent differs from `final`.

Keep personal data out of `input`: case ids are enough to retrieve the case for adjudication.
