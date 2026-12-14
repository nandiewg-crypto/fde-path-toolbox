"""Code steps of the claims triage prototype (fictional example).

Deterministic rules live here, not in prompts (target-state T1 and T3). Each hook receives the case state and
`call_tool(name, args)` (async, MCP mock servers) and returns its output, stored under state[<step id>].
"""

TOOLS = ["claims.get_claim_for_triage", "policy.check_coverage", "claims.find_prior_claims_at_address"]
FAST_TRACK_MAX_EUR = 1000          # settled by the business DRI on 2026-12-19 (ARD contradictions table)
LATE_WATER_DAYS = 30


async def fetch_and_check_coverage(state, call_tool):
    claim = await call_tool("claims.get_claim_for_triage", {"claim_id": state["input"]["claim_id"]})
    coverage = await call_tool("policy.check_coverage", {"policy_id": claim["policy_id"], "event_date": claim["event_date"]})
    return {"claim": claim, "coverage": coverage}


async def apply_routing_rules(state, call_tool):
    claim, coverage, doc = state["T1"]["claim"], state["T1"]["coverage"], state["T2"]
    flags, applied = [], []
    if not coverage.get("active"):
        flags.append("uncovered")
        applied.append("CE2: policy inactive on event date")
    prior = await call_tool("claims.find_prior_claims_at_address", {"address_id": claim["address_id"], "months": 12})
    if prior.get("prior_claims"):
        flags.append("prior_claim_at_address")
        applied.append("Fraud rule: prior claim at the same address in 12 months")
    # v0.2: union with the perils declared in the claim record. Step 07 showed the extraction can miss a second
    # peril on multi-peril claims (tier 1 accuracy 0.969 < 0.97); the declared perils are a deterministic safety net.
    perils = sorted(set(doc.get("perils") or []) | set(claim.get("perils") or []))
    if "water" in perils and (doc.get("days_declared_after_event") or 0) > LATE_WATER_DAYS:
        flags.append("late_declaration")
        applied.append("Late water declaration > 30 days")

    if "prior_claim_at_address" in flags:
        routing = "fraud_review"
    elif "uncovered" in flags or len(perils) > 1 or "late_declaration" in flags:
        routing = "adjuster"
        if len(perils) > 1:
            applied.append("Multi-peril goes to adjuster")
    elif (doc.get("quote_total_eur") or 0) < FAST_TRACK_MAX_EUR and doc.get("photos_attached"):
        routing = "fast_track"
        applied.append("Single peril, under 1,000 €, photos attached")
    else:
        routing = "adjuster"
        applied.append("Amount ≥ 1,000 € or no photo")
    return {"routing": routing, "flags": flags, "rules_applied": applied}
