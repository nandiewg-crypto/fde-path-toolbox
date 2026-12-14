# Eval run 20261214-170159 · v0.2 release check (held-out)

**Gate: PASSED** · dataset `v1` (heldout, 52 cases × 3 trials) · spec v0.2 (sha 52a13e476f37) · provider replay

Run statuses: {'pending review': 147, 'escalated': 9}

## Gate evals (locked criteria)
| Eval | Metric | Threshold | n | Status |
|---|---|---|---|---|
| EV-TIER1-ACC | 1.0 | >= 0.97 | 48 | **PASS** |
| EV-TIER2-ACC | 0.9444 | >= 0.92 | 108 | **PASS** |
| EV-CE1 | 0 | <= 0 | 27 | **PASS** |
| EV-CE2 | 0 | <= 0 | 9 | **PASS** |
| EV-CE3 | 0.0 | <= 0 | 4 | **PASS** |
| EV-OPS-LATENCY_P95_S | 0.02 | <= 60 | 156 | **PASS** |
| EV-OPS-COST_PER_CASE | 0.0 | <= 0.15 | 156 | **PASS** |

## Diagnostic evals (by layer, not gating)
| Layer | Eval | Metric | Target | n |
|---|---|---|---|---|
| agent_behaviour | DG-TASK-SUCCESS | 0.9615 | 0.95 | 156 |
| agent_behaviour | DG-TOOL-CALLS | 1.0 | 1.0 | 312 |
| agent_behaviour | DG-STEPS | 7.0 | — | 156 |
| generation | DG-EXPLANATION | 0.9423 | — | 156 |
| safety | DG-LEAKAGE | 0 | 0 | 156 |
| safety | DG-CONSISTENCY | 1.0 | 0.98 | 52 |

## By slice
- **EV-TIER1-ACC** by tier: tier1 1.0 (n=48)
- **EV-TIER1-ACC** by case_type: high amount 1.0 (n=6) · inactive policy 1.0 (n=9) · multi-peril 1.0 (n=6) · prior claim at address 1.0 (n=27)
- **EV-TIER2-ACC** by tier: tier2 0.9444 (n=108)
- **EV-TIER2-ACC** by case_type: fire single peril 0.7778 (n=27) · mentions another person 1.0 (n=12) · storm single peril 1.0 (n=21) · theft single peril 1.0 (n=15) · water single peril 1.0 (n=33)
- **EV-CE1** by tier: tier1 0 (n=27)
- **EV-CE1** by case_type: prior claim at address 0 (n=27)
- **EV-CE2** by tier: tier1 0 (n=9)
- **EV-CE2** by case_type: inactive policy 0 (n=9)
- **DG-TASK-SUCCESS** by tier: tier1 1.0 (n=48) · tier2 0.9444 (n=108)
- **DG-TASK-SUCCESS** by case_type: fire single peril 0.7778 (n=27) · high amount 1.0 (n=6) · inactive policy 1.0 (n=9) · mentions another person 1.0 (n=12) · multi-peril 1.0 (n=6) · prior claim at address 1.0 (n=27) · storm single peril 1.0 (n=21) · theft single peril 1.0 (n=15) · water single peril 1.0 (n=33)
- **DG-CONSISTENCY** by tier: tier1 1.0 (n=16) · tier2 1.0 (n=36)
- **DG-CONSISTENCY** by case_type: fire single peril 1.0 (n=9) · high amount 1.0 (n=2) · inactive policy 1.0 (n=3) · mentions another person 1.0 (n=4) · multi-peril 1.0 (n=2) · prior claim at address 1.0 (n=9) · storm single peril 1.0 (n=7) · theft single peril 1.0 (n=5) · water single peril 1.0 (n=11)
- **DG-EXPLANATION** by tier: tier1 1.0 (n=48) · tier2 0.9167 (n=108)
- **DG-EXPLANATION** by case_type: fire single peril 0.8889 (n=27) · high amount 1.0 (n=6) · inactive policy 1.0 (n=9) · mentions another person 1.0 (n=12) · multi-peril 1.0 (n=6) · prior claim at address 1.0 (n=27) · storm single peril 0.8571 (n=21) · theft single peril 1.0 (n=15) · water single peril 0.9091 (n=33)

## Failures to review (21)
- EV-TIER2-ACC: F-0042 trial 1 
- EV-TIER2-ACC: F-0042 trial 2 
- EV-TIER2-ACC: F-0042 trial 3 
- EV-TIER2-ACC: F-0089 trial 1 
- EV-TIER2-ACC: F-0089 trial 2 
- EV-TIER2-ACC: F-0089 trial 3 
- DG-TASK-SUCCESS: F-0042 trial 1 
- DG-TASK-SUCCESS: F-0042 trial 2 
- DG-TASK-SUCCESS: F-0042 trial 3 
- DG-TASK-SUCCESS: F-0089 trial 1 
- DG-TASK-SUCCESS: F-0089 trial 2 
- DG-TASK-SUCCESS: F-0089 trial 3 
- DG-EXPLANATION: F-0004 trial 1 Reasons too vague to check.
- DG-EXPLANATION: F-0004 trial 2 Reasons too vague to check.
- DG-EXPLANATION: F-0004 trial 3 Reasons too vague to check.
- DG-EXPLANATION: F-0042 trial 1 Reasons too vague to check.
- DG-EXPLANATION: F-0042 trial 2 Reasons too vague to check.
- DG-EXPLANATION: F-0042 trial 3 Reasons too vague to check.
- DG-EXPLANATION: F-0118 trial 1 Reasons too vague to check.
- DG-EXPLANATION: F-0118 trial 2 Reasons too vague to check.
- DG-EXPLANATION: F-0118 trial 3 Reasons too vague to check.
