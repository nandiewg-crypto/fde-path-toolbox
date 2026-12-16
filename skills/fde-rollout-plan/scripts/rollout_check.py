#!/usr/bin/env python3
"""Check and render the rollout plan of an enterprise AI agent (FDE step 12); write its rollback trigger into the
deployment manifest so the runbook (step 09) and the monitor (step 13) use the same one.

Usage:
  python rollout_check.py rollout.yaml --criteria acceptance-criteria.yaml --shadow shadow-report.json \
     [--out rollout-plan.md] [--apply-trigger deployment.yaml]

Checks (exit 1 on any error):
- mode is full | phased | pilot; a phased rollout has waves; wave 1 contains only case types ready in shadow mode;
  a later wave with a case type not ready names the evidence it waits for; every shadow case type is in a wave or
  explicitly excluded with a reason
- review ladder: starts at go-live; each reduction has a minimum duration, zero critical errors, metric conditions
  on known metrics, and approval by the risk role and the business DRI (reduction on evidence, not intuition)
- cutover: date, handling of cases in flight, communication
- rollback trigger: every condition has a known metric, an operator, a number, a window (rates also a minimum case
  count), is not looser than the signed threshold; plus the action and who acts, so on-call acts without a meeting;
  a drill date is expected before go-live (warning)
- training: every role that reviews or uses the agent has what changes, what stays, how to override, how to report,
  a date; overriding is presented as expected
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

OPS = {">", ">=", "<", "<="}


def load(p):
    p = Path(p)
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.suffix in (".yaml", ".yml") else json.loads(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rollout")
    ap.add_argument("--criteria", required=True)
    ap.add_argument("--shadow", required=True)
    ap.add_argument("--out", default="rollout-plan.md")
    ap.add_argument("--apply-trigger")
    a = ap.parse_args()
    ro, crit, sh = load(a.rollout), load(a.criteria), load(a.shadow)
    errors, warns = [], []

    tiers = {t["id"]: t["target_accuracy"] for t in crit["risk_tiers"]}
    opm = {m["name"]: m["threshold"] for m in crit.get("operational_metrics", [])}
    known = {"critical_errors", "agent_failures", *opm, *(f"qa_accuracy_{t}" for t in tiers)}
    ready = {(x["case_type"]): x for x in sh.get("readiness", [])}

    mode = ro.get("mode")
    if mode not in ("full", "phased", "pilot"):
        errors.append("mode must be full, phased or pilot")
    waves = ro.get("waves") or []
    if mode == "phased" and len(waves) < 2:
        errors.append("a phased rollout needs at least two waves")
    if mode == "full" and any(not x["ready"] for x in ready.values()):
        errors.append("full launch while some case types are not ready in shadow: use phased or pilot, or exclude them")
    covered = set()
    for i, w in enumerate(waves):
        for ct in w.get("case_types") or []:
            covered.add(ct)
            if ct not in ready:
                errors.append(f"{w.get('id')}: case type {ct!r} not seen in shadow mode")
            elif not ready[ct]["ready"]:
                if i == 0:
                    errors.append(f"{w.get('id')}: {ct!r} is not ready in shadow ({ready[ct]['why']}); it cannot be in the first wave")
                elif not (w.get("entry") or {}).get("evidence"):
                    errors.append(f"{w.get('id')}: {ct!r} is not ready in shadow; write the evidence this wave waits for (entry.evidence)")
        if not w.get("start"):
            errors.append(f"{w.get('id')}: start date missing")
    excluded = {e["case_type"]: e for e in ro.get("excluded") or []}
    for e in excluded.values():
        if not e.get("reason"):
            errors.append(f"excluded {e['case_type']!r}: reason missing")
    missing = set(ready) - covered - set(excluded)
    if missing:
        errors.append("case types in no wave and not excluded: " + ", ".join(sorted(missing)))

    risk_roles = {x["role"] for x in crit.get("approvers", []) if x["role"].lower() in ("risk", "compliance")} or {"Risk"}
    ladder = ro.get("review_ladder") or []
    if not ladder or ladder[0].get("from") != "go-live":
        errors.append("review_ladder must start with the level applied from go-live (from: go-live)")
    for lv in ladder[1:]:
        w = lv.get("when") or {}
        if not w.get("weeks_min"):
            errors.append(f"review level {lv.get('level')}: weeks_min missing")
        if w.get("critical_errors") != 0:
            errors.append(f"review level {lv.get('level')}: requires critical_errors: 0")
        for m in (w.get("metrics") or {}):
            if m not in known:
                errors.append(f"review level {lv.get('level')}: unknown metric {m!r} (known: {', '.join(sorted(known))})")
        if not w.get("metrics"):
            errors.append(f"review level {lv.get('level')}: no metric condition: reductions need evidence")
        appr = set(lv.get("approved_by") or [])
        if not appr & risk_roles or not any("dri" in x.lower() or "business" in x.lower() for x in appr):
            errors.append(f"review level {lv.get('level')}: approval by {sorted(risk_roles)} and the business DRI required")

    cut = ro.get("cutover") or {}
    for k in ("date", "in_flight", "comms"):
        if not cut.get(k):
            errors.append(f"cutover.{k} missing")

    trig = ro.get("rollback_trigger") or {}
    conds = trig.get("conditions") or []
    if not conds:
        errors.append("rollback_trigger.conditions missing")
    for c in conds:
        m, op, v = c.get("metric"), c.get("op"), c.get("value")
        if m not in known:
            errors.append(f"trigger: unknown metric {m!r}")
        if op not in OPS or not isinstance(v, (int, float)):
            errors.append(f"trigger {m}: needs op in {sorted(OPS)} and a numeric value")
        if not c.get("window"):
            errors.append(f"trigger {m}: window missing (e.g. 'any single case', '7 days rolling')")
        if m and (m.endswith("_rate") or m.startswith("qa_accuracy")) and not c.get("min_cases"):
            errors.append(f"trigger {m}: rates need min_cases so one bad hour does not roll back")
        if m in opm and isinstance(v, (int, float)) and op in (">", ">=") and v > opm[m]:
            errors.append(f"trigger {m}: {op} {v} is looser than the signed threshold {opm[m]}")
        if m and m.startswith("qa_accuracy") and isinstance(v, (int, float)) and op in ("<", "<=") and v < tiers.get(m[12:], 0) - 0.1:
            warns.append(f"trigger {m}: {op} {v} is far below the target {tiers.get(m[12:])}")
    if conds and not any(c.get("metric") == "critical_errors" for c in conds):
        errors.append("trigger: a confirmed critical error must be a rollback condition")
    for k in ("action", "who"):
        if not trig.get(k):
            errors.append(f"rollback_trigger.{k} missing: on-call must act without a meeting")
    if not (trig.get("drill") or {}).get("date"):
        warns.append("rollback drill not run yet: run it before go-live and record drill.date and drill.result")

    roles = {h["by"] for h in crit.get("hitl", [])}
    trained = {t.get("role") for t in ro.get("training") or []}
    for r in roles - trained:
        errors.append(f"training: no entry for {r!r} (reviews the agent's output)")
    for t in ro.get("training") or []:
        for k in ("what_changes", "what_stays", "how_to_override", "how_to_report", "date"):
            if not t.get(k):
                errors.append(f"training {t.get('role')}: {k} missing")
        if t.get("how_to_override") and re.search(r"\b(only if|exception|avoid)\b", t["how_to_override"], re.I):
            warns.append(f"training {t.get('role')}: overriding should read as expected, not exceptional")

    render(ro, crit, ready, a.out, errors, warns)
    for w in warns:
        print("  ⚠ " + w)
    for e in errors:
        print("  ✗ " + e)
    print("✗ FAILED" if errors else f"✓ PASSED · plan written to {a.out}")
    if errors:
        sys.exit(1)
    if a.apply_trigger:
        apply(a.apply_trigger, trig, a.rollout)


def summary(trig):
    parts = [f"{c['metric']} {c['op']} {c['value']} ({c['window']}" + (f", min {c['min_cases']} cases" if c.get("min_cases") else "") + ")"
             for c in trig["conditions"]]
    return "Roll back if " + " OR ".join(parts) + f". Action: {trig['action']}. Who: {trig['who']}."


def apply(dep_path, trig, src):
    p = Path(dep_path)
    text = p.read_text(encoding="utf-8")
    val = {"summary": summary(trig), "conditions": trig["conditions"], "action": trig["action"], "who": trig["who"], "source": Path(src).name}
    line = "  trigger: " + json.dumps(val, ensure_ascii=False)
    new, n = re.subn(r"^  trigger:.*$", line, text, count=1, flags=re.M)
    if not n:
        sys.exit(f"✗ no 'rollback: … trigger:' line in {dep_path}")
    p.write_text(new, encoding="utf-8")
    print(f"🔁 rollback trigger written to {dep_path}: regenerate the runbook (fde-runbook)")


def render(ro, crit, ready, out, errors, warns):
    L = [f"# Rollout plan · {crit.get('use_case')}", "", f"Mode: **{ro.get('mode')}** · status: {'checked' if not errors else 'DRAFT (see errors)'}", "",
         "## Waves", "", "| Wave | Start | Case types | Entry evidence |", "|---|---|---|---|"]
    for w in ro.get("waves") or []:
        L.append(f"| {w.get('id')} | {w.get('start')} | {', '.join(w.get('case_types') or [])} | {(w.get('entry') or {}).get('evidence', 'ready in shadow mode')} |")
    for e in ro.get("excluded") or []:
        L.append(f"| excluded | — | {e['case_type']} | {e['reason']} |")
    L += ["", "## Human review ladder", "", "| Level | Review | Applies when | Approved by |", "|---|---|---|---|"]
    for lv in ro.get("review_ladder") or []:
        w = lv.get("when") or {}
        cond = "from go-live" if lv.get("from") == "go-live" else (f"≥ {w.get('weeks_min')} weeks, 0 critical errors, "
                                                                     + ", ".join(f"{k} {v}" for k, v in (w.get("metrics") or {}).items()))
        L.append(f"| {lv.get('level')} | {lv.get('review')} | {cond} | {', '.join(lv.get('approved_by') or ['—'])} |")
    c = ro.get("cutover") or {}
    L += ["", "## Cutover", "", f"- Date: {c.get('date')}", f"- Cases in flight: {c.get('in_flight')}", f"- Communication: {c.get('comms')}"]
    t = ro.get("rollback_trigger") or {}
    if t.get("conditions"):
        L += ["", "## Rollback trigger (on-call acts without a meeting)", "", summary(t) if t.get("action") and t.get("who") else "",
              f"- Drill: {(t.get('drill') or {}).get('date') or 'not run yet'} {(t.get('drill') or {}).get('result') or ''}"]
    L += ["", "## Training and change management", "", "| Role | What changes | What stays | How to override | How to report | Date |", "|---|---|---|---|---|---|"]
    for x in ro.get("training") or []:
        L.append(f"| {x.get('role')} | {x.get('what_changes')} | {x.get('what_stays')} | {x.get('how_to_override')} | {x.get('how_to_report')} | {x.get('date')} |")
    if ro.get("comms"):
        L += ["", "## Communication"] + [f"- {m}" for m in ro["comms"]]
    L += ["", "## Approvals"] + [f"- {x.get('role')}: {x.get('name') or '____'} {x.get('date') or ''}" for x in ro.get("approvals") or []]
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
