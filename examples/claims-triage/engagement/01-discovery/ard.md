# Agent Requirement Document: Claims intake triage

| Field | Value |
|---|---|
| Use case ID | UC-01 |
| Version | 1.0 |
| Status | v1 reviewed |
| Business DRI | M. Durand, Head of Claims Operations |
| DRI review | M. Durand, 2026-12-18 |
| FDE | FDE team |
| Last updated | 2026-12-18 |

> Fictional example. Source tags: `[S01 12:40]` session and timestamp, `[SOP-v3 §2.1]` document and section.

## 1. Business problem
Twelve claims handlers spend a large share of their time on first-level triage of new property claims: about 18 minutes per claim [S01 26:10] for 4,120 claims per month [S02 07:45]. About 8% of claims are re-routed after a wrong first routing [S01 28:00], which adds cycle time for customers. The goal is to free handler time for complex claims and reduce misrouting. Step 01 routed this use case to Build (priority 2.61).

## 2. Current-state workflow
### 2.1 Steps
| # | Actor | Input | Action | Output | System | Source |
|---|---|---|---|---|---|---|
| W1 | Claims handler | New claim in queue (form, photos or PDF quote) | Opens the claim | Claim to assess | Claims system | [S01 01:10] |
| W2 | Claims handler | Claim | Checks the policy was active on the event date | Coverage status | Policy admin | [S01 03:10] |
| W3 | Claims handler | Description and attachments | Identifies the peril | Peril type | Claims system | [S01 05:40] |
| W4 | Claims handler | Amount, photos, peril | Routes to fast-track or adjuster | Routing decision | Claims system | [S01 08:45] |

### 2.2 Decision rules
| Rule | Condition | Source |
|---|---|---|
| Fast-track below 1,000 € with photos, otherwise adjuster (threshold settled by DRI on 2026-12-19) | amount < 1000 and photos | [S01 08:45], [S02 09:10] |
| Multi-peril claims always go to an adjuster | more than one peril | [S01 12:00] |

### 2.3 Exceptions and escalations
| Case | Handling | Frequency | Source |
|---|---|---|---|
| Water damage declared more than 30 days after the event | Adjuster with late-declaration flag | about 1 in 20 water claims | [S01 15:20] |

### 2.4 Tacit knowledge
| What experts do | Why it matters | Source |
|---|---|---|
| Check whether the same address claimed in the last 12 months | Undocumented fraud signal | [S01 21:05] |

### 2.5 Divergences between SOP and practice
| Topic | SOP says | Practice | Source |
|---|---|---|---|
| Photo requirement | Photos mandatory above 500 € | Accepted without photos up to 1,500 € for long-standing customers | [S01 09:30 vs SOP-v3 §2.1] |

### 2.6 Systems
| System | Used for | Access | Owner | Source |
|---|---|---|---|---|
| Claims system | Claim record, queue, routing | REST API read; no write API | IT claims platform team | [S02 04:00] |
| Policy admin | Policy status and coverage | SOAP API read | Policy admin team | [S02 11:30] |
| Document store | Photos and PDF quotes | Read with service account | IT claims platform team | [S02 16:20] |

## 3. Proposed scope
**In scope:** first-level triage of new property claims: coverage check, peril identification, routing recommendation, data extraction from PDF quotes.
**Out of scope:** payment decisions, adjuster work, customer communication.
**Dependent workflows:** weekly fraud review uses the late-declaration flag; the claims dashboard reports routing volumes.

## 4. Guardrails and human review
Handlers confirm every routing recommendation during the pilot; fraud signals always go to a human. The agent never pays, closes or rejects a claim. To be refined in step 05.

## 5. Evaluation and success criteria
### 5.1 Baseline (current process)
| Metric | Value | Period | How measured | Source |
|---|---|---|---|---|
| Volume | 4,120 claims per month | Nov 2026 | claims system logs | [S02 07:45] |
| Cycle time (first-level triage) | ≈18 min per claim | Nov 2026 | estimate (handlers) | [S01 26:10] |
| Error rate (re-routing) | ≈8% | Nov 2026 | estimate (escalation lead) | [S01 28:00] |
| Quality | to be measured on a sample of 200 claims | Dec 2026 | SME review | [S01 28:00] |

### 5.2 Success criteria (draft, locked in step 05)
Halve triage time per claim and keep re-routing at or below the current rate; critical errors: fast-tracking a claim with a fraud signal, routing an uncovered claim to payment.

## 6. Security and governance
Personal data of policyholders (name, address, photos). Data stays in the EU region. Read access needed on the claims system, policy admin and document store; security review requested (ticket SEC-311), started 2026-12-14. Audit log of every recommendation required by compliance.

## 7. Roles, risks and timeline
### 7.1 Roles
| Role | Who | Commitment |
|---|---|---|
| Executive sponsor | COO | Monthly steering |
| Business DRI | M. Durand, Head of Claims Operations | Weekly |
| SMEs | Senior claims handler, escalation lead | 2 h per week |
| Connector engineer | IT claims platform team | 2 days per week |
| Agent owner (post go-live) | Claims operations | To confirm |
| Agent steward | Escalation lead | To confirm |

### 7.2 Risks
| Risk | Impact | Mitigation | Owner |
|---|---|---|---|
| No write API on the claims system | Agent cannot route by itself | Recommendation shown in the UI; handler confirms | IT claims platform team |
| Fast-track threshold disputed | Wrong rule in the agent | DRI settles before step 03 | Business DRI |
| Undocumented fraud check | Fraud slips through fast-track | Add the address check as an explicit rule | Escalation lead |

### 7.3 Timeline
Architecture (step 03) and platform design (step 04) in January; acceptance criteria signed (step 05) by 2027-01-29.

## Contradictions to settle
| Topic | Version A (source) | Version B (source) | Owner | Due | Resolution |
|---|---|---|---|---|---|
| Fast-track threshold | 1,500 € [S01 08:45] | 1,000 € since October policy update [S02 09:10] | Business DRI | 2026-12-19 | 1,000 € confirmed by DRI on 2026-12-19 |

## Open questions
| # | Question | Owner | Due | Status |
|---|---|---|---|---|
| 1 | Confirm triage time and re-routing rate with claims system logs | Claims operations analyst | 2026-12-22 | open |
| 2 | Is the fraud flag history exposed by the claims API? | IT claims platform team | 2026-12-19 | open |
| 3 | Can routing be written back through an API, or only through the UI? | IT claims platform team | 2026-12-22 | open |

## Change log
| Date | Version | Change | Trigger |
|---|---|---|---|
| 2026-12-15 | 0.1 | ARD opened from triage | Step 01 |
| 2026-12-17 | 0.2 | Workflow, systems and baseline from S01, S02 | Sessions S01, S02 |
| 2026-12-18 | 1.0 | Reviewed by business DRI | DRI review |
| 2026-12-19 | 1.1 | Fast-track threshold settled at 1,000 € | DRI decision |
