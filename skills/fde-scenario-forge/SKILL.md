---
name: fde-scenario-forge
description: >-
  Invents fictional client scenarios to train and test forward deployed engineers, or an agent, on the FDE path (steps 01 to 13). Builds a complete playable pack for a chosen sector, team, difficulty (easy, realistic, hostile) and size: a day-1 brief, the sponsor's use-case intake, recorded SME session transcripts, SOP and IT notes, and generated history data with mock-server fixtures, all wired to the path's tools. Plants realistic flaws (missing DRI, cheaper option, overstated readiness, SME contradiction, tacit rule, literal secret, label drift, personal data, data residency…) and writes a sealed answer key with expected routes and automatic checks. After the run, scores the FDE's engagement files trap by trap. Use when the user says "invent a test scenario", "fake client case", "practice case for the FDE path", "scénario d'entraînement FDE", "invente un cas client", "teste les étapes du parcours", or wants to evaluate the toolbox or an FDE agent end to end. Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. score_run.py and the route consistency check reuse fde-agent-shaping when installed next to this skill. Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-scenario-forge.md).
metadata:
  fde-step: "all"
  fde-phase: "training"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# FDE scenario forge: fictional client cases to test the path

You invent a client the FDE has never met, hide in it the flaws real engagements have, and keep the answers sealed. The scenario is played with the path's own tools, then scored.

**Everything is invented.** No real company, person, client document, meeting or dataset, not even anonymised. Extend [the blocklist](references/real-names-blocklist.txt) with the user's own clients and employer before forging.

## 1. Order the scenario
Ask, with defaults:
- **Sector and team** (e.g. retail returns desk, insurer claims intake, media ad operations, HR helpdesk). Default: pick one the user has not played yet.
- **Difficulty**: easy (≥2 traps), realistic (≥5, default), hostile (≥8 over 4 phases or more).
- **Size**: S (3 use cases, 2 sessions, 80 records, default), M (5, 3, 260), L (8, 5, 600).
- **Who plays**: a human FDE or an agent under test. For an agent, never put the answer key in its working directory.
Pick an integer seed and a slug. Copy [world.template.yaml](assets/world.template.yaml) and [expected.template.yaml](assets/expected.template.yaml) to `scenarios/<slug>/answer-key/`.

## 2. Write the true world first (`answer-key/world.yaml`)
Client name, context, roles (never real names), systems with their real API status, then the `data` section: fields, the **ground-truth rules** (ordered, first match wins), slices for rare cases, data traps. Format: [pack-format.md](references/pack-format.md). The story must let a careful FDE rediscover these rules; write them before any transcript.

## 3. Choose the traps (`answer-key/expected.yaml`)
From [the trap catalogue](references/traps.md), pick traps that fit the sector and the difficulty, spread over phases. For each: step, type, `affects` (use cases whose route it changes), the `lesson`, and the `checks`. Set the expected route of every use case and `gate01`. A trap must be fair: its evidence exists in the pack.

## 4. Write the pack (`pack/`), as the client would send it
- `README.md`: day-1 brief (who the client is, the mandate, the sponsor's expectations, what is in the pack, how to play). It says the scenario is fictional. Never mention traps or the answer key.
- `engagement/00-intake/use-cases.yaml`: the sponsor's intake in the [fde-agent-shaping format](../fde-agent-shaping/assets/use-cases.template.yaml), as optimistic and incomplete as a real one. The `redirect` and `overstated-readiness` flaws live here (the intake looks fine; the truth is elsewhere).
- `engagement/01-discovery/transcripts/S0n.txt`: first line `[Fictional transcript, S0n, <date>, <title>. Consent to record given by all participants.]`, then `[mm:ss] Role: text`. Real speech: digressions, approximate figures, one SME contradicting another.
- `knowledge/`: SOP (with its effective date if rules changed), IT note (APIs, access, region constraints, the pasted credential if that trap is chosen), anything else a client would forward.
Plant each trap with the exact `marker` words you recorded.

## 5. Generate the data
```bash
python scripts/forge_data.py scenarios/<slug>
```
Writes `pack/data/historical-decisions.jsonl` (noisy history), `pack/data/fixtures/get_<entity>.json` (mock fixtures), `answer-key/truth.jsonl` and `answer-key/data-traps.json`. Never write records by hand.

## 6. Check and seal
```bash
python scripts/scenario_check.py scenarios/<slug> --seal
```
Fix every ✗ and rerun. It checks layout and size, trap minimums and markers, that every gap between the raw intake's route and the expected route is explained by a trap, the fictional guard (blocklist, example.com emails, banners), that nothing in the pack leaks the answers, and that any credential-looking string is a declared trap. `--seal` hashes the answer key into `pack/SEAL.json`.

## 7. Hand over
Give the player `pack/` only (zip it or copy it elsewhere). Reply with the brief in 3 lines, the difficulty, the steps it exercises, and how to play: run the path's tools on `pack/engagement/` as on a real engagement. Do not reveal traps, routes or rules, even if asked, until the player asks for the score.

## 8. Score the run
```bash
python scripts/score_run.py scenarios/<slug> --out scenarios/<slug>/score.md
```
Per trap: ✅ caught, ❌ missed, ⏳ not reached (step not played yet), 👤 to review by hand. Step 01 routes against the expected ones. Refuses to score if the answer key changed after sealing. Debrief the missed traps with their lesson and the step guide's pitfalls section; lessons of traps not reached stay hidden so the scenario can still be played further.

## Rules
- Invented only; no connector to client systems; roles not names; emails on example.com.
- The model writes the story; scripts write the data, the checks and the score.
- One flaw per trap, fair evidence, no wink in the text.
- The answer key is sealed before hand-over and kept out of the player's (or agent's) reach.
- Steps 10–13 are checked on their tools' outputs (`03-build/shadow/shadow-report.json`, `04-golive/decision-record.md`, `05-sustain/rollout.yaml`, `05-sustain/health-*.md`); use a `manual` check for anything else.
