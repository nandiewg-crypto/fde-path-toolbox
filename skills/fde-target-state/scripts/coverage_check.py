#!/usr/bin/env python3
"""Check the target-state design against the ARD and render the architecture document (FDE step 03).

Usage: python coverage_check.py target-state.yaml --ard ard.md [--out architecture.md] [--json result.json]

Gate checks:
- every current step (ARD §2.1 W ids) is mapped by a target step or dropped with reason and approver
- agent steps have an escalation (when + to); human_review steps have a reviewer
- pattern is on the ladder, justified, and simpler rungs are rejected with a reason
- sub-agents are justified by context or permissions; `next` links are valid
- no target step is designed on a contradiction still open in the ARD
Renders architecture.md: current vs target side by side, target steps, Mermaid flowchart.
Exit code 0 when the gate passes.
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

LADDER = ["code", "single_call", "prompt_chain", "routing", "parallelization",
          "orchestrator_workers", "evaluator_optimizer", "autonomous_agent"]
OWNERS = {"code", "agent", "human_review", "human"}
STOP = {"the", "a", "of", "and", "to", "for", "on", "in", "is", "with", "le", "la", "de", "des", "du", "et"}


def ard_current(text):
    rows = {}
    for m in re.finditer(r"^\|\s*(W\d+)\s*\|(.*)$", text, re.M):
        cells = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
        rows[m.group(1)] = {"actor": cells[0] if cells else "", "action": cells[2] if len(cells) > 2 else ""}
    return rows


def open_contradictions(text):
    m = re.search(r"^##\s+Contradictions to settle\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    topics = []
    if not m:
        return topics
    lines = [l for l in m.group(1).splitlines() if l.strip().startswith("|")]
    if len(lines) < 3:
        return topics
    head = [h.strip().lower() for h in lines[0].strip().strip("|").split("|")]
    for l in lines[2:]:
        row = dict(zip(head, [c.strip() for c in l.strip().strip("|").split("|")]))
        if row.get("topic") and not row.get("resolution"):
            topics.append(row["topic"])
    return topics


def q(s):
    """Escape text for a quoted Mermaid label."""
    return str(s).replace('"', "#quot;")


def words(s):
    return {w for w in re.findall(r"[a-zà-ÿ0-9]+", str(s).lower()) if w not in STOP and len(w) > 2}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target"); ap.add_argument("--ard", required=True)
    ap.add_argument("--out"); ap.add_argument("--json")
    a = ap.parse_args()
    ts = yaml.safe_load(Path(a.target).read_text(encoding="utf-8")) or {}
    ard = Path(a.ard).read_text(encoding="utf-8")
    current = ard_current(ard)
    steps = ts.get("steps") or []
    ids = {s.get("id") for s in steps}
    fails, warns = [], []

    mapped = {w: [s["id"] for s in steps if w in (s.get("from_current") or [])] for w in current}
    dropped = {d.get("current"): d for d in ts.get("dropped") or [] if d.get("current")}
    for w in current:
        if not mapped[w] and w not in dropped:
            fails.append(f"{w} ({current[w]['action']}) is neither mapped nor dropped")
    for w, d in dropped.items():
        if w not in current:
            fails.append(f"dropped {w} is not a current step in the ARD")
        if not d.get("reason") or not d.get("approved_by"):
            fails.append(f"dropped {w} needs a reason and approved_by")
    for s in steps:
        sid = s.get("id")
        for w in s.get("from_current") or []:
            if w not in current:
                fails.append(f"{sid} maps unknown current step {w}")
        own = s.get("owner")
        if own not in OWNERS:
            fails.append(f"{sid}: owner must be one of {sorted(OWNERS)}")
        if own == "agent":
            e = s.get("escalation") or {}
            if not e.get("when") or not e.get("to"):
                fails.append(f"{sid}: agent step needs escalation.when and escalation.to")
        if own == "human_review" and not (s.get("review") or {}).get("by"):
            fails.append(f"{sid}: human_review step needs review.by")
        for n in s.get("next") or []:
            if n not in ids and n != "end":
                fails.append(f"{sid}: next {n} is not a step")
    if any(s.get("owner") == "agent" for s in steps) and not any(s.get("owner") in ("human_review", "human") for s in steps):
        warns.append("agent steps but no human review point: confirm with risk")

    p = ts.get("pattern") or {}
    if p.get("chosen") not in LADDER:
        fails.append(f"pattern.chosen must be one of {LADDER}")
    else:
        if not p.get("rationale"):
            fails.append("pattern.rationale missing")
        lower = LADDER[1:LADDER.index(p["chosen"])]
        rejected = {r.get("pattern"): r.get("why_not") for r in p.get("rejected_simpler") or []}
        missing = [x for x in lower if not rejected.get(x)]
        if missing:
            fails.append("simpler patterns not rejected with a reason: " + ", ".join(missing))
    for sa in ts.get("sub_agents") or []:
        if sa.get("justification") not in ("context", "permissions"):
            fails.append(f"sub-agent {sa.get('name')}: justification must be context or permissions")

    for topic in open_contradictions(ard):
        tw = words(topic)
        hits = [s["id"] for s in steps if tw and tw <= words(" ".join(map(str, s.get("decision_points") or [])) + " " + s.get("name", ""))]
        if hits:
            fails.append(f"steps {', '.join(hits)} rely on '{topic}', still open in the ARD: settle it first")
        else:
            warns.append(f"ARD contradiction still open: {topic}")

    owners_count = {o: sum(s.get("owner") == o for s in steps) for o in OWNERS}
    passed = not fails
    # Render architecture.md
    L = [f"# Architecture: {ts.get('use_case', '')}", "",
         f"**Trigger:** {ts.get('trigger', '')}  ", f"**Pattern:** `{p.get('chosen')}`: {p.get('rationale', '')}", "",
         "Simpler patterns rejected:"] + [f"- `{r.get('pattern')}`: {r.get('why_not')}" for r in p.get("rejected_simpler") or []] + [""]
    L += ["## Current vs target", "", "| Current (ARD) | Today | → Target | Owner |", "|---|---|---|---|"]
    for w, info in current.items():
        tgt = ", ".join(mapped[w]) or f"dropped: {dropped.get(w, {}).get('reason', '?')}"
        own = ", ".join(sorted({s['owner'] for s in steps if s['id'] in mapped[w]})) or "—"
        L.append(f"| {w} | {info['actor']}: {info['action']} | {tgt} | {own} |")
    L += ["", "## Target steps", "", "| ID | Step | Owner | Tools | Model role | Escalation / review |", "|---|---|---|---|---|---|"]
    for s in steps:
        e, r = s.get("escalation") or {}, s.get("review") or {}
        er = f"→ {e.get('to')} when {e.get('when')}" if e.get("to") else (f"review by {r.get('by')} ({r.get('when')})" if r.get("by") else "—")
        L.append(f"| {s['id']} | {s.get('name', '')} | {s.get('owner')} | {', '.join(s.get('tools') or []) or '—'} | {s.get('model_role') or '—'} | {er} |")
    L += ["", "## Diagram", "", "```mermaid", "flowchart TD", f'  start(["{q(ts.get("trigger", "Trigger"))}"])']
    if steps:
        L.append(f"  start --> {steps[0]['id']}")
    for s in steps:
        label = q(s.get("name", s["id"]))
        L.append(f'  {s["id"]}["{s["id"]} · {label}<br/><i>{s.get("owner")}</i>"]:::{s.get("owner")}')
        for n in s.get("next") or []:
            L.append(f"  {s['id']} --> {'finish' if n == 'end' else n}")
        e = s.get("escalation") or {}
        if e.get("to"):
            L.append(f'  {s["id"]} -. "{q(e.get("when"))}" .-> esc_{s["id"]}(["{q(e.get("to"))}"]):::human')
    if any("end" in (s.get("next") or []) for s in steps):
        L.append('  finish(["End"])')
    L += ["  classDef code fill:#e8eef6,stroke:#1f3a5f", "  classDef agent fill:#e7f4ea,stroke:#2e7d32",
          "  classDef human_review fill:#fff4e0,stroke:#b26a00", "  classDef human fill:#f1f1f1,stroke:#6b7280", "```", ""]
    if ts.get("sub_agents"):
        L += ["## Sub-agents"] + [f"- {x.get('name')}: {x.get('justification')} ({x.get('detail', '')})" for x in ts["sub_agents"]] + [""]
    L += ["## Coverage check", f"Owners: " + " · ".join(f"{k} {v}" for k, v in owners_count.items())]
    L += [f"- ❌ {f}" for f in fails] + [f"- ⚠️ {w}" for w in warns] + [f"", f"**Gate 03 (design coverage): {'PASSED' if passed else 'NOT PASSED'}**"]
    if a.out:
        Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Coverage check: {len(current)} current steps, {len(steps)} target steps")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Gate 03 (design coverage): {'PASSED' if passed else 'NOT PASSED'}" + (f" · wrote {a.out}" if a.out else ""))
    if a.json:
        Path(a.json).write_text(json.dumps({"passed": passed, "fails": fails, "warnings": warns}, indent=2), encoding="utf-8")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
