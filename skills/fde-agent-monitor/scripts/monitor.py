#!/usr/bin/env python3
"""Weekly health check of an enterprise AI agent in production (FDE step 13). Deterministic; run it on a schedule.

Usage:
  python monitor.py --log production-log.jsonl --criteria acceptance-criteria.yaml --deployment deployment.yaml \
     [--baseline shadow-log.jsonl] [--until 2027-04-25] --out health.md --json health.json --candidates candidates.jsonl

Production log (one case per line, written by the runtime and the review queue):
  {"case_id", "date", "tier", "case_type", "agent": {"decision", "escalated", "latency_s", "cost_eur", "tool_errors", "ce": []},
   "reviewed": bool, "override": {"decision", "reason"} | null,
   "qa": {"sampled": bool, "correct": bool | null, "expected": "<decision>"},
   "agent_release": "1.0", "agent_sop_version": "v3", "sop_version": "v3"}

Per ISO week: volume, critical errors, override and escalation rates, sampled-QA accuracy per tier, latency p95,
cost per case, agent failures. For the week ending --until (default: last date in the log) it evaluates:
- the rollback trigger from deployment.yaml (same conditions on-call uses): ROLLBACK if one is met;
- the signed thresholds and tier targets, input-mix drift vs the shadow baseline (PSI on case types),
  agent/SOP sync (cases handled by an agent on an older SOP version than the one in force), top override reasons: WARN;
and exports overridden and QA-failed cases as candidate eval cases for the next dataset version.
Exit 2 = ROLLBACK, 1 = WARN, 0 = OK.
"""
import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import yaml


def jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def p95(xs):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(math.ceil(0.95 * len(xs))) - 1)], 2) if xs else None


def metrics(rows, tiers):
    n = len(rows)
    m = {"cases": n,
         "critical_errors": sum(len(r["agent"].get("ce") or []) for r in rows),
         "override_rate": round(sum(bool(r.get("override")) for r in rows) / n, 4) if n else None,
         "escalation_rate": round(sum(bool(r["agent"].get("escalated")) for r in rows) / n, 4) if n else None,
         "latency_p95_s": p95([r["agent"]["latency_s"] for r in rows if r["agent"].get("latency_s") is not None]),
         "cost_per_case": round(sum(r["agent"].get("cost_eur") or 0 for r in rows) / n, 4) if n else None,
         "agent_failures": sum(r["agent"].get("decision") is None for r in rows)}
    for t in tiers:
        qa = [r["qa"]["correct"] for r in rows if r["tier"] == t and (r.get("qa") or {}).get("sampled")]
        m[f"qa_accuracy_{t}"] = round(sum(qa) / len(qa), 4) if qa else None
        m[f"qa_n_{t}"] = len(qa)
    return m


def psi(cur, base):
    keys = set(cur) | set(base)
    nc, nb = sum(cur.values()) or 1, sum(base.values()) or 1
    s = 0.0
    for k in keys:
        a, b = max(cur.get(k, 0) / nc, 1e-4), max(base.get(k, 0) / nb, 1e-4)
        s += (a - b) * math.log(a / b)
    return round(s, 3)


