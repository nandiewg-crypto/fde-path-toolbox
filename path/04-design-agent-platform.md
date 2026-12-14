# Phase 2 · Discover & design: Step 04 · Design the agent platform

## Why
The agent needs a platform: tools to reach source systems, a sandboxed runtime to execute safely, and infrastructure to observe it. The aim is a platform later agents reuse (S1). Building a new platform per use case is the classic trap; design one platform per enterprise or business unit.

## Goals of the step
- **Tool catalogue** designed around tasks, one MCP server per source system, an **entitlement** (read / write / never) on every tool
- **Runtime** defined: isolation, credentials, network egress, session state, observability
- **Hosting** chosen and justified (vendor-managed, third-party cloud or self-hosted)
- **Platform approved by IT and security**; production environment requests filed
- **Mock servers** ready for the prototype (06) and the evals (07)

## What the FDE does
1. **Design the MCP servers**: usually one per source system, with tools built around tasks, plus the sandboxed runtime (isolation, credentials, network) and supporting infrastructure (container lifecycle, session state, observability) (S1). → `fde-mcp-designer`
2. **Design task-oriented tools** (`get_claim_for_triage` rather than a raw `GET /claims/{id}`). Fewer, well-described tools beat many thin API wrappers. Descriptions say what the tool does, when to use it, what it returns and its limits. → `fde-mcp-designer`
3. **Start from the target state** (step 03): every tool referenced in `target-state.yaml` exists in the catalogue, and no tool exists without a step. → `fde-mcp-designer`
4. **Ask the reuse question per system**: does an internal API or an MCP server already exist? Extend rather than rebuild. → `fde-mcp-designer`
5. **Set entitlements**: read by default; write only with audit, described side effects and human review downstream; never for actions that stay with people (finalized in step 05). → `fde-mcp-designer`
6. **Generate the server skeletons and mocks**: production backends to wire, fixture-based mocks that behave like production (latency, errors), in-process tests. → `fde-mcp-scaffolder`
7. **Review security and runtime and decide hosting** with the client's security and IT platform teams. Hosting is usually driven by data residency and maintenance ownership, not by the agent itself (S1). → `checklists/04-security-runtime-checklist.md`
8. **File the production environment requests now**: they are the long pole of step 09.

> Use the [reference architecture](../docs/reference-architecture.md) as the checklist of layers the platform must provide: guardrails in and out, knowledge and RAG, human-in-the-loop service, observability.

## Running it with the client
- Bring **IT platform and security in as co-designers**, not reviewers: their constraints shape the tools.
- Ask "**who will own these MCP servers in a year?**" The answer often decides hosting.
- **Reuse** the existing internal APIs and identity provider; never create a parallel access path.
- Ask system owners to validate the tool descriptions and the backend mapping of their system.
- Agree **sensitive data handling** before recording any production response for the mocks.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Tool catalogue (servers, tools, entitlements, auth, reuse) | `engagement/02-design/tools.yaml`, `tools-report.md` | fde-mcp-designer |
| MCP server skeletons, mocks, fixtures, tests | `engagement/03-build/mcp-servers/<server>/` | fde-mcp-scaffolder |
| Security, runtime and hosting review, environment requests | `checklists/04-security-runtime-checklist.md` (filled) | checklist |

## Exit gate
`tools_check.py` passes (every target tool covered, entitlements set, writes audited, secrets as references) · generated `test_server.py` passes on every server · platform approved by IT platform and security (names and dates in the checklist) · hosting decided · environment requests filed.

## Pitfalls
- **A one-off platform per agent** instead of a shared platform per enterprise or business unit (S1).
- **Endpoint-shaped tools** that copy the API one call at a time and force the model to orchestrate low-level calls.
- **Write tools without an entitlement or audit trail**.
- **Secrets in prompts or configuration**, or one shared service account with broad rights.
- **Mocks that don't behave like production** (formats, latency, errors): the evals then measure another world.
- **Choosing hosting for the agent's sake**, ignoring residency and who maintains the platform (S1).
- **Rebuilding what exists**: skipping the reuse question per system.
- **Starting production environment requests after the build**.
- **Recording production data for mocks** before security agreed the handling.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-mcp-designer`](../skills/fde-mcp-designer/SKILL.md) | Skill + Claude Code subagent | Claude Opus 5.5 | Task-oriented tool catalogue per source system; descriptions, typed inputs, outputs, backend mapping; entitlements; reuse question; coverage of the target state |
| [`fde-mcp-scaffolder`](../skills/fde-mcp-scaffolder/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | MCP server skeletons (Python SDK 1.x and 2.x), fixture-based mocks with latency and errors, audit log for writes, in-process tests |
| [`04-security-runtime-checklist.md`](../checklists/04-security-runtime-checklist.md) | Checklist | — | Platform scope, entitlements, identity, isolation, network, data protection, observability, hosting decision, environment requests, sign-off |

Connectors (read-only): API documentation (developer portal, OpenAPI), code repositories (existing clients and MCP servers), knowledge base (IAM, network and security policies).
