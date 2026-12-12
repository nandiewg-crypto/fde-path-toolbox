# Pattern ladder: pick the simplest that holds

From *Building effective agents* (Anthropic). Climb only when the rung below fails a concrete need; write why each simpler rung was rejected.

| Rung | Pattern (`pattern.chosen`) | Use when | Ask before climbing |
|---|---|---|---|
| 0 | `code` | Rules are fully known | Can an SME write the rule on one page? |
| 1 | `single_call` | One transformation (extract, classify, summarize) | Does it need more than one step or any tool? |
| 2 | `prompt_chain` | Fixed sequence of LLM steps, each checkable | Does the sequence change from case to case? |
| 3 | `routing` | Inputs fall into distinct categories handled differently | Are categories stable and known in advance? |
| 4 | `parallelization` | Independent sub-tasks, or several votes for confidence | Are the sub-tasks really independent? |
| 5 | `orchestrator_workers` | Sub-tasks can't be known in advance and depend on the input | Can the sub-tasks be listed for 90% of cases? |
| 6 | `evaluator_optimizer` | Clear evaluation criteria and iterative refinement adds value | Is one good pass enough? |
| 7 | `autonomous_agent` | Open-ended, path varies by case, many tools, needs to recover from errors | Why can't a workflow with routing do it? |

## Step ownership (per target step)
| Owner | Meaning | Required fields |
|---|---|---|
| `code` | Deterministic logic (rules, lookups, validations) | — |
| `agent` | Model decides or produces | `escalation.when`, `escalation.to` |
| `human_review` | Human approves or corrects agent output | `review.by`, `review.when` |
| `human` | Stays fully with people | — |

## Sub-agents
Only for **context** (a sub-task would overflow or pollute the main context) or **permissions** (a sub-task needs different access). Write which one in `sub_agents[].justification`.

## Hybrid is normal
Most production designs mix code for the rules, a routed workflow for standard cases, and agent steps only where judgment is needed, with human review on high-risk outputs.
