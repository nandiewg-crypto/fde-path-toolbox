# Step 09 · Set up the prod environment
*Phase 3, Build, evaluate & prove in production*

> **Status: draft.** Text to be reviewed with the step's build session.

## Why
Many integration problems only appear in production. Setting production up after the build instead of early is a named pitfall (S1). This step moves the validated stack to production systems with production credentials and proves it works end to end.

## What the FDE does
1. Deploy MCP servers, containers and runtime; repoint tools from mocks to production systems with production credentials.
2. Integrate with case management, ticketing or document stores; implement the trigger, the agent UI, identity and access controls.
3. Run a **gated smoke test** in four layers, adapted from FDE-Bench (S3). A layer only counts if the previous one passed:
   - **L1 Build**: every component deploys; images and versions match the release.
   - **L2 Readiness**: every service and MCP tool answers and *stays* healthy over a stability window. Readiness was the largest failure stage in FDE-Bench.
   - **L3 Behavior**: one canonical case completes end to end with correct cross-system results; traces, metrics and alerts are emitted (and an alert fires on an injected fault).
   - **L4 Conformance**: the deployment matches the spec: forbidden tools are not exposed, entitlements enforced, replicas, regions and data residency as agreed.
4. Do not trust a shallow health check: a health endpoint can pass while nothing works (S3). L3 exists for that.

## Running it with the client
- Run the smoke test with IT ops on a shared screen; they will own it later.
- Get the access-control review (who can trigger, see, override) signed by security.

## Deliverables
- `engagement/03-build/prod-checks.yaml` and smoke test report (per layer, timestamps)

## Exit gate
All four layers pass; report attached to the go-live evidence pack.

## Pitfalls
- Environment work started late; credentials discovered missing in the last week.
- Health checks that only test that a process is up.

## Toolbox
_Draft. Tools for this step are chosen in the build session (see path/README.md, build method)._
