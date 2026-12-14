---
name: fde-deploy-conformance
description: >-
  Checks that what runs in production for an enterprise AI agent is exactly what was evaluated and signed (FDE step 09, Set up the prod environment). Connects to the production MCP servers (stdio or HTTP) and runs smoke-test layers L1 build (release run passed its gate, deployed agent spec, prompts and models byte-identical to the evaluated ones, every server deployed, versions), L2 readiness (every server answers on every probe over a stability window, optional health tool) and L4 conformance (exposed tools equal the catalogue, no never tool exposed, read/write annotations match entitlements, signed entitlements match, region allowed with evidence, no literal secret), each layer counted only if the previous one passed. Use when the user says "deployment conformance", "smoke test", "check production", "is prod what we evaluated", "before go-live checks". Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML and the MCP Python SDK (1.x or 2.x). Needs network or process access to the production MCP servers. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-deploy-conformance.md).
metadata:
  fde-step: "09"
  fde-phase: "build-evaluate"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Deployment conformance (FDE step 09)

Production must run the release that passed the evals, expose exactly the signed tools, and stay up. Prove it with a check, not a health endpoint.

## 0. Inputs
- The **release run**: the eval run (`results.json`) on the golden set whose gate PASSED in step 08, plus its held-out check.
- The deployed agent spec and prompts folder (as deployed, not the working copy).
- `tools.yaml` (step 04) and the locked `acceptance-criteria.yaml` (step 05).
- `deployment.yaml` from [the template](assets/deployment.template.yaml), written with IT ops: how to reach each production MCP server (stdio command or HTTP URL), region, allowed regions from the security review, residency evidence link, owners and operations commands. Secrets only as references.

## 1. Run
```bash
python scripts/conformance_check.py --deployment engagement/03-build/deploy/deployment.yaml \
  --tools engagement/02-design/tools.yaml --criteria engagement/02-design/acceptance-criteria.yaml \
  --release-run engagement/03-build/evals/runs/<id>/results.json \
  --deployed-spec <deployed agent-spec.yaml> --deployed-prompts <deployed prompts/> \
  --probes 5 --interval 30 --out engagement/03-build/deploy/conformance-report.md
```
Choose the stability window with IT ops (e.g. 5 probes × 30 s). See [the layers](references/layers.md) for what each layer checks and how to fix it.

## 2. Read and fix
Report findings layer by layer, in order: an L1 failure (wrong release deployed) makes L2 and L4 meaningless. Typical fixes: redeploy the evaluated release (never re-evaluate what happens to be deployed), fix a server's start command or credentials, remove an extra or `never` tool from a server, correct the region. Rerun until L1, L2 and L4 pass.

## 3. L3 and sign-off
L3 behaviour (canonical case end to end in production, injected fault, alert received) is run with IT ops from `checklists/09-production-readiness-checklist.md`. Attach the conformance report and the checklist to the go-live evidence (step 11). Rerun this check after every deployment, and daily with `--probes 3` (runbook, step 13).

Close with: layer statuses, findings with their fix and owner, and the report path. Never mark a layer as passed by hand. See [harness](references/harness.md).
