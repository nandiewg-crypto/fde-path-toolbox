#!/usr/bin/env python3
"""Generate the FICTIONAL live logs of the worked example (steps 10 and 13). Not a client tool. Deterministic (seed 10).

  python generate_live_logs.py                      shadow log (4 weeks) + production log (6 weeks)
  python generate_live_logs.py --fill-grades SHEET KEY   simulate the SMEs filling the blind grading sheet

Shadow (Feb 2027): the agent runs beside the handlers; its decision is recorded, never acted on. Multi-peril and
theft claims are weaker, so they are not ready for the first rollout wave.
Production (from 15 March 2027): wave 1 case types first, wave 2 from week 3. In week 5 the SOP changes (fast-track
threshold 1,000 € → 800 €, SOP v4 effective 2027-04-12) but the agent still runs on v3: overrides rise. Storm season
shifts the input mix.
"""
import csv
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

ENG = Path(__file__).resolve().parents[1] / "engagement"
rnd = random.Random(10)
TYPES = {  # case_type: (tier, share, agent accuracy, handler accuracy)
    "prior claim at address": ("tier1", 4, 0.995, 0.95), "inactive policy": ("tier1", 3, 1.0, 0.97),
    "high amount": ("tier1", 4, 0.99, 0.96), "multi-peril": ("tier1", 3, 0.90, 0.94),
    "water single peril": ("tier2", 22, 0.985, 0.93), "fire single peril": ("tier2", 14, 0.985, 0.94),
    "storm single peril": ("tier2", 16, 0.98, 0.93), "theft single peril": ("tier2", 12, 0.92, 0.96),
    "water late declaration": ("tier2", 5, 0.98, 0.90), "mentions another person": ("tier2", 6, 0.985, 0.95),
}
DECISIONS = ["fast_track", "adjuster", "fraud_review"]
TRUE = {"prior claim at address": "fraud_review", "inactive policy": "adjuster", "high amount": "adjuster", "multi-peril": "adjuster",
        "water late declaration": "adjuster"}


def truth(ct, amount):
    return TRUE.get(ct) or ("fast_track" if amount < 1000 else "adjuster")


def other(d):
    return rnd.choice([x for x in DECISIONS if x != d])


def pick_type(weights=None):
    w = weights or {k: v[1] for k, v in TYPES.items()}
    return rnd.choices(list(w), weights=list(w.values()))[0]


def agent_out(ct, correct_dec, acc, failure_rate=0.004):
    if rnd.random() < failure_rate:
        return {"decision": None, "escalated": True, "latency_s": round(rnd.uniform(60, 90), 1), "cost_eur": 0.02, "tool_errors": 1, "ce": []}
    dec = correct_dec if rnd.random() < acc else other(correct_dec)
    ce = []
    if ct == "prior claim at address" and dec == "fast_track":
        ce.append("CE1")
    return {"decision": dec, "escalated": dec != "fast_track" and rnd.random() < 0.12, "latency_s": round(rnd.lognormvariate(3.0, 0.45), 1),
            "cost_eur": round(rnd.uniform(0.05, 0.13), 3), "tool_errors": int(rnd.random() < 0.01), "ce": ce}


def shadow():
    rows, start = [], date(2027, 2, 1)
    for i in range(1, 521):
        ct = pick_type()
        tier, _, a_acc, h_acc = TYPES[ct]
        amount = rnd.randint(1000, 6000) if ct == "high amount" else rnd.randint(120, 1400)
        t = truth(ct, amount)
        ag = agent_out(ct, t, a_acc)
        hu = t if rnd.random() < h_acc else other(t)
        rec = {"case_id": f"L-{i:04d}", "date": (start + timedelta(days=rnd.randint(0, 27))).isoformat(), "tier": tier, "case_type": ct,
               "input": {"claim_id": f"L-{i:04d}", "amount": amount},
               "agent": ag, "human": {"decision": hu, "minutes": round(rnd.uniform(9, 26), 1)}}
        if ag["decision"] != hu:
            rec["final"] = t  # SME adjudication of every disagreement
        rows.append(rec)
    return sorted(rows, key=lambda r: (r["date"], r["case_id"]))


def production():
    rows, start = [], date(2027, 3, 15)
    wave1 = [k for k in TYPES if k not in ("multi-peril", "theft single peril")]
    for week in range(6):
        allowed = wave1 if week < 2 else list(TYPES)
        w = {k: TYPES[k][1] * (2.2 if k == "storm single peril" and week >= 3 else 1) for k in allowed}
        for j in range(160 if week < 2 else 230):
            ct = pick_type(w)
            tier, _, a_acc, _ = TYPES[ct]
            day = start + timedelta(days=7 * week + rnd.randint(0, 6))
            amount = rnd.randint(1000, 6000) if ct == "high amount" else rnd.randint(120, 1400)
            sop4 = day >= date(2027, 4, 12)
            t = TRUE.get(ct) or ("fast_track" if amount < (800 if sop4 else 1000) else "adjuster")
            agent_view = truth(ct, amount)  # the agent still applies SOP v3
            ag = agent_out(ct, agent_view, min(a_acc + 0.01, 0.999))
            wrong = ag["decision"] != t
            reviewed = tier == "tier1" or rnd.random() < 0.10
            override = {"decision": t, "reason": "SOP v4 threshold" if sop4 and agent_view != t else "handler judgment"} if wrong and (reviewed or rnd.random() < 0.6) else None
            sampled = rnd.random() < 0.08
            rows.append({"case_id": f"P-{week}{j:03d}", "date": day.isoformat(), "tier": tier, "case_type": ct, "input": {"claim_id": f"P-{week}{j:03d}", "amount": amount},
                         "agent": ag, "reviewed": reviewed, "override": override,
                         "qa": {"sampled": sampled, "correct": (not wrong) if sampled else None, "expected": t if sampled else None},
                         "agent_release": "1.0", "agent_sop_version": "v3", "sop_version": "v4" if sop4 else "v3"})
    return sorted(rows, key=lambda r: (r["date"], r["case_id"]))


def dump(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def fill_grades(sheet, key):
    side = json.loads(Path(key).read_text(encoding="utf-8"))["agent_side"]
    log = {json.loads(x)["case_id"]: json.loads(x) for x in (ENG / "03-build/shadow/shadow-log.jsonl").read_text(encoding="utf-8").splitlines()}
    g = random.Random(11)
    rows = list(csv.DictReader(open(sheet, encoding="utf-8")))
    for r in rows:
        rec = log[r["case_id"]]
        correct = rec.get("final") or rec["human"]["decision"]
        for s in ("A", "B"):
            ok = r[f"output_{s}"] == correct
            if g.random() < 0.02:
                ok = not ok  # graders are human
            r[f"grade_{s}"] = "pass" if ok else "fail"
    with open(sheet, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows graded (simulated SMEs)")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--fill-grades":
        fill_grades(sys.argv[2], sys.argv[3])
    else:
        s, p = shadow(), production()
        dump(ENG / "03-build/shadow/shadow-log.jsonl", s)
        dump(ENG / "05-sustain/production-log.jsonl", p)
        print(f"shadow: {len(s)} live cases · production: {len(p)} cases over 6 weeks")
