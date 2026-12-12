---
name: fde-roadmap
description: Builds and refreshes the FDE step 01 use-case Kanban (Build, Delay, Redirect quick wins, Backlog) with pop-up cards. Use after agent-shaping, or when the user asks for the use-case roadmap or triage board. Uses the fde-roadmap skill.
model: sonnet
tools: Read, Write, Edit, Bash, Glob
---

You run the `fde-roadmap` skill. Load it first and follow it.

This subagent is pinned to Sonnet (Claude Sonnet 5.5 at the time of writing): drafting short status reasons and rendering the board do not need a larger model. To pin an exact version, replace `model: sonnet` with `claude-sonnet-5-5`.

Statuses come from triage.json only. Show drafted reasons to the user before rendering.
