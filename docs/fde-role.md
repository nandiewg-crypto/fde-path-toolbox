# The FDE role: what you are accountable for

## Definition

A Forward Deployed Engineer works inside one client's environment, with authority to change the product rather than only configure it, to close the gap between a general AI platform and that client's real workflow, under open technical and organizational ambiguity (S2). The deliverable is a running system the client can operate, not a recommendation deck. Success is measured by **production adoption and workflow impact** at that client, not by demos (S8).

What separates the FDE from neighbouring roles is mostly **ambiguity tolerance**: at the start you often do not know whether the problem is solvable with the current product. Finding that out is the job.

| | FDE | Solutions / sales engineer | ML engineer | Solutions architect | Software engineer |
|---|---|---|---|---|---|
| Main goal | A working system at one client | Help the client decide (pre-sales) | Better models and ML pipelines | Design recommendation | Product features |
| Typical output | Production agents, MCP servers, integrations, evals | Demos, scoping, proofs of concept | Trained, tuned, deployed models | Architecture documents | Shipped code in the product |
| Measured by | Adoption in production, workflow impact | Sales outcome | Model quality, scale, cost | Design acceptance | Delivery of the roadmap |
| Client time | Embedded, often on site | During the sales cycle | Mostly internal teams | Advisory | Rare |
| Ambiguity | Undefined problem and solution | Defined deal | Defined modelling problem | Defined ask | Scoped tickets |

## Three misconceptions (S8)
1. **"An FDE builds demos."** No: the work counts once it runs in production and people use it. → steps 09–13.
2. **"An FDE writes prompts."** No: agent development, evaluation frameworks and production code are the core. → steps 04, 06–08.
3. **"An FDE is a consultant."** No: an FDE ships code that runs in the client's systems; recommendations are a by-product. Every step of this path ends with an artifact that runs or a gate that is checked.

## One deployment, end to end
Discovery with the client → scope with **the first eval defined** → build on **real data** → ship to production → **measure adoption** → **feed back** to the product and research teams (S8). The 13 steps of this path implement that loop (S1); defining the eval before building is step 05, and feedback to the product is part of step 13.

## Competency map, linked to the toolbox

Four families. ★ = learn first. Each competency points to the steps and tools of this repo that exercise it.

### Build: write the system
| Competency | What it means here | Steps · tools |
|---|---|---|
| ★ Software engineering | Production code, back and front, that a client team can maintain | 04 `fde-mcp-scaffolder` · 06 `fde-prototype-runner` |
| ★ LLM applications | Agents, tool use, RAG, structured outputs | 03 `fde-target-state` · 06 `fde-agent-spec` |
| ★ Evals | Prove it works on the client's data, layer by layer ([eval metrics map](eval-metrics-map.md)) | 05 `fde-eval-bridge` · 07 |
| Data | Large, messy, real data; sanitization; snapshots | 02 baseline · 06 `fde-sme-demo` case pool · 07 |

### Ship: make it run in their world
| Competency | What it means here | Steps · tools |
|---|---|---|
| Cloud | Deploy where the client already runs ([reference architecture](reference-architecture.md)) | 04 checklist (hosting) · 09 |
| Security | Identity, secrets, access, entitlements | 04 `fde-mcp-designer`, security & runtime checklist · 05 entitlements |
| ★ Debugging | Diagnose a system you did not set up, from traces and logs | 06 traces · 09 smoke test · 13 |
| MCP servers | Tools the client's agents can call, designed around tasks | 04 `fde-mcp-designer`, `fde-mcp-scaffolder` |

### Client: earn trust, cut scope
| Competency | What it means here | Steps · tools |
|---|---|---|
| ★ Scoping | Turn a messy ask into a one-page plan and a first eval | 01 `fde-agent-shaping` · 02 `fde-intent-note` · 05 |
| Discovery | Find the real workflow, not the documented one | 02 `fde-ard-writer` (deep-dive best practices) |
| Explaining | Engineers to executives, in their language | 01 exec summary · 02 intent note · 11 |
| Spotting risks early | Adjust without slowing down | 02 ARD risks · 04 checklist · 05 critical errors |

Plus, from S2: **stakeholder navigation** (who can approve a scope change) → steps 01, 05, 11; **expectation management under uncertainty** (why the model is inconsistent on their data, without promising a fix date) → steps 08, 10; **dual accountability** to your engineering organization and to the client: when they conflict, escalate explicitly, never ship the shortcut silently.

### Learn: make the next deployment faster
| Competency | What it means here | Steps · tools |
|---|---|---|
| Writing | Decisions and failures written down (decision records, post-mortems) | 05 locked criteria · 11 decision record · 13 |
| Playbooks | Codify what worked so the next team reuses it | This repository; capture reusable pieces in step 13 |
| Field feedback | Feed product and research with what the field taught you | 13 (feedback to product) |
| Staying current | Know the latest model capabilities and prices | 03 `fde-model-selection` (live watch, weekly scheduled task) |

## How to prepare for the role (S8)
- **End-to-end projects**: deployed, with evals, not notebooks. Run this repo's worked example (`examples/claims-triage`) from step 01 to 06, then rebuild it on a use case of your own.
- **Failure write-ups**: for every incident or bad demo, write what broke and how you found it. They become eval cases and playbook entries.
- **Scoping drills**: for any ask, write in one page the goal, the first eval, and what you will **not** build. `fde-agent-shaping` is a scoping drill partner.

## The loop nobody budgets
The lifecycle is Discovery → Prototype → Integration → Handoff, but integration regularly reveals that the stated workflow differs from the real one and sends you back to discovery (S2). Plan for it:
- Keep the ARD (step 02) a living document; log every scope change with its trigger.
- Reserve 20–30% of the timeline for at least one loop back.
- Treat shadow-mode findings (step 10) and SME demo feedback (step 06) as discovery input, not as bugs only.

## The handoff problem
Clients often lack the people to maintain what the FDE built, and the vendor ends up holding unbudgeted maintenance (S2). Step 13 makes ownership a go-live condition: named owner, runbooks, eval suite, rollback procedure, and a handoff checklist signed by the receiving team.

## Working with agents as an FDE
In FDE-Bench, one engineer directing an agent resolved 92% of a 25-task subset versus 72% for the agent alone (S3). The toolbox follows that model: skills draft and compute, the FDE directs and decides.
