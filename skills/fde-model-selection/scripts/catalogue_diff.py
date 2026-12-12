#!/usr/bin/env python3
"""Compare two versions of the model catalogue for the weekly LLM watch (FDE step 03).

Usage: python catalogue_diff.py models.previous.yaml models.yaml [--out watch-report.md] [--price-threshold 0.10]

Reports new and removed models, status changes, announced end-of-life dates, price changes above the
threshold, context window changes and benchmark signal changes.
"""
import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")


def index(p):
    return {m["id"]: m for m in (yaml.safe_load(Path(p).read_text(encoding="utf-8")) or {}).get("models", [])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("previous"); ap.add_argument("current")
    ap.add_argument("--out"); ap.add_argument("--price-threshold", type=float, default=0.10)
    a = ap.parse_args()
    old, new = index(a.previous), index(a.current)
    items = []
    for mid in sorted(set(new) - set(old)):
        m = new[mid]
        items.append(f"🆕 New model **{mid}** ({m.get('vendor')}, {m.get('status')}), context {m.get('context_tokens')}")
    for mid in sorted(set(old) - set(new)):
        items.append(f"➖ Removed from catalogue: **{mid}**")
    for mid in sorted(set(old) & set(new)):
        o, n = old[mid], new[mid]
        if o.get("status") != n.get("status"):
            items.append(f"🔁 {mid}: status {o.get('status')} → {n.get('status')}")
        if n.get("end_of_life") and n.get("end_of_life") != o.get("end_of_life"):
            items.append(f"⏳ {mid}: end of life announced for {n['end_of_life']}")
        for k in ("input", "output"):
            po, pn = (o.get("price_per_mtok") or {}).get(k), (n.get("price_per_mtok") or {}).get(k)
            if po and pn and abs(pn - po) / po > a.price_threshold:
                items.append(f"💲 {mid}: {k} price {po} → {pn} ({(pn - po) / po:+.0%})")
        if o.get("context_tokens") != n.get("context_tokens"):
            items.append(f"📏 {mid}: context {o.get('context_tokens')} → {n.get('context_tokens')}")
        for k in ("benchmark_signal", "tool_use_reliability"):
            if o.get(k) != n.get(k):
                items.append(f"📊 {mid}: {k} {o.get(k)} → {n.get(k)}")
    md = "# LLM watch report\n\n" + ("\n".join(f"- {i}" for i in items) if items else "No material change.") + "\n"
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8"); print(f"Wrote {a.out} ({len(items)} changes)")
    else:
        print(md)


if __name__ == "__main__":
    main()
