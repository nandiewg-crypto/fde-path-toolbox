#!/usr/bin/env python3
"""Build, freeze and version the golden dataset and its held-out set (FDE step 07).

Usage:
  python build_dataset.py --eval-spec eval-spec.yaml --sources cases.jsonl [more.jsonl ...] --out evals/datasets \
      --version v1 [--candidates candidate-eval-cases.jsonl] [--previous evals/datasets/v0] [--corrections corrections.yaml] [--seed 7]

Each source case: id, tier, case_type, tags, input, label {...}, rationale, source. Candidate cases from the SME demo
(step 06) are added only when `status: approved`. A frozen version directory is never overwritten.

Checks: labels with rationale · no duplicate IDs · cases per tier and per critical error (tag
critical_error_prone:<CE>) at least as required by eval-spec.yaml · personal-data patterns in inputs (sanitization).
Split: held-out share of eval-spec, stratified by tier. Writes golden.jsonl, heldout.jsonl, manifest.json
(fingerprints, counts, proportions, eval-spec fingerprint, previous version, changelog).
"""
import argparse
import datetime as dt
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

PII = {"email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "phone": re.compile(r"(?<!\w)\+?\d[\d .-]{8,}\d(?!\w)"),
       "iban": re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")}


def read_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--eval-spec", required=True); ap.add_argument("--sources", nargs="+", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--version", required=True)
    ap.add_argument("--candidates"); ap.add_argument("--previous"); ap.add_argument("--corrections")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    vdir = Path(a.out) / a.version
    if vdir.exists():
        sys.exit(f"{vdir} exists and is frozen. Build a new version instead.")
    spec = yaml.safe_load(Path(a.eval_spec).read_text(encoding="utf-8")) or {}
    req = spec.get("dataset_requirements") or {}
    fails, warns, changelog = [], [], []

    cases = []
    for s in a.sources:
        for c in read_jsonl(s):
            c.setdefault("source", Path(s).name)
            cases.append(c)
    if a.candidates:
        cand = read_jsonl(a.candidates)
        appr = [c for c in cand if c.get("status") == "approved"]
        for c in appr:
            cases.append({"id": c["case_id"], "tier": c.get("tier"), "case_type": c.get("case_type"), "tags": c.get("tags", []),
                          "input": c.get("input"), "label": c.get("sme_label"), "rationale": c.get("rationale"),
                          "source": c.get("source", "SME demo")})
            changelog.append({"action": "add", "id": c["case_id"], "reason": f"SME demo candidate approved ({c.get('labelled_by', '')})"})
        if len(appr) < len(cand):
            warns.append(f"{len(cand) - len(appr)} demo candidates not approved yet (status != approved): left out")

    if a.corrections:
        corr = (yaml.safe_load(Path(a.corrections).read_text(encoding="utf-8")) or {}).get("corrections") or []
        index = {c["id"]: c for c in cases}
        for k in corr:
            if k.get("id") not in index or not k.get("reason") or k.get("action") not in ("remove", "relabel"):
                fails.append(f"correction {k}: needs a known id, action remove|relabel and a reason"); continue
            if k["action"] == "remove":
                cases = [c for c in cases if c["id"] != k["id"]]
            else:
                index[k["id"]]["label"], index[k["id"]]["rationale"] = k["new_label"], k.get("new_rationale", index[k["id"]].get("rationale"))
            changelog.append({"action": k["action"], "id": k["id"], "reason": k["reason"]})

    ids = Counter(c.get("id") for c in cases)
    for i, n in ids.items():
        if n > 1:
            fails.append(f"duplicate case id {i}")
    for c in cases:
        if not c.get("label"):
            fails.append(f"{c.get('id')}: label missing")
        if not str(c.get("rationale") or "").strip():
            fails.append(f"{c.get('id')}: rationale missing (keep the reasoning behind each label)")
        if c.get("input") is None:
            fails.append(f"{c.get('id')}: input missing (freeze the input as the agent sees it)")
        txt = json.dumps(c.get("input"), ensure_ascii=False)
        for kind, rx in PII.items():
            if rx.search(txt):
                warns.append(f"{c.get('id')}: possible {kind} in input, check sanitization")

    tiers = Counter(c.get("tier") for c in cases)
    for t, need in (req.get("per_tier") or {}).items():
        if tiers.get(t, 0) < (need or 0):
            fails.append(f"tier {t}: {tiers.get(t, 0)} cases, eval-spec requires {need}")
    for ce, need in (req.get("critical_error_cases") or {}).items():
        have = sum(f"critical_error_prone:{ce}" in (c.get("tags") or []) for c in cases)
        if have < need:
            fails.append(f"{ce}: {have} cases where it could occur, eval-spec requires {need}")
    synthetic = sum("synthetic" in (c.get("tags") or []) for c in cases)
    if synthetic:
        warns.append(f"{synthetic} synthetic cases: acceptable for first prototypes only, replace with real snapshots")

    if fails:
        print("\n".join("❌ " + f for f in fails)); sys.exit(1)

    ratio = req.get("held_out_ratio", 0.2)
    rnd = random.Random(a.seed)
    by_tier = defaultdict(list)
    for c in sorted(cases, key=lambda c: c["id"]):
        by_tier[c.get("tier")].append(c)
    golden, heldout = [], []
    for t, lst in by_tier.items():
        rnd.shuffle(lst)
        k = max(1, round(len(lst) * ratio)) if len(lst) > 1 else 0
        heldout += lst[:k]
        golden += lst[k:]
    vdir.mkdir(parents=True)
    for name, rows in (("golden.jsonl", golden), ("heldout.jsonl", heldout)):
        (vdir / name).write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in sorted(rows, key=lambda c: c["id"])) + "\n", encoding="utf-8")
    prev = json.loads((Path(a.previous) / "manifest.json").read_text()) if a.previous else None
    manifest = {
        "version": a.version, "created": dt.date.today().isoformat(), "frozen": True,
        "eval_spec_fingerprint": spec.get("criteria_fingerprint"), "seed": a.seed,
        "files": {"golden.jsonl": sha(vdir / "golden.jsonl"), "heldout.jsonl": sha(vdir / "heldout.jsonl")},
        "counts": {"total": len(cases), "golden": len(golden), "heldout": len(heldout)},
        "proportions": {"tier": dict(tiers), "case_type": dict(Counter(c.get("case_type") for c in cases))},
        "sources": sorted({str(c.get("source")) for c in cases}),
        "previous_version": prev and prev["version"], "changelog": changelog, "warnings": warns,
    }
    (vdir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    for w in warns[:10]:
        print(f"⚠️  {w}")
    if len(warns) > 10:
        print(f"⚠️  … {len(warns) - 10} more warnings in manifest.json")
    print(f"Froze {vdir}: {len(golden)} golden + {len(heldout)} held-out cases · tiers {dict(tiers)} · "
          f"fingerprints {manifest['files']}")


if __name__ == "__main__":
    main()
