#!/usr/bin/env python3
"""Score and route AI use cases (FDE step 01). Deterministic: the model never computes the route.

Usage:
  python score_and_route.py use-cases.yaml [--out triage-report.md] [--json triage.json]

Input: engagement/00-intake/use-cases.yaml (see assets/use-cases.template.yaml).
Rules: references/scoring.md. Output triage.json is read by the fde-roadmap skill.
"""
import argparse
import json
import sys
from pathlib import Path

TECH = ["orchestration", "judgment", "steerability", "verifiable_output", "definability"]
COMM = ["business_value", "volume", "error_tolerance", "compensating_controls", "durability"]
READY = ["systems", "process_knowledge", "data_access", "people", "security", "measurability"]
REDIRECT_OPTIONS = ["existing_product", "plain_code", "ml_model", "solver"]
ROUTES = ["Build", "Delay", "Redirect", "Backlog"]
QUADRANTS = {  # (strong technical, strong commercial)
    (True, True): "Top priority",
    (False, True): "Prove it technically (over-engineering risk)",
    (True, False): "Prove it economically (with human controls)",
    (False, False): "Deprioritize",
}
FITS = {"yes", "partial", "no", "unknown"}


def load(path):
    text = Path(path).read_text(encoding="utf-8")
    if str(path).endswith((".yaml", ".yml")):
        try:
            import yaml
        except ImportError:
            sys.exit("PyYAML is required for YAML input: pip install pyyaml (or pass JSON)")
        return yaml.safe_load(text)
    return json.loads(text)


def scores(group, keys, uc_id, missing):
    out = {}
    for k in keys:
        v = (group or {}).get(k)
        if v is None:
            missing.append(k)
            v = 0
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 3:
            raise ValueError(f"{uc_id}: score {k}={v!r} must be a number from 0 to 3")
        out[k] = float(v)
    return out, sum(out.values()) / len(out)


def route(uc):
    uid = uc.get("id", "?")
    missing = []
    t, t_mean = scores(uc.get("technical"), TECH, uid, missing)
    c, c_mean = scores(uc.get("commercial"), COMM, uid, missing)
    r, r_mean = scores(uc.get("readiness"), READY, uid, missing)
    options = uc.get("options") or {}
    for name, o in options.items():
        fit = (o or {}).get("fit", "unknown")
        if fit not in FITS:
            raise ValueError(f"{uid}: options.{name}.fit={fit!r} must be one of {sorted(FITS)}")
    reasons, blockers = [], []
    cheaper = [k for k in REDIRECT_OPTIONS if (options.get(k) or {}).get("fit") == "yes"]

    # Checkpoint 1: agent-shaped = technical shape AND commercial shape, and no cheaper option fits
    tech_ok = t_mean >= 1.5 and t["definability"] > 0 and t["verifiable_output"] > 0
    comm_ok = c_mean >= 1.5
    shaped = tech_ok and comm_ok and not cheaper
    if cheaper:
        reasons.append("Not an agent: a cheaper option fits (" + ", ".join(cheaper) + ").")
    if not tech_ok:
        reasons.append(f"Weak technical shape ({t_mean:.1f}/3; definability {t['definability']:.0f}, "
                       f"verifiable output {t['verifiable_output']:.0f}).")
    if not comm_ok:
        reasons.append(f"Weak commercial shape ({c_mean:.1f}/3).")
    if shaped:
        reasons.append("Agent-shaped: strong technical and commercial shape.")

    # Checkpoint 2: ready to build = no readiness block at 1/3 or below
    for k in READY:
        if r[k] <= 1:
            note = (uc.get("blockers") or {}).get(k, "no unblock plan written")
            blockers.append(f"{k.replace('_', ' ')} {r[k]:.0f}/3: {note}")
    ready = not blockers
    reasons.append("Ready to build." if ready else "Not ready: gaps to close first.")

    # Four outcomes (Anthropic FDE playbook, step 01)
    auto = {(True, True): "Build", (True, False): "Delay",
            (False, True): "Redirect", (False, False): "Backlog"}[(shaped, ready)]
    quadrant = QUADRANTS[(t_mean >= 1.5, c_mean >= 1.5)]
    final = auto
    ov = uc.get("override")
    if ov:
        if ov.get("route") not in ROUTES or not ov.get("reason"):
            raise ValueError(f"{uid}: override needs route in {ROUTES} and a written reason")
        final = ov["route"]
        reasons.append(f"Override from {auto}: {ov['reason']}")

    reqs = uc.get("access_requests") or []
    started = [a for a in reqs if (a or {}).get("status") in ("filed", "granted")]
    goal = None
    if final == "Build":
        goal = {"business_dri": bool(uc.get("business_dri")), "access_requests_started": bool(started)}
    rec = uc.get("recommendation") or {}
    if rec.get("option") and rec["option"] not in options:
        raise ValueError(f"{uid}: recommendation.option {rec['option']!r} is not a key of options")

    return {
        "id": uid, "name": uc.get("name", ""), "owner": uc.get("owner", ""),
        "business_dri": uc.get("business_dri"), "description": uc.get("description", ""),
        "route": final, "auto_route": auto, "agent_shaped": shaped, "ready": ready, "quadrant": quadrant,
        "priority": round(0.5 * c_mean + 0.2 * t_mean + 0.3 * r_mean, 2),
        "technical": round(t_mean, 2), "business": round(c_mean, 2), "readiness": round(r_mean, 2),
        "technical_detail": t, "business_detail": c, "readiness_detail": r,
        "reasons": reasons, "blockers": blockers, "missing": sorted(set(missing)),
        "recommendation": rec, "decision": uc.get("decision") or {"status": "pending"},
        "access_requests": reqs, "status_reason": uc.get("status_reason") or "", "goal": goal,
    }


