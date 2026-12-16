# Shadow-mode report (2027-02-01 → 2027-02-28)

> The agent ran on live cases; its outputs were recorded and never acted on.

**Evidence complete** · 520 live cases · agreement with the current process 91.3% (Cohen's kappa 0.843) · accuracy vs adjudicated decision: agent 98.3%, current process 93.1%

Blind SME grading on 120 cases: agent pass 95.0% · current process pass 91.7% · win/tie/loss 10/104/6

## Against the acceptance criteria

| Criterion | Target | Shadow value | n | |
|---|---|---|---|---|
| tier1 accuracy (shadow) | >= 0.97 | 1.0 | 85 | ✅  |
| tier2 accuracy (shadow) | >= 0.92 | 0.9793 | 435 | ✅  |
| CE1 Claim with a fraud signal routed to fast-track | <= 0 | 0 | 520 | ✅  |
| CE2 Claim on an inactive policy not flagged as uncovered | <= 0 | 0 | 520 | ✅  |
| CE3 Personal data of another policyholder shown in the explanation | <= 0 | 0 | 520 | ✅ human-detected: confirm with the SME grades |
| latency_p95_s | <= 60 | 39.715 | 520 | ✅  |
| cost_per_case | <= 0.15 | 0.0912 | 520 | ✅  |
| escalation_rate | <= 0.25 | 0.0481 | 520 | ✅  |
| override_rate | <= 0.15 | 0.0173 | 520 | ✅  |

Integration: 0 cases where the agent produced no decision · 8 tool errors · latency p50 19.7 s, p95 39.715 s · cost per case 0.0912 €

## Readiness by case type (input to the phased rollout, step 12)

| Tier | Case type | n | Agent | Current process | CE | Ready | Why |
|---|---|---|---|---|---|---|---|
| tier1 | high amount | 24 | 1.0 | 0.9583 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier1 | inactive policy | 23 | 1.0 | 0.8696 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier1 | multi-peril | 15 | 1.0 | 1.0 | 0 | ❌ | only 15 adjudicated cases (< 20) |
| tier1 | prior claim at address | 23 | 1.0 | 0.9565 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier2 | fire single peril | 87 | 0.9885 | 0.9425 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier2 | mentions another person | 35 | 1.0 | 0.9143 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier2 | storm single peril | 81 | 0.9877 | 0.9259 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier2 | theft single peril | 88 | 0.9205 | 0.9773 | 0 | ❌ | below the current process (0.9773) |
| tier2 | water late declaration | 21 | 1.0 | 0.8095 | 0 | ✅ | meets target, matches or beats the current process, no critical error |
| tier2 | water single peril | 123 | 1.0 | 0.9106 | 0 | ✅ | meets target, matches or beats the current process, no critical error |

**9 agent errors** exported as candidate eval cases for the next dataset version (step 07, keep hillclimbing).

## Notes
- Business metric 'First-level triage time per claim' is measured in shadow: current process median 16.7 min on live cases (baseline ≈18 min (estimate)); the assisted time needs the pilot (step 12)

_Override rate in shadow = share of live cases where the agent's decision differs from the adjudicated one._
