#!/usr/bin/env python3
"""Check the Agent Requirement Document against the step 02 exit gate.

Usage: python ard_check.py engagement/01-discovery/ard.md [--json result.json]

Gate: DRI review recorded (name + date) · sections 1, 2, 3, 6 without TODO · baseline (§5.1) has at least
one row with value and source · every open question and contradiction has owner and due date ·
workflow rows (§2) carry sources. Exit code 0 when the gate passes, 1 otherwise.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED = {1: "Business problem", 2: "Current-state workflow", 3: "Proposed scope", 4: "Guardrails and human review",
            5: "Evaluation and success criteria", 6: "Security and governance", 7: "Roles, risks and timeline"}
NO_TODO = [1, 2, 3, 6]
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def sections(text):
    parts, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(\d)\.\s", line)
        if m or re.match(r"^##\s+\D", line):
            if cur is not None:
                parts[cur] = "\n".join(buf)
            cur, buf = (int(m.group(1)) if m else line.strip("# ").strip()), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        parts[cur] = "\n".join(buf)
    return parts


def tables(block):
    """Return list of tables: each a list of dict rows keyed by lower-case header."""
    out, lines = [], block.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\|\s*-", lines[i + 1].strip()):
            head = [h.strip().lower() for h in lines[i].strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                row = dict(zip(head, cells + [""] * (len(head) - len(cells))))
                if any(v for v in row.values()):
                    rows.append(row)
                j += 1
            out.append(rows)
            i = j
        else:
            i += 1
    return out


def header_field(text, name):
    m = re.search(rf"^\|\s*{re.escape(name)}\s*\|\s*(.*?)\s*\|", text, re.M | re.I)
    return m.group(1) if m else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ard")
    ap.add_argument("--json")
    a = ap.parse_args()
    text = Path(a.ard).read_text(encoding="utf-8")
    sec = sections(text)
    fails, warns = [], []

    review = header_field(text, "DRI review")
    if not review or review.lower() == "pending" or not DATE.search(review):
        fails.append("DRI review not recorded (expected '<name>, YYYY-MM-DD' in the header table)")
    for n, title in REQUIRED.items():
        if n not in sec:
            fails.append(f"Section {n}. {title} missing")
    for n in NO_TODO:
        if n in sec and "TODO" in sec[n]:
            fails.append(f"Section {n}. {REQUIRED[n]} still contains TODO")
    for n in (4, 5, 7):
        if n in sec and "TODO" in sec[n]:
            warns.append(f"Section {n}. {REQUIRED[n]} has TODO (allowed at this gate, completed in later steps)")

    # Baseline
    base_rows = []
    if 5 in sec:
        m = re.search(r"###\s*5\.1.*?(?=\n###|\Z)", sec[5], re.S)
        for t in tables(m.group(0) if m else ""):
            base_rows += t
    filled = [r for r in base_rows if r.get("value") and r.get("source")]
    if not filled:
        fails.append("Baseline (§5.1) has no row with both a value and a source")
    est = [r.get("metric") for r in filled if "estimate" in (r.get("how measured", "") + r.get("value", "")).lower()]
    if est:
        warns.append("Baseline estimates to confirm with data: " + ", ".join(est))

    # Workflow sources
    if 2 in sec:
        rows = [r for t in tables(sec[2]) for r in t]
        missing = [r for r in rows if "source" in r and not r["source"]]
        if not rows:
            fails.append("Section 2 has no workflow rows")
        if missing:
            fails.append(f"Section 2: {len(missing)} row(s) without source")

    # Owned items
    for name in ("Open questions", "Contradictions to settle"):
        rows = [r for t in tables(sec.get(name, "")) for r in t]
        open_rows = [r for r in rows if r.get("status", "").lower() not in ("closed", "done", "resolved")
                     and not r.get("resolution")]
        bad = [r for r in open_rows if not r.get("owner") or not DATE.search(r.get("due", ""))]
        if bad:
            fails.append(f"{name}: {len(bad)} open item(s) without owner or due date")
        if name == "Contradictions to settle" and open_rows:
            warns.append(f"{len(open_rows)} contradiction(s) still open (owned)")

    passed = not fails
    print(f"ARD check: {Path(a.ard).name}")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Gate 02: {'PASSED' if passed else 'NOT PASSED'}")
    if a.json:
        Path(a.json).write_text(json.dumps({"gate_02_passed": passed, "fails": fails, "warnings": warns,
                                            "dri_review": review}, indent=2, ensure_ascii=False), encoding="utf-8")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
