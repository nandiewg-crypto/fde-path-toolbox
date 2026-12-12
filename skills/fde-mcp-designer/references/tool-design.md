# Designing MCP tools for agents

## One server per source system
A server maps to a system and its owner (claims system → `claims`, policy admin → `policy`). The owner team can operate it, version it and reuse it for the next agent.

## Tools around tasks, not endpoints
| Endpoint-shaped (avoid) | Task-shaped (prefer) | Why |
|---|---|---|
| `get_claim`, `get_claim_history`, `get_claim_documents` | `get_claim_for_triage` | One call returns what the step needs; the model doesn't orchestrate three calls |
| `http_get(url)` | `check_coverage(policy_id, event_date)` | Narrow input, clear output, no arbitrary access |
| `search(query)` returning 500 rows | `find_prior_claims_at_address(address, months=12)` | Bounded result, relevant fields only |

Rules:
- **Name**: `verb_object` in snake_case, readable by a human (`check_coverage`, not `pol_chk`).
- **Description**: what it does, **when to use it**, what it returns, and its limits. The model chooses tools from descriptions; write them like instructions to a new colleague (40–400 characters).
- **Inputs**: few, typed, documented; enums instead of free text where possible; IDs rather than names.
- **Outputs**: only the fields the step needs; stable structure; explicit `not_found` instead of empty results.
- **Errors**: actionable messages ("policy not found for this ID; ask the handler") rather than stack traces.
- **Size**: a server with more than ~10 tools is usually mixing tasks; split by task family or trim.

## Entitlements (finalized in step 05)
| Entitlement | Meaning | Required |
|---|---|---|
| `read` | No side effect | — |
| `write` | Changes a system | `audit: true`, `side_effects` described, a human review step downstream or an explicit risk acceptance |
| `never` | Documented so the boundary is explicit; **not generated** | `reason` |

## Credentials and access
- `auth.type`: `service_account` (narrow, per server), `oauth` / `user_delegation` (acts with the user's rights, preferred when users differ in access).
- `auth.secret_ref`: always a reference (`env:NAME`, `vault:path`), never a literal secret.
- One identity per server; no shared super-user account.

## Reuse question (per system)
`existing.status`: `none` · `api` (internal API to wrap) · `mcp` (an MCP server already exists: extend it rather than build another). Ask the system owner.
