# The FDE role: what you are accountable for

## Definition

A Forward Deployed Engineer works inside one client's environment, with authority to change the product rather than only configure it, to close the gap between a general AI platform and that client's real workflow, under open technical and organizational ambiguity (S2). The deliverable is a running system the client can operate, not a recommendation deck.

What separates the FDE from neighbouring roles is mostly **ambiguity tolerance**: at the start you often do not know whether the problem is solvable with the current product. Finding that out is the job.

| | FDE | Solutions architect | Sales engineer | Software engineer |
|---|---|---|---|---|
| Output | Working integration in the client stack | Design recommendation | Demo for a deal | Shipped product feature |
| Client contact | Continuous, embedded | Advisory | Time-boxed to the deal | Rare |
| Ambiguity | Undefined problem and solution | Defined ask | Defined deal | Scoped tickets |

## Competencies the path trains

**Technical** (by frequency of use, S2)
1. *Integration engineering*: building against undocumented client systems, legacy data, internal APIs → steps 04, 09.
2. *Applied AI reliability*: prompts and context that survive malformed inputs, retrieval that degrades silently on real documents, agent evaluation outside the model's original test conditions → steps 06–08, 10, 13.
3. *Rapid prototyping that a later team can extend* → step 06. The tension between speed and durable code is real: re-scope prototype code explicitly before handoff instead of calling it production-ready.

**Client-facing and organizational**
1. *Discovery facilitation*: getting the real operational problem out of people who have not articulated it → step 02.
2. *Stakeholder navigation*: knowing who can approve a scope change and who only has opinions → steps 01, 05, 11.
3. *Expectation management under uncertainty*: explaining why a model is inconsistent on the client's data without overpromising a fix date → steps 08, 10.
4. *Dual accountability*: to your engineering org for quality, to the client for delivery. When they conflict, escalate explicitly. Never ship the shortcut silently.

## The loop nobody budgets

The lifecycle is Discovery → Prototype → Integration → Handoff, but integration regularly reveals that the stated workflow differs from the real one and sends you back to discovery (S2). Plan for it:

- Keep the ARD (step 02) a living document; log every scope change with its trigger.
- Reserve 20–30% of the timeline for at least one loop back.
- Treat shadow-mode findings (step 10) as discovery input, not as bugs only.

## The handoff problem

Clients often lack the people to maintain what the FDE built, and the vendor ends up holding unbudgeted maintenance (S2). Step 13 makes ownership a go-live condition: named owner, runbooks, eval suite, rollback procedure, and a handoff checklist signed by the receiving team.

## Working with agents as an FDE

In FDE-Bench, one engineer directing an agent resolved 92% of a 25-task subset versus 72% for the agent alone (S3). The toolbox follows that model: skills draft and compute, the FDE directs and decides.
