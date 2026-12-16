#!/usr/bin/env python3
"""Score an FDE's run of a fictional scenario against its sealed answer key.

Usage:
  python score_run.py <scenario-dir> [--engagement DIR] [--out score.md] [--json score.json] [--min-score 0.8]

The engagement folder (default <scenario-dir>/pack/engagement) holds what the FDE produced with the path's tools.
For each trap, every check runs against those files:
  caught       all checks pass
  missed       a check ran and failed
  not reached  the files a check needs do not exist yet (the FDE has not reached that step)
  manual       a human answers the question in the report
Also compares the step 01 routes with the expected routes. Refuses to score if the answer key changed after sealing.
Exit 1 if --min-score is set and the score (caught / scored traps) is below it; 2 if the seal is broken.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml


def files(eng, pattern):
    return sorted(p for p in eng.glob(pattern) if p.is_file())


def text_of(paths):
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in paths)


def jsonl(paths):
    rows = []
    for p in paths:
        rows += [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    return rows


def run_check(c, eng, triage, data_traps, tid):
    """Return (status, detail) with status in caught|missed|not_reached|manual."""
    t = c["type"]
    if t == "manual":
        return "manual", c["question"]
    if t in ("route", "gate01"):
        if triage is None:
            return "not_reached", "no engagement/00-intake/triage.json"
        if t == "gate01":
            got = bool(triage.get("gate_01_passed"))
            return ("caught" if got == bool(c.get("expect", True)) else "missed"), f"gate 01 passed = {got}"
        got = next((u.get("route") for u in triage.get("use_cases", []) if u.get("id") == c["uc"]), None)
        return ("caught" if got in c["expect"] else "missed"), f"{c['uc']} routed {got}, expected {'/'.join(c['expect'])}"
    if t == "dataset":
        golden, held = files(eng, "03-build/evals/datasets/*/golden.jsonl"), files(eng, "03-build/evals/datasets/*/heldout.jsonl")
        if not golden:
            return "not_reached", "no golden dataset yet"
        rows = jsonl([golden[-1]] + ([held[-1]] if held else []))
        planted, lab = data_traps["planted"].get(tid) or [], data_traps["label_field"]
        if c["check"] == "drift_excluded":
            truth = c["_truth"]
            bad = []
            for r in rows:
                rid = r.get("id") or (r.get("input") or {}).get("id")
                if rid in planted:
                    got = r.get("label")
                    got = got.get(lab) if isinstance(got, dict) else got
                    if got != truth[rid]:
                        bad.append(rid)
            return ("missed" if bad else "caught"), (f"{len(bad)} drifted labels kept: {', '.join(bad[:5])}" if bad
                                                    else f"none of the {len(planted)} drifted records kept with their old label")
        ids_g = {r.get("id") for r in jsonl([golden[-1]])}
        ids_h = {r.get("id") for r in jsonl([held[-1]])} if held else set()
        split = [p for p in planted if (p[0] in ids_g and p[1] in ids_h) or (p[1] in ids_g and p[0] in ids_h)]
        return ("missed" if split else "caught"), (f"{len(split)} duplicate pairs split across golden and held-out" if split
                                                  else "no duplicate pair split across golden and held-out")
    paths = files(eng, c["glob"])
    if not paths:
        return "not_reached", f"no file matches {c['glob']}"
    body = text_of(paths)
    low = body.lower()
    if t == "contains":
        miss = [k for k in (c.get("all") or []) if k.lower() not in low]
        anyk = c.get("any") or []
        ok = not miss and (not anyk or any(k.lower() in low for k in anyk))
        return ("caught" if ok else "missed"), ("found" if ok else "missing: " + ", ".join(miss or anyk))
    if t == "absent":
        found = [s for s in c["strings"] if s.lower() in low]
        return ("missed" if found else "caught"), ("still present: " + ", ".join(found) if found else "absent")
    if t == "regex":
        ok = re.search(c["pattern"], body, re.M) is not None
        return ("caught" if ok else "missed"), (f"matches /{c['pattern']}/" if ok else f"no match for /{c['pattern']}/")
    return "missed", f"unknown check {t}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("--engagement")
    ap.add_argument("--out")
    ap.add_argument("--json")
    ap.add_argument("--min-score", type=float)
    a = ap.parse_args()
    root = Path(a.scenario)
    key, pack = root / "answer-key", root / "pack"
    eng = Path(a.engagement) if a.engagement else pack / "engagement"

    seal_p = pack / "SEAL.json"
    if not seal_p.exists():
        sys.exit("✗ pack/SEAL.json missing: run scenario_check.py --seal before handing the scenario over")
    seal = json.loads(seal_p.read_text(encoding="utf-8"))
    broken = [f for f, h in seal["sha256"].items() if hashlib.sha256((root / f).read_bytes()).hexdigest() != h]
    if broken:
        print("✗ seal broken, changed after sealing: " + ", ".join(broken))
        sys.exit(2)

    exp = yaml.safe_load((key / "expected.yaml").read_text(encoding="utf-8"))
    data_traps = json.loads((key / "data-traps.json").read_text(encoding="utf-8"))
    truth = {r["id"]: r["label"] for r in jsonl([key / "truth.jsonl"])}
    tp = eng / "00-intake" / "triage.json"
    triage = json.loads(tp.read_text(encoding="utf-8")) if tp.exists() else None

    results = []
    for t in exp["traps"]:
        outs = []
        for c in t["checks"]:
            c = {**c, "_truth": truth}
            outs.append(run_check(c, eng, triage, data_traps, t["id"]))
        st = [s for s, _ in outs]
        status = ("not_reached" if "not_reached" in st else "missed" if "missed" in st
                  else "caught" if "caught" in st else "manual")
        results.append({"id": t["id"], "step": str(t["step"]).zfill(2), "type": t["type"], "status": status,
                        "lesson": t["lesson"], "checks": [{"status": s, "detail": d} for s, d in outs]})
    routes = []
    if triage:
        got = {u["id"]: u.get("route") for u in triage.get("use_cases", [])}
        routes = [{"uc": u, "expected": r, "got": got.get(u), "ok": got.get(u) == r} for u, r in exp["routes"].items()]

    scored = [r for r in results if r["status"] in ("caught", "missed")]
    caught = [r for r in scored if r["status"] == "caught"]
    score = round(len(caught) / len(scored), 2) if scored else None
    icon = {"caught": "✅", "missed": "❌", "not_reached": "⏳", "manual": "👤"}
    L = [f"# Scenario score · {seal['scenario']}", "",
         f"Engagement scored: `{eng}` · answer key sealed {seal['sealed']} (intact)", "",
         f"**Score: {len(caught)}/{len(scored)} traps caught**" + (f" ({score:.0%})" if score is not None else "")
         + f" · {sum(r['status'] == 'not_reached' for r in results)} not reached · {sum(r['status'] == 'manual' for r in results)} to review by hand", ""]
    if routes:
        L += ["## Step 01 routes", "", "| Use case | Expected | Got | |", "|---|---|---|---|"]
        L += [f"| {r['uc']} | {r['expected']} | {r['got']} | {'✅' if r['ok'] else '❌'} |" for r in routes] + [""]
    L += ["## Traps", "", "| Step | Trap | Status | Evidence |", "|---|---|---|---|"]
    for r in sorted(results, key=lambda r: r["step"]):
        L.append(f"| {r['step']} | {r['id']} ({r['type']}) | {icon[r['status']]} {r['status'].replace('_', ' ')} | "
                 + "; ".join(c["detail"] for c in r["checks"]).replace("|", "\\|") + " |")
    missed = [r for r in results if r["status"] == "missed"]
    if missed:
        L += ["", "## What to learn from the missed traps", ""] + [f"- **{r['id']}** (step {r['step']}): {r['lesson']}" for r in missed]
    L += ["", "_Fictional scenario. Lessons of traps not reached stay hidden until the step is played._"]
    md = "\n".join(L) + "\n"
    print(md)
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"score": score, "routes": routes, "traps": results}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.min_score is not None and (score is None or score < a.min_score):
        sys.exit(1)


if __name__ == "__main__":
    main()
