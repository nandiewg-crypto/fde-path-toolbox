#!/usr/bin/env python3
"""Shadow-mode evidence for an enterprise AI agent (FDE step 10). Deterministic: the model never computes these numbers.

Usage:
  # 1. blind grading sheet: SMEs grade two outputs per case without knowing which is the agent
  python shadow_report.py blind-sheet --log shadow-log.jsonl --sample 120 --seed 7 --out grading-sheet.csv --key blind-key.json
  # 2. report once SMEs filled grade_A / grade_B (pass | fail)
  python shadow_report.py report --log shadow-log.jsonl --criteria acceptance-criteria.yaml \
      [--grades grading-sheet.csv --key blind-key.json] [--min-per-tier 50] [--min-per-type 20] [--margin 0.02] \
      --out shadow-report.md --json shadow-report.json --candidates candidate-eval-cases.jsonl

Log (one live case per line; the agent's output was recorded, never acted on):
  {"case_id", "date", "tier", "case_type", "input": {...},
   "agent": {"decision", "escalated", "latency_s", "cost_eur", "tool_errors", "ce": ["CE1"]},
   "human": {"decision", "minutes"},
   "final": "<adjudicated correct decision>"}      # final: SME adjudication, required where agent and human disagree

Report: agreement and Cohen's kappa (agent vs current process), accuracy of both against the adjudicated decision,
blind SME pass rates and win/tie/loss, critical errors, integration errors, latency p50/p95, cost per case,
escalation rate, override proxy (agent ≠ adjudicated), each compared with the locked acceptance criteria;
readiness per case type for the phased rollout (step 12); wrong agent cases exported as candidate eval cases.
Exit 1 if the evidence is incomplete (sample too small, disagreements not adjudicated, grades missing).
"""
import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml


def jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return round(xs[lo] + (xs[hi] - xs[lo]) * (k - lo), 3)


def kappa(a, b):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def rate(num, den):
    return round(num / den, 4) if den else None


