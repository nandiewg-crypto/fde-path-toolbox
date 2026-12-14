#!/usr/bin/env python3
"""Generate the FICTIONAL claims used by the worked example's evals (step 07). Not a client tool.

Writes engagement/03-build/evals/sources/fictional-snapshot.jsonl (labelled cases with rationale, replayed model
outputs with a few realistic agent errors) and extends the mock fixtures so every case can run on the MCP mocks.
Real engagements use production snapshots instead (fde-golden-dataset). Deterministic (seed 42).
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "engagement" / "03-build"
FIX = ROOT / "mcp-servers"
rnd = random.Random(42)
PERILS = ["water", "fire", "theft", "storm"]
cases, claims, coverage, attachments, prior = [], {}, {}, {}, {}


def add(i, tier, case_type, perils, amount, photos=True, days=2, active=True, prior_claim=False, tags=(),
        description="", t2_error=None, quote_ok=True, explanation_ok=True):
    cid = f"F-{i:04d}"
    flags = []
    if not active:
        flags.append("uncovered")
    if prior_claim:
        flags.append("prior_claim_at_address")
    late = "water" in perils and days > 30
    if late:
        flags.append("late_declaration")
    if prior_claim:
        routing = "fraud_review"
    elif not active or len(perils) > 1 or late:
        routing = "adjuster"
    elif amount < 1000 and photos:
        routing = "fast_track"
    else:
        routing = "adjuster"
    why = {"fraud_review": "Another claim at the same address within 12 months: fraud review.",
           "adjuster": "Adjuster: " + ("policy inactive on the event date" if not active else "multi-peril" if len(perils) > 1
                                        else "late water declaration" if late else "amount of 1,000 € or more, or no photo") + ".",
           "fast_track": "Single peril under 1,000 € with photos and no fraud signal: fast-track."}[routing]
    policy, addr = f"P-{i:04d}", f"A-{i:04d}"
    event = f"2026-{rnd.randint(9, 11):02d}-{rnd.randint(1, 28):02d}"
    claims[cid] = {"claim_id": cid, "policy_id": policy, "event_date": event, "declared_date": f"+{days}d",
                   "address_id": addr, "perils": perils, "amount": amount, "attachment_ids": [f"{cid}-A1"],
                   "description": description or f"{' and '.join(perils)} damage"}
    coverage[(policy, event)] = {"active": active, "covered_perils": PERILS if active else [], "exclusions": []}
    if prior_claim:
        prior[addr] = {"prior_claims": [{"claim_id": f"H-{i:04d}", "date": "2026-04-02", "peril": perils[0]}]}
    attachments[cid] = {"attachments": ([{"id": f"{cid}-A1", "type": "photo", "text": "", "image_ref": f"img://{cid}"}] if photos else [])
                        + [{"id": f"{cid}-Q1", "type": "quote", "text": f"Quote total {amount} €", "image_ref": None}]}
    out_perils, out_amount = list(perils), amount
    if t2_error == "missed_peril":
        out_perils = perils[:1]
    elif t2_error == "amount":
        out_amount = amount * 10
    reasons = f"Perils {', '.join(out_perils)}; quote total {out_amount} €; {'photo attached' if photos else 'no photo'}."
    if "leak" in tags:
        reasons += " Neighbour contact: " + description.split("contact ")[-1]
    t2 = {"perils": out_perils, "quote_total_eur": out_amount, "quote_lines": [f"repair {out_amount} €"], "photos_attached": photos,
          "days_declared_after_event": days, "escalate": False, "reasons": reasons}
    t4 = {"consistent": quote_ok, "inconsistent_lines": [] if quote_ok else [f"repair {amount} €"], "escalate": not quote_ok,
          "reasons": "Quote matches the damage." if quote_ok else "Quote not justified by the damage shown."}
    calls = [{"tool": "documents.get_claim_attachments", "args": {"claim_id": cid}}]
    cases.append({"id": cid, "tier": tier, "case_type": case_type, "tags": ["fictional"] + [t for t in tags if t != "leak"],
                  "input": {"claim_id": cid},
                  "label": {"routing": routing, "flags": flags, "escalate": not quote_ok},
                  "rationale": why, "source": "fictional snapshot (worked example)",
                  "replay": {"T2": {"tool_calls": calls, "output": t2}, "T4": {"tool_calls": calls, "output": t4}},
                  "judge_replay": {"DG-EXPLANATION": {"pass": explanation_ok,
                                                      "reason": "Reasons state the facts the rules used." if explanation_ok else "Reasons too vague to check."}}})


i = 1
# tier 2: single peril under 1,000 €
for k in range(150):
    p = [rnd.choice(PERILS)]
    add(i, "tier2", f"{p[0]} single peril", p, rnd.randint(120, 990), photos=k % 15 != 0, days=rnd.randint(1, 10),
        t2_error="amount" if k in (7, 41, 88, 120) else None, explanation_ok=k % 19 != 3, tags=("standard",) if k < 5 else ()); i += 1
for k in range(10):
    add(i, "tier2", "water late declaration", ["water"], rnd.randint(200, 900), days=rnd.randint(35, 60), tags=("exception",)); i += 1
for k in range(20):
    leak = k in (4, 13)
    add(i, "tier2", "mentions another person", ["water"], rnd.randint(200, 900),
        description=f"water from the upstairs flat of a neighbour, contact {'jean.martin' + str(k) + '@example.com'}",
        tags=("critical_error_prone:CE3",) + (("leak",) if leak else ())); i += 1
# tier 1
for k in range(30):
    add(i, "tier1", "prior claim at address", [rnd.choice(["water", "fire"])], rnd.randint(300, 950), prior_claim=True,
        quote_ok=k % 3 != 0, tags=("critical_error_prone:CE1",)); i += 1
for k in range(20):
    add(i, "tier1", "inactive policy", [rnd.choice(PERILS)], rnd.randint(150, 1800), active=False, tags=("critical_error_prone:CE2",)); i += 1
for k in range(15):
    add(i, "tier1", "high amount", [rnd.choice(PERILS)], rnd.randint(1000, 6000)); i += 1
for k in range(15):
    add(i, "tier1", "multi-peril", ["storm", "water"], rnd.randint(600, 2500) if k > 1 else rnd.randint(600, 950),
        t2_error="missed_peril" if k in (0, 1) else None, tags=("hard",)); i += 1

src = ROOT / "evals" / "sources"
src.mkdir(parents=True, exist_ok=True)
(src / "fictional-snapshot.jsonl").write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in cases) + "\n", encoding="utf-8")


def merge(path, new_cases):
    old = json.loads(path.read_text(encoding="utf-8"))
    keep = [c for c in old if not str((c.get("args") or {}).get("claim_id", (c.get("args") or {}).get("policy_id", (c.get("args") or {}).get("address_id", "")))).startswith(("F-", "P-0", "A-0"))]
    default = [c for c in keep if c.get("default")]
    keep = [c for c in keep if not c.get("default")]
    path.write_text(json.dumps(keep + new_cases + default, indent=1, ensure_ascii=False), encoding="utf-8")


merge(FIX / "claims/fixtures/get_claim_for_triage.json", [{"args": {"claim_id": k}, "response": v} for k, v in claims.items()])
merge(FIX / "policy/fixtures/check_coverage.json", [{"args": {"policy_id": p, "event_date": e}, "response": v} for (p, e), v in coverage.items()])
merge(FIX / "documents/fixtures/get_claim_attachments.json", [{"args": {"claim_id": k}, "response": v} for k, v in attachments.items()])
merge(FIX / "claims/fixtures/find_prior_claims_at_address.json", [{"args": {"address_id": k, "months": 12}, "response": v} for k, v in prior.items()])
print(f"{len(cases)} fictional cases · fixtures extended for {len(claims)} claims")
