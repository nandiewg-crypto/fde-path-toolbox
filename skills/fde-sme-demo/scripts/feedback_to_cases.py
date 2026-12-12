#!/usr/bin/env python3
"""Turn SME demo feedback into candidate eval cases and ARD updates (FDE step 06 → 07).

Usage: python feedback_to_cases.py feedback.csv --run runs/<timestamp>/ --cases demo-cases.jsonl
                                   [--out candidate-eval-cases.jsonl] [--report demo-feedback.md] [--date YYYY-MM-DD]

feedback.csv columns: case_id, step, sme_role, verdict (ok | wrong | partial | missing), sme_expected (JSON or
text), rationale, ard_ref (empty = rule not in the ARD yet), severity (critical | major | minor).
Every row becomes a labelled candidate case for the golden dataset (step 07), with the agent's output from the
trace, the SME label and its rationale. Rationale without an ARD reference becomes a proposed ARD update.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

VERDICTS = {"ok", "wrong", "partial", "missing"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("feedback"); ap.add_argument("--run", required=True); ap.add_argument("--cases", required=True)
    ap.add_argument("--out", default="candidate-eval-cases.jsonl"); ap.add_argument("--report", default="demo-feedback.md")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    cases = {c["id"]: c for c in (json.loads(l) for l in Path(a.cases).read_text(encoding="utf-8").splitlines() if l.strip())}
    rows = list(csv.DictReader(Path(a.feedback).open(encoding="utf-8")))
    errors, out, ard_updates = [], [], []
    for i, r in enumerate(rows, 2):
        cid, step, verdict = r.get("case_id", "").strip(), r.get("step", "").strip(), r.get("verdict", "").strip().lower()
        if cid not in cases:
            errors.append(f"line {i}: unknown case {cid}"); continue
        if verdict not in VERDICTS:
            errors.append(f"line {i}: verdict must be one of {sorted(VERDICTS)}"); continue
        if verdict != "ok" and not r.get("rationale", "").strip():
            errors.append(f"line {i}: a {verdict} verdict needs the SME's rationale"); continue
        trace_p = Path(a.run) / f"{cid}.json"
        agent_out = None
        if trace_p.exists():
            st = json.loads(trace_p.read_text(encoding="utf-8")).get("state") or {}
            agent_out = st.get(step)
        exp = r.get("sme_expected", "").strip()
        try:
            exp = json.loads(exp) if exp else None
        except ValueError:
            pass
        out.append({"case_id": cid, "input": cases[cid].get("input"), "tier": cases[cid].get("tier"),
                    "case_type": cases[cid].get("case_type"), "step": step, "verdict": verdict,
                    "agent_output": agent_out, "sme_label": agent_out if verdict == "ok" else exp,
                    "rationale": r.get("rationale", "").strip(), "severity": r.get("severity", "").strip() or None,
                    "labelled_by": r.get("sme_role", "").strip(), "source": f"SME demo {a.date}, run {Path(a.run).name}",
                    "status": "candidate"})
        if verdict != "ok" and not r.get("ard_ref", "").strip():
            ard_updates.append((cid, step, r.get("rationale", "").strip(), r.get("sme_role", "").strip()))
    if errors:
        print("\n".join("❌ " + e for e in errors)); sys.exit(1)
    Path(a.out).write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n", encoding="utf-8")
    by_step = Counter((x["step"], x["verdict"]) for x in out)
    steps = sorted({x["step"] for x in out})
    L = [f"# SME demo feedback ({a.date})", "", f"{len(out)} reactions on {len({x['case_id'] for x in out})} cases, run `{Path(a.run).name}`.", "",
         "| Step | ok | partial | wrong | missing |", "|---|---|---|---|---|"]
    L += [f"| {s} | " + " | ".join(str(by_step[(s, v)]) for v in ("ok", "partial", "wrong", "missing")) + " |" for s in steps]
    crit = [x for x in out if x["severity"] == "critical" and x["verdict"] != "ok"]
    L += ["", "## Critical findings"] + ([f"- {x['case_id']} {x['step']}: {x['rationale']}" for x in crit] or ["- None"])
    L += ["", "## Proposed ARD updates (rules not in the ARD yet)"] + ([f"- {c} {s}: {t} _(from {who})_" for c, s, t, who in ard_updates] or ["- None"])
    L += ["", f"Candidate eval cases: `{a.out}` → review with SMEs, then add to the golden dataset in step 07."]
    Path(a.report).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Wrote {len(out)} candidate eval cases → {a.out}; report → {a.report} ({len(ard_updates)} ARD updates proposed)")


if __name__ == "__main__":
    main()
