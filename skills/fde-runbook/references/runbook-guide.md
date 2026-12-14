# What makes a runbook usable at 3 a.m.

- **Commands, not descriptions**: `systemctl stop mcp-claims`, not "stop the claims server".
- **One owner per component**, reachable (channel or pager), for the next 12 months.
- **Thresholds come from the signed criteria**, not from intuition; a critical error is a stop-and-escalate, never a ticket.
- **Rollback without a meeting**: the trigger (step 12) says metric, threshold, window and who acts; the procedure works by flag or redeploy in minutes; the previous process is ready to take over.
- **Diagnostics start from the symptom** the on-call sees (latency, cost, error rate, escalations, overrides, user report), then point to traces, servers and owners.
- **No production patching by hand**: every fix is a release that goes through the evals and the conformance check.
- **Model upgrades are changes**: a new model version is evaluated before deployment, like a prompt change.
- **Tested before go-live**: one start/stop cycle and one diagnostic run with the on-call team.
