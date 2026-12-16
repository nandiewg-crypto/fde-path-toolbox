# Practice scenarios

Fictional clients to practise the FDE path, or to test an agent that plays it, before a real engagement does. Made with [`fde-scenario-forge`](../../skills/fde-scenario-forge/SKILL.md).

| Scenario | Sector · team | Difficulty | Size | Exercises |
|---|---|---|---|---|
| [`maison-lumen`](maison-lumen/pack/README.md) | Retail · returns and refunds desk | realistic | S | Steps 01, 02, 04, 05, 06, 07, 09 |

## Play
1. Copy `<scenario>/pack/` somewhere else (or give it to the agent under test). **Do not open `answer-key/`**: it holds the expected routes, the planted flaws and the true rules.
2. Read `pack/README.md`, then run the path's tools on `pack/engagement/` as on a real engagement.
3. Score whenever you want:
   ```bash
   python skills/fde-scenario-forge/scripts/score_run.py examples/scenarios/<scenario> --engagement <your copy>/engagement
   ```
   ✅ caught · ❌ missed (with the lesson) · ⏳ not reached yet · 👤 to review by hand. Lessons of steps you have not played stay hidden.

## Make your own
Ask the `fde-scenario-forge` skill (or subagent) for a sector, a team, a difficulty and a size. It writes the world and the flaws, generates the data with `forge_data.py`, validates and seals with `scenario_check.py --seal`, and keeps the answer key away from the player.

_Spoiler: `maison-lumen/answer-key/sample-score-naive-run.md` shows the score of a run that trusts the intake._
