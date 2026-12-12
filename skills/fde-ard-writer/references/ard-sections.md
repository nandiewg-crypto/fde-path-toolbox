# ARD: what good looks like, section by section

| § | Section | Filled from | Good when |
|---|---|---|---|
| 1 | Business problem | step 01 triage + sponsor/DRI | Problem stated in business terms with a number (cost, time, risk); "why now" explicit |
| 2 | Current-state workflow | extractions (steps, rules, exceptions, tacit knowledge, divergences, systems) | An SME recognizes their work and can't find a missing step; every row has a source |
| 3 | Proposed scope | FDE + DRI | In/out explicit; dependent workflows named (who consumes the output today) |
| 4 | Guardrails and human review | SMEs, risk | Review points and forbidden actions listed; refined in step 05 |
| 5 | Evaluation and success criteria | extractions (metrics) + BI | Baseline for volume, cycle time, error rate, quality with period and method; estimates flagged |
| 6 | Security and governance | security, IT, data owners | Data classes, residency, access per system, review status with a link |
| 7 | Roles, risks, timeline | step 01 checklist + DRI | Every role named; risks have owners; milestones dated |

## Gate (checked by scripts/ard_check.py)
- `DRI review` filled with a name and a date
- Sections 1, 2, 3 and 6 contain no `TODO`
- Baseline table (§5.1) has at least one row with a value and a source; estimates are allowed but flagged
- Every open question and every contradiction has an owner and a due date
- Section 2 rows carry source tags

## Writing rules
- Plain language; tables over prose for workflow and baseline.
- Do not move findings between sections to make the document look complete.
- Each update adds a change-log row with the trigger (session, decision, correction).
