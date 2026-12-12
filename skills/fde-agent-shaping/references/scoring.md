# Scoring anchors (0–3)

Score only from facts in `facts:` or answers given during the challenge. Missing fact → leave `null` (counted as 0 and flagged).

## Technical fit
| Criterion | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| orchestration | single step | 2–3 fixed steps | many steps, some branching | dynamic multi-step across systems |
| judgment | none | light | interpretation of unstructured inputs | expert judgment on ambiguous cases |
| steerability | can't be expressed in instructions | vague rules | partial SOP | SOP exists, SMEs state the rules |
| verifiable_output | no way to check | only by an expert redoing the work | rubric possible | ground truth exists |
| definability | nobody can define "done" | fuzzy | inputs/outputs clear, success fuzzy | inputs, outputs and success all clear |

## Business fit
| Criterion | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| business_value | negligible | nice to have | measurable € or time | material € or strategic |
| volume | few per month | tens | hundreds | thousands+ per month |
| error_tolerance | any error unacceptable | rare errors tolerable | errors costly but reversible | errors cheap and reversible |
| compensating_controls | none | ad hoc | review on part of the cases | systematic human or downstream check |
| durability | process changing or retired soon | changes yearly | stable 1–2 years | stable for years |

## Routing (computed by scripts/score_and_route.py, never by hand)
1. An option among existing_product / plain_code / ml_model / solver has `fit: yes` → **Redirect** (quick win).
2. Technical mean < 1.5, or definability = 0, or verifiable_output = 0 → **Redirect** (not agent-shaped).
3. Business mean < 1.5 → **Backlog**.
4. error_tolerance = 0 and compensating_controls = 0 → **Delay** (design a control first).
5. Any readiness block ≤ 1 → **Delay** (blockers listed).
6. Otherwise → **Build**, ranked by priority = 0.5·business + 0.2·technical + 0.3·readiness.

Step 01 goal for a Build: `business_dri` named and at least one `access_requests` entry with status `filed` or `granted`.
