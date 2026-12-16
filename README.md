# FDE Path & Toolbox

**A field guide and a toolbox for Forward Deployed Engineers (FDEs) who take one AI agent from idea to production inside an enterprise.**

The path follows the **5 phases and 13 steps** of Anthropic's forward deployed engineering playbook, *[How Anthropic's engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents)* (Abby Sticha, Dec 2026). For every step you get:

- **A step guide** (`path/`): why the step exists, its goals, what the FDE does, how to run it with the client's business, IT, risk and security teams, deliverables, exit gate and **pitfalls**.
- **Tools** chosen for that step: portable **skills** ([Agent Skills](https://agentskills.io) format), Claude Code **subagents** pinned to a model, or plain **checklists**. Each skill declares its **harness**: the connectors it reads from, the knowledge it retrieves (RAG management) and the instructions it follows.

One source of truth, installable in **Claude** (Claude Code, Claude apps), **OpenAI** (Codex, ChatGPT) and **Google** (Gemini CLI).

> **Status: v1.0.0.** All 13 steps are written and their tools tested end to end on a fictional insurer (step 08 reuses the tools of 06–07). A scenario forge invents fictional client cases to practise and test the path.

---

## The path

| Phase | Step | Tools | Status |
|---|---|---|---|
| **1 · Prioritize** | [01 Prioritize the use case](path/01-prioritize-use-case.md) | `fde-agent-shaping` · readiness checklist · `fde-roadmap` | ✅ Built |
| **2 · Discover & design** | [02 Discover the use case](path/02-discover-use-case.md) | `fde-ard-writer` · `fde-intent-note` | ✅ Built |
| | [03 Design the agent architecture](path/03-design-agent-architecture.md) | `fde-target-state` · `fde-model-selection` | ✅ Built |
| | [04 Design the agent platform](path/04-design-agent-platform.md) | `fde-mcp-designer` · `fde-mcp-scaffolder` · security & runtime checklist | ✅ Built |
| | [05 Design the acceptance criteria](path/05-design-acceptance-criteria.md) | `fde-acceptance-criteria` · `fde-eval-bridge` | ✅ Built |
| **3 · Build, evaluate & prove in production** | [06 Build the agent prototype](path/06-build-prototype.md) | `fde-agent-spec` · `fde-prototype-runner` · `fde-sme-demo` | ✅ Built |
| | [07 Create the evals](path/07-create-evals.md) | `fde-golden-dataset` · `fde-graders` · `fde-eval-harness` | ✅ Built |
| | [08 Hillclimb on the evals](path/08-hillclimb.md) | Reuses steps 06–07 tools (no dedicated tool) | ✅ Written |
| | [09 Set up the prod environment](path/09-prod-environment.md) | `fde-deploy-conformance` · production readiness checklist · `fde-runbook` | ✅ Built |
| | [10 Run in production shadow mode](path/10-shadow-mode.md) | `fde-shadow-report` | ✅ Built |
| **4 · Go live** | [11 Finalize go-live sign-off](path/11-go-live-signoff.md) | `fde-golive-record` | ✅ Built |
| **5 · Sustain** | [12 Plan the rollout](path/12-plan-rollout.md) | `fde-rollout-plan` | ✅ Built |
| | [13 Maintain the agent](path/13-maintain-agent.md) | `fde-agent-monitor` · handoff checklist | ✅ Built |

The path is not strictly linear: integration findings regularly send you back to discovery. Budget for that loop (see [`docs/fde-role.md`](docs/fde-role.md)).

## Guides

| You want to… | Read |
|---|---|
| Understand the FDE role | [`docs/fde-role.md`](docs/fde-role.md): competencies linked to the tools, FDE vs neighbouring roles, misconceptions, how to prepare |
| Design the production system | [`docs/reference-architecture.md`](docs/reference-architecture.md): 8 vendor-neutral layers (interface, API, orchestration, guardrails, tools, RAG, HITL, observability) |
| Choose what to measure | [`docs/eval-metrics-map.md`](docs/eval-metrics-map.md): metrics per layer and their graders; gate vs diagnostic evals |
| Install the skills | [`docs/installation.md`](docs/installation.md) |
| Wire connectors and knowledge | [`docs/harness.md`](docs/harness.md) |
| Practise the path on a fictional client | [Practice scenarios](#practice-scenarios) and [`examples/scenarios/`](examples/scenarios/README.md) |

---

## Step 01 at a glance

**Goal:** at least one use case routed **Build**, with a **named business DRI** and **access requests started**.

Two checkpoints, four outcomes:

| | Ready to build | Not ready |
|---|---|---|
| **Agent-shaped** | **Build**: dedicated team, go to phase 2 | **Delay**: close the listed gaps first |
| **Not agent-shaped** | **Redirect**: another tool or solution (quick win) | **Backlog**: wait for models or the organization to evolve |

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-agent-shaping`](skills/fde-agent-shaping/SKILL.md) | Skill + subagent | Claude Opus 5.5 | Challenges the FDE on every cheaper option (existing product, plain code, ML model, solver, single LLM call, fixed AI workflow) with its motivation; scores technical and business fit; recommends the simplest viable option; computes the route; produces a **3-slide exec summary** for the business owner (`.pptx`, plus Claude Slides on Claude) |
| [`01-readiness-checklist.md`](checklists/01-readiness-checklist.md) | Checklist | — | Checkpoint 2 with the client: systems and environments, process knowledge, data access, people (DRI, sponsor, SMEs, connector engineer, agent owner and steward, human-in-the-loop), security and compliance, measurability; access-request tracker |
| [`fde-roadmap`](skills/fde-roadmap/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Interactive **Kanban** (Build · Delay · Redirect quick wins · Backlog) with a pop-up per use case: description, scores, reason for status |

Try it on the fictional example:

```bash
pip install -r requirements.txt
cd examples/claims-triage/engagement/00-intake
python ../../../../skills/fde-agent-shaping/scripts/score_and_route.py use-cases.yaml --out triage-report.md
python ../../../../skills/fde-agent-shaping/scripts/exec_summary.py use-cases.yaml UC-01 --lang fr
python ../../../../skills/fde-roadmap/scripts/build_kanban.py triage.json --cases use-cases.yaml --out roadmap.html --lang fr
```

## Step 02 at a glance

**Goal:** ARD started on day one and reviewed by the business DRI, baseline recorded, every open question owned and dated, then a one-page Deployment Intent Note for sponsors. The step guide includes **best practices for deep-dive sessions** with SMEs and engineers.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-ard-writer`](skills/fde-ard-writer/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Extracts sourced findings from recorded sessions and SOPs (workflow, rules, exceptions, tacit knowledge, SOP divergences, systems, metrics, contradictions, open questions); consolidates them and flags cross-session conflicts; writes and maintains the 7-section **ARD** with its baseline; checks the exit gate |
| [`fde-intent-note`](skills/fde-intent-note/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Writes the one-page **Deployment Intent Note** from the DRI-reviewed ARD and the findings; checks one page, seven sections, a dated decision and that **every figure is traceable** |

Both output Markdown, plus a Doc on Claude.

## Step 03 at a glance

**Goal:** target-state workflow validated by SMEs with nothing silently dropped, the simplest agentic pattern that holds, human review points seen by risk, and a model choice decided on the client's own cases.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-target-state`](skills/fde-target-state/SKILL.md) | Skill + subagent | Claude Opus 5.5 | Redesigns the workflow from the ARD; code / agent / human review / human per step; climbs the **pattern ladder** only as far as needed; blocks design on open contradictions; checks every current step is mapped or dropped with an approver; renders the architecture document with a **Mermaid diagram** (Whiteboard on Claude) |
| [`fde-model-selection`](skills/fde-model-selection/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | **Live LLM watch** on the web (sourced, dated catalogue); client constraints filter first; weights **locked before scores**; cost per case and per month at real volume; weighted matrix, **provisional until a pilot on client cases**; weekly watch prompt for a scheduled task with a catalogue diff |

## Step 04 at a glance

**Goal:** one shared platform: task-oriented MCP tools with an entitlement each, a sandboxed runtime, hosting decided, IT and security approval, and mocks ready for the prototype and evals.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-mcp-designer`](skills/fde-mcp-designer/SKILL.md) | Skill + subagent | Claude Opus 5.5 | Designs one MCP server per system with **task-oriented tools** (descriptions that say when to use them, typed inputs, backend mapping), **entitlements** read / write / never, audit for writes, secret references, the reuse question; checks the catalogue covers the target state and nothing more |
| [`fde-mcp-scaffolder`](skills/fde-mcp-scaffolder/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Generates **MCP server skeletons** (Python SDK 1.x and 2.x) with read/write annotations and audit log, **fixture-based mocks** with production-like latency and errors, and an in-process test per server |
| [`04-security-runtime-checklist.md`](checklists/04-security-runtime-checklist.md) | Checklist | — | Identity, isolation, network, data protection, observability, **hosting decision**, environment requests and sign-off with security and IT |

## Step 05 at a glance

**Goal:** the bar is agreed before the build, signed and locked: targets per risk tier, critical errors, human review and its reduction rules, entitlements, metrics against baseline, and a measurement for every criterion.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-acceptance-criteria`](skills/fde-acceptance-criteria/SKILL.md) | Skill + subagent | Claude Opus 5.5 | Builds **risk tiers**, **critical errors** (detected by code or a human, never an LLM alone), HITL checkpoints and reduction rules, entitlements matching the tool catalogue, interaction, business and operational metrics; guides the risk and compliance session; **locks the signed version by fingerprint** and allows **one** recorded, re-signed recalibration |
| [`fde-eval-bridge`](skills/fde-eval-bridge/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Turns each locked criterion into an **eval specification** (metric, grader type and spec, signed threshold, hard fail) and **dataset requirements**; refuses criteria changed after lock; lists metrics measured in shadow and production |

## Step 06 at a glance

**Goal:** a working first version on the mocks, in front of SMEs fast, with every reaction turned into an eval case or an ARD update.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-agent-spec`](skills/fde-agent-spec/SKILL.md) | Skill + subagent | Claude Opus 5.5 | Structured **agent spec** from ARD, target state, tools and locked criteria (rules with sources, deterministic rules in code, every critical error covered); generates **one versioned system prompt per agent step** |
| [`fde-prototype-runner`](skills/fde-prototype-runner/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Runs the prototype on the **MCP mocks** following the designed pattern (code hooks, agent steps with only their own tools, human review pending); **Claude, OpenAI, Gemini** or **replay** without keys; readable traces per case |
| [`fde-sme-demo`](skills/fde-sme-demo/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Selects demo cases covering tiers, exception, hard case and critical errors; demo script built to find mistakes; turns SME feedback into **labelled candidate eval cases** and **proposed ARD updates** |

## Step 07 at a glance

**Goal:** real, frozen eval data; graders that implement the signed criteria and are proven trustworthy; one command that says where the agent stands and where it breaks.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-golden-dataset`](skills/fde-golden-dataset/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Builds the **golden and held-out sets** from real snapshots and approved demo cases; checks labels with rationale and coverage per tier and critical error; **freezes with fingerprints**; corrections become new versions |
| [`fde-graders`](skills/fde-graders/SKILL.md) | Skill + subagent | Claude Opus 5.5 | **Declarative graders**: gate graders from the eval spec, 4–6 **diagnostic** graders per layer of the metrics map, judge rubrics; validates them with **null baselines** and **judge calibration** |
| [`fde-eval-harness`](skills/fde-eval-harness/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | **One command**: N trials per case through the prototype runner, grading, **gate** against locked thresholds, report **by layer and slice**, held-out protection, review sheet for SMEs |

The worked example ships 260 fictional claims: the baseline run **fails** its gate on multi-peril claims and one data leak, which is what step 08 starts from. Spec v0.2 (a code output guardrail and a deterministic safety net on perils) passes the gate on the same frozen dataset and on the held-out check.

## Step 09 at a glance

**Goal:** production runs exactly the evaluated release with the signed tools, stays up, completes a real case, and ops can run it without the FDE.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-deploy-conformance`](skills/fde-deploy-conformance/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Connects to the production MCP servers (stdio or HTTP) and runs the **gated smoke-test layers L1 build** (evaluated release, byte-identical spec and prompts), **L2 readiness** (probes over a stability window) and **L4 conformance** (exposed tools vs catalogue and signed entitlements, no `never` tool, region, secrets) |
| [`09-production-readiness-checklist.md`](checklists/09-production-readiness-checklist.md) | Checklist | — | Identity, integrations, trigger, interface, guardrails, HITL, observability, **L3 behaviour test** (canonical case, injected fault, alert), access review, sign-offs |
| [`fde-runbook`](skills/fde-runbook/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | **Operations runbook** generated from the sources: owners, alerts with signed thresholds, start/stop/deploy, rollback, diagnostics per server and symptom, change management |

---

## Step 10 at a glance

**Goal:** live evidence, agent vs current process on the same cases and rubric, before anyone acts on the agent's output.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-shadow-report`](skills/fde-shadow-report/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | **Blind grading sheet** for SMEs; report of agreement and Cohen's kappa, accuracy of agent and current process vs **SME adjudication**, blind win/tie/loss, critical and integration errors, latency, cost, escalation and override rates **against the locked criteria**; **readiness by case type** for the rollout waves; agent errors exported as eval cases |

## Step 11 at a glance

**Goal:** a near-mechanical go/no-go: the bar set at step 05, its evidence, operations shown ready, one owner who decides.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-golive-record`](skills/fde-golive-record/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | Each signed criterion with its **offline, held-out and shadow evidence**; **operations readiness** (owner, rollback procedure and trigger, on-call, conformance, checklist, training, governance documents); computes **go / go with conditions / no-go**; validates the recorded decision (single owner, consistent with evidence, critical errors never waived, all approvers signed) |

## Step 12 at a glance

**Goal:** launch where the agent proved itself, reduce review only on evidence, make rollback a reflex.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-rollout-plan`](skills/fde-rollout-plan/SKILL.md) | Skill + subagent | Claude Opus 5.5 | **Waves from shadow readiness** (wave 1 = ready case types only), **review ladder** with evidence and risk/DRI approval, cutover with cases in flight, **rollback trigger** checked for actionability and **written into the deployment manifest** (runbook and monitor use the same), training and change management per role |

## Step 13 at a glance

**Goal:** keep the agent working and in step with the SOP, and let the client's team run and change it.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-agent-monitor`](skills/fde-agent-monitor/SKILL.md) | Skill + subagent | Claude Sonnet 5.5 | **Weekly health check** (🟢 OK / 🟠 WARN / 🔴 ROLLBACK): the on-call trigger, signed thresholds, sampled QA per tier, **input drift** (PSI), **agent/SOP out of step**, override reasons, trend; candidate eval cases; monthly review agenda, post-incident template |
| [`13-handoff-checklist.md`](checklists/13-handoff-checklist.md) | Checklist | — | Ownership, operate, evaluate, change, knowledge; signed after the receiving team runs one release |

---

## Practice scenarios

**Goal:** test an FDE, or an agent, on the path before a real client does: invented cases with realistic flaws and a sealed answer key.

| Tool | Type | Model | What it does |
|---|---|---|---|
| [`fde-scenario-forge`](skills/fde-scenario-forge/SKILL.md) | Skill + subagent | Claude Opus 5.5 | Invents a **fictional client** for a chosen sector, team, difficulty (easy, realistic, hostile) and size: day-1 brief, sponsor intake, SME transcripts, SOP, IT note, and **generated history data with mock fixtures**. Plants **flaws from a catalogue** (cheaper option, overstated readiness, SME contradiction, tacit rule, untraced figure, pasted key, critical error, label drift, personal data, duplicates, data residency), **seals the answer key**, then **scores the player's engagement files** trap by trap (caught, missed, not reached) |

Worked example: [`examples/scenarios/maison-lumen`](examples/scenarios/README.md), a fictional retailer's returns desk (realistic, 11 flaws over 5 phases). A naive run that trusts the intake scores 0/6 on the steps played; a careful run scores 11/11.

---

## Install

```bash
# Claude Code: the repo is a plugin marketplace (skills + subagents)
/plugin marketplace add nandiewg-crypto/fde-path-toolbox
/plugin install fde-toolbox@fde-path-toolbox

# Gemini CLI: the repo is an extension
gemini extensions install https://github.com/nandiewg-crypto/fde-path-toolbox

# Codex CLI, or any Agent Skills client
./install.sh --target codex                # ~/.agents/skills
./install.sh --target claude               # ~/.claude/skills + ~/.claude/agents
./install.sh --target codex --project .    # repo-scoped install
```

Claude apps and ChatGPT: run `python tools/build_adapters.py` and upload `dist/<skill>.zip`. Details in [`docs/installation.md`](docs/installation.md).

**About models.** A skill does not choose its model; the host does. On Claude Code, the subagents in `agents/` pin each skill to its recommended model. Elsewhere, the recommended model is listed in the skill metadata and in `AGENTS.md` / `GEMINI.md`.

---

## Repository layout

```
path/                 Step guides: README (method, timeline) + 01..13
checklists/           Checklists used with the client
skills/<skill>/
  SKILL.md            Portable instructions + metadata
  references/         harness.md (connectors, knowledge, model) + method references
  assets/             Templates the skill fills in
  scripts/            Deterministic helpers (Python 3.10+, PyYAML, python-pptx)
agents/               Claude Code subagents pinning a skill to a model
examples/             Fictional insurer running every script end to end; practice scenarios (scenarios/)
docs/                 FDE role, harness, installation, sources
tools/                validate_skills.py, build_adapters.py
.claude-plugin/       Claude Code plugin + marketplace manifests  (generated)
gemini-extension.json, GEMINI.md, AGENTS.md                      (generated)
```

Each engagement keeps its files in an `engagement/` folder (one subfolder per phase). Tools read the outputs of earlier steps from there; `use-cases.yaml` is the shared contract of step 01.

---

## Principles

- **Plain code first.** An agent is the last resort, not the default.
- **Computed, not argued.** Scores, routes and gates come from scripts; the model challenges, drafts and explains.
- **Recommend, don't decide.** The FDE recommends; the business owner decides, and the decision is recorded.
- **Sourced facts only.** Every client fact carries its source; missing information stays missing and becomes a question.
- **Read-only on client systems.** Tools draft; the FDE posts.
- **Pitfalls in every step.** Each guide names the traps before you meet them.

---

## Build method

Each step is built in the same six moves:

1. Name the phase and the step.
2. Write the step text (always with pitfalls).
3. The maintainer chooses the tools: skill, subagent, plugin or checklist.
4. The maintainer states each tool's use, action and, when it matters, its model.
5. Challenge: overlaps, data contracts between tools, portability, who decides.
6. Build, test on the example, document.

## Contributing

```bash
python tools/validate_skills.py   # Agent Skills spec + repo conventions (also run in CI)
python tools/build_adapters.py    # regenerate Claude, Codex and Gemini entry points
```

`skills/` is the only source: never edit generated files by hand.

## Sources

Anthropic's FDE playbook (backbone), *FDE in the AI Ecosystem* (role and competencies), *FDE-Bench* (arXiv:2609.27571, deployment checks), Claude Hub's French summary, Anthropic's Claude FDE learning path, an FDE career map, a reference architecture diagram and an LLM eval metrics map. Full list and mapping in [`docs/sources.md`](docs/sources.md).

## License

[Apache-2.0](LICENSE)
