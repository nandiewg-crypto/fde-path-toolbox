#!/usr/bin/env python3
"""Check that the eval specification faithfully covers the locked acceptance criteria (FDE step 05 → 07).

Usage: python eval_spec_check.py eval-spec.yaml --criteria acceptance-criteria.yaml [--out eval-spec.md]

Fails when: the spec was built on another criteria version (fingerprint) · a tier, critical error or offline
operational metric has no eval · a critical error is graded by a model · a model grader has no rubric or SME
calibration (agreement >= 0.8 on >= 20 cases) · a threshold differs from the criteria · a grader spec is TODO ·
dataset requirements are below the criteria minimums · a shadow/production metric is missing from not_offline.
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

GRADERS = {"code", "model", "human"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--criteria", required=True); ap.add_argument("--out")
    a = ap.parse_args()
    s = yaml.safe_load(Path(a.spec).read_text(encoding="utf-8")) or {}
    c = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8")) or {}
    fails, warns = [], []
    fp = (c.get("lock") or {}).get("fingerprint")
    if not fp:
        fails.append("criteria are not locked")
    elif fp != content_fingerprint(c):
        fails.append("criteria changed after lock (fingerprint mismatch): re-sign first")
    elif s.get("criteria_fingerprint") != fp:
        fails.append(f"spec built on criteria {s.get('criteria_fingerprint')}, current lock is {fp}: regenerate or update")

    by_crit = {}
    for e in s.get("evals") or []:
        by_crit.setdefault(e.get("criterion"), []).append(e)
        g = e.get("grader") or {}
        gt, eid = g.get("type"), e.get("id")
        if gt not in GRADERS:
            fails.append(f"{eid}: grader type must be code, model or human (now {gt})")
        if not g.get("spec") or "TODO" in str(g.get("spec")):
            fails.append(f"{eid}: grader spec missing (TODO)")
        if gt == "model":
            if not g.get("rubric"):
                fails.append(f"{eid}: model grader needs an SME rubric")
            cal = g.get("calibration") or {}
            if (cal.get("sme_agreement_min") or 0) < 0.8 or (cal.get("sample") or 0) < 20:
                fails.append(f"{eid}: model grader needs SME calibration (agreement >= 0.8 on >= 20 cases)")
        if str(e.get("criterion", "")).startswith("critical_error:") and gt == "model":
            fails.append(f"{eid}: critical errors are graded by code or a human, never by a model alone")

    def expect(crit, value, op):
        evs = by_crit.get(crit) or []
        if not evs:
            fails.append(f"no eval for {crit}")
            return
        for e in evs:
            th = e.get("threshold") or {}
            if th.get("value") != value or th.get("op") != op:
                fails.append(f"{e.get('id')}: threshold {th.get('op')} {th.get('value')} differs from criteria {op} {value}")

    for t in c.get("risk_tiers") or []:
        expect(f"tier:{t['id']}", t.get("target_accuracy"), ">=")
    for e in c.get("critical_errors") or []:
        expect(f"critical_error:{e['id']}", e.get("max_allowed", 0), "<=")
        for ev in by_crit.get(f"critical_error:{e['id']}") or []:
            if (ev.get("grader") or {}).get("type") != e.get("detection"):
                warns.append(f"{ev.get('id')}: grader type differs from criteria detection ({e.get('detection')})")
    offline_names = []
    for m in c.get("operational_metrics") or []:
        if m.get("measured_in") == "eval":
            expect(f"operational:{m['name']}", m.get("threshold"), "<=")
            offline_names.append(m["name"])
    later = {x.get("criterion") for x in s.get("not_offline") or []}
    for m in c.get("operational_metrics") or []:
        if m.get("measured_in") != "eval" and f"operational:{m['name']}" not in later:
            fails.append(f"operational:{m['name']} (measured in {m.get('measured_in')}) missing from not_offline")
    for m in c.get("business_metrics") or []:
        if f"business:{m['name']}" not in later:
            fails.append(f"business:{m['name']} missing from not_offline")

    dr = s.get("dataset_requirements") or {}
    for t in c.get("risk_tiers") or []:
        if (dr.get("per_tier") or {}).get(t["id"], 0) < (t.get("min_eval_cases") or 0):
            fails.append(f"dataset: tier {t['id']} needs at least {t.get('min_eval_cases')} cases")
    for e in c.get("critical_errors") or []:
        if not (dr.get("critical_error_cases") or {}).get(e["id"]):
            fails.append(f"dataset: no cases planned where {e['id']} could occur")
    if not 0.1 <= (dr.get("held_out_ratio") or 0) <= 0.4:
        warns.append("held_out_ratio outside 0.1-0.4")
    if (dr.get("trials_per_case") or 1) < 2:
        warns.append("one trial per case: agents are non-deterministic, use 3+")

    passed = not fails
    if a.out:
        L = [f"# Eval specification: {s.get('use_case', '')}", "",
             f"Built on criteria v{s.get('criteria_version')} (fingerprint `{s.get('criteria_fingerprint')}`)", "",
             "| Eval | Criterion | Grader | Threshold | Blocking |", "|---|---|---|---|---|"]
        for e in s.get("evals") or []:
            th = e.get("threshold") or {}
            L.append(f"| {e.get('id')} | {e.get('criterion')} | {(e.get('grader') or {}).get('type')} | {th.get('op')} {th.get('value')} | "
                     f"{'hard fail' if e.get('hard_fail') else ('yes' if e.get('blocking') else 'no')} |")
        L += ["", "## Measured later (shadow / production)"] + [f"- {x.get('criterion')}: {x.get('measured_in')}" for x in s.get("not_offline") or []]
        L += ["", "## Dataset requirements", f"- Per tier: {dr.get('per_tier')}", f"- Critical-error cases: {dr.get('critical_error_cases')}",
              f"- Held-out ratio: {dr.get('held_out_ratio')} · trials per case: {dr.get('trials_per_case')}", f"- Source: {dr.get('source')}",
              "", f"**Bridge check: {'PASSED' if passed else 'NOT PASSED'}**"] + [f"- ❌ {f}" for f in fails] + [f"- ⚠️ {w}" for w in warns]
        Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(s.get('evals') or [])} evals for {len(by_crit)} criteria")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Bridge check: {'PASSED' if passed else 'NOT PASSED'}" + (f" · wrote {a.out}" if a.out else ""))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
