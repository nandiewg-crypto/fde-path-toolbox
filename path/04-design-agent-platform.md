# Step 04 · Design the agent platform
*Phase 2, Discover & design*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
The agent needs a platform: tools to reach source systems, a runtime to execute safely, infrastructure to observe it. Building a new platform per use case is a classic trap; design one platform per enterprise or business unit that the next agents reuse (S1).

## What the FDE does
1. **MCP servers**: usually one per source system, with tools designed around *tasks* ("get_claim_with_history") rather than raw endpoints ("GET /claims/{id}"). Fewer, well-described tools beat many thin wrappers.
2. **Sandboxed runtime**: isolation, credential handling (no secrets in prompts, scoped service identities), network egress rules.
3. **Supporting infrastructure**: container lifecycle, session state, tracing and logging, cost metering.
4. **Hosting choice**: vendor-managed, third-party cloud, or self-hosted. Data residency and who maintains it usually decide, more than the agent itself (S1).
5. Map every tool to an entitlement level: read / write / never (finalized in step 05).

## Running it with the client
- Bring IT platform and security in as co-designers, not reviewers. Their constraints shape the tool design.
- Ask: "who will own these MCP servers in a year?" The answer often decides hosting.
- Reuse existing internal APIs and identity providers; avoid creating a parallel access path.
- Start production environment provisioning now (it is the long pole of step 09).

## Deliverables
- `engagement/02-design/platform.md` (MCP servers and tools, runtime, infra, hosting decision, security controls)
- `engagement/02-design/tools.yaml` (tool catalogue), from which MCP server skeletons are generated

## Exit gate
Platform design approved by IT and security; credentials and network approach agreed; environment requests filed.

## Pitfalls
- One-off platform per agent.
- Tools that mirror the API one-to-one, which forces the model to orchestrate low-level calls.
- Write tools without an explicit entitlement and audit trail.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
