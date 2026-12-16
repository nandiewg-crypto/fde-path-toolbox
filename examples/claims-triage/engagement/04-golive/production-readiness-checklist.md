<!-- Fictional example: filled copy of checklists/09-production-readiness-checklist.md -->
# Step 09 · Production readiness checklist

Run with IT ops on a shared screen; they will own production. Each line needs evidence (link, screenshot, ticket, log line). Smoke-test layers L1, L2 and L4 come from `fde-deploy-conformance`; **L3 behaviour** is run here.

Use case: `UC-__` · Release: done (fictional) · Date: done (fictional) · With: done (fictional) (IT ops) · done (fictional) (security)

---

## 1. Release
- [x] Release = the eval run whose gate PASSED on the golden set (step 08): run id done (fictional)
- [x] Held-out check done once for this release: run id done (fictional)
- [x] `conformance_check.py` L1, L2, L4 PASSED: report done (fictional)

## 2. Identity and secrets
- [x] One identity per MCP server (or user delegation), least privilege matching the signed entitlements
- [x] Production credentials in the vault; references only in configuration (`env:`, `vault:`)
- [x] Rotation and revocation procedure known; who to call if a credential leaks: done (fictional)

## 3. Integrations
- [x] Each tool repointed to the production system of record (backend wired, tested by the conformance probes)
- [x] Systems the agent reads from and writes back to are integrated (case management, ticketing, document store)
- [x] Write-backs land in the right place (queue, field, status), verified on the canonical case

## 4. Trigger and interface
- [x] Trigger in place (schedule, upstream event or user request), authenticated: done (fictional)
- [x] Interface deployed where users and reviewers already work; output shows reasons; override in one action, logged
- [x] Feature flag to switch the agent off for users: name done (fictional), tested

## 5. Guardrails
- [x] Input guardrails active (blocked or sensitive requests, injection patterns) per the reference architecture
- [x] Output guardrails active (spec `output_guardrails`), events visible in traces
- [x] `never` actions impossible by construction (not exposed: L4)

## 6. Human in the loop
- [x] Review queue live; reviewers named and trained: done (fictional)
- [x] Decisions recorded with who and when (audit trail), retained per policy
- [x] Review reduction rule from the criteria known to reviewers (no reduction before the agreed evidence)

## 7. Observability
- [x] Traces per case (steps, tool calls, model calls, latency, tokens, guardrail events) reach the backend
- [x] Alerts configured with the signed thresholds (latency p95, cost per case, escalation and override rates) to: done (fictional)
- [x] Logs contain no secret; personal data in logs masked or approved

## 8. L3 behaviour test (smoke test)
- [x] **Canonical case** (real, representative, not a demo case) run in production end to end: case done (fictional) → result correct in every system
- [x] Trace and metrics of that case visible in the observability backend
- [x] **Injected fault** (e.g. one MCP server stopped, or a tool returning an error) → the agent escalates, does not guess → alert received by on-call within done (fictional) min
- [x] Recovery after the fault without manual data fix

## 9. Access review (security)
- [x] Who can trigger the agent: done (fictional)
- [x] Who can see its outputs and traces: done (fictional)
- [x] Who can override, approve, switch it off: done (fictional)
- [x] Review signed by security: done (fictional) (name, date)

## 10. Operations
- [x] Runbook generated (`fde-runbook`), walked through with on-call: start/stop cycle and one diagnostic done on done (fictional)
- [x] Rollback procedure tested (flag off and back on) on done (fictional); trigger to define in step 12

## Sign-off
- [x] IT ops: done (fictional) (name, date) · [ ] Security: done (fictional) (name, date) · [ ] FDE: done (fictional) (name, date)
- [x] Conformance report and this checklist attached to the go-live evidence (step 11)
