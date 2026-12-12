# Phase 2 · Discover & design: Step 03 · Design the agent architecture

## Why
Automating today's process step by step copies its inefficiencies. This step reimagines the workflow end to end, then decides precisely what the agent does, what stays with people, where review happens and how unhandled cases escalate (S1). It is also where the **LLM choice** and the **agentic workflow pattern** are decided.

## Goals of the step
- **Target-state workflow** written at the same level of detail as the current state and validated by the SMEs; every current step kept, changed or explicitly dropped
- **Agentic pattern** chosen and justified: the simplest one that meets the acceptance criteria
- **Model shortlist** decided on evidence (benchmarks, then the client's own cases), confirmed by evals in step 08
- **Human review points and escalation paths** named and seen by risk

## What the FDE does
1. **Reimagine the process end to end**, then decide for each step: agent, human, human review of agent output, or deterministic code (S1). → `fde-target-state`
2. **Write the target state side by side with the current state** (ARD §2) so SMEs can compare. Every current step (W1, W2…) is mapped to the target or dropped with a reason and an approver. → `fde-target-state`
3. **Choose the pattern**, from simplest to most autonomous: single call → prompt chain → routing → parallelization → orchestrator-workers → evaluator-optimizer → autonomous agent (S4). The simplest pattern that holds wins; rules stay in code. → `fde-target-state`
4. **Define triggers, tools, decision points, escalation paths** and any sub-agent split (only when context size or permissions require it) (S1).
5. **Select the model(s)** in three moves → `fde-model-selection`:
   - *Live watch*: refresh the model catalogue from the web (independent leaderboards, official pricing and context pages, deprecation notices), every value with source and date.
   - *Filter and weigh*: client constraints remove models first (residency, hosting, approved vendors, context needed); weights are agreed with the client and locked before scores are seen; cost per case is computed at the real volume from the ARD baseline.
   - *Decide on client cases*: benchmarks only build the shortlist; the choice is made on a pilot sample of the client's cases and confirmed by evals in step 08. Consider tiering (a small model to route or extract, a large one for judgment).
6. **Draw the target workflow** (Mermaid in the architecture document; a Whiteboard on Claude for co-design sessions).

## Running it with the client
- Walk SMEs through current and target state side by side. For each removed activity ask: "who does this today, and does anyone downstream rely on it?"
- Check **dependent workflows**: reports, audits, other teams consuming the output (ARD §3).
- Show **risk and compliance the review points now**, not at step 11.
- Agree the **model selection weights with the sponsor and IT before any score is shown**; present the choice as reversible and evidence-based, not as a vendor preference.
- Settle the **open contradictions of the ARD** before designing on a disputed rule.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Target-state design (steps, owners, pattern, escalation, dropped steps) | `engagement/02-design/target-state.yaml` | fde-target-state |
| Architecture document (side by side, Mermaid diagram, pattern rationale) | `engagement/02-design/architecture.md` (+ Whiteboard on Claude) | fde-target-state |
| Model catalogue (live, sourced, dated) | `engagement/02-design/models.yaml` | fde-model-selection |
| Model selection matrix and recommendation | `engagement/02-design/model-matrix.yaml`, `model-selection.md` | fde-model-selection |

## Exit gate
`coverage_check.py` passes (every current step mapped or dropped with reason and approver; every agent step has an escalation; review points owned; no design on an open contradiction) · SMEs confirm the target state · risk has seen the review points · model shortlist agreed with locked weights and a pilot plan.

## Pitfalls
- **Dropping something people do today**, or not checking the dependent workflows (S1).
- **Autonomous agent where a fixed workflow would do**: more cost, latency and risk for nothing.
- **Choosing the model on public benchmarks** instead of the client's cases; leaderboards are often self-reported or contaminated.
- **Stale model data**: prices, context windows and availability change monthly; an undated figure is a wrong figure.
- **Tuning the weights after seeing the scores** to make a favourite model win.
- **Ignoring cost per case at real volume**: an excellent model ten times too expensive kills the business case.
- **Sub-agents too early**: harder to evaluate, debug and secure.
- **Designing on a disputed rule** from the ARD: the dispute gets baked into the design.
- **Ignoring hosting and residency** until step 04: they can eliminate the preferred model.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-target-state`](../skills/fde-target-state/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Redesign the workflow from the ARD; agent / human / review / code per step; pattern choice; coverage check; architecture document with Mermaid; Whiteboard on Claude |
| [`fde-model-selection`](../skills/fde-model-selection/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Live LLM watch on the web, sourced catalogue, constraint filter, locked weights, cost per case at real volume, weighted matrix, pilot-based decision; weekly scheduled watch prompt |

Connectors: web search and fetch (leaderboards, vendor pricing and docs); knowledge base for client AI policy (approved vendors, residency); engagement workspace (ARD, triage).
