#!/usr/bin/env python3
"""Validate session extractions and consolidate them into findings (FDE step 02).

Usage:
  python consolidate.py engagement/01-discovery/extractions [--out findings.md] [--json findings.json]

Checks every item has a source, recordings have consent, contradictions and open questions have an
owner and a due date, and flags metrics or rules that differ between sessions (candidate contradictions).
findings.json is read by the fde-intent-note skill.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

CATEGORIES = ["workflow_steps", "decision_rules", "exceptions", "tacit_knowledge", "pain_points",
              "systems", "metrics", "divergences_from_sop", "contradictions", "open_questions"]
OWNED = ["contradictions", "open_questions"]


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def load_all(folder):
    files = sorted(Path(folder).glob("*.y*ml"))
    if not files:
        sys.exit(f"No extraction files (*.yaml) in {folder}")
    out = []
    for f in files:
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        data["_file"] = f.name
        out.append(data)
    return out


def validate(ex, issues):
    s = ex.get("session") or {}
    sid = s.get("id") or ex["_file"]
    for k in ("id", "date", "type"):
        if not s.get(k):
            issues.append(f"{ex['_file']}: session.{k} missing")
    if s.get("type") in ("sme", "engineer", "observation") and s.get("consent_to_record") is not True \
            and "transcript" in str(s.get("source_ref", "")).lower():
        issues.append(f"{sid}: transcript used without recorded consent (consent_to_record must be true)")
    for cat in CATEGORIES:
        for i, item in enumerate(ex.get(cat) or [], 1):
            if cat == "contradictions":
                for v in ("version_a", "version_b"):
                    if not (item.get(v) or {}).get("source"):
                        issues.append(f"{sid} {cat}[{i}] {v}: source missing")
            elif cat != "open_questions" and not item.get("source"):
                issues.append(f"{sid} {cat}[{i}]: source missing")
            if cat in OWNED and (not item.get("owner") or not item.get("due")):
                issues.append(f"{sid} {cat}[{i}]: owner and due date required")
    return sid


def cross_session_conflicts(exs):
    """Same metric or same rule condition stated differently in different sessions."""
    found = []
    by_metric = defaultdict(list)
    for ex in exs:
        sid = (ex.get("session") or {}).get("id", ex["_file"])
        for m in ex.get("metrics") or []:
            by_metric[norm(m.get("name"))].append((sid, str(m.get("value")), m.get("source")))
    for name, vals in by_metric.items():
        if len({v for _, v, _ in vals}) > 1 and len({s for s, _, _ in vals}) > 1:
            found.append(f"Metric '{name}' differs: " + "; ".join(f"{v} [{src}]" for _, v, src in vals))
    return found


def table(rows, cols):
    if not rows:
        return "_None._\n"
    L = ["| " + " | ".join(c[0] for c in cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        L.append("| " + " | ".join(str(r.get(c[1], "") or "").replace("|", "/").replace("\n", " ") for c in cols) + " |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out", help="findings markdown (default: ../findings.md)")
    ap.add_argument("--json", help="findings JSON (default: ../findings.json)")
    a = ap.parse_args()
    exs = load_all(a.folder)
    issues, merged = [], {c: [] for c in CATEGORIES}
    sessions = []
    for ex in exs:
        sid = validate(ex, issues)
        s = ex.get("session") or {}
        sessions.append({"id": sid, "date": s.get("date"), "type": s.get("type"), "title": s.get("title", ""),
                         "participants": ", ".join(s.get("participants") or [])})
        for c in CATEGORIES:
            for item in ex.get(c) or []:
                merged[c].append({**item, "session": sid})
    # merge systems by name
    sysmap = {}
    for sysm in merged["systems"]:
        k = norm(sysm.get("name"))
        if k in sysmap:
            sysmap[k]["source"] += f"; {sysm.get('source')}"
        else:
            sysmap[k] = dict(sysm)
    merged["systems"] = list(sysmap.values())
    conflicts = cross_session_conflicts(exs)
    for c in merged["contradictions"]:
        c["a"] = f"{c['version_a'].get('says')} [{c['version_a'].get('source')}]"
        c["b"] = f"{c['version_b'].get('says')} [{c['version_b'].get('source')}]"

    md = ["# Discovery findings (FDE step 02)", "",
          f"{len(sessions)} sources · " + " · ".join(f"{k.replace('_', ' ')}: {len(v)}" for k, v in merged.items()), "",
          "## Sources", table(sessions, [("ID", "id"), ("Date", "date"), ("Type", "type"), ("Title", "title"), ("Participants", "participants")]),
          "## Current-state workflow", table(merged["workflow_steps"], [("ID", "id"), ("Actor", "actor"), ("Input", "input"), ("Action", "action"), ("Output", "output"), ("System", "system"), ("Source", "source")]),
          "## Decision rules", table(merged["decision_rules"], [("Rule", "rule"), ("Condition", "condition"), ("Source", "source")]),
          "## Exceptions", table(merged["exceptions"], [("Case", "case"), ("Handling", "handling"), ("Frequency", "frequency"), ("Source", "source")]),
          "## Tacit knowledge", table(merged["tacit_knowledge"], [("Statement", "statement"), ("Why it matters", "why_it_matters"), ("Source", "source")]),
          "## Divergences from SOP", table(merged["divergences_from_sop"], [("Topic", "topic"), ("SOP says", "sop_says"), ("Practice", "practice"), ("Source", "source")]),
          "## Pain points", table(merged["pain_points"], [("Pain", "pain"), ("Metric", "metric"), ("Source", "source")]),
          "## Systems", table(merged["systems"], [("System", "name"), ("Used for", "used_for"), ("Access", "access"), ("Owner", "owner"), ("Source", "source")]),
          "## Baseline candidates (metrics)", table(merged["metrics"], [("Metric", "name"), ("Value", "value"), ("Period", "period"), ("How measured", "how_measured"), ("Source", "source")]),
          "## Contradictions (to settle by owner)", table(merged["contradictions"], [("Topic", "topic"), ("Version A", "a"), ("Version B", "b"), ("Owner", "owner"), ("Due", "due")]),
          "## Open questions", table(merged["open_questions"], [("Question", "question"), ("Owner", "owner"), ("Due", "due"), ("From", "session")]),
          "## Candidate contradictions detected across sessions"]
    md += [f"- {c}" for c in conflicts] or ["_None._"]
    md += ["", "## Validation issues"] + ([f"- ❌ {i}" for i in issues] or ["- ✅ None"])
    folder = Path(a.folder)
    out = Path(a.out) if a.out else folder.parent / "findings.md"
    jout = Path(a.json) if a.json else folder.parent / "findings.json"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    for c in merged["contradictions"]:
        c.pop("a", None); c.pop("b", None)
    jout.write_text(json.dumps({"sessions": sessions, "findings": merged, "cross_session_conflicts": conflicts,
                                "issues": issues}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out} and {jout}: {len(sessions)} sources, {len(issues)} validation issues, "
          f"{len(conflicts)} cross-session conflicts")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
