#!/usr/bin/env python3
"""Go-live decision record for an enterprise AI agent (FDE step 11). Deterministic: the evidence decides, people sign.

Usage:
  python golive_check.py --criteria acceptance-criteria.yaml --eval-spec eval-spec.yaml \
     --release-run evals/runs/<id>/results.json --heldout-run evals/runs/<id>/results.json \
     --shadow shadow/shadow-report.json --conformance deploy/conformance-report.md \
     --checklist ../04-golive/production-readiness-checklist.md --deployment deploy/deployment.yaml \
     [--rollout ../05-sustain/rollout.yaml] --decision ../04-golive/golive.yaml --out ../04-golive/decision-record.md

For every signed criterion (tiers, critical errors, operational thresholds) it puts side by side the offline gate
result (release run), the held-out check and the shadow result, and marks it met, not met or waived. It then checks
operations readiness (named agent owner, rollback procedure and trigger, on-call, conformance L1/L2/L4, readiness
checklist complete, training planned) and computes the recommendation:
  no-go               a critical error not met (never waivable), another criterion not met and not waived,
                      or operations not ready
  go with conditions  everything met, with waivers or conditions recorded
  go                  everything met, nothing waived
Finally it validates the recorded decision in golive.yaml: one decision owner (the one named in the criteria), a
decision consistent with the evidence, and sign-off from every approver role of the criteria.
Exit 0 when the decision is recorded, consistent and fully signed; 1 otherwise (the record still shows what is missing).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml


def load(p):
    p = Path(p)
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.suffix in (".yaml", ".yml") else json.loads(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    for k in ("criteria", "eval-spec", "release-run", "heldout-run", "shadow", "conformance", "checklist", "deployment", "decision"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--rollout")
    ap.add_argument("--out", default="decision-record.md")
    a = ap.parse_args()

    crit, spec = load(a.criteria), load(a.eval_spec)
    rel, held, shadow = load(a.release_run), load(a.heldout_run), load(a.shadow)
    dep, dec = load(a.deployment), load(a.decision) or {}
    roll = load(a.rollout) if a.rollout and Path(a.rollout).exists() else None
    evals = spec if isinstance(spec, list) else spec.get("evals", spec.get("gate_evals", []))
    by_crit = {e.get("criterion"): e.get("id") for e in evals if isinstance(e, dict) and e.get("id")}
    waivers = {w["criterion"]: w for w in dec.get("waivers") or []}
    blockers, rows = [], []

    for k, w in waivers.items():
        if k.startswith("critical_error:"):
            blockers.append(f"Waiver on {k}: critical errors cannot be waived")
        if not w.get("justification") or not w.get("approved_by"):
            blockers.append(f"Waiver on {k}: needs a justification and approved_by (risk)")
    if not (crit.get("lock") or {}).get("fingerprint"):
        blockers.append("Acceptance criteria are not locked (step 05)")

    def offline(key):
        eid = by_crit.get(key)
        g = (rel.get("gate_evals") or {}).get(eid) if eid else None
        h = (held.get("gate_evals") or {}).get(eid) if eid else None
        fmt = lambda x: f"{x['metric']} {x['status']}" if x else "—"
        return fmt(g), fmt(h), (g is None or g["status"] == "PASS") and (h is None or h["status"] == "PASS"), g is not None

    def shadow_val(prefix):
        c = next((c for c in shadow.get("checks", []) if c["criterion"].startswith(prefix)), None)
        return (f"{c['value']} (n={c['n']})", c["met"]) if c else ("—", True)

    items = [(f"tier:{t['id']}", f"{t['id']} accuracy ≥ {t['target_accuracy']}", f"{t['id']} accuracy", False) for t in crit["risk_tiers"]]
    items += [(f"critical_error:{c['id']}", f"{c['id']} {c['description']} ≤ {c.get('max_allowed', 0)}", c["id"], True)
              for c in crit.get("critical_errors", [])]
    items += [(f"operational:{m['name']}", f"{m['name']} ≤ {m['threshold']}", m["name"], False) for m in crit.get("operational_metrics", [])]
    for key, label, sprefix, is_ce in items:
        g, h, off_ok, has_off = offline(key)
        s, s_ok = shadow_val(sprefix)
        if not has_off and s == "—":
            status, ok = "no evidence", False
        else:
            ok = off_ok and s_ok
            status = "met" if ok else "not met"
        if not ok and key in waivers:
            if not is_ce:
                status, ok = "waived", True
        if not ok:
            blockers.append(f"{label}: {status}")
        rows.append((label, g, h, s, status, (waivers.get(key) or {}).get("justification", "")))

    if rel.get("gate") != "PASSED":
        blockers.append(f"Release run gate {rel.get('gate')}")
    if held.get("gate") != "PASSED":
        blockers.append(f"Held-out check {held.get('gate')}")
    if (held.get("versions") or {}).get("agent_spec_sha") != (rel.get("versions") or {}).get("agent_spec_sha"):
        blockers.append("Held-out check and release run are not on the same agent spec")
    if not shadow.get("evidence_complete"):
        blockers.append("Shadow evidence incomplete (step 10)")

    # operations readiness
    conf = Path(a.conformance).read_text(encoding="utf-8")
    layers = {l: bool(re.search(rf"\|\s*{l}[^|]*\|\s*\*\*PASS\*\*", conf)) for l in ("L1", "L2", "L4")}
    unchecked = re.findall(r"^\s*- \[ \] (.+)$", Path(a.checklist).read_text(encoding="utf-8"), re.M)
    rb = dep.get("rollback") or {}
    owner = next((c.get("name") for c in dep.get("contacts", []) if c.get("role", "").lower() == "agent owner"), None)
    training = (roll or {}).get("training") or []
    ops = [("Agent owner named", bool(owner), owner or "none in deployment.yaml contacts"),
           ("Rollback procedure", bool(rb.get("procedure")), "deployment.yaml rollback.procedure"),
           ("Rollback trigger actionable without a meeting", bool(rb.get("trigger")), (rb.get("trigger") or {}).get("summary", "not defined: step 12") if isinstance(rb.get("trigger"), dict) else str(rb.get("trigger") or "not defined: step 12")),
           ("On-call and alert destination", bool((dep.get("alerts") or {}).get("on_call")), str((dep.get("alerts") or {}).get("on_call"))),
           ("Conformance L1, L2, L4 passed", all(layers.values()), ", ".join(f"{k} {'PASS' if v else 'not PASS'}" for k, v in layers.items())),
           ("Production readiness checklist complete", not unchecked, f"{len(unchecked)} open item(s)" + (f": {unchecked[0][:60]}…" if unchecked else "")),
           ("Users trained or training scheduled", bool(training) and all(t.get("date") for t in training), f"{len(training)} role(s) in rollout.yaml" if training else "no rollout.yaml training plan"),
           ("Governance documents reflect the new process", bool(dec.get("governance_docs_updated")), str(dec.get("governance_docs_updated") or "not confirmed in golive.yaml"))]
    for name, ok, _ in ops:
        if not ok:
            blockers.append(f"Operations not ready: {name}")

    conditions = dec.get("conditions") or []
    reco = "no-go" if blockers else ("go with conditions" if waivers or conditions else "go")

    # recorded decision
    issues = []
    owner_named = crit.get("decision_owner")
    recorded = (dec.get("decision") or "").replace("_", " ")
    if not recorded:
        issues.append("Decision not recorded yet")
    elif recorded not in ("go", "go with conditions", "no-go", "no go"):
        issues.append(f"Unknown decision {recorded!r}")
    elif recorded == "go" and reco != "go":
        issues.append(f"Recorded 'go' but the evidence gives '{reco}'")
    elif recorded == "go with conditions" and reco == "no-go":
        issues.append("Recorded 'go with conditions' but blockers remain (see above)")
    if recorded and dec.get("decided_by") != owner_named:
        issues.append(f"Decided by {dec.get('decided_by')!r}, but the single decision owner in the criteria is {owner_named!r}")
    signed = {s.get("role") for s in dec.get("signoffs") or [] if s.get("name") and s.get("date")}
    needed = {x["role"] for x in crit.get("approvers", [])}
    if recorded and needed - signed:
        issues.append("Sign-off missing from: " + ", ".join(sorted(needed - signed)))

    ok = lambda b: "✅" if b else "❌"
    L = [f"# Go-live decision record · {crit.get('use_case')}", "",
         f"Prepared {date.today().isoformat()} · criteria v{crit.get('version')} locked {crit.get('lock', {}).get('locked_on')} "
         f"(fingerprint {crit.get('lock', {}).get('fingerprint')}) · release run {rel.get('run_id')} ({rel.get('gate')}) · "
         f"held-out {held.get('run_id')} ({held.get('gate')}) · shadow {shadow.get('cases')} live cases {shadow.get('period')}", "",
         f"## Recommendation from the evidence: **{reco.upper()}**", ""]
    if blockers:
        L += [f"- ❌ {b}" for b in blockers] + [""]
    L += ["## Criteria signed at step 05", "", "| Criterion | Offline gate (release) | Held-out | Shadow (live) | Status | Waiver |", "|---|---|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows]
    L += ["", "## Operations readiness", "", "| Item | | Evidence |", "|---|---|---|"] + [f"| {n} | {ok(o)} | {e} |" for n, o, e in ops]
    L += ["", "## Conditions attached"] + ([f"- {c}" for c in conditions] or ["- none"])
    L += ["", "## Decision", "", f"Single decision owner (from the criteria): **{owner_named}**", "",
          f"- Decision: **{recorded or 'pending'}** · by {dec.get('decided_by') or '—'} · on {dec.get('date') or '—'}",
          f"- Rationale: {dec.get('rationale') or '—'}", "", "| Role | Name | Date |", "|---|---|---|"]
    sig = {s.get("role"): s for s in dec.get("signoffs") or []}
    L += [f"| {r} | {(sig.get(r) or {}).get('name') or '____'} | {(sig.get(r) or {}).get('date') or '____'} |" for r in sorted(needed)]
    if issues:
        L += ["", "## Not yet valid"] + [f"- ❌ {i}" for i in issues]
    else:
        L += ["", "✅ Decision recorded by the single owner, consistent with the evidence, fully signed."]
    Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
