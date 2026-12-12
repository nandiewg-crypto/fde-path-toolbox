---
name: fde-mcp-designer
description: >-
  Designs the MCP tool catalogue of an enterprise agent platform (FDE step 04, Design). From the target-state workflow and the systems in the Agent Requirement Document, proposes one MCP server per source system with task-oriented tools (names, descriptions that say when to use them, typed inputs, outputs, backend mapping), sets an entitlement on every tool (read, write, never) with audit for writes, records whether an API or MCP server already exists, uses secret references only, and checks that the catalogue covers every tool the target state needs and nothing more. Use when the user says "design the MCP tools", "tool catalogue", "which MCP servers", "design tools for the agent", "entitlements", or "tools.yaml". Recommended model: Claude Opus 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires target-state.yaml from fde-target-state. Recommended model Claude Opus 5.5 (Claude Code subagent agents/fde-mcp-designer.md).
metadata:
  fde-step: "04"
  fde-phase: "discover-design"
  recommended-model: "claude-opus-5-5"
  version: "0.1.0"
---

# MCP tool designer (FDE step 04)

Design few, well-described, task-shaped tools, each with an explicit entitlement, for exactly what the target workflow needs.

## 0. Inputs
- `engagement/02-design/target-state.yaml` (gate 03 passed): the `tools` listed per step define the scope.
- `engagement/01-discovery/ard.md` §2.6 systems (access, owner) and §6 security.
- API documentation for each system, fetched through the connectors in [harness](references/harness.md). If an API spec is missing, ask the system owner; do not guess endpoints.

## 1. Servers
One server per source system, named in lowercase after the system. For each, ask the FDE or system owner the **reuse question**: does an MCP server or internal API already exist? Record `existing.status` (none / api / mcp); if an MCP server exists, extend it rather than design a new one. Set `auth` with a secret **reference** (`env:` or `vault:`), never a value.

## 2. Tools
Follow [the tool design rules](references/tool-design.md):
- Start from each target step's needs and design **around the task**: one call returns what the step needs.
- Write descriptions as instructions: what it does, when to use it, what it returns, its limits.
- Type every input; keep outputs to the fields the step uses.
- Map each tool to its backend calls (`backend`) and the steps that use it (`used_by`).
- Rename the target-state tool references to `<server>.<tool>` if they changed, and update `target-state.yaml` accordingly (tell the FDE).

## 3. Entitlements
- `read` by default.
- `write` only when a target step needs to change a system: `audit: true`, `side_effects` described, and a human review step downstream (or an explicit risk acceptance by the DRI).
- `never` for actions that must stay with people (from ARD §4): documented with a `reason`, not generated.
Entitlements are proposals until signed in step 05.

## 4. Check
```bash
python scripts/tools_check.py engagement/02-design/tools.yaml --target engagement/02-design/target-state.yaml \
  --ard engagement/01-discovery/ard.md --out engagement/02-design/tools-report.md
```
Fix every failure; review warnings with the FDE (endpoint-shaped tools, oversized servers, unanswered reuse question).

## 5. Hand-off
`tools.yaml` is the contract for `fde-mcp-scaffolder` (code and mocks) and for the security and runtime checklist (`checklists/04-security-runtime-checklist.md`). Close with: servers and tool counts per entitlement, write tools and their controls, reuse decisions, the gate result, and the questions for system owners.
