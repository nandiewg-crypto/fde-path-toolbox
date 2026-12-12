# The skill harness: connectors, knowledge, instructions

A skill is only as good as what it can read. Every skill in this repo declares its harness in `references/harness.md` with three parts.

## 1. Connectors (MCP)

What the skill reads from (and, rarely, drafts into). Connectors are **declared, not bundled**: each client has its own stack, so the skill names the *role* of a source and lists typical implementations.

| Role | Typical connectors |
|---|---|
| Work tracking | Jira, Linear, Azure DevOps, GitHub Issues |
| Knowledge base / SOPs | Confluence, Notion, SharePoint, Google Drive |
| Conversations | Slack, Teams, meeting transcripts |
| Source systems the agent will use | Client APIs, databases, case management, ticketing (built in step 04) |
| Observability | Langfuse, Arize, Datadog, OpenTelemetry backends, the agent's own trace store |

Rules applied by all skills:
- **Read-only by default.** A skill never writes to a client system. It drafts; the FDE posts.
- **Least privilege.** Request the narrowest scope (one space, one project, one channel).
- **Sensitive data agreement first** (step 07): no production data moves before the handling rules are agreed with security.

## 2. Knowledge (RAG management)

Each skill lists the knowledge it needs, in priority order:

1. **Engagement workspace**: the files this toolbox produces (`engagement/` folder: ARD, criteria, eval results…). Always the first source of truth.
2. **Client sources** via connectors: SOPs, process docs, policies, past incidents.
3. **Skill references** (`references/*.md`): method knowledge bundled with the skill, loaded on demand.

Managing that knowledge over the engagement:
- **Index what is stable, fetch what changes.** SOPs and policies can be indexed (chunk by heading, keep the source URL and last-modified date on every chunk). Tickets, threads and metrics are fetched live.
- **Freshness.** Re-index when a source changes; every chunk carries `source`, `version`, `retrieved_at`. Skills cite the source of any client fact they use.
- **Conflicts.** When two sources disagree (e.g. SOP vs what SMEs say), the skill surfaces the conflict instead of picking one. It goes to the ARD open-questions list.
- **No silent gaps.** If a needed source is unavailable, the skill says so and asks; it never fills the gap with plausible content.

Recommended engagement layout (created by `fde-discovery-ard`):

```
engagement/
  00-intake/use-cases.yaml         step 01
  01-discovery/ard.md              step 02 (living document)
  02-design/architecture.md        step 03
  02-design/platform.md            step 04
  02-design/acceptance-criteria.yaml  step 05
  03-build/agent-spec.yaml         step 06
  03-build/evals/                  steps 07-08
  03-build/prod-checks.yaml        step 09
  03-build/shadow/                 step 10
  04-golive/decision-record.md     step 11
  05-sustain/rollout-plan.md       step 12
  05-sustain/runbook.md            step 13
```

## 3. Instructions

The `SKILL.md` body. Conventions across the toolbox:
- Start by locating the engagement folder and the outputs of earlier steps; stop and ask if a required input is missing.
- Run the scripts for anything that must be exact (scores, splits, statistics, gate checks). Do not compute by hand.
- End with: the artifact produced, open questions, and the gate status of the step.
- Write for two readers: the FDE (precise) and the client sponsor (plain language summary on top).
