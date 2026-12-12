# FDE Path & Toolbox (Codex and AGENTS.md tools)

Install the skills with `./install.sh --target codex` (copies to ~/.agents/skills) or copy `skills/*` into `.agents/skills/` of your project.

Method: `path/README.md`. Each step guide in `path/` says which tools to use. Engagement files live in `engagement/`.

| Step | Skill | Recommended model | When to use |
|---|---|---|---|
| 01 | `fde-agent-shaping` (`skills/fde-agent-shaping/SKILL.md`) | claude-opus-5-5 | Challenges whether an AI use case should be an agent at all (FDE step 01, Checkpoint 1). Interrogates the forward deployed engineer on every cheaper option (existing product, plain code, ML model, solver, single LLM call, fixed AI workflow) with the motivation for each, scores technical fit and business fit from sourced facts, recommends the simplest option that meets the need, computes the routing (Build, Delay, Redirect, Backlog) and produces a 3-slide exec summary for the business owner. |
| 01 | `fde-roadmap` (`skills/fde-roadmap/SKILL.md`) | claude-sonnet-5-5 | Builds the step 01 AI use-case roadmap as an interactive Kanban (FDE path, Prioritize phase). Columns Build, Delay, Redirect (quick wins) and Backlog; each card opens a pop-up with the use case name, description, scores and the reason for its status. Drafts a short, sourced status reason per use case, then renders a self-contained HTML page, published as an artifact on Claude. |

Rules for every skill: read-only on client systems; facts carry their source; deterministic results (scores, routes, statistics) come from the skill's scripts, never computed by hand.
