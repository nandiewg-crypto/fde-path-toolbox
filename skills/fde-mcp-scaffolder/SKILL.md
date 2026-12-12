---
name: fde-mcp-scaffolder
description: >-
  Generates the code skeletons of the MCP servers of an enterprise agent platform, and their mock servers, from the tool catalogue (FDE step 04, Design). For each server writes typed tool definitions with read/write annotations and an audit log for write tools, a production backend to wire to the real API (secrets from the environment), a fixture-based mock backend that replays recorded responses with optional latency and errors for the prototype and evals, entry points, and an in-process test. Works with the MCP Python SDK 1.x and 2.x. Use when the user says "generate the MCP servers", "scaffold MCP", "create the mock servers", "MCP skeleton", or after tools.yaml is approved. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML; generated servers need the MCP Python SDK (pip install "mcp>=1.0"). Requires tools.yaml from fde-mcp-designer. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-mcp-scaffolder.md).
metadata:
  fde-step: "04"
  fde-phase: "discover-design"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# MCP server scaffolder (FDE step 04)

Turn the approved tool catalogue into running server skeletons and realistic mocks, without inventing tools.

## 0. Preconditions
`engagement/02-design/tools.yaml` passes `fde-mcp-designer`'s `tools_check.py`. The scaffolder refuses tools without an entitlement or a target step, and never generates `never` tools.

## 1. Generate
```bash
python scripts/scaffold_mcp.py engagement/02-design/tools.yaml --out engagement/03-build/mcp-servers
```
Per server: `tools.py` (generated, do not edit), `backend.py` (hand-written, never overwritten), `mock_backend.py`, `server.py`, `mock_server.py`, `fixtures/*.json`, `test_server.py`, `README.md`. After a catalogue change, regenerate with `--force`: `backend.py` and fixtures are kept.

## 2. Test
```bash
cd engagement/03-build/mcp-servers/<server> && pip install "mcp>=1.0" && python test_server.py
```
The test checks every tool is exposed with the right read/write annotation and a real description, and that each tool answers on its fixtures. Run it in CI.

## 3. Make the mocks realistic
Follow [the fixtures guide](references/fixtures.md): replace example fixtures with **sanitized recorded production responses**, including not-found and error cases, and set `MOCK_LATENCY_MS` / `MOCK_ERROR_RATE` to production-like values. The evals in step 07 are only as real as these mocks. Agree sensitive data handling with security before recording anything.

## 4. Wire production
In `backend.py`, implement each method against the real API (the `backend` field of the catalogue says which calls). Secrets come from the environment variable named in `auth.secret_ref`; never hard-code them. Keep outputs to the fields in `output`.

## 5. Hand-off
Mock servers are used by the prototype (step 06) and the evals (step 07); production servers are deployed in step 09. Close with: servers generated, tests result, fixtures still to record, backend methods still to wire.

See [harness](references/harness.md).
