#!/usr/bin/env python3
"""Check the agent spec against the upstream design (FDE step 06).

Usage: python spec_check.py agent-spec.yaml   (paths in `based_on` are resolved relative to the spec)

Fails when: steps differ from the target state (ids, owners) · an agent step uses a tool outside its target-state
tools, unknown to the catalogue, or `never` · an agent step lacks instructions, output_schema, escalate_when or a
known model role · a code step has no hook · a rule has no source · a critical error of the locked criteria is
covered by no rule or code step · the criteria are not locked · not_yet_production is empty.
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


def load(base, rel):
    p = (base / rel).resolve()
    if not p.exists():
        sys.exit(f"Missing upstream file: {p}")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    a = ap.parse_args()
    sp = Path(a.spec)
    s = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
    b = s.get("based_on") or {}
    ts, cat, cr = load(sp.parent, b["target_state"]), load(sp.parent, b["tools"]), load(sp.parent, b["criteria"])
    fails, warns = [], []

    fp = (cr.get("lock") or {}).get("fingerprint")
    body = {k: v for k, v in cr.items() if k not in META}
    if not fp or fp != hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]:
        fails.append("acceptance criteria not locked or changed after lock")

    ts_steps = {x["id"]: x for x in ts.get("steps") or []}
    sp_steps = {x.get("id"): x for x in s.get("steps") or []}
    if list(sp_steps) != [x for x in ts_steps]:
        warns.append(f"step order differs from target state: spec {list(sp_steps)} vs target {list(ts_steps)}")
    for sid in set(ts_steps) - set(sp_steps):
        fails.append(f"target step {sid} missing from the spec")
    for sid in set(sp_steps) - set(ts_steps):
        fails.append(f"spec step {sid} not in the target state")

    entl = {f"{sv['name']}.{t['name']}": t.get("entitlement") for sv in cat.get("servers") or [] for t in sv.get("tools") or []}
    models = s.get("models") or {}
    covered = set()
    for g in s.get("global_rules") or []:
        if not g.get("source"):
            fails.append(f"global rule {g.get('id')}: source missing")
        covered |= set(g.get("covers") or [])
    for g in s.get("output_guardrails") or []:
        for sid in g.get("steps") or []:
            if sid not in sp_steps or sp_steps[sid].get("owner") != "agent":
                fails.append(f"output guardrail {g.get('id')}: {sid} is not an agent step")
        if not set(g.get("mask") or []) <= {"email", "phone", "iban"}:
            fails.append(f"output guardrail {g.get('id')}: mask must be among email, phone, iban")
        covered |= set(g.get("covers") or [])
    for sid, st in sp_steps.items():
        tgt = ts_steps.get(sid) or {}
        if tgt and st.get("owner") != tgt.get("owner"):
            fails.append(f"{sid}: owner {st.get('owner')} differs from target state ({tgt.get('owner')})")
        covered |= set(st.get("covers") or [])
        if st.get("owner") == "code" and not st.get("hook"):
            fails.append(f"{sid}: code step needs a hook function")
        if st.get("owner") == "agent":
            for k in ("instructions", "output_schema", "escalate_when"):
                if not st.get(k):
                    fails.append(f"{sid}: {k} missing")
            if st.get("model_role") not in models or not models.get(st.get("model_role")):
                fails.append(f"{sid}: model_role '{st.get('model_role')}' not set in models")
            for t in st.get("tools") or []:
                if t not in entl:
                    fails.append(f"{sid}: tool {t} not in the catalogue")
                elif entl[t] == "never":
                    fails.append(f"{sid}: tool {t} is 'never'")
                elif t not in (tgt.get("tools") or []):
                    fails.append(f"{sid}: tool {t} is not among this step's tools in the target state")
            for r in st.get("rules") or []:
                if not r.get("source"):
                    fails.append(f"{sid} rule {r.get('id')}: source missing")
                covered |= set(r.get("covers") or [])
    for ce in cr.get("critical_errors") or []:
        if ce["id"] not in covered:
            fails.append(f"critical error {ce['id']} ({ce.get('description')}) is covered by no rule or code step")
    if not s.get("not_yet_production"):
        fails.append("not_yet_production is empty: list what the prototype deliberately does not do")
    for k in s.get("knowledge") or []:
        if not (sp.parent / k.get("path", "")).exists():
            warns.append(f"knowledge file {k.get('path')} not found")

    passed = not fails
    print(f"Spec check: {len(sp_steps)} steps, {sum(x.get('owner') == 'agent' for x in sp_steps.values())} agent steps, "
          f"critical errors covered: {sorted(covered & {c['id'] for c in cr.get('critical_errors') or []})}")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Spec check: {'PASSED' if passed else 'NOT PASSED'}")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
