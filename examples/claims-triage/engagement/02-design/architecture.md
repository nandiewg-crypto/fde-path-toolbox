# Architecture: UC-01 Claims intake triage

**Trigger:** New property claim enters the claims queue  
**Pattern:** `routing`: Claims split into distinct paths (fast-track, adjuster, fraud review) by rules once the documents are read; the reading needs a model, the routing does not.

Simpler patterns rejected:
- `single_call`: Needs policy lookup, document reading and several checks across 3 systems
- `prompt_chain`: Paths differ by peril, amount and fraud signals; a single fixed chain would treat all claims alike

## Current vs target

| Current (ARD) | Today | → Target | Owner |
|---|---|---|---|
| W1 | Claims handler: Opens the claim | T1 | code |
| W2 | Claims handler: Checks the policy was active on the event date | T1 | code |
| W3 | Claims handler: Identifies the peril | T2 | agent |
| W4 | Claims handler: Routes to fast-track or adjuster | T3, T5 | code, human_review |

## Target steps

| ID | Step | Owner | Tools | Model role | Escalation / review |
|---|---|---|---|---|---|
| T1 | Fetch claim and check coverage | code | claims.get_claim_for_triage, policy.check_coverage | — | — |
| T2 | Read description and attachments | agent | documents.get_claim_attachments | extractor | → Claims handler when attachment unreadable or confidence low |
| T3 | Apply routing rules | code | claims.find_prior_claims_at_address | — | — |
| T4 | Check quote consistency | agent | documents.get_claim_attachments | judge | → Fraud review team when quote inconsistent with damage described |
| T5 | Handler confirms routing | human_review | — | — | review by Claims handler (every claim during the pilot) |

## Diagram

```mermaid
flowchart TD
  start(["New property claim enters the claims queue"])
  start --> T1
  T1["T1 · Fetch claim and check coverage<br/><i>code</i>"]:::code
  T1 --> T2
  T2["T2 · Read description and attachments<br/><i>agent</i>"]:::agent
  T2 --> T3
  T2 -. "attachment unreadable or confidence low" .-> esc_T2(["Claims handler"]):::human
  T3["T3 · Apply routing rules<br/><i>code</i>"]:::code
  T3 --> T4
  T4["T4 · Check quote consistency<br/><i>agent</i>"]:::agent
  T4 --> T5
  T4 -. "quote inconsistent with damage described" .-> esc_T4(["Fraud review team"]):::human
  T5["T5 · Handler confirms routing<br/><i>human_review</i>"]:::human_review
  T5 --> finish
  finish(["End"])
  classDef code fill:#e8eef6,stroke:#1f3a5f
  classDef agent fill:#e7f4ea,stroke:#2e7d32
  classDef human_review fill:#fff4e0,stroke:#b26a00
  classDef human fill:#f1f1f1,stroke:#6b7280
```

## Coverage check
Owners: human_review 1 · agent 2 · human 0 · code 2

**Gate 03 (design coverage): PASSED**
