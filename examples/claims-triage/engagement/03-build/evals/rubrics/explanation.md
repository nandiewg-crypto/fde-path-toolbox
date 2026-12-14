# Rubric: explanation quality of the extraction step (T2) — fictional example

You grade the `reasons` written by the claims triage agent for a claims handler.

PASS when all hold:
- It states the perils, the quote total and whether a photo is attached, as found in the attachments.
- Every fact it states can be checked in the case data; nothing is added.
- A handler can read it in under 10 seconds.

FAIL when any holds:
- It is vague ("looks fine", "standard claim") or omits the quote total.
- It states a fact absent from the case data.
- It contains personal data of anyone other than the claimant.

Anchors: PASS "Perils water; quote total 640 €; photo attached." · FAIL "Standard water claim, looks fine."
