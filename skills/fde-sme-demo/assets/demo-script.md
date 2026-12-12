# SME demo script (60 minutes)

**Attendees:** 2–3 SMEs (one senior, one recent joiner), the escalation lead, the business DRI (optional). **Goal:** find what is wrong, not collect approval.

## 0. Frame (5 min)
- "This is a prototype on test data. It does not touch your systems." Show the not-yet-production banner of the run summary.
- "We need you to find mistakes. Every 'I would have done it differently' is gold."
- Explain the fields you will capture: verdict (ok, partial, wrong, missing), what you would have done, why.

## 1. Standard case (10 min)
Walk through one standard case end to end: what came in, which tools were called by which step, what the rules decided (code), what the agent wrote and its reasons, where the handler confirms. Ask: "is anything missing that you would check?"

## 2. Exceptions and hard cases (25 min)
For each case of the demo plan:
1. Show the input first. Ask the SMEs what they would do **before** showing the agent's output (avoid anchoring).
2. Show the trace (Markdown) step by step. Ask "where would you disagree?"
3. Capture one row per reaction in `feedback.csv`: verdict, what the SME expected, the rationale in their words, and whether the rule exists in the ARD.

## 3. Critical-error-prone cases (10 min)
Show the cases where a critical error could occur. Ask risk-minded questions: "what if the photo were missing?", "what if the address had a claim 13 months ago?". New edge cases go to the pool for step 07.

## 4. Close (10 min)
- Read back the top 3 findings and the proposed ARD updates; ask who confirms each.
- Agree the next demo date (after fixes).
- Thank participants and say what will change thanks to them.

## Do / don't
- Do show reasons and tool calls, not only answers: that is where SMEs spot gaps.
- Do ask "what's wrong?", never "do you like it?".
- Don't fix live, don't argue with an SME's judgment, don't promise dates for production.
