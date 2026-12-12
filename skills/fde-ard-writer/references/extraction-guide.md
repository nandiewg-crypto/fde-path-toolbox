# Extraction guide: transcript or SOP → sourced findings

## Reading order
1. Read the whole transcript once before extracting; note who speaks (by role).
2. Extract per category of `assets/extraction.template.yaml`, in transcript order.
3. Re-read to catch what hides in asides: "except when", "usually", "it depends", "we never", "I always double-check".

## What counts as what
| Category | Signal in the text | Example |
|---|---|---|
| workflow_steps | An actor does something with an input and produces an output | "I open the policy and check the dates" |
| decision_rules | A condition leads to a choice | "Under 1,500 € with photos, fast-track" |
| exceptions | A case leaves the normal path | "Unless it's a water claim declared late" |
| tacit_knowledge | Unwritten expertise | "You just know when a quote looks inflated" → ask what criterion |
| pain_points | Time lost, rework, frustration, with a number if given | "Re-keying takes forever, 5–6 minutes" |
| systems | A tool or data source is named | "I check in the policy admin screen" |
| metrics | A figure about volume, time, errors, quality | "We get about 200 a day" |
| divergences_from_sop | Practice differs from the document | SOP: photos above 500 €; practice: 1,500 € |
| contradictions | Two sources disagree on a fact | S01 says 1,500 €, S03 says 1,000 € |
| open_questions | Something nobody could answer | "Not sure the API exposes fraud flags" |

## Rules
- **Source every item**: session id + timestamp (or document + section). No source, no item.
- **Quote sparingly, paraphrase precisely**: keep the speaker's meaning and numbers exactly; do not round or generalize ("about 200 a day" stays "about 200 a day").
- **Roles, not names**. The only name allowed is the business DRI.
- **Never resolve a contradiction.** Record both versions and set the owner to the business DRI unless another owner is obvious (e.g. a system question → the system owner).
- **A figure stated as an estimate stays an estimate**: set `how_measured: "estimate"` and add an open question to confirm it with data.
- **Do not invent the missing step.** If the transcript jumps from A to C, add an open question "What happens between A and C?".
- `consent_to_record: false` → the extraction comes from notes; set `source_ref` to the notes file.
