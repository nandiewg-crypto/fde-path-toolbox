# Sources

The path is a structured reading of three sources. Step guides paraphrase them; go to the originals for the exact wording.

| # | Source | What this repo takes from it |
|---|---|---|
| S1 | Abby Sticha, *How Anthropic's engineers turn ideas into AI agents*, Claude blog, "Notes from the Field", 7 Dec 2026. https://claude.com/blog/how-anthropics-engineers-turn-ideas-into-ai-agents | Backbone: 5 phases, 13 steps, checkpoints, the Agent Requirement Document (ARD), acceptance criteria, golden dataset, hillclimbing, shadow mode, go-live sign-off, rollout and maintenance practices |
| S2 | Muhammad Faisal Laiq, *Forward Deployed Engineer (FDE) in the AI Ecosystem* (preprint) | FDE definition, technical and client-facing competency framework, the Discovery → Prototype → Integration → Handoff lifecycle with its feedback loop, the handoff failure mode |
| S3 | W. Ding, J. Zhan, Y. Li, Q. Guo, *FDE-Bench: Evaluating LLM Agents for Deployment Environment Configuration*, arXiv:2609.27571, Sep 2026 | Four gated, programmatic check layers (build → readiness → behavior → conformance) reused in step 09; rejecting eval tasks that a do-nothing or stub submission passes, reused in step 07; evidence that an engineer directing an agent beats the agent alone |
| S4 | Anthropic, *Building effective agents* (2024) | Workflow vs agent patterns referenced in step 03 |
| S6 | Claude Hub, *Des idées aux agents IA : la méthode Anthropic*, https://www.claudehub.fr/veille/des-idees-aux-agents-ia-methode-anthropic/ | French terminology; reading of Redirect / Backlog and the quadrant labels of the technical × commercial grid |
| S7 | Anthropic Partners, *Claude FDE learning path* (Skilljar), https://anthropic-partners.skilljar.com/path/claude-fde | Training path for FDEs (platform, Claude Code, MCP, Agent Skills, Delivery Methodology, enterprise adoption); recommended onboarding |
| S8 | Shashikant (DevWithData), *What a Forward Deployed Engineer actually does*, applied AI career map, Dec 2026 (infographic, built from Palantir's engineering blog and OpenAI and Anthropic FDE job pages) | FDE vs solutions engineer vs ML engineer, competency families (build, ship, client, learn), one-deployment loop with first eval and feedback to product, three misconceptions, how to prepare → `docs/fde-role.md` |
| S9 | *Atlas AI FDE: complete architecture diagram* (shared diagram, author not stated) | Layers of a production RAG and agent system (guardrails in and out, ingestion, vector index, HITL approvals, observability), made vendor-neutral → `docs/reference-architecture.md` |
| S10 | *LLM Eval Metrics Map* (shared infographic, author not stated) | Metrics per layer (retrieval, generation, safety, agent behaviour, operations) with code / model / human graders; pick 4–6, score by layer, calibrate judges, report by slice → `docs/eval-metrics-map.md` |
| S5 | Agent Skills specification, https://agentskills.io/specification | Skill packaging format used for every skill |

## Mapping

| Step | S1 | S2 lifecycle stage | S3 |
|---|---|---|---|
| 01 Prioritize | Checkpoints 1–2, routing | Discovery (feasibility) | |
| 02 Discover | ARD, SME deep dives, baseline | Discovery | |
| 03 Architecture | Target-state workflow | Discovery → Prototype | |
| 04 Platform | MCP, runtime, hosting | Integration | |
| 05 Acceptance criteria | Locked bar, risk tiers | Discovery | |
| 06 Prototype | Demo-first prototype | Prototype | |
| 07 Evals | Golden dataset, graders | Prototype | Null-baseline gate |
| 08 Hillclimb | Hillclimb loop | Prototype | |
| 09 Prod environment | Smoke test | Integration | 4 gated layers |
| 10 Shadow mode | Live side-by-side grading | Integration (loop back to Discovery) | |
| 11 Go-live sign-off | Decision record | Integration → Handoff | |
| 12 Rollout | Phased rollout, rollback trigger | Handoff/Scale | |
| 13 Maintain | Owner, regression, drift | Handoff/Scale | Observability checks |
