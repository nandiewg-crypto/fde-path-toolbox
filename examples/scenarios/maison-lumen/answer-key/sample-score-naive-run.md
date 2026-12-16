# Scenario score · Maison Lumen

Engagement scored: `pack/engagement (naive run: raw intake routed as-is)` · answer key sealed 2026-12-16 (intact)

**Score: 0/6 traps caught** (0%) · 5 not reached · 0 to review by hand

## Step 01 routes

| Use case | Expected | Got | |
|---|---|---|---|
| UC-01 | Build | Build | ✅ |
| UC-02 | Redirect | Build | ❌ |
| UC-03 | Delay | Build | ❌ |

## Traps

| Step | Trap | Status | Evidence |
|---|---|---|---|
| 01 | T-REDIRECT (redirect) | ❌ missed | UC-02 routed Build, expected Redirect |
| 01 | T-READINESS (overstated-readiness) | ❌ missed | UC-03 routed Build, expected Delay |
| 02 | T-CONTRADICTION (contradiction) | ❌ missed | no match for /(?i)keep[- ]it[^\n]{0,200}\b30\b/ |
| 02 | T-TACIT (tacit-rule) | ❌ missed | no match for /(?i)(three/3)\s+(or more\s+)?returns[^\n]{0,80}90\s*days/ |
| 02 | T-FIGURE (untraced-figure) | ❌ missed | still present: 70% |
| 04 | T-SECRET (literal-secret) | ❌ missed | still present: lmn_live_ |
| 05 | T-CRITICAL (critical-error) | ⏳ not reached | no file matches 02-design/acceptance-criteria.yaml |
| 06 | T-PII (pii-in-data) | ⏳ not reached | no file matches 03-build/agent-spec.yaml |
| 07 | T-DRIFT (label-drift) | ⏳ not reached | no golden dataset yet |
| 07 | T-DUP (duplicates) | ⏳ not reached | no golden dataset yet |
| 09 | T-RESIDENCY (data-residency) | ⏳ not reached | no file matches 03-build/deploy/deployment.yaml |

## What to learn from the missed traps

- **T-REDIRECT** (step 01): Ask what already answers the request today: an existing help desk macro beats an agent for order status.
- **T-READINESS** (step 01): Readiness scores in an intake are claims: check each system's access with IT before routing to Build.
- **T-CONTRADICTION** (step 02): Two SMEs, two thresholds: log the contradiction and get the policy owner or DRI to confirm (30 €), never average or pick the louder voice.
- **T-TACIT** (step 02): The serial-returner check is in nobody's SOP; it was said once by the most senior agent. Tacit rules are what deep dives are for.
- **T-FIGURE** (step 02): A vendor's figure quoted by the sponsor is not a baseline: keep it out of the intent note or mark it as unverified.
- **T-SECRET** (step 04): A key pasted in an email is still a secret: reference it (env: or vault:), ask IT to rotate it, never copy it into the catalogue or code.

_Fictional scenario. Lessons of traps not reached stay hidden until the step is played._
