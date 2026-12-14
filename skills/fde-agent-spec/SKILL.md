---
name: fde-agent-spec
description: >-
  Writes the agent spec of an enterprise AI agent prototype and generates its system prompts (FDE step 06, Build). Derives from the ARD, target-state workflow, tool catalogue, locked acceptance criteria and model selection a structured spec: role, context, model per role, global guardrails, and per step the owner (code, agent, human review), instructions in the SMEs' order, sourced rules, allowed tools, output schema and escalation condition; checks that every critical error is covered by a rule or code step and that the spec matches the target state; then assembles one versioned system prompt per agent step. Use when the user says "agent spec", "write the system prompt", "build the prompt", "turn the SOP into instructions", "prepare the prototype", or after step 05. Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires outputs of steps 02-05. Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-agent-spec.md).
metadata:
  fde-step: "06"
  fde-phase: "build-evaluate"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# Agent spec and prompts (FDE step 06)

One structured spec, from which prompts, prototype and evals derive. Edit the spec, regenerate the prompts.

## 0. Inputs
ARD (§2 workflow and rules, §4 guardrails), `target-state.yaml`, `tools.yaml`, `acceptance-criteria.yaml` (**locked**), `eval-spec.yaml`, model selection roles. Create `engagement/03-build/agent-spec.yaml` from [the template](assets/agent-spec.template.yaml).

## 1. Write the spec
Follow [the spec guide](references/spec-guide.md):
- **Steps**: same ids, owners and order as the target state. Code steps get a `hook` (implemented in the prototype's `hooks.py`); human review steps name the reviewer.
- **Agent steps**: instructions in the order SMEs work, naming the tool to call at each point; rules with their ARD source; only the tools the target state gives this step; an `output_schema` holding every field the graders in `eval-spec.yaml` check; an `escalate_when` condition; a `model_role` from the model selection.
- **Global rules** from the ARD guardrails, `never` entitlements and critical errors, each with `covers` listing the critical errors it prevents.
- **Deterministic rules go to code steps**, not prompts.
- **Output guardrails** (`output_guardrails`): code masks of personal data (email, phone, IBAN) applied by the runner to declared fields of agent outputs before anyone sees them; they can cover a critical error (`covers`).
- **Knowledge files**: long reference material (SOP extracts, policy wording) saved under `engagement/03-build/knowledge/` with their source.
- **not_yet_production**: what the prototype deliberately skips (retries, production credentials, logging…).

## 2. Check
```bash
python scripts/spec_check.py engagement/03-build/agent-spec.yaml
```
Fails on any drift from the target state or catalogue, a missing output schema or escalation, an unsourced rule, a critical error covered by nothing, criteria not locked, or an empty `not_yet_production`.

## 3. Generate the prompts
```bash
python scripts/assemble_prompt.py engagement/03-build/agent-spec.yaml --out engagement/03-build/prompts
```
One system prompt per agent step plus `manifest.json` (spec version and prompt hashes, recorded by every prototype and eval run). Review the prompts with the FDE; any change goes back into the spec.

## 4. Hand-off
`fde-prototype-runner` runs the spec, prompts, hooks and mock servers on demo cases; `fde-sme-demo` collects the SMEs' reactions; step 07 builds evals on the same output schema. Close with: steps and owners, critical errors and the rules covering them, `not_yet_production`, and the check result. See [harness](references/harness.md).
