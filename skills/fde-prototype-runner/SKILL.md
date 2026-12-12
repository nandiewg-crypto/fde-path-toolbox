---
name: fde-prototype-runner
description: >-
  Runs the first working version of an enterprise AI agent on the MCP mock servers (FDE step 06, Build). Executes the agent spec step by step as designed in the target state: code steps as Python hooks, agent steps with the model of their role, their generated system prompt and only their own tools, human review steps as pending; supports Claude, OpenAI and Gemini, plus a replay mode without API keys for CI and offline demos; writes readable traces per case (tool calls, model outputs, reasons, escalations, tokens) and a run summary with the not-yet-production banner. Use when the user says "run the prototype", "test the agent on cases", "prototype runner", "demo run", "try it with Gemini / OpenAI / Claude", or after the agent spec is ready. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML and the MCP Python SDK; plus anthropic, openai or google-genai for the chosen provider. Requires agent-spec.yaml and prompts from fde-agent-spec and mock servers from fde-mcp-scaffolder. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-prototype-runner.md).
metadata:
  fde-step: "06"
  fde-phase: "build-evaluate"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Prototype runner (FDE step 06)

Get a working first version in front of SMEs fast, on the mocks, following the validated design.

## 0. Preconditions
- `engagement/03-build/agent-spec.yaml` passes `spec_check.py`, and `prompts/` is generated (`fde-agent-spec`).
- Mock servers exist in `engagement/03-build/mcp-servers/` and pass their tests (`fde-mcp-scaffolder`).
- Demo cases in `engagement/03-build/demo-cases.jsonl` (selected with `fde-sme-demo`), sanitized.

## 1. Implement the code steps
Copy [the hooks template](assets/hooks.template.py) to `engagement/03-build/hooks.py` and write one async function per `code` step of the spec (`hook:` name). Deterministic rules from the ARD go here, with a comment citing their source (e.g. the threshold the DRI settled). List the tools the hooks call in `TOOLS`.

## 2. Run
```bash
python scripts/run_prototype.py --spec engagement/03-build/agent-spec.yaml --prompts engagement/03-build/prompts \
  --servers engagement/03-build/mcp-servers --hooks engagement/03-build/hooks.py \
  --cases engagement/03-build/demo-cases.jsonl --provider anthropic --out engagement/03-build/runs
```
Providers and keys: [providers](references/providers.md). Use `--provider replay` without keys (CI, offline demo), `--case ID` for one case. The model IDs come from the spec, never from the command line.

## 3. Read the traces
Open `runs/<timestamp>/summary.md` and the per-case Markdown traces. For each case check: right tools called by the right step, output fields complete, escalations justified, `reasons` readable by an SME, expected label (if any) matched. Typical fixes: unclear instructions or missing rule → spec (then regenerate prompts); wrong deterministic rule → `hooks.py`; unrealistic tool response → fixtures.

## 4. Before the SME demo
Rerun after each fix, keep the run folders (they are versioned evidence: spec sha and prompt hashes are in the summary), and show the not-yet-production banner at the start of the demo.

Close with: cases run, statuses, issues found and where they were fixed, and the run folder to use for the demo. See [harness](references/harness.md).
