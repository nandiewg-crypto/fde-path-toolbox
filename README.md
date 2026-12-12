# FDE Path & Toolbox

**A field guide and a skill toolbox for Forward Deployed Engineers who take one AI agent from idea to production inside an enterprise.**

The path follows the 5 phases and 13 steps that Anthropic's forward deployed engineering team published in *How Anthropic's engineers turn ideas into AI agents* (Dec 2026). Each step comes with:

1. **A step guide** (`path/`): why the step exists, what the FDE does, how to run it with the client's business, IT, risk and security teams, what you hand over, the exit gate, and the traps.
2. **Tools** chosen per step: skills (`skills/`), Claude Code subagents pinned to a model (`agents/`), or plain checklists (`checklists/`). Skills are portable [Agent Skills](https://agentskills.io) packages (`SKILL.md` + scripts + templates + references), each with its **harness**: the connectors it reads from, the knowledge it retrieves (RAG management) and the instructions it follows. One source of truth, installable in **Claude** (Claude Code, Claude apps), **OpenAI** (Codex, ChatGPT) and **Google** (Gemini CLI).

```
Phase 1 PRIORITIZE ─────────► 01 Prioritize the use case ............ fde-agent-shaping · readiness checklist · fde-roadmap
Phase 2 DISCOVER & DESIGN ──► 02 Discover the use case .............. (draft)
                              03 Design the agent architecture ...... (draft)
                              04 Design the agent platform .......... (draft)
                              05 Design the acceptance criteria ..... (draft)
Phase 3 BUILD, EVALUATE,    ► 06 Build the agent prototype .......... (draft)
        PROVE IN PROD         07 Create the evals ................... (draft)
                              08 Hillclimb on the evals ............. (draft)
                              09 Set up the prod environment ........ (draft)
                              10 Run in production shadow mode ...... (draft)
Phase 4 GO LIVE ────────────► 11 Finalize go-live sign-off .......... (draft)
Phase 5 SUSTAIN ────────────► 12 Plan the rollout ................... (draft)
                              13 Maintain the agent ................. (draft)
                 ▲                                                      │
                 └──── feedback loop: integration findings reopen discovery ┘
```

## Start here

| You are… | Read |
|---|---|
| New to the FDE role | [`docs/fde-role.md`](docs/fde-role.md): competencies, posture, the discovery ↔ integration loop |
| Starting an engagement | [`path/README.md`](path/README.md), then step 01 |
| Installing the skills | [`docs/installation.md`](docs/installation.md) |
| Wiring connectors and knowledge | [`docs/harness.md`](docs/harness.md) |
| Checking where the method comes from | [`docs/sources.md`](docs/sources.md) |

## Quick install

```bash
# Claude Code: the repo is a plugin marketplace
/plugin marketplace add <owner>/fde-path-toolbox
/plugin install fde-toolbox@fde-path-toolbox

# Gemini CLI: the repo is an extension
gemini extensions install https://github.com/<owner>/fde-path-toolbox

# Codex CLI / any Agent Skills client: copy the skills
./install.sh --target codex      # → ~/.agents/skills
./install.sh --target claude     # → ~/.claude/skills
```

For Claude apps (claude.ai) and ChatGPT, upload the per-skill zips built by `python tools/build_adapters.py` (see `dist/`).

## Repository layout

```
path/            13 step guides (step 01 built, 02-13 draft)
skills/          skills in Agent Skills format
agents/          Claude Code subagents that pin a skill to a model (Opus, Sonnet)
checklists/      checklists used with the client
  <skill>/SKILL.md            instructions + metadata (portable)
  <skill>/references/         harness.md + domain references (loaded on demand)
  <skill>/assets/             templates the skill fills in
  <skill>/scripts/            deterministic helpers (Python 3.10+, stdlib + PyYAML)
examples/        a fictional insurer (claims-triage) that runs every script end to end
tools/           validate_skills.py, build_adapters.py
.claude-plugin/  Claude Code plugin + marketplace manifests (generated)
gemini-extension.json, GEMINI.md, AGENTS.md   Gemini and Codex entry points (generated)
```

## Design principles

- **Plain code first.** Step 01 routes work away from agents whenever rules, an ML model or a single API call would do.
- **Evidence over opinion.** Acceptance criteria are locked before the build (05); every gate decision cites eval and shadow-mode evidence (07 → 11).
- **Deterministic where possible.** Scripts compute scores, splits, smoke tests and decision records; the model drafts, the FDE and the client decide.
- **Human-in-the-loop by default.** No skill writes to a client system. They draft, the FDE validates.
- **Reusable platform.** MCP servers and runtime (04) are designed for the next agent, not only this one.

## Contributing

Run `python tools/validate_skills.py` before any PR. CI runs it on every push. Then run `python tools/build_adapters.py` to regenerate the manifests.

License: Apache-2.0.
