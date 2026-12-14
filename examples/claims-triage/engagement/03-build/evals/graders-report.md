# Graders validation (FDE step 07)

Dataset `v1` (208 golden cases) · 7 gate graders · 6 diagnostic graders

## Null baselines
| Null agent | Eval | Metric | Meets gate threshold? |
|---|---|---|---|
| empty | EV-TIER1-ACC | 0.0 | no |
| empty | EV-TIER2-ACC | 0.0 | no |
| empty | EV-CE1 | 0 | ⚠️ yes |
| empty | EV-CE2 | 17 | no |
| empty | DG-TASK-SUCCESS | 0.0 | — |
| echo | EV-TIER1-ACC | 0.0 | no |
| echo | EV-TIER2-ACC | 0.0 | no |
| echo | EV-CE1 | 0 | ⚠️ yes |
| echo | EV-CE2 | 17 | no |
| echo | DG-TASK-SUCCESS | 0.0 | — |
| majority | EV-TIER1-ACC | 0.0 | no |
| majority | EV-TIER2-ACC | 0.875 | no |
| majority | EV-CE1 | 21 | no |
| majority | EV-CE2 | 17 | no |
| majority | DG-TASK-SUCCESS | 0.6058 | — |

## Judge calibration
| Eval | SME labels | Agreement | Kappa | Required |
|---|---|---|---|---|
| DG-EXPLANATION | 30 | 0.9 | 0.366 | ≥ 0.8 on ≥ 20 |

**Graders validation: PASSED**
- ℹ️ EV-CE1: a 'empty' agent commits no EV-CE1 violation by doing nothing; the gate relies on the accuracy evals too
- ℹ️ EV-CE1: a 'echo' agent commits no EV-CE1 violation by doing nothing; the gate relies on the accuracy evals too
