# Maison Lumen · returns desk (fictional practice scenario)

> **Fictional.** Maison Lumen, its people, systems and data are invented to practise the FDE path. Any resemblance to a real company is accidental.

## Day 1 brief

Maison Lumen sells lamps, textiles, furniture and decor online and in 40 stores, and runs a marketplace where third-party sellers list their own products. Since free returns were launched in January, return requests have doubled. The customer care team (22 agents) is behind, and refunds now take 9 days on average.

The COO, your sponsor, wants "AI on customer care" live before the spring sales. In the kick-off he quoted a vendor's case study: "agents like this make returns handling 70% faster". He sent three use cases (in `engagement/00-intake/use-cases.yaml`) and expects a recommendation in two weeks.

You are the forward deployed engineer on this mandate.

## What is in the pack

| Path | What it is |
|---|---|
| `engagement/00-intake/use-cases.yaml` | The COO's intake, filled in by his chief of staff |
| `engagement/01-discovery/transcripts/` | Two recorded deep-dive sessions (returns desk; quality, policy and care management) |
| `knowledge/sop.md` | Returns and refunds SOP, current version |
| `knowledge/it-note.md` | Email from the IT integration lead about systems and access |
| `data/historical-decisions.jsonl` | Export of past return decisions (Jan–Nov 2026), as kept by the help desk. Customers sometimes re-submitted the same request through another channel |
| `data/fixtures/get_return_request.json` | The same requests as mock responses for the order management system tool |

## How to play

Run the path step by step with its tools, writing your outputs in `engagement/` as on a real engagement (`00-intake/triage.json`, `01-discovery/ard.md`, `02-design/…`, `03-build/…`). Treat everything you are told as a claim to verify. When you want feedback, ask for your score.
