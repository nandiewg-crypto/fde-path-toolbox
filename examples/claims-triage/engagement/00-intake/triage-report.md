# Use-case triage report (FDE step 01)

**Summary:** Build: 1 · Delay: 1 · Redirect: 2 · Backlog: 1

| ID | Use case | Owner | Status | Priority | Technical | Business | Readiness |
|---|---|---|---|---|---|---|---|
| UC-01 | Claims intake triage | Head of Claims Operations | **Build** | 2.61 | 2.8 | 2.6 | 2.5 |
| UC-03 | Subrogation recovery assistant | Recovery team manager | **Delay** | 2.14 | 2.2 | 2.4 | 1.67 |
| UC-02 | Policy renewal reminders | CRM lead | **Redirect** | 2.45 | 2.0 | 2.4 | 2.83 |
| UC-04 | HR policy Q&A | HR operations | **Redirect** | 1.96 | 1.8 | 1.6 | 2.67 |
| UC-05 | Broker email summarization | Broker relations | **Backlog** | 1.56 | 1.8 | 1.4 | 1.67 |

## Rationale
### UC-01 Claims intake triage: Build
- Agent-shaped and valuable, ready to build.
- Recommended option: **agent**. Hybrid: rules pre-filter the 30% simple claims, an agent handles the rest with handler review on fraud signals.
### UC-02 Policy renewal reminders: Redirect
- Cheaper option fits: plain_code (quick win).
- Recommended option: **plain_code**. Configure a scheduled campaign in the CRM.
### UC-03 Subrogation recovery assistant: Delay
- Agent-shaped and valuable, but blocked.
- Blocker: systems 1/3: Recovery tool has no API; vendor export planned for Q2
- Blocker: data access 1/3: Historical letters are scanned PDFs, no export yet
- Recommended option: **agent**. Agent for identification, fixed workflow for letters, once data is accessible.
### UC-04 HR policy Q&A: Redirect
- Cheaper option fits: existing_product (quick win).
- Recommended option: **existing_product**. Load the leave policies into the existing intranet assistant.
### UC-05 Broker email summarization: Backlog
- Business fit too low for now (1.4/3).

## Step 01 goal: at least one Build with a named business DRI and access requests started
- UC-01: DRI ✅ M. Durand, Head of Claims Operations · access requests ✅ started

**Gate 01: PASSED**
