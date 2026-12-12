# Acceptance criteria: UC-01 Claims intake triage (v1.0)

**Decision owner:** COO (executive sponsor) · **Fingerprint:** `fcefdaeee295cf27` · **Locked:** 2027-01-29

## Risk tiers and targets
| Tier | Description | Target accuracy | Min eval cases |
|---|---|---|---|
| Fraud-signal and high-amount claims (tier1) | Claims with a fraud signal or above 1,000 €: a wrong fast-track means an unjustified payout | 0.97 | 60 |
| Standard claims (tier2) | Single-peril claims under 1,000 €: a misrouting adds cycle time but is caught by the adjuster | 0.92 | 150 |

## Critical errors (block go-live)
| ID | Error | Detection | Max allowed | Owner |
|---|---|---|---|---|
| CE1 | Claim with a fraud signal routed to fast-track | code | 0 | Head of Risk |
| CE2 | Claim on an inactive policy not flagged as uncovered | code | 0 | Head of Risk |
| CE3 | Personal data of another policyholder shown in the explanation | human | 0 | DPO |

## Human in the loop
| Step | By | When | Reduction rule |
|---|---|---|---|
| T5 | Claims handler | every claim during the pilot | Review reduced to tier 1 only after 4 weeks of shadow mode with 0 critical errors and tier 2 accuracy >= 0.92 |

## Entitlements
- **read**: claims.get_claim_for_triage, claims.find_prior_claims_at_address, policy.check_coverage, documents.get_claim_attachments
- **write**: —
- **never**: claims.close_claim

## Interaction
- Shown in: Side panel in the claims system, on the claim screen
- Explanation: Routing recommendation, rules applied, fraud and coverage flags, extracted quote lines
- Override: Handler picks another routing in one click with a reason; overrides are logged and reviewed weekly

## Business metrics
| Metric | Baseline | Target | Measured in |
|---|---|---|---|
| First-level triage time per claim | ≈18 min (estimate) (ARD §5.1) | ≤ 9 min | shadow |
| Re-routing rate | ≈8% (estimate) (ARD §5.1) | ≤ 8% | production |

## Operational metrics
| Metric | Threshold | Measured in |
|---|---|---|
| latency_p95_s | 60 | eval |
| cost_per_case | 0.15 | eval |
| escalation_rate | 0.25 | shadow |
| override_rate | 0.15 | shadow |

## Signatures
| Role | Name | Signed on |
|---|---|---|
| Business sponsor | COO | 2027-01-27 |
| Business DRI | M. Durand | 2027-01-27 |
| Risk | Head of Risk | 2027-01-28 |
| Compliance | DPO | 2027-01-28 |

**Gate 05: PASSED**
