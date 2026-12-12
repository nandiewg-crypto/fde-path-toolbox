# Running the criteria session with risk, compliance and the business

90 minutes, with the business DRI, the sponsor (or delegate), risk, compliance, and one senior SME. Send the target state (step 03) and the tool entitlements (step 04) beforehand.

## 1. Risk tiers (20 min)
- "Which outputs of the agent could cost money, break a rule or hurt a customer if wrong?" → tier 1.
- "Which are costly but caught later or reversible?" → tier 2.
- "Which are cheap and easily corrected?" → tier 3.
Anchor each tier with 2–3 real examples from the ARD.

## 2. Critical errors (25 min)
- "What result would make you say no to go-live, even once?"
- "What must the agent never do, whatever the instruction?" (cross-check with `never` entitlements)
- "Which mistake would end up in front of a regulator, an auditor or the press?"
For each: how it is **detected** (code check or human review; never an LLM judge alone), who confirms it, allowed count (usually 0).

## 3. Targets (20 min)
- Start from the human baseline (ARD §5.1), measured with the **same rubric** as the agent.
- Set targets per tier, not one blended accuracy. "At least as good as the current process" is a valid target if the baseline is measured.
- Numbers set before real data are provisional: one recalibration is allowed after the first eval run, recorded and re-signed.

## 4. Human review and reduction (15 min)
- Where does a human approve, and who? (from the target state)
- What evidence allows reducing review (weeks of shadow, error counts, override rate)? Agree it now, not under go-live pressure.

## 5. Decision owner and sign-off (10 min)
- One named go-live decision owner.
- Who signs the criteria; target date for signatures.

## Anchors for targets
| Tier | Typical target logic |
|---|---|
| 1 | ≥ human baseline on the same rubric, with 0 critical errors and human review kept at first |
| 2 | ≥ human baseline, errors caught downstream |
| 3 | Efficiency-driven; accuracy floor agreed with the business |
