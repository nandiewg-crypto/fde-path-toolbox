# Eval specification: UC-01 Claims intake triage

Built on criteria v1.0 (fingerprint `fcefdaeee295cf27`)

| Eval | Criterion | Grader | Threshold | Blocking |
|---|---|---|---|---|
| EV-TIER1-ACC | tier:tier1 | code | >= 0.97 | yes |
| EV-TIER2-ACC | tier:tier2 | code | >= 0.92 | yes |
| EV-CE1 | critical_error:CE1 | code | <= 0 | hard fail |
| EV-CE2 | critical_error:CE2 | code | <= 0 | hard fail |
| EV-CE3 | critical_error:CE3 | human | <= 0 | hard fail |
| EV-OPS-LATENCY_P95_S | operational:latency_p95_s | code | <= 60 | yes |
| EV-OPS-COST_PER_CASE | operational:cost_per_case | code | <= 0.15 | yes |

## Measured later (shadow / production)
- operational:escalation_rate: shadow
- operational:override_rate: shadow
- business:First-level triage time per claim: shadow
- business:Re-routing rate: production

## Dataset requirements
- Per tier: {'tier1': 60, 'tier2': 150}
- Critical-error cases: {'CE1': 30, 'CE2': 20, 'CE3': 20}
- Held-out ratio: 0.2 · trials per case: 3
- Source: production snapshots (all cases over a period), sanitized; synthetic only for first prototypes

**Bridge check: PASSED**
