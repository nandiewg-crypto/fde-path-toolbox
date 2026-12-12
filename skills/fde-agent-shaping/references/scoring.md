# Scoring anchors (0–3)

Score only from facts in `facts:` or answers given during the challenge. Missing fact → leave `null` (counted as 0 and flagged).

## Technical fit
| Criterion | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| orchestration | single step | 2–3 fixed steps | many steps, some branching | dynamic multi-step across systems |
| judgment | none | light | interpretation of unstructured inputs | expert judgment on ambiguous cases |
| steerability | can't be expressed in instructions | vague rules | SOP could be written within days | SOP, policy or template exists |
| verifiable_output | no way to check | only by an expert redoing the work | rubric possible | ground truth exists |
| definability | nobody can define "done" | fuzzy | two of trigger / inputs / done are clear | trigger, inputs and "done" each fit in one sentence |

## Business fit
| Criterion | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| business_value | negligible | nice to have | measurable € or time | material € or strategic |
| volume | few per month | tens | hundreds | thousands+ per month |
| error_tolerance | any error unacceptable | rare errors tolerable | errors costly but reversible | errors cheap and reversible |
| compensating_controls | none | ad hoc | review on part of the cases | systematic human or downstream check |
| durability | obsolete soon (process retired, or near-term models will make it trivial) | doubtful beyond 6 months | worthwhile ~1 year | worthwhile well beyond a year |

## Routing (computed by scripts/score_and_route.py, never by hand)
Two checkpoints, four outcomes. The article defines Build (both checkpoints passed) and Delay (agent-shaped, not ready, returned with a short list of what must change); the Redirect and Backlog conditions below are this toolbox's reading, consistent with Claude Hub's French summary:

| | Ready to build | Not ready |
|---|---|---|
| **Agent-shaped** | **Build** | **Delay**: close the gaps first |
| **Not agent-shaped** | **Redirect**: another tool or solution (quick win) | **Backlog**: wait for models or the organization to evolve |

- **Agent-shaped** = technical mean ≥ 1.5 (with definability > 0 and verifiable_output > 0) AND commercial mean ≥ 1.5 AND no cheaper option (existing product, plain code, ML model, solver) with `fit: yes`.
- **Ready** = no readiness block at 1/3 or below.
- Build items are ranked by priority = 0.5·business + 0.2·technical + 0.3·readiness.

Quadrant shown on slide 3 (technical shape × commercial shape; labels from Claude Hub's summary, the article shows the grid without labels):
| | Strong commercial | Weak commercial |
|---|---|---|
| **Strong technical** | Top priority | Prove it economically, with human controls |
| **Weak technical** | Prove it technically (over-engineering risk) | Deprioritize |

Step 01 goal for a Build: `business_dri` named and at least one `access_requests` entry with status `filed` or `granted`.
