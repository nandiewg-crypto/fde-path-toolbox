# Step 06 · Build the agent prototype
*Phase 3, Build, evaluate & prove in production*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
A demo gets faster and better feedback than a written spec (S1). The prototype exists to make SMEs react, and to turn the SOP and ARD into the agent's first spec: system prompt, skills, tools and knowledge sources.

## What the FDE does
1. Translate SOP + ARD into an **agent spec**: role, inputs, step-by-step procedure, decision rules, escalation rules, output format, tools, knowledge sources.
2. Assemble the system prompt from the spec (generated, then edited by hand). Keep business rules in skills/knowledge files rather than one giant prompt.
3. Wire the tools against **mock MCP servers** (from step 04) so the prototype runs without production access.
4. Demo to SMEs on 5–10 real (sanitized) cases, including one known hard case. Capture every reaction as a candidate eval case.
5. Build the first working version on the chosen runtime.

## Running it with the client
- Demo early, ugly and real: one day of build, then show it.
- Ask SMEs to think aloud: "what would you have done here?" Their answer is the rubric for step 07.
- Re-scope prototype code explicitly: mark what must be hardened before production (S2).

## Deliverables
- `engagement/03-build/agent-spec.yaml` and generated `system-prompt.md`
- Demo feedback log, which seeds the golden dataset

## Exit gate
SMEs have seen the agent on real cases; feedback logged; spec v1 agreed.

## Pitfalls
- Polishing before demoing.
- Prototyping on synthetic cases that hide real messiness.
- Encoding all rules in the prompt, which makes changes risky and untestable.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
