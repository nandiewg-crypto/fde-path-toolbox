#!/usr/bin/env python3
"""Generate the eval specification skeleton from the locked acceptance criteria (FDE step 05 → 07).

Usage: python build_eval_spec.py acceptance-criteria.yaml --out eval-spec.yaml [--force]

One eval per risk tier (accuracy), per critical error (count, grader = the criterion's detection: code or human),
per operational metric measured offline (latency, cost). Metrics measured in shadow or production are listed
under `not_offline` for steps 10 and 13. Grader specs are left as TODO for the skill to fill.
Refuses criteria that are not locked.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")


META = {"approvers", "lock", "recalibrations"}


def content_fingerprint(c):
    """Same fingerprint as fde-acceptance-criteria/scripts/criteria_check.py."""
    body = {k: v for k, v in c.items() if k not in META}
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("criteria"); ap.add_argument("--out", required=True); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    c = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8")) or {}
    fp = (c.get("lock") or {}).get("fingerprint")
    if not fp:
        sys.exit("Criteria are not locked: run fde-acceptance-criteria to sign and lock them first.")
    if fp != content_fingerprint(c):
        sys.exit("Criteria changed after lock (fingerprint mismatch): re-sign and record the recalibration first.")
    if Path(a.out).exists() and not a.force:
        sys.exit(f"{a.out} exists; use --force to regenerate (hand-written grader specs would be lost).")
    evals, not_offline = [], []
    for t in c.get("risk_tiers") or []:
        evals.append({"id": f"EV-{t['id'].upper()}-ACC", "criterion": f"tier:{t['id']}", "metric": "accuracy",
                      "description": f"Share of {t.get('name', t['id'])} cases judged correct",
                      "grader": {"type": "TODO", "spec": "TODO", "rubric": None, "calibration": None},
                      "threshold": {"op": ">=", "value": t.get("target_accuracy")}, "blocking": True})
    for e in c.get("critical_errors") or []:
        evals.append({"id": f"EV-{e['id']}", "criterion": f"critical_error:{e['id']}", "metric": "count",
                      "description": e.get("description"),
                      "grader": {"type": e.get("detection"), "spec": "TODO", "rubric": None, "calibration": None},
                      "threshold": {"op": "<=", "value": e.get("max_allowed", 0)}, "blocking": True, "hard_fail": True})
    for m in c.get("operational_metrics") or []:
        if m.get("measured_in") == "eval":
            evals.append({"id": f"EV-OPS-{m['name'].upper()}", "criterion": f"operational:{m['name']}", "metric": m["name"],
                          "grader": {"type": "code", "spec": "TODO"}, "threshold": {"op": "<=", "value": m.get("threshold")},
                          "blocking": True})
        else:
            not_offline.append({"criterion": f"operational:{m['name']}", "measured_in": m.get("measured_in"), "threshold": m.get("threshold")})
    for m in c.get("business_metrics") or []:
        not_offline.append({"criterion": f"business:{m['name']}", "measured_in": m.get("measured_in"), "target": m.get("target")})
    spec = {
        "use_case": c.get("use_case"), "criteria_version": c.get("version"), "criteria_fingerprint": fp,
        "dataset_requirements": {
            "source": "production snapshots (all cases over a period), sanitized; synthetic only for first prototypes",
            "per_tier": {t["id"]: t.get("min_eval_cases") for t in c.get("risk_tiers") or []},
            "critical_error_cases": {e["id"]: 20 for e in c.get("critical_errors") or []},
            "held_out_ratio": 0.2, "trials_per_case": 3,
        },
        "evals": evals, "not_offline": not_offline,
    }
    Path(a.out).write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"Wrote {a.out}: {len(evals)} offline evals, {len(not_offline)} metrics for shadow/production · fill every TODO")


if __name__ == "__main__":
    main()
