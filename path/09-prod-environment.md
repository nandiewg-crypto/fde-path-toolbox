# Phase 3 · Build, evaluate & prove in production: Step 09 · Set up the prod environment

## Why
Many integration problems only appear in production. Once the agent clears the bar on the golden dataset, the stack is promoted into the production environment (S1): the validated release moves to the real systems with real credentials, and a smoke test proves it works end to end.

## Goals of the step
- The **evaluated release deployed** in production (MCP servers, runtime, guardrails, HITL service, observability), nothing more
- Every tool **repointed to its system of record** with production credentials and the **signed entitlements**
- **Trigger** and **interface** in place, where users already work
- A **smoke test in four gated layers** passed, with a timestamped report
- An **operations runbook** the client's ops team can use without the FDE

## What the FDE does
1. **Deploy the MCP servers, containers and agent runtime** from test into production (S1), from the release whose eval run passed in step 08: same agent spec, prompts and models, byte for byte.
2. **Repoint each tool at the production systems of record, using production credentials** (S1): wire each `backend.py`, secrets from the vault only.
3. **Integrate with the systems the agent reads from and writes back to** (case management, ticketing, document stores) (S1).
4. **Implement the trigger** (schedule, upstream event or user request) and **deploy the interface** where users and reviewers see the output and act on it (S1).
5. **Implement agent identity, access controls and the entitlements agreed in the acceptance criteria** (S1).
6. **Deploy the production layers** of the [reference architecture](../docs/reference-architecture.md) designed upstream: input and output guardrails (including the ones added during the hillclimb), HITL service with audit trail, traces and alerts.
7. **Run the smoke test in four gated layers** (adapted from S3). The source asks for a production smoke test confirming that the agent reaches every tool and can complete a case (S1); a layer only counts if the previous one passed:
   - **L1 Build**: the deployed release is the evaluated one; every server is deployed. → `fde-deploy-conformance`
   - **L2 Readiness**: every service and MCP tool answers and *stays* healthy over a stability window; readiness was the largest failure stage in FDE-Bench (S3). → `fde-deploy-conformance`
   - **L3 Behaviour**: a canonical case completes end to end with correct results in every system; traces and metrics are emitted; an injected fault raises an alert. → `checklists/09-production-readiness-checklist.md`
   - **L4 Conformance**: production matches the spec: no `never` tool exposed, annotations match entitlements, region and residency as agreed, no literal secret. → `fde-deploy-conformance`
8. **Write the runbook with ops**: components and owners, daily checks, alerts with the signed thresholds, start/stop/deploy order, rollback, diagnostics, change management. → `fde-runbook`
9. **Do not trust a shallow health check**: an endpoint can answer while nothing works (S3); L2 speaks the MCP protocol and L3 proves the work gets done.

## Running it with the client
- Run the smoke test with **IT ops on a shared screen**: they will own it.
- Get the **access review** (who can trigger, see, override, switch off) **signed by security**.
- Walk the **runbook** with the on-call team: one start/stop cycle and one diagnostic, before go-live.
- Environment requests started in step 04 should make this step days, not weeks.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Deployment manifest (servers, region, owners, ops commands, rollback, contacts) | `engagement/03-build/deploy/deployment.yaml` | fde-deploy-conformance (template) |
| Conformance report L1, L2, L4 (timestamped) | `engagement/03-build/deploy/conformance-report.md` | fde-deploy-conformance |
| Production readiness checklist with L3 and sign-offs | `checklists/09-production-readiness-checklist.md` (filled) | checklist |
| Operations runbook | `engagement/03-build/deploy/runbook.md` (+ Doc on Claude) | fde-runbook |

## Exit gate
`conformance_check.py` passes L1, L2 and L4 · L3 behaviour test passed and signed in the checklist · access review signed by security · runbook complete (rollback trigger may wait for step 12) and walked through with on-call · reports attached to the go-live evidence (step 11).

## Pitfalls
- **Production set up only after the build**: missing credentials discovered in the last week.
- **Health checks that only test that a process is up** (S3).
- **Deploying a different version** from the one that passed the evals ("just a small prompt fix").
- **Secrets in configuration**, or one service account shared across servers.
- **`never` tools still exposed**, or broader rights in production than in test.
- **Guardrails, audit or alerts postponed** "until after go-live".
- **A demo case as the canonical case**: use a real, representative one.
- **A runbook nobody tested**: commands that do not work at 3 a.m.
- **Believing the smoke test is enough**: integration problems that never appear in test show up in shadow mode (S1, step 10).

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-deploy-conformance`](../skills/fde-deploy-conformance/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Connects to the production MCP servers (stdio or HTTP) and checks L1 build (evaluated release, byte-identical spec, prompts, models), L2 readiness (probes over a stability window), L4 conformance (exposed tools vs catalogue and signed entitlements, annotations, region, secrets) |
| [`09-production-readiness-checklist.md`](../checklists/09-production-readiness-checklist.md) | Checklist | — | Release, identity and secrets, integrations, trigger and interface, guardrails, HITL, observability, **L3 behaviour test**, access review, operations, sign-offs |
| [`fde-runbook`](../skills/fde-runbook/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Operations runbook generated from the deployment manifest, tools, spec and signed criteria: owners, daily checks, alerts, start/stop/deploy, rollback, diagnostics per server and symptom, change management; flags gaps |

Connectors: production MCP servers (read-only protocol calls), CI/CD (release artifacts), cloud console (region evidence), knowledge base and paging tool (ops standards, on-call).
