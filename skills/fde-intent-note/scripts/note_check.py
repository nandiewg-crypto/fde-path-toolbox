#!/usr/bin/env python3
"""Check a Deployment Intent Note (FDE step 02) before it goes to sponsors.

Usage: python note_check.py intent-note.md --ard ard.md [--findings findings.json] [--max-words 450]

Checks: the ARD has a recorded DRI review (gate prerequisite) · the seven sections exist (English or
French headings) · one page (word limit) · every figure in the note appears in the ARD or findings ·
the decision section contains a date. Exit code 0 when all checks pass.
"""
import argparse
import re
import sys
from pathlib import Path

SECTIONS = [
    ("Problem", "Problème"), ("What we intend to deploy", "Ce que nous voulons déployer"), ("Scope", "Périmètre"),
    ("Who is affected", "Qui est concerné"), ("Success measure", "Mesure du succès"),
    ("Top risks", "Principaux risques"), ("Decision expected", "Décision attendue"),
]
DATE = re.compile(r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}")
NUM = re.compile(r"(?<![\w.])\d[\d\s.,]*\d(?:\s?%|\s?k€|\s?€|\s?min|\s?h)?|(?<![\w.])\d(?:\s?%)?(?![\w])")


def norm_num(s):
    return re.sub(r"[\s,.  ]", "", s)


def section_body(text, names):
    for n in names:
        m = re.search(rf"^##\s+{re.escape(n)}\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S | re.I)
        if m:
            return m.group(1)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("note")
    ap.add_argument("--ard", required=True)
    ap.add_argument("--findings")
    ap.add_argument("--max-words", type=int, default=450)
    a = ap.parse_args()
    note = Path(a.note).read_text(encoding="utf-8")
    ard = Path(a.ard).read_text(encoding="utf-8")
    corpus = ard + (Path(a.findings).read_text(encoding="utf-8") if a.findings else "")
    fails, warns = [], []

    m = re.search(r"^\|\s*DRI review\s*\|\s*(.*?)\s*\|", ard, re.M | re.I)
    if not m or not DATE.search(m.group(1)):
        fails.append("ARD has no recorded DRI review: write the note after gate 02 (run ard_check.py)")

    bodies = {}
    for names in SECTIONS:
        b = section_body(note, names)
        if b is None:
            fails.append(f"Missing section: {names[0]} / {names[1]}")
        else:
            bodies[names[0]] = b
            if not b.strip() or "<" in b and ">" in b and re.search(r"<[^>]{3,}>", b):
                fails.append(f"Section '{names[0]}' is empty or still has template placeholders")

    words = len(re.findall(r"\w+", re.sub(r"^#.*$", "", note, flags=re.M)))
    if words > a.max_words:
        fails.append(f"Too long for one page: {words} words (max {a.max_words})")

    corpus_nums = {norm_num(x) for x in NUM.findall(corpus)}
    header_dates = set(DATE.findall(note.split("\n## ", 1)[0]))
    untraced = []
    body = re.sub(r"^#.*$", "", note, flags=re.M)
    body = re.sub(r"^\s*\d+[.)]\s", "", body, flags=re.M)                       # list markers
    body = re.sub(r"§\s?\d+(\.\d+)*", "", body)                                  # section refs
    body = re.sub(r"(?i)\b(steps?|étapes?|phases?)\s+\d+(\s*(à|to|-|–|et|and)\s*\d+)?", "", body)  # step refs
    body = re.sub(r"\bv\d+(\.\d+)*", "", body)                                    # versions
    for raw in NUM.findall(body):
        n = norm_num(re.sub(r"[%€a-z]", "", raw, flags=re.I))
        if len(n) <= 1 or any(raw.strip() in d for d in header_dates) or DATE.search(raw):
            continue
        if n not in {re.sub(r"[%€a-z]", "", c, flags=re.I) for c in corpus_nums}:
            untraced.append(raw.strip())
    if untraced:
        fails.append("Figures not found in the ARD or findings: " + ", ".join(sorted(set(untraced))))

    dec = bodies.get("Decision expected", "")
    if dec and not DATE.search(dec):
        fails.append("Decision expected has no date")
    if "TODO" in note:
        fails.append("Note still contains TODO")

    print(f"Intent note check: {Path(a.note).name} ({words} words)")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print("Ready for sponsors" if not fails else "Not ready")
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
