# FDE Path & Toolbox (Codex and AGENTS.md tools)

Install the skills with `./install.sh --target codex` (copies to ~/.agents/skills) or copy `skills/*` into `.agents/skills/` of your project.

Method: `path/README.md`. Each step guide in `path/` says which tools to use. Engagement files live in `engagement/`.

| Step | Skill | Recommended model | When to use |
|---|---|---|---|
| 01 | `fde-agent-shaping` (`skills/fde-agent-shaping/SKILL.md`) | claude-opus-5-5 | Challenges whether an AI use case should be an agent at all (FDE step 01, Checkpoint 1). Interrogates the forward deployed engineer on every cheaper option (existing product, plain code, ML model, solver, single LLM call, fixed AI workflow) with the motivation for each, scores technical fit and business fit from sourced facts, recommends the simplest option that meets the need, computes the routing (Build, Delay, Redirect, Backlog) and produces a 3-slide exec summary for the business owner. |
| 01 | `fde-roadmap` (`skills/fde-roadmap/SKILL.md`) | claude-sonnet-5-5 | Builds the step 01 AI use-case roadmap as an interactive Kanban (FDE path, Prioritize phase). Columns Build, Delay, Redirect (quick wins) and Backlog; each card opens a pop-up with the use case name, description, scores and the reason for its status. Drafts a short, sourced status reason per use case, then renders a self-contained HTML page, published as an artifact on Claude. |
| 02 | `fde-ard-writer` (`skills/fde-ard-writer/SKILL.md`) | claude-sonnet-5-5 | Writes and maintains the Agent Requirement Document (ARD) for an enterprise AI agent (FDE step 02, Discover). Extracts sourced findings from recorded SME and engineer sessions and SOPs (workflow steps, decision rules, exceptions, tacit knowledge, divergences from the SOP, systems, baseline metrics, contradictions, open questions), consolidates them across sessions, fills the 7-section ARD with its baseline, and checks the step 02 exit gate. |
| 02 | `fde-intent-note` (`skills/fde-intent-note/SKILL.md`) | claude-sonnet-5-5 | Writes the one-page Deployment Intent Note for executive sponsors (FDE step 02, Discover), from the Agent Requirement Document reviewed by the business DRI and the findings extracted from recorded discovery sessions. Covers the problem with its baseline cost, what will be deployed and what stays human, scope, who is affected, success measure, top risks and the decision expected, then checks that every figure is traceable. |

Rules for every skill: read-only on client systems; facts carry their source; deterministic results (scores, routes, statistics) come from the skill's scripts, never computed by hand.
