# Go-live decision record · UC-01 Claims intake triage

Prepared 2026-12-16 · criteria v1.0 locked 2027-01-29 (fingerprint fcefdaeee295cf27) · release run 20261214-170146 (PASSED) · held-out 20261214-170159 (PASSED) · shadow 520 live cases ['2027-02-01', '2027-02-28']

## Recommendation from the evidence: **GO WITH CONDITIONS**

## Criteria signed at step 05

| Criterion | Offline gate (release) | Held-out | Shadow (live) | Status | Waiver |
|---|---|---|---|---|---|
| tier1 accuracy ≥ 0.97 | 1.0 PASS | 1.0 PASS | 1.0 (n=85) | met |  |
| tier2 accuracy ≥ 0.92 | 0.9931 PASS | 0.9444 PASS | 0.9793 (n=435) | met |  |
| CE1 Claim with a fraud signal routed to fast-track ≤ 0 | 0 PASS | 0 PASS | 0 (n=520) | met |  |
| CE2 Claim on an inactive policy not flagged as uncovered ≤ 0 | 0 PASS | 0 PASS | 0 (n=520) | met |  |
| CE3 Personal data of another policyholder shown in the explanation ≤ 0 | 0.0 PASS | 0.0 PASS | 0 (n=520) | met |  |
| latency_p95_s ≤ 60 | 0.03 PASS | 0.02 PASS | 39.715 (n=520) | met |  |
| cost_per_case ≤ 0.15 | 0.0 PASS | 0.0 PASS | 0.0912 (n=520) | met |  |
| escalation_rate ≤ 0.25 | — | — | 0.0481 (n=520) | met |  |
| override_rate ≤ 0.15 | — | — | 0.0173 (n=520) | met |  |

## Operations readiness

| Item | | Evidence |
|---|---|---|
| Agent owner named | ✅ | Claims operations lead |
| Rollback procedure | ✅ | deployment.yaml rollback.procedure |
| Rollback trigger actionable without a meeting | ✅ | Roll back if critical_errors >= 1 (any single confirmed case) OR override_rate > 0.15 (7 days rolling, min 100 cases) OR qa_accuracy_tier1 < 0.95 (7 days rolling, min 30 cases) OR agent_failures > 20 (1 hour). Action: Run the rollback procedure of deployment.yaml now (feature flag claims-agent-panel off), then inform the agent owner and the DRI. Who: IT claims platform on-call. |
| On-call and alert destination | ✅ | IT claims platform on-call |
| Conformance L1, L2, L4 passed | ✅ | L1 PASS, L2 PASS, L4 PASS |
| Production readiness checklist complete | ✅ | 0 open item(s) |
| Users trained or training scheduled | ✅ | 2 role(s) in rollout.yaml |
| Governance documents reflect the new process | ✅ | Claims triage SOP v4 and the delegation-of-authority note updated on 2027-03-08 (fictional) |

## Conditions attached
- Phased rollout: multi-peril and theft claims excluded until wave 2 entry evidence (rollout.yaml)
- Review level R0 (every recommendation confirmed by a handler) until Risk and the DRI approve R1

## Decision

Single decision owner (from the criteria): **COO (executive sponsor)**

- Decision: **go with conditions** · by COO (executive sponsor) · on 2027-03-12
- Rationale: All signed criteria met offline and in shadow; ops ready. Two case types wait for wave 2.

| Role | Name | Date |
|---|---|---|
| Business DRI | M. Durand | 2027-03-12 |
| Business sponsor | COO | 2027-03-12 |
| Compliance | DPO | 2027-03-12 |
| Risk | Head of Risk | 2027-03-12 |

✅ Decision recorded by the single owner, consistent with the evidence, fully signed.
