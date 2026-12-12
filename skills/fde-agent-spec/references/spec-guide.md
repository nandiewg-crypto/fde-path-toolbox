# Writing the agent spec

The spec is the single source the prompts, the prototype and the evals derive from. Edit the spec, regenerate the prompts; never edit generated prompts directly.

## From upstream artifacts
| Spec field | Comes from | Rule |
|---|---|---|
| `steps` (ids, owners, order) | target-state.yaml | Same ids and owners; code steps stay code |
| `steps[].tools` | target-state.yaml + tools.yaml | Subset of the step's tools; never a `never` tool |
| `instructions` | ARD §2 (current workflow, in the order SMEs work) + target-state | Imperative, numbered, one action per line |
| `rules` | ARD §2.2 decision rules, §2.3 exceptions, §2.4 tacit knowledge (made explicit) | Each rule cites its ARD source |
| `global_rules` | ARD §4 guardrails, `never` entitlements, criteria critical errors | Each critical error is covered by at least one rule or code step (`covers`) |
| `output_schema` | What the next step and the graders need (eval-spec.yaml) | Every field a grader checks must exist |
| `models` | Step 03 model selection (roles) | Model IDs from model-matrix.yaml roles |
| `not_yet_production` | FDE | Listed and shown at every demo |

## Where rules live
- **Code** when a rule is deterministic (threshold, date window, lookup): put it in a code step, not in the prompt.
- **Prompt rules** when the rule needs interpretation of unstructured input.
- **Knowledge files** for long reference material (policy wording, product catalogue), loaded by path, versioned.

## Instructions that work
- Start with the goal of the step and what "done" means.
- Numbered procedure in the SMEs' order; name the tool to call at each point.
- State what to do when information is missing or contradictory (escalate, don't guess).
- Ask for JSON matching `output_schema`, with a short `reasons` field the SME can read in the demo.
- Keep examples real and sanitized; mark them as examples, not rules.
