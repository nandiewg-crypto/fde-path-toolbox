# Monthly agent review (60 minutes)

Owner: the agent owner (use case tech lead + SME lead). Attendees: business DRI, team leads, ops, risk (quarterly), FDE until handoff.

| # | Topic | Input | Decision expected |
|---|---|---|---|
| 1 | Health trend | Last 4 weekly `health-*.md` | Any action items still open? |
| 2 | Overrides | Top reasons, examples | Rule to add to the ARD / SOP, prompt or tool fix, or "agent right, training needed" |
| 3 | SOP sync | SOP change log vs `agent_sop_version` | Release needed? Date |
| 4 | Releases | Eval runs (gate, held-out), conformance | Approve or roll back staged releases; model upgrades planned |
| 5 | Incidents | Post-incident reviews | Actions owned and dated |
| 6 | Review ladder | QA accuracy, critical errors, weeks at level | Propose next level to risk and the DRI (step 12 conditions) |
| 7 | Cost and volume | Cost per case, volume trend | Budget, model or caching changes |
| 8 | Dataset | Candidate cases confirmed by SMEs | Next dataset version and changelog |
| 9 | Back to product and research | Recurring failure patterns, missing platform capabilities, reusable pieces | Feedback sent to the platform team / vendor; patterns added to the shared library |
| 10 | Handoff | `checklists/13-handoff-checklist.md` | Items closed this month |

Minutes: decisions and owners only, stored next to the runbook.
