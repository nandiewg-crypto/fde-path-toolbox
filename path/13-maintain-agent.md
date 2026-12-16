# Phase 5 · Sustain: Step 13 · Maintain the agent

## Why
The goal is to keep the agent working after launch and to let people beyond the original build team run and change it; Phase 5 does not end until the agent is retired (S1). The main risk is the agent and the SOP drifting apart, so that the agent runs on old and new guidance side by side (S1). The other is the handoff gap: nobody owns or budgets the agent once the FDE leaves (S2).

## Goals of the step
- An owner named before go-live, usually the use case's tech lead together with the SME lead, who keeps runbooks, eval suite, prompts and rollback procedure current (S1).
- The agent inside the company's release process: prompt, tool or model changes are reviewed, tested against the eval suite and rolled out in stages (S1).
- The agent measured: sampled QA on live output, regression evals on every change including model upgrades, alerts on drift and cost per case, every wrong case added to the golden dataset (S1).
- Agent and SOP kept in step, and SME decisions flowing back into the SOP (S1).
- A receiving team that can operate, evaluate and change the agent without the FDE.

## What the FDE does
1. **Schedule the weekly health check** from day one: trigger, thresholds, QA, drift, SOP sync, overrides. Act on it the same week.
2. **Route every change through the release process**: new dataset version when needed, evals with the gate, held-out check, conformance, staged rollout, runbook regenerated. With an eval suite in place, a model upgrade becomes a routine change rather than a project (S1).
3. **Keep the SOP and the agent in step**: one change procedure for both, same effective date. SME decisions on new cases go back into the SOP (S1).
4. **Feed the dataset**: overridden and QA-failed cases, confirmed by an SME, enter the next version.
5. **Run the monthly agent review** with the owner, and a blameless post-incident review after any rollback or critical error.
6. **Hand off**: run the handoff checklist; the receiving team runs one full release while the FDE watches.
7. **Send feedback upstream**: recurring failure patterns and missing platform capabilities to the platform team, vendor or research; reusable pieces to the shared library for the next agent.

## Running it with the client
- **The owner chairs**, the FDE supports, then leaves. The handoff date is set at go-live, not when the FDE is reassigned.
- **Overrides are the best signal you have**: review them weekly with team leads and tell users what changed because of them.
- **Risk sees the review ladder evidence quarterly**; reductions follow the step 12 conditions.
- **SOP owners are in the loop**: a procedure change without an agent release is an incident waiting to happen.

## Deliverables
| Deliverable | Content | Tool |
|---|---|---|
| `05-sustain/health-<week>.md` / `.json` | Weekly status (OK, WARN, ROLLBACK), trend, actions, override reasons | `fde-agent-monitor` |
| `05-sustain/candidate-eval-cases.jsonl` | Overridden and QA-failed cases for the next dataset version | `fde-agent-monitor` |
| Monthly review minutes, post-incident reviews | Decisions and owners | `fde-agent-monitor` references |
| Maintained runbook, eval suite in CI, current prompts, rollback procedure (S1) | | `fde-runbook`, `fde-eval-harness`, `fde-agent-spec` |
| `05-sustain/handoff-checklist.md` (signed) | Ownership, operate, evaluate, change, knowledge | Checklist |

## Exit gate
None for the phase: it continues until the agent is retired (S1). For the FDE's engagement: owner named, weekly check scheduled, regression suite running on every change, handoff checklist signed after one release run by the receiving team.

## Pitfalls
- **SOP updated, agent not** (or the reverse): the agent runs on old and new guidance side by side (S1).
- **Silent model upgrades** without regression evals; prompt "hotfixes" outside the release process.
- **Alerts nobody owns**, or thresholds quietly loosened to stop the noise.
- **QA sampling too thin** to see a tier degrade (a handful of cases a week).
- **Overrides read as user error** instead of signal; the dataset stops growing.
- **An FDE who remains the only person able to change the agent** (S2).
- **No budget after launch**: runs, reviews and changes are nobody's line item (S2).

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-agent-monitor`](../skills/fde-agent-monitor/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | **Weekly health check** on the production log: critical errors, override and escalation rates, sampled QA per tier, latency, cost, trend; evaluates **the same rollback trigger as on-call** and the signed thresholds; **input-mix drift** vs shadow (PSI); **agent/SOP out of step**; top override reasons; candidate eval cases. Monthly review agenda and post-incident template |
| [`13-handoff-checklist.md`](../checklists/13-handoff-checklist.md) | Checklist | — | Ownership, operate, evaluate, change, knowledge, sign-off by the receiving team |

Reused: `fde-golden-dataset`, `fde-graders`, `fde-eval-harness` (every change), `fde-deploy-conformance` and `fde-runbook` (every release), `fde-model-selection` (weekly LLM watch before upgrades).

Connectors: production log or trace store, review queue and QA tool, SOP repository (read-only); the owner's channel for the weekly summary.
