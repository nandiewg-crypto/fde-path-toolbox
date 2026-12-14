# Step 09 · Production readiness checklist

Run with IT ops on a shared screen; they will own production. Each line needs evidence (link, screenshot, ticket, log line). Smoke-test layers L1, L2 and L4 come from `fde-deploy-conformance`; **L3 behaviour** is run here.

Use case: `UC-__` · Release: ____ · Date: ____ · With: ____ (IT ops) · ____ (security)

---

## 1. Release
- [ ] Release = the eval run whose gate PASSED on the golden set (step 08): run id ____
- [ ] Held-out check done once for this release: run id ____
- [ ] `conformance_check.py` L1, L2, L4 PASSED: report ____

## 2. Identity and secrets
- [ ] One identity per MCP server (or user delegation), least privilege matching the signed entitlements
- [ ] Production credentials in the vault; references only in configuration (`env:`, `vault:`)
- [ ] Rotation and revocation procedure known; who to call if a credential leaks: ____

## 3. Integrations
- [ ] Each tool repointed to the production system of record (backend wired, tested by the conformance probes)
- [ ] Systems the agent reads from and writes back to are integrated (case management, ticketing, document store)
- [ ] Write-backs land in the right place (queue, field, status), verified on the canonical case

## 4. Trigger and interface
- [ ] Trigger in place (schedule, upstream event or user request), authenticated: ____
- [ ] Interface deployed where users and reviewers already work; output shows reasons; override in one action, logged
- [ ] Feature flag to switch the agent off for users: name ____, tested

## 5. Guardrails
- [ ] Input guardrails active (blocked or sensitive requests, injection patterns) per the reference architecture
- [ ] Output guardrails active (spec `output_guardrails`), events visible in traces
- [ ] `never` actions impossible by construction (not exposed: L4)

## 6. Human in the loop
- [ ] Review queue live; reviewers named and trained: ____
- [ ] Decisions recorded with who and when (audit trail), retained per policy
- [ ] Review reduction rule from the criteria known to reviewers (no reduction before the agreed evidence)

## 7. Observability
- [ ] Traces per case (steps, tool calls, model calls, latency, tokens, guardrail events) reach the backend
- [ ] Alerts configured with the signed thresholds (latency p95, cost per case, escalation and override rates) to: ____
- [ ] Logs contain no secret; personal data in logs masked or approved

## 8. L3 behaviour test (smoke test)
- [ ] **Canonical case** (real, representative, not a demo case) run in production end to end: case ____ → result correct in every system
- [ ] Trace and metrics of that case visible in the observability backend
- [ ] **Injected fault** (e.g. one MCP server stopped, or a tool returning an error) → the agent escalates, does not guess → alert received by on-call within ____ min
- [ ] Recovery after the fault without manual data fix

## 9. Access review (security)
- [ ] Who can trigger the agent: ____
- [ ] Who can see its outputs and traces: ____
- [ ] Who can override, approve, switch it off: ____
- [ ] Review signed by security: ____ (name, date)

## 10. Operations
- [ ] Runbook generated (`fde-runbook`), walked through with on-call: start/stop cycle and one diagnostic done on ____
- [ ] Rollback procedure tested (flag off and back on) on ____; trigger to define in step 12

## Sign-off
- [ ] IT ops: ____ (name, date) · [ ] Security: ____ (name, date) · [ ] FDE: ____ (name, date)
- [ ] Conformance report and this checklist attached to the go-live evidence (step 11)
