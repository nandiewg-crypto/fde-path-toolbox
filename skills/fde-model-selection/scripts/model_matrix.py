#!/usr/bin/env python3
"""Filter, score and rank candidate LLMs for one use case (FDE step 03). Deterministic.

Usage:
  python model_matrix.py model-matrix.yaml models.yaml [--out model-selection.md] [--json result.json]
                         [--today YYYY-MM-DD] [--stale-days 30]

1. Excludes models failing a hard constraint (vendor, region, context, capability, status).
2. Requires weights summing to 1 and locked (by + on) before scoring; prints their fingerprint.
3. Computes cost per case and per month at the real volume.
4. Min-max normalizes criteria (cost and latency inverted) and ranks by weighted score.
5. Without pilot results on client cases, the ranking is marked PROVISIONAL (shortlist only).
6. Flags catalogue values older than --stale-days.
"""
import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

CRITERIA = {  # name: higher_is_better
    "quality_client_cases": True, "benchmark_signal": True, "tool_use_reliability": True,
    "cost_per_case": False, "latency_p50_s": False, "vendor_terms": True,
}


def load(p):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8")) or {}


def excluded(m, c):
    reasons = []
    if c.get("allowed_vendors") and m.get("vendor") not in c["allowed_vendors"]:
        reasons.append(f"vendor {m.get('vendor')} not approved")
    regions = set(m.get("regions") or [])
    for r in c.get("required_regions") or []:
        if r not in regions:
            reasons.append(f"region {r} unavailable")
    if (m.get("context_tokens") or 0) < (c.get("min_context_tokens") or 0):
        reasons.append(f"context {m.get('context_tokens')} < {c['min_context_tokens']}")
    caps = set(m.get("capabilities") or [])
    for cap in c.get("required_capabilities") or []:
        if cap not in caps:
            reasons.append(f"missing {cap}")
    if m.get("status") in (c.get("exclude_status") or []):
        reasons.append(f"status {m.get('status')}")
    return reasons


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("matrix"); ap.add_argument("catalogue")
    ap.add_argument("--out"); ap.add_argument("--json")
    ap.add_argument("--today"); ap.add_argument("--stale-days", type=int, default=30)
    a = ap.parse_args()
    mx, cat = load(a.matrix), load(a.catalogue)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    errors, warns = [], []

    w = {k: float(v) for k, v in (mx.get("weights") or {}).items()}
    unknown = set(w) - set(CRITERIA)
    if unknown:
        errors.append(f"unknown criteria in weights: {sorted(unknown)}")
    if abs(sum(w.values()) - 1) > 1e-6:
        errors.append(f"weights sum to {sum(w.values()):.3f}, must be 1")
    lock = mx.get("weights_locked") or {}
    if not lock.get("by") or not lock.get("date"):
        errors.append("weights not locked: set weights_locked.by and .date before showing any score")
    fingerprint = hashlib.sha256(json.dumps(w, sort_keys=True).encode()).hexdigest()[:12]
    if errors:
        print("\n".join("❌ " + e for e in errors)); sys.exit(1)

    vol = mx.get("volume_per_month")
    tpc = mx.get("tokens_per_case") or {}
    pilot = (mx.get("pilot") or {}).get("results") or {}
    terms = mx.get("vendor_terms") or {}
    rows, out_rows = [], []
    for m in cat.get("models") or []:
        mid = m.get("id")
        for s in m.get("sources") or []:
            try:
                age = (today - dt.date.fromisoformat(str(s.get("retrieved_at")))).days
                if age > a.stale_days:
                    warns.append(f"{mid}: {s.get('field')} is {age} days old, refresh before deciding")
            except ValueError:
                warns.append(f"{mid}: {s.get('field')} has no valid retrieved_at")
        if not m.get("sources"):
            warns.append(f"{mid}: no sources, values cannot be trusted")
        why = excluded(m, mx.get("constraints") or {})
        if why:
            out_rows.append((mid, "; ".join(why))); continue
        p = pilot.get(mid) or {}
        tin = p.get("input_tokens") or tpc.get("input")
        tout = p.get("output_tokens") or tpc.get("output")
        price = m.get("price_per_mtok") or {}
        cost = None
        if tin is not None and tout is not None and price.get("input") is not None:
            cost = (tin * price["input"] + tout * price.get("output", 0)) / 1e6
        rows.append({
            "id": mid, "vendor": m.get("vendor"),
            "quality_client_cases": p.get("accuracy"),
            "benchmark_signal": m.get("benchmark_signal"),
            "tool_use_reliability": m.get("tool_use_reliability"),
            "cost_per_case": cost,
            "latency_p50_s": p.get("latency_p50_s", m.get("latency_p50_s")),
            "vendor_terms": terms.get(mid),
            "currency": price.get("currency", ""),
            "monthly_cost": cost * vol if cost is not None and vol else None,
        })
    if not rows:
        print("No candidate passes the constraints."); sys.exit(1)

    provisional = not any(r["quality_client_cases"] is not None for r in rows)
    for crit, higher in CRITERIA.items():
        vals = [r[crit] for r in rows if r[crit] is not None]
        lo, hi = (min(vals), max(vals)) if vals else (0, 0)
        for r in rows:
            v = r[crit]
            if v is None:
                r[f"n_{crit}"] = None
            elif hi == lo:
                r[f"n_{crit}"] = 1.0
            else:
                n = (v - lo) / (hi - lo)
                r[f"n_{crit}"] = n if higher else 1 - n
    for r in rows:
        used = {c: wt for c, wt in w.items() if r.get(f"n_{c}") is not None}
        total = sum(used.values())
        r["score"] = round(sum(r[f"n_{c}"] * wt for c, wt in used.items()) / total, 3) if total else 0
        r["missing"] = [c for c in w if w[c] > 0 and r.get(f"n_{c}") is None]
    rows.sort(key=lambda r: -r["score"])

    def f(v, nd=2):
        return "—" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))

    L = [f"# Model selection: {mx.get('use_case', '')}", "",
         f"Weights locked by {lock['by']} on {lock['date']} · fingerprint `{fingerprint}` · "
         f"volume {vol or '?'} cases/month · tokens per case {tpc.get('input', '?')} in / {tpc.get('output', '?')} out ({tpc.get('source', '?')})", ""]
    L.append("> ⚠️ **PROVISIONAL**: no pilot results on client cases. Use this ranking as a shortlist only; decide after the pilot."
             if provisional else f"> Decision basis: pilot on {(mx.get('pilot') or {}).get('sample_size', '?')} client cases.")
    L += ["", "| Rank | Model | Score | Pilot accuracy | Benchmark | Tool use | Cost/case | Cost/month | Latency p50 | Terms | Missing |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        L.append(f"| {i} | {r['id']} | **{r['score']}** | {f(r['quality_client_cases'])} | {f(r['benchmark_signal'], 0)} | "
                 f"{f(r['tool_use_reliability'], 0)} | {f(r['cost_per_case'], 4)} {r['currency']} | {f(r['monthly_cost'], 0)} {r['currency']} | "
                 f"{f(r['latency_p50_s'], 1)} s | {f(r['vendor_terms'], 0)} | {', '.join(r['missing']) or '—'} |")
    L += ["", "## Excluded by constraints"] + ([f"- {m}: {why}" for m, why in out_rows] or ["_None._"])
    L += ["", "## Data freshness"] + ([f"- ⚠️ {x}" for x in warns] or ["- ✅ All values within freshness limit"])
    L += ["", "## Weights", "| Criterion | Weight |", "|---|---|"] + [f"| {k} | {v:.2f} |" for k, v in w.items()]
    md = "\n".join(L) + "\n"
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8"); print(f"Wrote {a.out}")
    else:
        print(md)
    if a.json:
        Path(a.json).write_text(json.dumps({"provisional": provisional, "fingerprint": fingerprint, "ranking": rows,
                                            "excluded": out_rows, "warnings": warns}, indent=2, default=str), encoding="utf-8")
    print(f"Top: {rows[0]['id']} ({rows[0]['score']}){' PROVISIONAL' if provisional else ''} · {len(out_rows)} excluded · {len(warns)} freshness warnings")


if __name__ == "__main__":
    main()
