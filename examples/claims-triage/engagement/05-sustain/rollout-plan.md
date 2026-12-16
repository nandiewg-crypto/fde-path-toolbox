# Rollout plan · UC-01 Claims intake triage

Mode: **phased** · status: checked

## Waves

| Wave | Start | Case types | Entry evidence |
|---|---|---|---|
| W1 | 2027-03-15 | water single peril, fire single peril, storm single peril, water late declaration, mentions another person, prior claim at address, inactive policy, high amount | ready in shadow mode |
| W2 | 2027-03-29 | multi-peril, theft single peril | Fix released through the gate (v0.3) and 20+ adjudicated live cases per type in shadow at or above the current process |

## Human review ladder

| Level | Review | Applies when | Approved by |
|---|---|---|---|
| R0 | Handler confirms every recommendation (side panel) | from go-live | — |
| R1 | Tier 1 always reviewed; tier 2 sampled at 10% for QA | ≥ 4 weeks, 0 critical errors, qa_accuracy_tier2 >= 0.92, override_rate <= 0.15 | Risk, Business DRI |
| R2 | Tier 1 always reviewed; tier 2 sampled at 5% | ≥ 12 weeks, 0 critical errors, qa_accuracy_tier2 >= 0.95, qa_accuracy_tier1 >= 0.97 | Risk, Business DRI |

## Cutover

- Date: 2027-03-15
- Cases in flight: Claims already assigned before 08:00 on cutover day stay with their handler; only new claims get a recommendation
- Communication: Team briefing on 2027-03-12, message in #claims-ops on the day, FAQ page in the claims knowledge base

## Rollback trigger (on-call acts without a meeting)

Roll back if critical_errors >= 1 (any single confirmed case) OR override_rate > 0.15 (7 days rolling, min 100 cases) OR qa_accuracy_tier1 < 0.95 (7 days rolling, min 30 cases) OR agent_failures > 20 (1 hour). Action: Run the rollback procedure of deployment.yaml now (feature flag claims-agent-panel off), then inform the agent owner and the DRI. Who: IT claims platform on-call.
- Drill: 2027-03-10 Flag off in 3 min, handlers back on manual triage, no claim lost

## Training and change management

| Role | What changes | What stays | How to override | How to report | Date |
|---|---|---|---|---|---|
| Claims handler | A routing recommendation with its reasons appears in the side panel for new claims | You decide the routing; fraud review and adjuster work are unchanged | Pick another routing in one click and give a reason: overrides are expected and reviewed weekly to improve the agent | Report button in the panel, or #claims-agent-feedback | 2027-03-11 |
| Escalation lead | Weekly override review with the agent owner | Escalation rules and fraud referrals | Same as handlers | Weekly review | 2027-03-11 |

## Communication
- Sponsor note to the claims organisation: what the agent does and does not do (2027-03-08)
- Weekly 'what we learned from your overrides' message to handlers

## Approvals
- Business DRI: M. Durand 2027-03-09
- Risk: Head of Risk 2027-03-09
- Operations: IT claims platform lead 2027-03-10