def report(res):
    count = {k: sum(x["route"] == k for x in res) for k in ROUTES}
    L = ["# Use-case triage report (FDE step 01)", "",
         "**Summary:** " + " · ".join(f"{k}: {v}" for k, v in count.items()), "",
         "| ID | Use case | Owner | Status | Priority | Technical | Business | Readiness |",
         "|---|---|---|---|---|---|---|---|"]
    for x in sorted(res, key=lambda x: (ROUTES.index(x["route"]), -x["priority"])):
        L.append(f"| {x['id']} | {x['name']} | {x['owner']} | **{x['route']}** | {x['priority']} | "
                 f"{x['technical']} | {x['business']} | {x['readiness']} |")
    L += ["", "## Rationale"]
    for x in res:
        L.append(f"### {x['id']} {x['name']}: {x['route']}")
        L.append(f"- Quadrant (technical × commercial): {x['quadrant']}")
        L += [f"- {r}" for r in x["reasons"]] + [f"- Blocker: {b}" for b in x["blockers"]]
        if x["recommendation"].get("option"):
            L.append(f"- Recommended option: **{x['recommendation']['option']}**. {x['recommendation'].get('rationale', '')}")
        if x["missing"]:
            L.append(f"- Missing scores (counted as 0, confirm): {', '.join(x['missing'])}")
    builds = [x for x in res if x["route"] == "Build"]
    ok = [x for x in builds if x["goal"]["business_dri"] and x["goal"]["access_requests_started"]]
    L += ["", "## Step 01 goal: at least one Build with a named business DRI and access requests started"]
    for x in builds:
        g = x["goal"]
        L.append(f"- {x['id']}: DRI {'✅ ' + str(x['business_dri']) if g['business_dri'] else '❌ missing'} · "
                 f"access requests {'✅ started' if g['access_requests_started'] else '❌ not started'}")
    L += ["", f"**Gate 01: {'PASSED' if ok else 'NOT PASSED'}**"
          + ("" if ok else (" (no Build use case)" if not builds else " (DRI or access requests missing)"))]
    return "\n".join(L) + "\n", bool(ok)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--out", help="markdown report (default: stdout)")
    ap.add_argument("--json", help="results JSON, read by fde-roadmap (default: triage.json next to input)")
    a = ap.parse_args()
    ucs = (load(a.input) or {}).get("use_cases")
    if not ucs:
        sys.exit("No `use_cases` list found in input.")
    try:
        res = [route(uc) for uc in ucs]
    except ValueError as e:
        sys.exit(f"Invalid input: {e}")
    md, passed = report(res)
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
        print(f"Wrote {a.out}")
    else:
        print(md)
    jp = Path(a.json) if a.json else Path(a.input).with_name("triage.json")
    jp.write_text(json.dumps({"gate_01_passed": passed, "use_cases": res}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {jp} (gate 01 {'passed' if passed else 'not passed'})")


if __name__ == "__main__":
    main()
