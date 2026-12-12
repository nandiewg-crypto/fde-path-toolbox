# Phase 1 · Prioritize: Step 01 · Prioritize the use case

## Why
Most backlogs mix agent-shaped problems with work that plain code, an existing product or a classic ML model would solve faster and more reliably. Building an agent for work that is fully deterministic once the rules are written down is the first and most expensive mistake (S1). This step turns a backlog into routing decisions: **Build**, **Delay**, **Redirect (quick win)** or **Backlog**.

## Prerequisite
Before prioritizing, the company has defined its AI strategy and its expected place in the AI ecosystem, and leadership and the transformation office agree on **ambition** (how far to go) and **pace** (how fast) (S1). Without it, triage has no yardstick for value: check it with the sponsor first.

## Goals of the step
- **At least one use case routed Build**
- **Its business DRI is named**
- **Its access requests are started** (filed with IT, data and security owners)

## What the FDE does
1. **Gather the backlog** in one place: one entry per use case, with its business owner and a one-line description in the client's words.
2. **Checkpoint 1: is it agent-shaped?** Challenge every cheaper option first: existing product, plain code, classic ML model, solver, single LLM call, fixed AI workflow. Only then score technical fit (orchestration, judgment, steerability, verifiable output, definability) and business fit (value, volume, error tolerance, compensating controls, durability). Recommend the simplest option that meets the need. → `fde-agent-shaping`
3. **Present the case to the business owner** with a 3-slide exec summary: the options and their motivations, the use case, the scores and the recommended option. The business owner decides. → `fde-agent-shaping`
4. **Checkpoint 2: is it ready to build?** Run the readiness checklist with the business owner and the IT lead: systems and environments, process knowledge (including edge cases experts handle by instinct), data access (read access to live production data), people (business DRI, SMEs, connector engineer, executive sponsor, agent owner and steward), security and compliance, measurability. Each item must be in place or on a firm date. → `checklists/01-readiness-checklist.md`
5. **Route and share**: two checkpoints give four outcomes, computed, never argued, then published as a Kanban for sponsors. → `fde-roadmap`

   | | Ready | Not ready |
   |---|---|---|
   | **Agent-shaped** | **Build**: dedicated team, go to phase 2 | **Delay**: return with a short list of what must change |
   | **Not agent-shaped** | **Redirect**: another tool or solution (quick win) | **Backlog**: wait for models or the organization to evolve |
6. **Start access requests** for every Build the same week.

## Running it with the client
- Run the challenge as a working session with the business owner, the use-case author and an IT lead. Score live so disagreements surface in the room, not in email.
- Ask for numbers: volume per month, cost of one error, share of cases that follow the rules. "A lot" and "it would be bad" are not scores.
- Present a Redirect as a win: a quick automation shipped next week builds credibility for the agent work.
- Name the people the checklist requires (business DRI, agent owner, agent steward, SMEs) before leaving the room. An unnamed role is a blocker.
- Keep the recommendation and the decision separate: you recommend, the business owner decides, and the decision is recorded.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Scored and routed backlog | `engagement/00-intake/use-cases.yaml`, `triage.json`, `triage-report.md` | fde-agent-shaping |
| Exec summary per use case (3 slides) | `exec-summary-<id>.pptx` (+ Claude Slides artifact) | fde-agent-shaping |
| Readiness checklist per use case | `checklists/01-readiness-checklist.md` (filled) | checklist |
| Use-case Kanban | `roadmap.html` (artifact on Claude) | fde-roadmap |

## Exit gate
Gate 01 passes when at least one use case is **Build**, with a **named business DRI** and **access requests filed or granted**. `score_and_route.py` checks it and the Kanban displays it.

## Pitfalls
- **Choosing the most impressive use case** instead of the one that is ready and valuable.
- **Building an agent for deterministic work**: if the rules fit on one page, it is plain code.
- **Skipping the cheaper options** because "the business wants AI". The motivation of each option must be on slide 1.
- **Readiness as an afterthought**: "we'll get access" is not access. Access requests, environment setup and security reviews carry most of the schedule risk: start them on day one (S1).
- **Ignoring error tolerance**: high volume plus zero tolerance plus no compensating control is a Delay until a control is designed.
- **Unnamed roles**: no business DRI, agent owner or steward means nobody will decide or maintain.
- **Arguing statuses by hand**: once the checklist is filled, the route is computed. Exceptions go through a written override.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-agent-shaping`](../skills/fde-agent-shaping/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Challenge cheaper options, score fit, recommend, route, 3-slide exec summary |
| [`01-readiness-checklist.md`](../checklists/01-readiness-checklist.md) | Checklist | none | Checkpoint 2 with the client; access-request tracker |
| [`fde-roadmap`](../skills/fde-roadmap/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Kanban Build / Delay / Redirect (quick wins) / Backlog with pop-up cards |

Connectors: work tracking (Jira, Linear), knowledge base (Confluence, Notion, SharePoint), BI for volume and error figures. All read-only.
