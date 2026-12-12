#!/usr/bin/env python3
"""Check, fingerprint and render the acceptance criteria (FDE step 05).

Usage:
  python criteria_check.py acceptance-criteria.yaml [--tools tools.yaml] [--target target-state.yaml]
                           [--out acceptance-criteria.md] [--print-fingerprint]

Gate: complete criteria (tiers with targets, critical errors detected by code or human, HITL steps, entitlements,
interaction, business metrics with baseline, operational thresholds) · a single decision owner · every approver
signed · locked fingerprint matches the content · at most one recalibration · entitlements match tools.yaml ·
HITL steps exist in the target state. --print-fingerprint prints the fingerprint to store in lock.fingerprint.
"""
import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

META = {"approvers", "lock", "recalibrations"}


def fingerprint(c):
    body = {k: v for k, v in c.items() if k not in META}
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]


def d(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("criteria"); ap.add_argument("--tools"); ap.add_argument("--target")
    ap.add_argument("--out"); ap.add_argument("--print-fingerprint", action="store_true")
    a = ap.parse_args()
    c = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8")) or {}
    fp = fingerprint(c)
    if a.print_fingerprint:
        print(fp); return
    fails, warns = [], []

    tiers = c.get("risk_tiers") or []
    tier_ids = {t.get("id") for t in tiers}
    if not tiers:
        fails.append("no risk tiers")
    for t in tiers:
        v = t.get("target_accuracy")
        if not isinstance(v, (int, float)) or not 0 < v <= 1:
            fails.append(f"tier {t.get('id')}: target_accuracy must be between 0 and 1")
        if not t.get("examples"):
            warns.append(f"tier {t.get('id')}: no examples, anchor it with real cases")
    ces = c.get("critical_errors") or []
    if not ces:
        fails.append("no critical errors listed: ask risk 'what result would make you say no?'")
    for e in ces:
        if e.get("detection") not in ("code", "human"):
            fails.append(f"{e.get('id')}: detection must be code or human, never an LLM judge alone")
        if e.get("tier") not in tier_ids:
            fails.append(f"{e.get('id')}: unknown tier {e.get('tier')}")
        if not e.get("owner"):
            fails.append(f"{e.get('id')}: owner missing")
    if not c.get("decision_owner"):
        fails.append("no single go-live decision owner")

    steps = set()
    if a.target:
        steps = {s.get("id") for s in (yaml.safe_load(Path(a.target).read_text(encoding="utf-8")) or {}).get("steps") or []}
    for h in c.get("hitl") or []:
        if not h.get("by") or not h.get("reduction_rule"):
            fails.append(f"HITL {h.get('step')}: 'by' and 'reduction_rule' required")
        if steps and h.get("step") not in steps:
            fails.append(f"HITL step {h.get('step')} not in the target state")
    if not c.get("hitl"):
        warns.append("no human-in-the-loop checkpoint: confirm with risk")

    ent = c.get("entitlements") or {}
    if a.tools:
        cat = yaml.safe_load(Path(a.tools).read_text(encoding="utf-8")) or {}
        tool_ent = {f"{s['name']}.{t['name']}": t.get("entitlement") for s in cat.get("servers") or [] for t in s.get("tools") or []}
        crit_ent = {t: k for k in ("read", "write", "never") for t in ent.get(k) or []}
        for t, e in tool_ent.items():
            if crit_ent.get(t) != e:
                fails.append(f"entitlement mismatch for {t}: catalogue {e}, criteria {crit_ent.get(t)}")
        for t in set(crit_ent) - set(tool_ent):
            fails.append(f"entitlement for unknown tool {t}")
    for k in ("where_shown", "explanation", "override"):
        if not (c.get("interaction") or {}).get(k):
            fails.append(f"interaction.{k} missing")
    for m in c.get("business_metrics") or []:
        if not m.get("baseline") or not m.get("target"):
            fails.append(f"business metric {m.get('name')}: baseline and target required")
    if not c.get("business_metrics"):
        fails.append("no business metric")
    for m in c.get("operational_metrics") or []:
        if m.get("threshold") is None:
            fails.append(f"operational metric {m.get('name')}: threshold missing")

    appr = c.get("approvers") or []
    unsigned = [x.get("role") for x in appr if not x.get("name") or not d(x.get("signed_on"))]
    lock = c.get("lock") or {}
    recs = c.get("recalibrations") or []
    if len(recs) > 1:
        fails.append(f"{len(recs)} recalibrations recorded: only one is allowed")
    if unsigned:
        fails.append("not signed by: " + ", ".join(unsigned))
    if not lock.get("fingerprint"):
        fails.append(f"not locked: after signatures, set lock.fingerprint to {fp} and lock.locked_on")
    elif lock["fingerprint"] != fp:
        fails.append(f"content changed after lock (locked {lock['fingerprint']}, now {fp}): re-sign and record a recalibration")
    if recs and lock.get("fingerprint"):
        r = recs[-1]
        if r.get("new_fingerprint") != lock["fingerprint"]:
            fails.append("recalibration new_fingerprint does not match the current lock")
        rd = d(r.get("date"))
        late = [x.get("role") for x in appr if rd and d(x.get("signed_on")) and d(x.get("signed_on")) < rd]
        if late:
            fails.append("approvers must re-sign after the recalibration: " + ", ".join(late))
    locked_on = d(lock.get("locked_on"))
    if lock.get("fingerprint") and not locked_on:
        fails.append("lock.locked_on missing")

    passed = not fails
    if a.out:
        L = [f"# Acceptance criteria: {c.get('use_case', '')} (v{c.get('version', '')})", "",
             f"**Decision owner:** {c.get('decision_owner') or 'to name'} · **Fingerprint:** `{fp}` · "
             f"**Locked:** {lock.get('locked_on') or 'not yet'}", "", "## Risk tiers and targets",
             "| Tier | Description | Target accuracy | Min eval cases |", "|---|---|---|---|"]
        L += [f"| {t.get('name')} ({t.get('id')}) | {t.get('description')} | {t.get('target_accuracy')} | {t.get('min_eval_cases')} |" for t in tiers]
        L += ["", "## Critical errors (block go-live)", "| ID | Error | Detection | Max allowed | Owner |", "|---|---|---|---|---|"]
        L += [f"| {e.get('id')} | {e.get('description')} | {e.get('detection')} | {e.get('max_allowed', 0)} | {e.get('owner')} |" for e in ces]
        L += ["", "## Human in the loop", "| Step | By | When | Reduction rule |", "|---|---|---|---|"]
        L += [f"| {h.get('step')} | {h.get('by')} | {h.get('when')} | {h.get('reduction_rule')} |" for h in c.get("hitl") or []]
        L += ["", "## Entitlements"] + [f"- **{k}**: {', '.join(ent.get(k) or []) or '—'}" for k in ("read", "write", "never")]
        i = c.get("interaction") or {}
        L += ["", "## Interaction", f"- Shown in: {i.get('where_shown')}", f"- Explanation: {i.get('explanation')}", f"- Override: {i.get('override')}"]
        L += ["", "## Business metrics", "| Metric | Baseline | Target | Measured in |", "|---|---|---|---|"]
        L += [f"| {m.get('name')} | {m.get('baseline')} ({m.get('baseline_source', '')}) | {m.get('target')} | {m.get('measured_in')} |" for m in c.get("business_metrics") or []]
        L += ["", "## Operational metrics", "| Metric | Threshold | Measured in |", "|---|---|---|"]
        L += [f"| {m.get('name')} | {m.get('threshold')} | {m.get('measured_in')} |" for m in c.get("operational_metrics") or []]
        L += ["", "## Signatures", "| Role | Name | Signed on |", "|---|---|---|"]
        L += [f"| {x.get('role')} | {x.get('name') or ''} | {x.get('signed_on') or ''} |" for x in appr]
        if recs:
            L += ["", "## Recalibration"] + [f"- {r.get('date')}: {r.get('reason')} ({r.get('previous_fingerprint')} → {r.get('new_fingerprint')})" for r in recs]
        L += ["", f"**Gate 05: {'PASSED' if passed else 'NOT PASSED'}**"] + [f"- ❌ {f}" for f in fails] + [f"- ⚠️ {w}" for w in warns]
        Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Criteria fingerprint: {fp}")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Gate 05: {'PASSED' if passed else 'NOT PASSED'}" + (f" · wrote {a.out}" if a.out else ""))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
