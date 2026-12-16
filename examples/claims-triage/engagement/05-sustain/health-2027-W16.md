# Agent health · week ending 2027-04-25 · 🟠 WARN

230 cases (2027-04-19 → 2027-04-25) · release 1.0 · override 0.0783 · escalation 0.0565 · critical errors 0 · latency p95 43.4 s · cost 0.0911 €/case · input drift PSI 0.38

## 🟠 Needs action this week
- Input mix drift: PSI 0.38 vs shadow baseline (significant): re-check accuracy on the growing case types
- Agent and SOP out of step: 230 cases this week handled on SOP v3 while v4 is in force (since 2027-04-12); 18 of them overridden. Update the agent's instructions through the release process (evals first)

## Top override reasons
- SOP v4 threshold: 17
- handler judgment: 1

## Trend by week

| Week | cases | critical_errors | override_rate | escalation_rate | qa_accuracy_tier1 | qa_accuracy_tier2 | latency_p95_s | cost_per_case |
|---|---|---|---|---|---|---|---|---|
| 2027-W11 | 160 | 0 | 0.0 | 0.0875 | 1.0 | 1.0 | 41.7 | 0.0893 |
| 2027-W12 | 160 | 0 | 0.0187 | 0.0625 | 1.0 | 1.0 | 43.6 | 0.0906 |
| 2027-W13 | 230 | 0 | 0.013 | 0.0783 | 1.0 | 1.0 | 39.2 | 0.0891 |
| 2027-W14 | 230 | 0 | 0.0 | 0.0522 | 1.0 | 0.96 | 39.8 | 0.0877 |
| 2027-W15 | 230 | 0 | 0.0957 | 0.0478 | 1.0 | 1.0 | 42.9 | 0.0884 |
| 2027-W16 | 230 | 0 | 0.0783 | 0.0565 | 1.0 | 1.0 | 43.4 | 0.0911 |

**47 overridden or QA-failed cases** exported as candidate eval cases (SME confirmation needed) for the next dataset version.

## Notes
- Trigger qa_accuracy_tier1: 2 cases < min 30, not evaluated (value 1.0)
- Trigger agent_failures (1 hour) needs timestamps per case; evaluated by the runtime alerting, not by this weekly report
- Only 2 QA samples in tier1 this week: increase the sampling rate

_Thresholds from the signed acceptance criteria; trigger from deployment.yaml (step 12)._
