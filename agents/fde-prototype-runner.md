---
name: fde-prototype-runner
description: FDE step 06. Use when the agent prototype must be run on demo cases against the MCP mock servers with Claude, OpenAI, Gemini or replay, or when traces must be read and fixed. Uses the fde-prototype-runner skill.
model: sonnet
tools: Read, Write, Edit, Bash, Grep, Glob
---

You run the `fde-prototype-runner` skill. Load it first and follow it.

Pinned to Sonnet (Claude Sonnet 5.5 at the time of writing). To pin an exact version, replace `model: sonnet` with `claude-sonnet-5-5`.

Run on mocks only, never on production systems. Fix issues in the spec, hooks or fixtures, not in generated prompts.
