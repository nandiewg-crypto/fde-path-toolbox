# Step 01 · Readiness checklist (Checkpoint 2: is it ready to build?)

Use this checklist once per use case that passed agent-shaping (Checkpoint 1). Fill it **with** the business owner and the IT lead; each line needs evidence, not intent. "We'll get access" is not access.

**How to score.** For each block, give a readiness score from 0 to 3 and copy it into `engagement/00-intake/use-cases.yaml` under `readiness:`.
`0` blocked, no path · `1` path known but not started · `2` in progress with a date · `3` done and evidenced.
Each item must be **in place or on a firm date** before a dedicated team is assigned (score 2 = firm date, 3 = in place).
**Any block ≤ 1 means not ready**: an agent-shaped use case goes to Delay, a non-agent-shaped one to Backlog (computed by `fde-agent-shaping/scripts/score_and_route.py`).

Use case: `UC-__` · Date: ____ · Filled with: ____

---

## 1. Systems → `readiness.systems`
- [ ] Every system the agent must read or act on is listed (name, owner, environment)
- [ ] Each system has an access path: API, database, export, or existing connector (MCP)
- [ ] Credentials and network paths confirmed
- [ ] Write actions (if any) are identified and supported by the system
- [ ] A **production-like test environment** exists for build and evals
- [ ] System owners know about the project

Evidence / links: ____ · Score: __/3

## 2. Process and business knowledge → `readiness.process_knowledge`
- [ ] An SOP or process description exists (link), or SMEs can state the rules
- [ ] Decision logic is documented; exceptions and escalations are known
- [ ] The **edge cases experts handle by instinct** have been surfaced (ask: "what do new joiners get wrong?")
- [ ] Observed practice has been compared with the documented process (or a session is planned)
- [ ] Business objective and value hypothesis are written down

Evidence / links: ____ · Score: __/3

## 3. Data access → `readiness.data_access`
- [ ] **Read access to live production data**, ideally with snapshot capability
- [ ] Historical cases are available for evals (period, volume, location)
- [ ] Data owner identified and has agreed in principle
- [ ] Data classification known (personal data, confidential, regulated)
- [ ] Handling path agreed or requested (masking, residency, retention)

Evidence / links: ____ · Score: __/3

## 4. People → `readiness.people`
- [ ] **Executive sponsor** named: ____
- [ ] **Business DRI** named (accountable for the outcome, settles disputed cases, decides scope changes): ____
- [ ] **Agent owner** named (accountable for the agent in production, after go-live): ____
- [ ] **Agent steward** named (day-to-day quality: reviews traces, overrides, SOP changes): ____
- [ ] **SMEs** committed with weekly review time (≥ 2 h/week): ____
- [ ] **Engineer for connectors** (MCP / integrations) assigned: ____
- [ ] **Human-in-the-loop** defined: which decisions a human reviews or approves, and who
- [ ] **Human guardrails for observability**: who watches the agent's metrics and alerts, and who can stop it
- [ ] Teams affected are identified and **ready to change how they work** (for step 12 change management)

Evidence / names: ____ · Score: __/3

## 5. Security → `readiness.security`
- [ ] Security and compliance review path known (who, form, lead time) and **started early enough to run alongside the build**
- [ ] Identity and access approach identified (service identity, user delegation, IAM roles)
- [ ] Data residency and hosting constraints known
- [ ] Model and vendor usage allowed by policy for this data class
- [ ] Logging and audit-trail requirements known

Evidence / links: ____ · Score: __/3

## 6. Measurability (metrics and evals) → `readiness.measurability`
- [ ] Baseline metrics available or measurable: volume, cycle time, error rate, quality
- [ ] Ground truth exists for past cases (decisions, outcomes) or SMEs can grade
- [ ] "Good output" can be defined with a rubric
- [ ] Critical errors (unacceptable mistakes) can be listed by risk/compliance
- [ ] Business KPI the agent should move is agreed with the owner

Evidence / links: ____ · Score: __/3

---

## Access requests tracker (Step 01 goal: requests started)

| System / data | Requested from | Date filed | Ticket / link | Expected date | Status |
|---|---|---|---|---|---|
| | | | | | not started / filed / granted |

Copy filed requests into `use-cases.yaml → access_requests` so the roadmap shows them.

## Step 01 goal check
- [ ] At least one use case routed **Build**
- [ ] Its **business DRI** is named
- [ ] Its **access requests are filed** (status filed or granted)
