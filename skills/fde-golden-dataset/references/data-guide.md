# Eval data: where it comes from and how it is handled

## Sources, best first (S1)
| Source | When | Watch out |
|---|---|---|
| Snapshot of every production system the agent reads, all cases over a period | Live read access exists | Needs the data handling agreed first; heaviest to set up, most faithful |
| Historical cases with SMEs annotating the reasoning | No live access yet | Skews toward common paths; reasoning rarely recorded; more work later in shadow mode |
| Sanitized, masked historical data keeping the real mess | Personal data cannot leave | Mask values, keep formats, lengths, typos and edge values |
| Synthetic cases | First prototypes only | Hard to bring to good eval quality; replace before go-live evidence |

## Rules
- **Freeze inputs as the agent sees them**: no pre-cleaning, no cherry-picking.
- **Production proportions** of common paths, edge cases and hard variants; add the minimum counts the eval spec requires on top (per tier, per critical error).
- **Cases where each critical error could occur** must be present, otherwise a zero count proves nothing.
- **Labels carry a rationale**: why this is the right outcome, in the SME's words.
- **SMEs review outputs rather than invent cases**: their time is better spent labelling and reviewing.
- **Version and lock**; hillclimb on a frozen version; new cases go to the next version; corrections are logged.
- **Held-out set**: never used while hillclimbing; checked before each release (the harness logs each use).
- **Mocks match the snapshot**: the fixtures of the MCP mock servers (step 04) serve the same snapshot as the dataset.

## Sensitive data handling note (sign before any data moves)
Data classes involved · masking method · where the eval data lives and who can read it · retention and deletion · whether any data reaches a model provider and under which terms · signed by security and the data owner, with date.