def blind_sheet(a):
    rows = jsonl(a.log)
    rnd = random.Random(a.seed)
    by_tier = defaultdict(list)
    for r in rows:
        by_tier[r["tier"]].append(r)
    pick = []
    for t in sorted(by_tier):  # stratified: each tier in proportion, at least 10
        k = max(10, round(a.sample * len(by_tier[t]) / len(rows)))
        pick += rnd.sample(by_tier[t], min(k, len(by_tier[t])))
    key, out = {}, []
    for r in pick:
        agent_is_a = rnd.random() < 0.5
        key[r["case_id"]] = "A" if agent_is_a else "B"
        ag, hu = r["agent"].get("decision"), r["human"].get("decision")
        out.append({"case_id": r["case_id"], "case_type": r["case_type"], "input": json.dumps(r.get("input", {}), ensure_ascii=False),
                    "output_A": ag if agent_is_a else hu, "output_B": hu if agent_is_a else ag, "grade_A": "", "grade_B": "", "comment": ""})
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    Path(a.key).write_text(json.dumps({"seed": a.seed, "agent_side": key}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(out)} cases in {a.out} (stratified by tier). Keep {a.key} away from the graders.")


def report(a):
    rows = jsonl(a.log)
    crit = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8"))
    targets = {t["id"]: t["target_accuracy"] for t in crit["risk_tiers"]}
    ces = {c["id"]: c for c in crit.get("critical_errors", [])}
    ops = {m["name"]: m for m in crit.get("operational_metrics", [])}
    issues, warns = [], []

    n = len(rows)
    agent_dec = [r["agent"].get("decision") for r in rows]
    human_dec = [r["human"].get("decision") for r in rows]
    failed = [r for r in rows if r["agent"].get("decision") is None]
    disagree = [r for r in rows if r["agent"].get("decision") != r["human"].get("decision")]
    unadjudicated = [r["case_id"] for r in disagree if not r.get("final")]
    if unadjudicated:
        issues.append(f"{len(unadjudicated)} disagreements without SME adjudication (final): {', '.join(unadjudicated[:5])}")

    def correct(r, side):
        final = r.get("final") or (r["human"]["decision"] if r["agent"].get("decision") == r["human"].get("decision") else None)
        return None if final is None else r[side].get("decision") == final

    def acc(rs, side):
        v = [correct(r, side) for r in rs]
        v = [x for x in v if x is not None]
        return (rate(sum(v), len(v)), len(v))

    tiers, types = defaultdict(list), defaultdict(list)
    for r in rows:
        tiers[r["tier"]].append(r); types[(r["tier"], r["case_type"])].append(r)
    for t, rs in tiers.items():
        if len(rs) < a.min_per_tier:
            issues.append(f"{t}: {len(rs)} live cases, below the agreed minimum {a.min_per_tier}")

    ce_counts = Counter(c for r in rows for c in r["agent"].get("ce") or [])
    lat = [r["agent"]["latency_s"] for r in rows if r["agent"].get("latency_s") is not None]
    cost = [r["agent"]["cost_eur"] for r in rows if r["agent"].get("cost_eur") is not None]
    esc = sum(bool(r["agent"].get("escalated")) for r in rows)
    tool_err = sum(int(r["agent"].get("tool_errors") or 0) for r in rows)
    wrong = [r for r in rows if correct(r, "agent") is False]
    measured = {"latency_p95_s": pct(lat, 0.95), "cost_per_case": round(sum(cost) / len(cost), 4) if cost else None,
                "escalation_rate": rate(esc, n), "override_rate": rate(len(wrong), n)}

    # blind grades
    blind = None
    if a.grades:
        if not a.key:
            sys.exit("--grades needs --key (blind-key.json) to unblind")
        side = json.loads(Path(a.key).read_text(encoding="utf-8"))["agent_side"]
        g = list(csv.DictReader(open(a.grades, encoding="utf-8")))
        filled = [x for x in g if x["grade_A"].strip() and x["grade_B"].strip()]
        if len(filled) < len(g):
            issues.append(f"{len(g) - len(filled)} blind-sheet rows not graded")
        wtl = Counter()
        ag_pass = hu_pass = 0
        for x in filled:
            s = side[x["case_id"]]
            ga, gh = (x["grade_A"], x["grade_B"]) if s == "A" else (x["grade_B"], x["grade_A"])
            ap, hp = ga.strip().lower() == "pass", gh.strip().lower() == "pass"
            ag_pass += ap; hu_pass += hp
            wtl["win" if ap and not hp else "loss" if hp and not ap else "tie"] += 1
        blind = {"n": len(filled), "agent_pass": rate(ag_pass, len(filled)), "human_pass": rate(hu_pass, len(filled)), "win_tie_loss": dict(wtl)}

    # criteria comparison
    checks = []
    for t, rs in sorted(tiers.items()):
        v, k = acc(rs, "agent")
        checks.append({"criterion": f"{t} accuracy (shadow)", "target": f">= {targets.get(t)}", "value": v, "n": k,
                       "met": v is not None and targets.get(t) is not None and v >= targets[t]})
    for cid, c in ces.items():
        checks.append({"criterion": f"{cid} {c['description']}", "target": f"<= {c.get('max_allowed', 0)}", "value": ce_counts.get(cid, 0),
                       "n": n, "met": ce_counts.get(cid, 0) <= c.get("max_allowed", 0),
                       "note": "human-detected: confirm with the SME grades" if c.get("detection") == "human" else ""})
    for name, m in ops.items():
        if m.get("measured_in") in ("shadow", "eval") and name in measured:
            v = measured[name]
            checks.append({"criterion": name, "target": f"<= {m['threshold']}", "value": v, "n": n,
                           "met": v is not None and v <= m["threshold"]})
    for bm in crit.get("business_metrics", []):
        if bm.get("measured_in") == "shadow":
            hm = [r["human"]["minutes"] for r in rows if r["human"].get("minutes") is not None]
            warns.append(f"Business metric '{bm['name']}' is measured in shadow: current process median "
                         f"{pct(hm, 0.5)} min on live cases (baseline {bm['baseline']}); the assisted time needs the pilot (step 12)")

    readiness = []
    for (t, ct), rs in sorted(types.items()):
        av, an = acc(rs, "agent")
        hv, _ = acc(rs, "human")
        ce_n = sum(len(r["agent"].get("ce") or []) for r in rs)
        why = []
        if an < a.min_per_type:
            why.append(f"only {an} adjudicated cases (< {a.min_per_type})")
        if av is not None and targets.get(t) is not None and av < targets[t]:
            why.append(f"accuracy {av} < target {targets[t]}")
        if av is not None and hv is not None and av < hv - a.margin:
            why.append(f"below the current process ({hv})")
        if ce_n:
            why.append(f"{ce_n} critical error(s)")
        readiness.append({"tier": t, "case_type": ct, "n": len(rs), "agent_acc": av, "human_acc": hv, "critical_errors": ce_n,
                          "ready": not why, "why": "; ".join(why) or "meets target, matches or beats the current process, no critical error"})

    if a.candidates:
        Path(a.candidates).write_text("".join(json.dumps({"id": f"SH-{r['case_id']}", "tier": r["tier"], "case_type": r["case_type"],
                                      "input": r.get("input", {"case_id": r["case_id"]}), "label": {"decision": r["final"]},
                                      "rationale": "Adjudicated by SME in shadow mode", "source": "shadow mode", "tags": ["shadow_error"]},
                                      ensure_ascii=False) + "\n" for r in wrong if r.get("final")), encoding="utf-8")

    complete = not issues
    res = {"cases": n, "period": [min(r["date"] for r in rows), max(r["date"] for r in rows)],
           "agreement": rate(n - len(disagree), n), "kappa": kappa([str(x) for x in agent_dec], [str(x) for x in human_dec]),
           "agent_accuracy": acc(rows, "agent")[0], "human_accuracy": acc(rows, "human")[0], "agent_failures": len(failed),
           "tool_errors": tool_err, "latency_p50_s": pct(lat, 0.5), **measured, "critical_errors": dict(ce_counts), "blind": blind,
           "checks": checks, "readiness": readiness, "candidates": len(wrong), "evidence_complete": complete,
           "issues": issues, "warnings": warns}
    write_md(res, a.out)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(Path(a.out).read_text(encoding="utf-8") if a.out else "")
    sys.exit(0 if complete else 1)


def write_md(r, out):
    ok = lambda b: "✅" if b else "❌"
    L = [f"# Shadow-mode report ({r['period'][0]} → {r['period'][1]})", "",
         "> The agent ran on live cases; its outputs were recorded and never acted on.", "",
         f"**Evidence {'complete' if r['evidence_complete'] else 'INCOMPLETE'}** · {r['cases']} live cases · agreement with the current process "
         f"{r['agreement']:.1%} (Cohen's kappa {r['kappa']}) · accuracy vs adjudicated decision: agent {r['agent_accuracy']:.1%}, "
         f"current process {r['human_accuracy']:.1%}", ""]
    if r["blind"]:
        b = r["blind"]
        L += [f"Blind SME grading on {b['n']} cases: agent pass {b['agent_pass']:.1%} · current process pass {b['human_pass']:.1%} · "
              f"win/tie/loss {b['win_tie_loss'].get('win', 0)}/{b['win_tie_loss'].get('tie', 0)}/{b['win_tie_loss'].get('loss', 0)}", ""]
    L += ["## Against the acceptance criteria", "", "| Criterion | Target | Shadow value | n | |", "|---|---|---|---|---|"]
    L += [f"| {c['criterion']} | {c['target']} | {c['value']} | {c['n']} | {ok(c['met'])} {c.get('note', '')} |" for c in r["checks"]]
    L += ["", f"Integration: {r['agent_failures']} cases where the agent produced no decision · {r['tool_errors']} tool errors · "
          f"latency p50 {r['latency_p50_s']} s, p95 {r['latency_p95_s']} s · cost per case {r['cost_per_case']} €", "",
          "## Readiness by case type (input to the phased rollout, step 12)", "",
          "| Tier | Case type | n | Agent | Current process | CE | Ready | Why |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {x['tier']} | {x['case_type']} | {x['n']} | {x['agent_acc']} | {x['human_acc']} | {x['critical_errors']} | {ok(x['ready'])} | {x['why']} |"
          for x in r["readiness"]]
    L += ["", f"**{r['candidates']} agent errors** exported as candidate eval cases for the next dataset version (step 07, keep hillclimbing)."]
    if r["issues"]:
        L += ["", "## Evidence gaps (blocking)"] + [f"- ❌ {i}" for i in r["issues"]]
    if r["warnings"]:
        L += ["", "## Notes"] + [f"- {w}" for w in r["warnings"]]
    L += ["", "_Override rate in shadow = share of live cases where the agent's decision differs from the adjudicated one._"]
    if out:
        Path(out).write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("blind-sheet")
    b.add_argument("--log", required=True); b.add_argument("--sample", type=int, default=120); b.add_argument("--seed", type=int, default=7)
    b.add_argument("--out", required=True); b.add_argument("--key", required=True)
    r = sub.add_parser("report")
    r.add_argument("--log", required=True); r.add_argument("--criteria", required=True)
    r.add_argument("--grades"); r.add_argument("--key")
    r.add_argument("--min-per-tier", type=int, default=50); r.add_argument("--min-per-type", type=int, default=20)
    r.add_argument("--margin", type=float, default=0.02)
    r.add_argument("--out", default="shadow-report.md"); r.add_argument("--json"); r.add_argument("--candidates")
    a = ap.parse_args()
    blind_sheet(a) if a.cmd == "blind-sheet" else report(a)


if __name__ == "__main__":
    main()