def cmp(v, op, x):
    return {">": v > x, ">=": v >= x, "<": v < x, "<=": v <= x}[op]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True); ap.add_argument("--criteria", required=True); ap.add_argument("--deployment", required=True)
    ap.add_argument("--baseline"); ap.add_argument("--until")
    ap.add_argument("--out", default="health.md"); ap.add_argument("--json"); ap.add_argument("--candidates")
    a = ap.parse_args()
    rows = sorted(jsonl(a.log), key=lambda r: r["date"])
    crit = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8"))
    dep = yaml.safe_load(Path(a.deployment).read_text(encoding="utf-8"))
    tiers = {t["id"]: t["target_accuracy"] for t in crit["risk_tiers"]}
    ops = {m["name"]: m["threshold"] for m in crit.get("operational_metrics", [])}
    trig = (dep.get("rollback") or {}).get("trigger") or {}
    until = date.fromisoformat(a.until) if a.until else date.fromisoformat(rows[-1]["date"])
    rows = [r for r in rows if date.fromisoformat(r["date"]) <= until]
    since = until - timedelta(days=6)
    cur = [r for r in rows if date.fromisoformat(r["date"]) >= since]

    weeks = defaultdict(list)
    for r in rows:
        y, w, _ = date.fromisoformat(r["date"]).isocalendar()
        weeks[f"{y}-W{w:02d}"].append(r)
    table = {k: metrics(v, tiers) for k, v in sorted(weeks.items())}
    m = metrics(cur, tiers)

    rollback, warns, notes = [], [], []
    if not trig:
        warns.append("No rollback trigger in deployment.yaml (step 12): rollback cannot be decided automatically")
    for c in trig.get("conditions") or []:
        name, op, val, win = c["metric"], c["op"], c["value"], c.get("window", "")
        if "hour" in win:
            notes.append(f"Trigger {name} ({win}) needs timestamps per case; evaluated by the runtime alerting, not by this weekly report")
            continue
        v = m.get(name)
        n = m.get(f"qa_n_{name[12:]}") if name.startswith("qa_accuracy") else m["cases"]
        if v is None:
            notes.append(f"Trigger {name}: no data this week")
        elif c.get("min_cases") and n < c["min_cases"]:
            notes.append(f"Trigger {name}: {n} cases < min {c['min_cases']}, not evaluated (value {v})")
        elif cmp(v, op, val):
            rollback.append(f"{name} = {v} {op} {val} ({win}, n={n})")
    for name, th in ops.items():
        if m.get(name) is not None and m[name] > th:
            warns.append(f"{name} = {m[name]} above the signed threshold {th}")
    for t, target in tiers.items():
        v = m.get(f"qa_accuracy_{t}")
        if v is not None and v < target:
            warns.append(f"Sampled QA accuracy {t} = {v} below the target {target} (n={m[f'qa_n_{t}']})")
        if m.get(f"qa_n_{t}", 0) < 10:
            notes.append(f"Only {m.get(f'qa_n_{t}', 0)} QA samples in {t} this week: increase the sampling rate")
    drift = None
    if a.baseline:
        base = Counter(r["case_type"] for r in jsonl(a.baseline))
        drift = psi(Counter(r["case_type"] for r in cur), base)
        if drift > 0.25:
            warns.append(f"Input mix drift: PSI {drift} vs shadow baseline (significant): re-check accuracy on the growing case types")
        elif drift > 0.1:
            notes.append(f"Input mix drift: PSI {drift} vs shadow baseline (moderate)")
    stale = [r for r in cur if r.get("sop_version") and r.get("agent_sop_version") and r["sop_version"] != r["agent_sop_version"]]
    if stale:
        first = min(r["date"] for r in rows if r.get("sop_version") != r.get("agent_sop_version"))
        ov = sum(bool(r.get("override")) for r in stale)
        warns.append(f"Agent and SOP out of step: {len(stale)} cases this week handled on SOP {stale[0]['agent_sop_version']} while "
                     f"{stale[0]['sop_version']} is in force (since {first}); {ov} of them overridden. Update the agent's instructions "
                     f"through the release process (evals first)")
    reasons = Counter((r.get("override") or {}).get("reason") for r in cur if r.get("override"))

    cands = [r for r in rows if r.get("override") or (r.get("qa") or {}).get("correct") is False]
    if a.candidates:
        Path(a.candidates).write_text("".join(json.dumps({
            "id": f"PR-{r['case_id']}", "tier": r["tier"], "case_type": r["case_type"], "input": r.get("input", {"case_id": r["case_id"]}),
            "label": {"decision": (r.get("override") or {}).get("decision") or r["qa"].get("expected")},
            "rationale": (r.get("override") or {}).get("reason") or "sampled QA", "source": "production", "tags": ["production_error"],
            "needs_sme_confirmation": True}, ensure_ascii=False) + "\n" for r in cands), encoding="utf-8")

    status = "ROLLBACK" if rollback else "WARN" if warns else "OK"
    icon = {"ROLLBACK": "🔴", "WARN": "🟠", "OK": "🟢"}[status]
    L = [f"# Agent health · week ending {until} · {icon} {status}", "",
         f"{m['cases']} cases ({since} → {until}) · release {cur[-1].get('agent_release') if cur else '—'} · "
         f"override {m['override_rate']} · escalation {m['escalation_rate']} · critical errors {m['critical_errors']} · "
         f"latency p95 {m['latency_p95_s']} s · cost {m['cost_per_case']} €/case" + (f" · input drift PSI {drift}" if drift is not None else ""), ""]
    if rollback:
        L += ["## 🔴 Rollback trigger met: on-call runs the rollback procedure now", "",
              f"Action: {trig.get('action')} · Who: {trig.get('who')}", ""] + [f"- {x}" for x in rollback] + [""]
    if warns:
        L += ["## 🟠 Needs action this week"] + [f"- {w}" for w in warns] + [""]
    if reasons:
        L += ["## Top override reasons"] + [f"- {k or 'no reason given'}: {v}" for k, v in reasons.most_common(5)] + [""]
    cols = ["cases", "critical_errors", "override_rate", "escalation_rate"] + [f"qa_accuracy_{t}" for t in tiers] + ["latency_p95_s", "cost_per_case"]
    L += ["## Trend by week", "", "| Week | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    L += [f"| {k} | " + " | ".join(str(v.get(c)) for c in cols) + " |" for k, v in table.items()]
    L += ["", f"**{len(cands)} overridden or QA-failed cases** exported as candidate eval cases (SME confirmation needed) for the next dataset version.", ""]
    if notes:
        L += ["## Notes"] + [f"- {x}" for x in notes] + [""]
    L += ["_Thresholds from the signed acceptance criteria; trigger from deployment.yaml (step 12)._"]
    Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    if a.json:
        Path(a.json).write_text(json.dumps({"status": status, "until": str(until), "week": m, "rollback": rollback, "warnings": warns,
                                            "notes": notes, "drift_psi": drift, "trend": table, "candidates": len(cands)}, indent=1) + "\n", encoding="utf-8")
    raise SystemExit({"ROLLBACK": 2, "WARN": 1, "OK": 0}[status])


if __name__ == "__main__":
    main()
