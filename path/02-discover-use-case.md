# Phase 2 · Discover & design: Step 02 · Discover the use case

## Why
The real process is rarely the documented one. Knowledge is outdated, undocumented, or held by experts with no time to share it, and risks found late (the week before go-live) are the most expensive (S1). Discovery captures how the work is actually done today, including what nobody wrote down, and sets the baseline every later claim will be measured against.

## Goals of the step
- **Agent Requirement Document (ARD) started on day one**, v1 reviewed by the business DRI
- **Baseline metrics recorded**: volume, cycle time, error rate, quality, each with source and period
- **Every open question owned and dated**
- **Deployment Intent Note** shared with sponsors once the ARD v1 is reviewed

## What the FDE does
1. **Open the ARD on day one** and keep it living. Seven sections (S1): business problem · current-state workflow · proposed scope · guardrails and human review · evaluation and success criteria · security and governance · roles, risks and timeline. → `fde-ard-writer`
2. **Run deep-dive sessions** with SMEs and engineers and **observe the workflow end to end** on real cases (best practices below).
3. **Record sessions (with consent) and extract**: the model turns each transcript or SOP into sourced workflow steps, decision rules, exceptions, tacit knowledge, pain points, systems, metrics, contradictions and open questions. → `fde-ard-writer`
4. **Record the baseline** in the ARD (section 5): without it, "the agent is better" cannot be proven.
5. **Play back the current state** to SMEs in writing; log every correction.
6. **Get the ARD v1 reviewed by the business DRI**, then **write the Deployment Intent Note**: one page for sponsors on the problem, scope, who is affected, the success measure against baseline, top risks and the decision expected. → `fde-intent-note`

## Running deep-dive sessions: best practices

### Before the session
- **Read first**: SOP, process maps, past incidents, 5–10 real cases. Arrive with hypotheses, not a blank page.
- **Invite the right mix** (3–5 people max per session): one experienced SME, one recent joiner (they know what is hard to learn), the person who handles escalations, and separately the engineer who owns each source system.
- **Book the cases, not just the people**: ask each SME to bring 3 recent cases, including one that went wrong.
- **Ask consent to record** in the invitation: what the recording is used for, who sees it, when it is deleted. No consent, no recording: take notes instead.
- **Send a 5-line agenda**: goal, what you will observe, what you need from them, duration (60–90 min), follow-up.

### SME sessions (how the work is done)
- **Observe, don't interview**: "show me the last case you handled, step by step, on your screen" beats "describe your process". Ask them to think aloud.
- **Follow one case end to end** before generalizing: inputs, systems opened, checks done, decision, output, who receives it.
- **Hunt for exceptions**: "when does this go wrong?", "what do you escalate, to whom?", "what do new joiners get wrong?", "what do you check that the SOP doesn't say?"
- **Surface tacit knowledge**: every "usually", "it depends", "you just know" is a rule nobody wrote down. Ask "how do you know?" until you reach a criterion.
- **Quantify while you are there**: how many per day, how long per case, how often the exception happens, what an error costs.
- **Separate facts from opinions**: note who said what; a strong opinion from one person is a hypothesis to check with another.
- **Never resolve a disagreement in the room**: record both versions and escalate to the business DRI, who settles disputed cases.

### Engineer sessions (how the systems work)
- **Walk the data path**: for each system, what data exists, how it is accessed (API, database, export), who owns it, rate limits, environments, credentials.
- **Ask about failure modes**: downtime, latency, data quality issues, fields nobody trusts.
- **Identify write actions** and their controls (approvals, audit trail) early: they drive security and entitlements later.
- **Confirm the production-like test environment** and snapshot capability for evals.

### After the session (within 24 hours)
- Run the extraction on the transcript, then **play back the current-state workflow in writing** to the SMEs; ask them to correct, not to approve.
- Update the ARD and the open-questions log; give every question an owner and a date.
- Tell participants what changed thanks to them: it keeps SMEs engaged for the next 11 steps.

## Running it with the client
- Get **2 hours per week of SME time** committed for the whole engagement, not only discovery.
- Keep **access requests and the security review running in parallel**; never wait for a finished ARD.
- Distinguish the **business DRI** (accountable, settles disputes) from the **SMEs** (knowledgeable).
- Use roles, not names, in shared documents; transcripts stay in the client's storage.

## Deliverables
| Deliverable | File | Tool |
|---|---|---|
| Session extractions (one per session or document) | `engagement/01-discovery/extractions/<session>.yaml` | fde-ard-writer |
| Consolidated findings | `engagement/01-discovery/findings.md` | fde-ard-writer |
| Agent Requirement Document (living) | `engagement/01-discovery/ard.md` (+ Doc on Claude) | fde-ard-writer |
| Deployment Intent Note | `engagement/01-discovery/intent-note.md` (+ Doc on Claude) | fde-intent-note |

## Exit gate
`ard_check.py` passes: ARD v1 **reviewed by the business DRI** (name and date recorded), **baseline** recorded with sources, sections 1–3 and 6 complete, every open question **owned and dated**, every contradiction escalated to an owner. The intent note is written only after this gate.

## Pitfalls
- **Taking the SOP as the truth** instead of comparing it with observed practice; log every divergence.
- **Interview-only discovery**: people describe the ideal process, not the real one. Observe real cases.
- **Missing the edge cases experts handle by instinct**: they are where agents fail first.
- **Resolving contradictions yourself**: escalate to the business DRI; your arbitration will be challenged at go-live.
- **No baseline**: improvement becomes unprovable and the go-live decision turns into opinion.
- **Waiting for a finished ARD** before starting access requests and the security review.
- **Discovering risks late**: security, data residency or a dependent workflow found in the last week stops the project.
- **Recording without consent**, or circulating transcripts with names: it destroys trust with the teams you need.
- **Writing the intent note before the DRI has reviewed the ARD**: sponsors read a version the business does not stand behind.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-ard-writer`](../skills/fde-ard-writer/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Extract sourced findings from transcripts and SOPs; consolidate; write and maintain the 7-section ARD with baseline; check the exit gate |
| [`fde-intent-note`](../skills/fde-intent-note/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Write the one-page Deployment Intent Note from the reviewed ARD and the extractions; check that every figure is traceable |

Connectors (read-only): meeting transcripts (Claude Meetings, Teams, Zoom, Google Meet), knowledge base for SOPs (Confluence, Notion, SharePoint), case or ticketing system for real cases, BI for baseline figures.
