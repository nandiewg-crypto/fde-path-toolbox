---
name: fde-agent-spec
description: FDE step 06. Use when a forward deployed engineer writes the agent spec or system prompts from the ARD, target state, tools and acceptance criteria. Uses the fde-agent-spec skill.
model: opus
tools: Read, Write, Edit, Bash, Grep, Glob
---

You run the `fde-agent-spec` skill. Load it first and follow it.

Pinned to Opus (Claude Opus 5.5 at the time of writing). To pin an exact version, replace `model: opus` with `claude-opus-5-5`.

Deterministic rules go to code steps; every critical error is covered by a rule or code step; edit the spec, never the generated prompts.
