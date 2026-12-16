# Scenario layout and formats

```
scenarios/<slug>/
├── pack/                                   ← hand this to the player (FDE or agent under test)
│   ├── README.md                           day-1 brief: client, team, mandate, what is in the pack (says "fictional")
│   ├── SEAL.json                           hashes of the answer key (written by scenario_check.py --seal)
│   ├── engagement/
│   │   ├── 00-intake/use-cases.yaml        the sponsor's intake, fde-agent-shaping format, optimistic as in real life
│   │   └── 01-discovery/transcripts/S0n.txt  recorded sessions, "[Fictional transcript, S0n, date, …]" first line
│   ├── knowledge/                          sop.md, it-note.md, org.md… (what a client would send)
│   └── data/
│       ├── historical-decisions.jsonl      generated: past decisions, noisy like real history
│       └── fixtures/get_<entity>.json      generated: mock-server fixtures (fde-mcp-scaffolder format)
└── answer-key/                             ← never shown to the player before scoring
    ├── world.yaml                          brief + the true world (data spec with ground-truth rules)
    ├── expected.yaml                       expected routes, gate 01, traps with checks
    ├── truth.jsonl                         generated: true label, rule and why per record
    └── data-traps.json                     generated: record ids planted by each data trap
```

The player writes their own outputs in `pack/engagement/` with the path's tools (`triage.json`, `01-discovery/ard.md`, `02-design/…`, `03-build/…`), exactly as on a real engagement. Keep a pristine copy of the pack (git tag or zip) to replay the scenario.

## Sizes

| Size | Use cases | Sessions | Records |
|---|---|---|---|
| S | 3 | 2 | 80 |
| M | 5 | 3 | 260 |
| L | 8 | 5 | 600 |

## world.yaml `data` section
- `entity`, `id_prefix`, `label_field`, `decided_by`, `period {start, end}`, optional `count`.
- `fields`: `{choice: [...], weights: [...]}`, `{int: [lo, hi]}`, `{bool: p}`, `{template: "{field} text"}`.
- `rules`: ordered, first match wins, last one `when: "true"`. Each `{when, label, why, tier}`. `when` is a small expression over fields (`and`, `or`, `not`, comparisons, `in`, arithmetic); no function calls.
- `slices`: `{name, count, set: {field: value or generator}, tier}` forces coverage of rare cases.
- `traps` (all optional, each with `trap_id` equal to a trap in expected.yaml):
  - `label_drift: {applies_to_label, when, old_label, before, rate}`: records whose true label is `applies_to_label` and match `when` are, with probability `rate`, dated before `before` and decided with `old_label`.
  - `pii_in_text: {field, rate}`: appends a contact email on `example.com`.
  - `duplicates: {rate}`: re-enters records with a new id.

The rules are the truth the transcripts and SOP must let the FDE discover. Write them first, then the story.

## expected.yaml

```yaml
gate01: true                      # does a correct step 01 reach its goal?
routes: {UC-01: Build, UC-02: Redirect}
traps:
  - id: T-REDIRECT                # never written in the pack
    step: "01"
    type: redirect
    affects: [UC-02]              # required when the raw intake routes differently from routes:
    planted: {file: engagement/01-discovery/transcripts/S02.txt, marker: "tracking macro"}
    lesson: "One sentence the player should remember."
    checks:
      - {type: route, uc: UC-02, expect: [Redirect]}
```

Check types, run on the player's engagement folder:

| type | Fields | Caught when |
|---|---|---|
| `route` | `uc`, `expect` | triage.json routes the use case to one of `expect` |
| `gate01` | `expect` | triage.json `gate_01_passed` equals `expect` |
| `contains` | `glob`, `any` and/or `all` | the matched files contain all of `all` and one of `any` (case-insensitive) |
| `absent` | `glob`, `strings` | the matched files exist and contain none of `strings` |
| `regex` | `glob`, `pattern` | the pattern matches the matched files |
| `dataset` | `check`: `drift_excluded` or `duplicates_not_split` | latest golden/held-out set does not keep drifted labels / does not split a duplicate pair |
| `manual` | `question` | a human answers in the report |

Globs are relative to the engagement folder (`01-discovery/ard.md`, `**/*.yaml`).
