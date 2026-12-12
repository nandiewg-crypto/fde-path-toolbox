# Phase 3 · Build, evaluate & prove in production: Step 06 · Build the agent prototype

## Why
A demo gets faster and better feedback than a written spec (S1). The prototype exists to produce a working first version quickly, make SMEs react, and turn the SOP and the ARD into the agent's first spec: system prompt, skills, tools and knowledge sources.

## Goals of the step
- **Agent spec v1** derived from the ARD, target state, tool catalogue and locked criteria: role, procedure, sourced rules, escalations, output format, tools, knowledge
- **Working prototype** running on the **mock servers** of step 04, following the step 03 pattern (no production access)
- **SME demo** on sanitized real cases, including a hard case, an exception and the cases where critical errors could occur
- **Every SME reaction captured** as a candidate eval case or a proposed ARD update
- Prototype **re-scoped**: what it deliberately does not do yet is listed (`not_yet_production`)

## What the FDE does
1. **Build the system prompt, skills, tools and knowledge sources from the SOP and the ARD** (S1), through a structured agent spec rather than one giant prompt. Deterministic rules go to code steps; every critical error is covered by a rule or a code step. → `fde-agent-spec`
2. **Generate one versioned system prompt per agent step** from the spec; never edit generated prompts. → `fde-agent-spec`
3. **Run the prototype on the mocks**: code steps as Python hooks, agent steps with the model of their role and only their tools, human review as pending; Claude, OpenAI or Gemini, or replay without keys. → `fde-prototype-runner`
4. **Read the traces** and fix in the right place: instructions or rules (spec), deterministic rules (hooks), unrealistic responses (fixtures).
5. **Select the demo cases** from a pool of sanitized real cases: every tier, an exception, a hard case, each critical error where it could occur. → `fde-sme-demo`
6. **Demo to SMEs, then build the first working version** on the chosen runtime (S1). Every reaction becomes a labelled candidate eval case for step 07; rules nobody had written become proposed ARD updates for the DRI. → `fde-sme-demo`

## Running it with the client
- **Demo early, ugly and real**: one day of build, then show it.
- Show the **input first**, ask SMEs what they would do, then show the agent's trace: it avoids anchoring.
- Show **reasons and tool calls**, not only answers: that is where SMEs spot gaps.
- Ask "**what's wrong?**", never "do you like it?". Ask SMEs to think aloud: their answers are the step 07 rubric.
- Start every demo with the **not-yet-production banner**.
- New rules surfaced in the demo go to the **DRI** for the ARD; the locked criteria do not move because a demo impressed someone.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Agent spec v1 | `engagement/03-build/agent-spec.yaml` | fde-agent-spec |
| System prompts per agent step + manifest | `engagement/03-build/prompts/` | fde-agent-spec |
| Code steps | `engagement/03-build/hooks.py` | fde-prototype-runner |
| Prototype runs (summary + traces per case) | `engagement/03-build/runs/<timestamp>/` | fde-prototype-runner |
| Demo plan, feedback, candidate eval cases, proposed ARD updates | `demo-plan.md`, `feedback.csv`, `candidate-eval-cases.jsonl`, `demo-feedback.md` | fde-sme-demo |

## Exit gate
`spec_check.py` passes · the prototype runs on the demo cases without errors · SMEs have seen the agent on real cases · feedback converted (`feedback_to_cases.py`) · proposed ARD updates handed to the DRI · agent spec v1 agreed · `not_yet_production` listed.

## Pitfalls
- **Polishing before demoing**; relying on a written spec when a demo gets faster feedback (S1).
- **Prototyping on synthetic cases** that hide the real mess.
- **All rules in the prompt**: changes become risky and untestable. Deterministic rules belong in code.
- **One big agent doing everything**, against the step 03 pattern and the per-step tool limits.
- **A prototype calling production systems** before access is approved.
- **Collecting "it's great"** instead of errors: a demo that produces no eval case was wasted.
- **Calling the prototype production-ready**: prototype code is re-scoped before hand-over.
- **Moving the locked criteria** because a demo impressed someone.
- **Editing generated prompts by hand**: the next regeneration silently erases the fix.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-agent-spec`](../skills/fde-agent-spec/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Agent spec from ARD, target state, tools and locked criteria; coverage of critical errors; one versioned system prompt per agent step |
| [`fde-prototype-runner`](../skills/fde-prototype-runner/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Runs the spec on the MCP mocks, step by step (code hooks, agent steps with their own tools, human review); Claude, OpenAI, Gemini or replay; readable traces and run summary |
| [`fde-sme-demo`](../skills/fde-sme-demo/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Demo case selection (tiers, exception, hard, critical-error-prone), demo script, feedback → labelled candidate eval cases and proposed ARD updates |

Connectors: case system (sanitized real cases), knowledge base (SOP, policies), meeting transcripts (demo, with consent), model APIs (Anthropic, OpenAI, Google) with keys from the environment.
