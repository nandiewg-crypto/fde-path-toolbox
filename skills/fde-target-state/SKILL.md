---
name: fde-target-state
description: >-
  Designs the target-state workflow of an enterprise AI agent (FDE step 03, Design). Starts from the Agent Requirement Document's current-state workflow, reimagines the process end to end, decides for each step whether it is code, agent, human review or human, chooses the simplest agentic pattern that holds (single call, prompt chain, routing, parallelization, orchestrator-workers, evaluator-optimizer, autonomous agent), defines triggers, tools, decision points and escalations, then checks that no current activity is silently dropped and renders a side-by-side architecture document with a Mermaid diagram (and a Whiteboard on Claude). Use when the user says "target state", "design the agent architecture", "target workflow", "which agentic pattern", "workflow or agent", "redesign the process", or "architecture diagram". Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires the ARD from fde-ard-writer. Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-target-state.md).
metadata:
  fde-step: "03"
  fde-phase: "discover-design"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# Target-state designer (FDE step 03)

Redesign the work, not just automate it, and prove nothing people do today got lost.

## 0. Preconditions
- `engagement/01-discovery/ard.md` has passed gate 02 (DRI review recorded). Read §2 (current state), §3 (scope, dependent workflows), §4 (guardrails) and the contradictions table.
- **Open contradictions block design on the disputed rule.** List them first and ask the FDE whether they are settled; if a step must rely on one, stop and escalate to the DRI.

## 1. Reimagine before mapping
Challenge the current process with the FDE, one question at a time: which steps exist only because of a system limitation, a hand-off or re-keying? What would the work look like if information arrived complete and pre-checked? Which exceptions deserve their own path? Use `findings.json` for the detail behind each current step (exceptions, tacit knowledge).

## 2. Write the target state
Create `engagement/02-design/target-state.yaml` from [the template](assets/target-state.template.yaml):
- One entry per target step with `owner`: `code` for rules, `agent` only where judgment on unstructured input is needed, `human_review` where risk requires approval, `human` for what stays with people.
- `from_current` maps every ARD step (W1, W2…). A current step not carried over goes to `dropped` with a reason and **the SME or DRI who approved** dropping it; ask, never assume.
- Agent steps get an escalation (`when`, `to`); review steps get a reviewer.
- Turn tacit knowledge from the ARD into explicit `decision_points` (e.g. the undocumented fraud check becomes a rule).

## 3. Choose the pattern
Walk up [the pattern ladder](references/patterns.md) from the bottom; for every rung below the chosen one, write why it was not enough (`rejected_simpler`). Sub-agents only for context or permissions reasons.

## 4. Check and render
```bash
python scripts/coverage_check.py engagement/02-design/target-state.yaml \
  --ard engagement/01-discovery/ard.md --out engagement/02-design/architecture.md
```
Fix every failure. The generated `architecture.md` has the side-by-side table, the target steps and a Mermaid diagram (rendered by GitHub and most Markdown viewers).

## 5. Co-design board (Claude)
**On Claude**, also create a Whiteboard from the same YAML when the Whiteboard artifact type is available: one lane per owner (code, agent, human review, human), one card per target step, arrows for `next` and dashed arrows for escalations. Use it in the SME session; bring their changes back into `target-state.yaml` and rerun the check. The YAML stays the source.

## 6. Hand-offs
- Model roles (`model_role`) feed `fde-model-selection` (which capability each agent step needs).
- Tools listed per step feed the platform design (step 04).
- Review points and escalations feed the acceptance criteria (step 05).

Close with: the pattern and why, the owner split, dropped steps and their approvers, the gate result, and what the SMEs must confirm. See [harness](references/harness.md).
