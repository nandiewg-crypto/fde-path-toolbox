# Discovery findings (FDE step 02)

2 sources · workflow steps: 4 · decision rules: 2 · exceptions: 1 · tacit knowledge: 1 · pain points: 1 · systems: 3 · metrics: 4 · divergences from sop: 1 · contradictions: 1 · open questions: 3

## Sources
| ID | Date | Type | Title | Participants |
|---|---|---|---|---|
| S01 | 2026-12-15 | sme | Claims handlers deep dive | Senior claims handler, Claims handler (6 months), Escalation lead |
| S02 | 2026-12-16 | engineer | Claims and policy systems walkthrough | Claims platform engineer, Policy admin engineer |

## Current-state workflow
| ID | Actor | Input | Action | Output | System | Source |
|---|---|---|---|---|---|---|
| W1 | Claims handler | New claim in queue (form, photos or PDF quote) | Opens the claim | Claim to assess | Claims system | S01 01:10 |
| W2 | Claims handler | Claim | Checks the policy was active on the event date | Coverage status | Policy admin | S01 03:10 |
| W3 | Claims handler | Description and attachments | Identifies the peril (water, fire, theft, storm) | Peril type | Claims system | S01 05:40 |
| W4 | Claims handler | Amount, photos, peril | Routes to fast-track or adjuster | Routing decision | Claims system | S01 08:45 |

## Decision rules
| Rule | Condition | Source |
|---|---|---|
| Under 1,500 € with photos → fast-track; otherwise adjuster | amount < 1500 and photos | S01 08:45 |
| Multi-peril claims always go to an adjuster | more than one peril | S01 12:00 |

## Exceptions
| Case | Handling | Frequency | Source |
|---|---|---|---|
| Water damage declared more than 30 days after the event | Adjuster with late-declaration flag | about 1 in 20 water claims | S01 15:20 |

## Tacit knowledge
| Statement | Why it matters | Source |
|---|---|---|
| Handlers check whether the same address claimed in the last 12 months | Undocumented fraud signal | S01 21:05 |

## Divergences from SOP
| Topic | SOP says | Practice | Source |
|---|---|---|---|
| Photo requirement | Photos mandatory above 500 € | Accepted without photos up to 1,500 € for long-standing customers | S01 09:30 vs SOP-v3 §2.1 |

## Pain points
| Pain | Metric | Source |
|---|---|---|
| Re-keying data from the PDF quote into the claims system | ≈6 min per claim | S01 25:30 |

## Systems
| System | Used for | Access | Owner | Source |
|---|---|---|---|---|
| Claims system | Claim record, queue, routing | REST API read; no write API (routing via UI) | IT claims platform team | S02 04:00 |
| Policy admin | Policy status and coverage | SOAP API read | Policy admin team | S02 11:30 |
| Document store | Photos and PDF quotes | S3-compatible, read with service account | IT claims platform team | S02 16:20 |

## Baseline candidates (metrics)
| Metric | Value | Period | How measured | Source |
|---|---|---|---|---|
| First-level triage time | ≈18 min per claim | Nov 2026 | estimate (handlers) | S01 26:10 |
| Volume | ≈4,000 claims per month | Nov 2026 | estimate (handlers) | S01 26:10 |
| Re-routing rate | ≈8% | Nov 2026 | estimate (escalation lead) | S01 28:00 |
| Volume | 4,120 claims per month | Nov 2026 | claims system logs | S02 07:45 |

## Contradictions (to settle by owner)
| Topic | Version A | Version B | Owner | Due |
|---|---|---|---|---|
| Fast-track threshold | 1,500 € [S01 08:45] | 1,000 € since the October policy update [S02 09:10] | Business DRI | 2026-12-19 |

## Open questions
| Question | Owner | Due | From |
|---|---|---|---|
| Confirm volume, triage time and re-routing rate with claims system logs | Claims operations analyst | 2026-12-22 | S01 |
| Is the fraud flag history exposed by the claims API? | IT claims platform team | 2026-12-19 | S02 |
| Can routing be written back through an API, or only through the UI? | IT claims platform team | 2026-12-22 | S02 |

## Candidate contradictions detected across sessions
- Metric 'volume' differs: ≈4,000 claims per month [S01 26:10]; 4,120 claims per month [S02 07:45]

## Validation issues
- ✅ None
