# Deployment conformance report (2026-12-14T17:03:25)

Environment `production` · region `eu-west-3` · release run `20261214-170146` (PASSED) · spec v0.2 sha `52a13e476f37` · probes 3 × 0.5s

| Layer | Status | Findings |
|---|---|---|
| L1 Build | **PASS** | 0 |
| L2 Readiness | **PASS** | 0 |
| L4 Conformance | **PASS** | 0 |
| L3 Behaviour | see checklist | canonical case, injected fault, alert |

## L1 Build
- ✅ no finding

## L2 Readiness
- ✅ no finding

## L4 Conformance
- ✅ no finding

## Servers probed
| Server | Version | Tools exposed | Probes ok | p95 latency (s) |
|---|---|---|---|---|
| claims |  | find_prior_claims_at_address, get_claim_for_triage | 3/3 | 0.01 |
| policy |  | check_coverage | 3/3 | 0.005 |
| documents |  | get_claim_attachments | 3/3 | 0.003 |


**Smoke test L1/L2/L4: PASSED** (L3 in the checklist)
