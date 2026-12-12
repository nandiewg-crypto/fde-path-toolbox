# Options catalogue: the cheaper alternatives to challenge

Challenge the agent hypothesis option by option, from cheapest to most autonomous. For each, ask the questions, record the answer **with its source**, and write the motivation the business owner will read on slide 1.

| Order | Option | Fits when | Challenge questions to the FDE | Motivation to show the business owner |
|---|---|---|---|---|
| 1 | **existing_product**: a product the client already licenses, or an off-the-shelf assistant | The out-of-the-box feature covers most of the need | Which tools does the team already pay for? Has anyone tried them on this task? What exactly is missing? | Fastest time to value, no build, vendor maintains it |
| 2 | **plain_code**: rules engine, script, RPA, BI | Once the rules are written down, nothing requires judgment | Can an SME write the rules on one page? What percentage of cases follow them without exception? | Deterministic, auditable, cheap to run, no model risk |
| 3 | **ml_model**: classic classification or regression | Structured inputs, labelled history, stable distribution | Is there labelled history? Are inputs structured? Does the decision need explanations from documents? | Cheap at volume, measurable, well-known governance |
| 4 | **solver**: optimization or scheduling | Formal objective and constraints | Is it an allocation or planning problem? Are constraints explicit? | Optimal answers with guarantees |
| 5 | **single_call**: one LLM call (extract, classify, summarize) | One transformation, no tools, no branching | Does the task need more than one step or any tool call? | Simple, cheap, easy to evaluate |
| 6 | **ai_workflow**: fixed chain of LLM calls and code | Steps are known in advance, little branching | Is the path through the task the same for most cases? | Predictable, testable, less autonomy risk |
| 7 | **agent**: model decides steps and tools dynamically | Multi-step, judgment on unstructured inputs, path varies by case, output verifiable | Why can't a fixed workflow do it? What varies between cases? How will we verify the output? | Handles variability and judgment; highest build and governance cost |

## Rules for the challenge
- Ask; do not assume. If the FDE cannot answer, `fit: unknown` and add the question to the follow-ups.
- A `yes` on options 1–4 routes the use case to **Redirect** (often a quick win). Say so plainly.
- Prefer `ai_workflow` over `agent` whenever the path is stable: the recommendation goes to the simplest option that meets the need.
- `partial` fits are worth naming: a hybrid (plain code for 80%, agent for exceptions) is often the best design. Note it in the rationale.
- Never write a motivation that is not grounded in a fact the FDE or client gave.
