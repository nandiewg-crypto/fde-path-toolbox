#!/usr/bin/env python3
"""Select the cases for an SME demo of the prototype (FDE step 06).

Usage: python select_demo_cases.py pool.jsonl --criteria acceptance-criteria.yaml [--n 8] [--out demo-cases.jsonl]
                                  [--plan demo-plan.md] [--seed 7]

Pool: one sanitized real case per line with `id`, `tier`, `case_type`, `tags` (e.g. "hard", "exception",
"critical_error_prone:CE1") and `input`. The selection guarantees, when the pool allows it: every risk tier, at
least one hard case, one exception, one case per critical error where it could occur; then fills with distinct
case types. The plan orders the demo: a standard case first, then exceptions, hard and critical-error-prone cases.
"""
import argparse
import json
import random
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pool"); ap.add_argument("--criteria", required=True); ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--out", default="demo-cases.jsonl"); ap.add_argument("--plan", default="demo-plan.md"); ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    pool = [json.loads(l) for l in Path(a.pool).read_text(encoding="utf-8").splitlines() if l.strip()]
    cr = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8")) or {}
    rnd = random.Random(a.seed)
    rnd.shuffle(pool)
    chosen, why, gaps = [], {}, []

    def pick(pred, reason):
        for c in chosen:  # a case already selected counts for every coverage it brings
            if pred(c):
                why[c["id"]] += f"; {reason}"
                return True
        for c in pool:
            if c["id"] not in why and pred(c):
                chosen.append(c); why[c["id"]] = reason
                return True
        return False

    if not pick(lambda c: "standard" in (c.get("tags") or []), "standard case to open the demo"):
        gaps.append("no standard case tagged 'standard'")
    for t in cr.get("risk_tiers") or []:
        if not pick(lambda c, t=t: c.get("tier") == t["id"], f"covers {t['id']}"):
            gaps.append(f"no case for {t['id']}")
    for tag in ("exception", "hard"):
        if not pick(lambda c, tag=tag: tag in (c.get("tags") or []), f"{tag} case"):
            gaps.append(f"no '{tag}' case in the pool")
    for ce in cr.get("critical_errors") or []:
        tag = f"critical_error_prone:{ce['id']}"
        if not pick(lambda c, tag=tag: tag in (c.get("tags") or []), f"{ce['id']} could occur ({ce.get('description')})"):
            gaps.append(f"no case where {ce['id']} could occur")
    types_seen = {c.get("case_type") for c in chosen}
    for c in pool:
        if len(chosen) >= a.n:
            break
        if c["id"] not in why and c.get("case_type") not in types_seen:
            chosen.append(c); why[c["id"]] = "new case type"; types_seen.add(c.get("case_type"))
    if len(chosen) > a.n:
        gaps.append(f"{len(chosen)} cases needed to cover tiers, hard, exception and critical errors (> --n {a.n})")

    order = {"standard": 0, "exception": 1, "hard": 2}
    chosen.sort(key=lambda c: min([order.get(t, 3) for t in c.get("tags") or []] + [3]))
    Path(a.out).write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in chosen) + "\n", encoding="utf-8")
    L = ["# SME demo plan", "", f"{len(chosen)} cases from a pool of {len(pool)}.", "",
         "| # | Case | Tier | Type | Why it is in the demo |", "|---|---|---|---|---|"]
    L += [f"| {i} | {c['id']} | {c.get('tier')} | {c.get('case_type')} | {why[c['id']]} |" for i, c in enumerate(chosen, 1)]
    L += ["", "## Gaps"] + ([f"- ⚠️ {g}" for g in gaps] or ["- None"])
    Path(a.plan).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Selected {len(chosen)} cases → {a.out}, plan → {a.plan}" + (f" · {len(gaps)} gaps" if gaps else ""))


if __name__ == "__main__":
    main()
