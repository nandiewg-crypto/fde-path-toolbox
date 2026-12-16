# The FDE path: 5 phases, 13 steps

Every step guide has the same shape: **Why** · **Goals** · **What the FDE does** · **Running it with the client** · **Deliverables** · **Exit gate** · **Pitfalls** (always) · **Toolbox**.

## Build method (how each step is built)
1. Name the phase and the step.
2. Write the step text (always with pitfalls).
3. The maintainer chooses which tools to create: skill, subagent, plugin or plain checklist.
4. The maintainer states each tool's use and action, including the model when it matters.
5. Challenge: overlaps, data contracts between tools, portability, who decides.
6. Build, test on the worked example, document.

| Step | Status |
|---|---|
| 01 | ✅ built: fde-agent-shaping, readiness checklist, fde-roadmap |
| 02 | ✅ built: fde-ard-writer, fde-intent-note |
| 03 | ✅ built: fde-target-state, fde-model-selection |
| 04 | ✅ built: fde-mcp-designer, fde-mcp-scaffolder, security & runtime checklist |
| 05 | ✅ built: fde-acceptance-criteria, fde-eval-bridge |
| 06 | ✅ built: fde-agent-spec, fde-prototype-runner, fde-sme-demo |
| 07 | ✅ built: fde-golden-dataset, fde-graders, fde-eval-harness |
| 08 | ✅ written, no dedicated tool (reuses 06–07 tools) |
| 09 | ✅ built: fde-deploy-conformance, production readiness checklist, fde-runbook |
| 10 | ✅ built: fde-shadow-report |
| 11 | ✅ built: fde-golive-record (+ step 09 checklist as evidence) |
| 12 | ✅ built: fde-rollout-plan |
| 13 | ✅ built: fde-agent-monitor, handoff checklist |
| all | ✅ built: fde-scenario-forge (fictional practice scenarios with sealed answer key and scoring) |

| Phase | Step | Exit gate | Tools |
|---|---|---|---|
| 1. Prioritize | [01 Prioritize the use case](01-prioritize-use-case.md) | Routing decision: Build / Delay / Redirect / Backlog | `fde-agent-shaping`, checklist, `fde-roadmap` |
| 2. Discover & design | [02 Discover the use case](02-discover-use-case.md) | ARD v1 reviewed by business DRI, baseline recorded, questions owned | `fde-ard-writer`, `fde-intent-note` |
| | [03 Design the agent architecture](03-design-agent-architecture.md) | SMEs validate target state; model shortlist with locked weights | `fde-target-state`, `fde-model-selection` |
| | [04 Design the agent platform](04-design-agent-platform.md) | Catalogue covers target state; platform approved by IT and security; hosting decided | `fde-mcp-designer`, `fde-mcp-scaffolder`, checklist |
| | [05 Design the acceptance criteria](05-design-acceptance-criteria.md) | Criteria signed and locked; every criterion has an eval | `fde-acceptance-criteria`, `fde-eval-bridge` |
| 3. Build, evaluate, prove | [06 Build the agent prototype](06-build-prototype.md) | SMEs saw the agent on real cases; feedback turned into eval cases | `fde-agent-spec`, `fde-prototype-runner`, `fde-sme-demo` |
| | [07 Create the evals](07-create-evals.md) | Dataset frozen; graders validated (null baselines, calibration); baseline run recorded | `fde-golden-dataset`, `fde-graders`, `fde-eval-harness` |
| | [08 Hillclimb on the evals](08-hillclimb.md) | Criteria met on golden, confirmed on held-out, or stop rule escalated | reuses `fde-eval-harness`, `fde-agent-spec` |
| | [09 Set up the prod environment](09-prod-environment.md) | Smoke test L1–L4 passed; access review signed; runbook walked through | `fde-deploy-conformance`, checklist, `fde-runbook` |
| | [10 Run in production shadow mode](10-shadow-mode.md) | Evidence complete: sample per tier, disagreements adjudicated, blind grades, every criterion measured live | `fde-shadow-report` |
| 4. Go live | [11 Finalize go-live sign-off](11-go-live-signoff.md) | Go / go with conditions / no-go recorded by the single owner, consistent with the evidence, fully signed | `fde-golive-record` |
| 5. Sustain | [12 Plan the rollout](12-plan-rollout.md) | Plan approved; wave 1 = ready case types; trigger in the manifest and drilled | `fde-rollout-plan` |
| | [13 Maintain the agent](13-maintain-agent.md) | Owner named, weekly check live, regression suite on every change, handoff signed | `fde-agent-monitor`, handoff checklist |

## Timeline guidance

Anthropic's FDEs observe that a prototype takes days while production takes much longer, mostly because of access, security reviews and approvals (S1). Front-load what is slow:

- **Week 1**: start access requests (data, systems, environments) and the security review in parallel with step 02. Do not wait for design.
- **From step 04**: stand up the production environment skeleton early (step 09 risk: doing it only after the build).
- **From step 07**: agree sensitive data handling before any data moves.
- **Budget one loop back to discovery** (see `docs/fde-role.md`).

## Cross-cutting topics

| Topic | Where it lives |
|---|---|
| Model (LLM) choice | Step 03 `fde-model-selection` (live watch, pilot), re-validated in 08 and on every model upgrade in 13 |
| Agentic workflow vs single call vs plain code | Step 01 (should it be an agent?), step 03 (which pattern) |
| Deployment intent note (for sponsors) | Step 02: `fde-intent-note`, written after the DRI review of the ARD |
| Evaluation and observability metrics | Step 05 (targets, `eval-spec.yaml`), 07–08 (offline, [eval metrics map](../docs/eval-metrics-map.md)), 10 (shadow), 13 (production) |
| Production architecture (guardrails, RAG, HITL, observability) | [Reference architecture](../docs/reference-architecture.md): designed across steps 03–05, built in 09 |
| FDE competencies and preparation | [FDE role](../docs/fde-role.md); practise on a fictional client with `fde-scenario-forge` ([example](../examples/scenarios/README.md)) |
| Security and governance | Steps 02 (ARD §6), 04, 05 (entitlements), 09, 11 |
| Change management | Steps 02 (who is affected), 12 (training, overrides as expected) |
