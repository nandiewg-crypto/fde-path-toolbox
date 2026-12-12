# Step 04 · Security and runtime checklist

Review with the client's security and IT platform teams **as co-designers**, from `engagement/02-design/tools.yaml` and `target-state.yaml`. Each line needs evidence (link, ticket, decision), not intent. Unchecked lines become open questions with an owner and a date.

Use case: `UC-__` · Date: ____ · Reviewed with: ____ (security) · ____ (IT platform)

---

## 1. Platform scope
- [ ] One shared platform per enterprise or business unit, reusable by the next agents (not a one-off for this use case)
- [ ] Owner of the MCP servers and runtime named for the next 12 months: ____
- [ ] Every tool in the catalogue is used by a target step; no extra tool

## 2. Tools and entitlements
- [ ] Every tool has an entitlement (read / write / never), reviewed by security
- [ ] Write tools: audit trail on, side effects described, human review downstream or a written risk acceptance
- [ ] `never` actions documented and **not exposed** by any server
- [ ] Tool outputs limited to the fields the step needs (data minimization)

## 3. Identity and credentials
- [ ] One identity per MCP server (service account) or user delegation where users' rights differ; no shared super-user
- [ ] Least privilege on each source system, matching the entitlements
- [ ] Secrets in a vault or secret manager, referenced (`env:`, `vault:`), never in code, prompts or tickets
- [ ] Credential rotation and revocation procedure known

## 4. Runtime isolation
- [ ] Agent and tools run in a sandbox (container or managed runtime) with no access beyond the declared tools
- [ ] File system and code execution limited to what the design needs
- [ ] Session state: where it is stored, for how long, who can read it
- [ ] Resource limits (time, memory, tokens per case) set

## 5. Network
- [ ] Egress allowlist: only the model endpoint and the source systems' APIs
- [ ] Ingress: how the trigger reaches the agent, authenticated
- [ ] Private connectivity to source systems where required (VPN, private link)

## 6. Data protection
- [ ] Data classification per tool output (personal, confidential, regulated)
- [ ] Data residency respected by the model endpoint, the runtime and the logs
- [ ] Model provider terms: no training on client data, retention period acceptable
- [ ] Sensitive data handling for fixtures and evals agreed (masking, storage) before any recording

## 7. Observability and audit
- [ ] Traces per case: prompts, tool calls, outputs, latency, cost (with access restricted)
- [ ] Audit log of write calls retained per policy
- [ ] Alerting owner named (errors, cost, latency)
- [ ] Logs do not contain secrets; personal data in logs masked or approved

## 8. Hosting decision
Options: vendor-managed runtime · third-party cloud · self-hosted. Hosting is usually decided by residency and maintenance ownership, not by the agent.

| Criterion | Vendor-managed | Third-party cloud | Self-hosted |
|---|---|---|---|
| Data residency met | | | |
| Who maintains it | | | |
| Security approval path | | | |
| Cost (run + people) | | | |
| Time to production | | | |

- [ ] Decision: ____ · Decided by: ____ · Date: ____ · Rationale: ____

## 9. Environments (start now: long pole of step 09)
| Environment | Purpose | Requested from | Ticket | Expected date | Status |
|---|---|---|---|---|---|
| Sandbox / pre-prod | Build, mocks recording, evals | | | | |
| Production | Shadow mode, go-live | | | | |

## Sign-off
- [ ] Platform design approved by IT platform: ____ (name, date)
- [ ] Platform design approved by security: ____ (name, date)
- [ ] Open items listed with owner and date
