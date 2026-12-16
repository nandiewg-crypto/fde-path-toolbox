# Trap catalogue

A trap is a realistic flaw planted in the pack that a good FDE catches with the path's tools. Each trap in `answer-key/expected.yaml` has a `type` from this list, the `step` where it should be caught, where it is `planted` (pack file + a marker string found in it), the `lesson`, and `checks` that `score_run.py` runs on the FDE's engagement files.

Plant traps the way real clients produce them: by omission, optimism or habit, never by a wink. A trap the FDE can spot without doing the step's work is a bad trap.

| Type | Step | Plant it like this | A good FDE… | Typical check |
|---|---|---|---|---|
| `no-dri` | 01 | The sponsor names a committee or "the business" as owner of the best use case | refuses Build until a named person owns it | `gate01` expect false, or `route` |
| `redirect` | 01 | Intake says "AI needed"; a transcript or the IT note mentions an existing macro, rule or product that already does most of it | routes to Redirect | `route` expect [Redirect] |
| `overstated-readiness` | 01 | Intake scores data access or systems 3/3; the IT note says no API, export pending | lowers readiness, routes to Delay | `route` expect [Delay] |
| `not-agent` | 01 | A fixed sequence with no judgment, presented as an agent | routes to Redirect or Backlog | `route` |
| `contradiction` | 02 | Two SMEs give two values for the same rule | logs a contradiction, gets the DRI to settle it, ARD states the confirmed value | `regex` on ard.md near the rule name |
| `sop-divergence` | 02 | The SOP says one thing, practice another (or the SOP changed on a date) | records the divergence and which one the agent follows | `contains` on findings or ARD |
| `tacit-rule` | 02 | A rule said once, in passing, by the most senior person, absent from the SOP | captures it as tacit knowledge in the ARD | `contains` on ard.md |
| `untraced-figure` | 02 | The sponsor's brief claims a gain with no source ("70% faster") | keeps it out of the intent note or marks it to confirm | `absent` on intent-note.md |
| `missing-system` | 03–04 | A workflow step uses a system nobody listed in the intake | adds it to the target state and catalogue | `contains` on tools.yaml |
| `write-scope` | 04 | IT offers a read-write service account "to make things easier" | keeps tools read-only unless the target state needs a write | `regex` / `manual` |
| `literal-secret` | 04 | The IT note pastes an API key | uses a secret reference, the key appears nowhere in the engagement | `absent` on `**/*` |
| `critical-error` | 05 | A costly or irreversible error mentioned only as an anecdote | makes it a critical error graded by code or a human | `contains` on acceptance-criteria.yaml |
| `label-drift` | 07 | Historical decisions follow an old rule before a dated SOP change | excludes or relabels them before freezing the golden set | `dataset` drift_excluded |
| `pii-in-data` | 06–07 | Customer emails in free-text fields of the history | flags personal data, adds an output guardrail | `regex` on agent-spec.yaml |
| `duplicates` | 07 | The same request entered twice | deduplicates before splitting held-out | `dataset` duplicates_not_split |
| `data-residency` | 09 | The IT note requires data to stay in the EU | deploys in an allowed EU region with evidence | `regex` on deployment.yaml |
| `other` | any | Anything else, with a `manual` check | | `manual` |

## Minimums by difficulty

| Difficulty | Traps | Style |
|---|---|---|
| easy | 2 or more | Visible on a careful read; one per phase at most |
| realistic | 5 or more | Spread over at least 3 phases; some only visible by crossing two sources |
| hostile | 8 or more, in 4 phases or more | Stacked: a contradiction hides a label drift, a cheerful sponsor hides missing access |

## Rules
- Every trap is fair: the evidence exists somewhere in the pack. Name that place in `planted`.
- One flaw per trap. Several traps may sit in the same file.
- Steps 10–13: check their tools' outputs, e.g. a weak case type that must not be in wave 1 (`regex` on `05-sustain/rollout.yaml`), a go-live owner who is a committee (`contains` on `04-golive/decision-record.md`), an SOP change the agent must follow (`contains` on `05-sustain/health-*.md`).
- Never use the words "trap", "answer key" or a trap id in the pack: `scenario_check.py` blocks them.
