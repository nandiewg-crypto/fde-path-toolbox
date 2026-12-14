#!/usr/bin/env python3
"""Validate the graders before trusting any score (FDE step 07).

Usage:
  python validate_graders.py graders.yaml --dataset evals/datasets/v1 [--calibration calibration.csv] [--out graders-report.md]

1. Coverage: every eval of eval-spec.yaml has a gate grader of the same type family; critical errors are graded by
   code or a human; model graders have a rubric file; diagnostics declare their layer.
2. Null baselines (FDE-Bench): three trivial agents run through the graders on the golden set without calling any
   model: `empty` (no output), `echo` (outputs copy the input), `majority` (every graded field set to the most frequent
   label). A gate accuracy grader that a null agent passes at its threshold is broken (or the threshold meaningless).
3. Calibration: for each model grader, agreement and Cohen's kappa between judge and SME on calibration.csv
   (case_id, eval_id, judge_pass, sme_pass); needs agreement >= the spec minimum on >= the spec sample.
Exit code 0 when coverage, null baselines and calibration pass.
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")
sys.path.insert(0, str(Path(__file__).parent))
import grader_lib as gl  # noqa: E402

LAYERS = {"retrieval", "generation", "safety", "agent_behaviour", "operations"}


def output_paths(cfg):
    for key in ("pass_if", "violation_if"):
        for c in cfg.get(key) or []:
            if str(c["path"]).startswith("output."):
                yield c


def set_path(d, path, value):
    parts = path.split(".")[1:]
    for p in parts[:-1]:
        d = d.setdefault(p, {})
    d[parts[-1]] = value


def null_results(kind, cases, cfgs):
    freq = {}
    if kind == "majority":
        for cfg in cfgs:
            for c in output_paths(cfg):
                if "ref" in c and c["ref"] not in freq:
                    vals = [json.dumps(gl.get({"label": x.get("label") or {}}, c["ref"]), sort_keys=True, default=str) for x in cases]
                    freq[c["ref"]] = json.loads(Counter(v for v in vals if v != json.dumps(None)).most_common(1)[0][0]) if vals else None
    recs = []
    for case in cases:
        state = {"input": case.get("input")}
        for cfg in cfgs:
            for c in output_paths(cfg):
                if kind == "echo":
                    set_path(state, c["path"], case.get("input"))
                elif kind == "majority" and "ref" in c:
                    set_path(state, c["path"], freq.get(c["ref"]))
        recs.append((case, 1, {"status": "completed", "state": state, "events": [], "duration_s": 0}))
    return recs


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None, None
    agree = sum(a == b for a, b in pairs) / n
    pj, ps = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pj * ps + (1 - pj) * (1 - ps)
    return round(agree, 3), (round((agree - pe) / (1 - pe), 3) if pe < 1 else 1.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("graders"); ap.add_argument("--dataset", required=True)
    ap.add_argument("--calibration"); ap.add_argument("--out")
    a = ap.parse_args()
    gp = Path(a.graders)
    g = yaml.safe_load(gp.read_text(encoding="utf-8")) or {}
    spec = yaml.safe_load((gp.parent / g["eval_spec"]).read_text(encoding="utf-8")) or {}
    gate, diag = g.get("gate") or {}, g.get("diagnostic") or {}
    fails, warns, info = [], [], []

    # 1. coverage
    evals = {e["id"]: e for e in spec.get("evals") or []}
    for eid, e in evals.items():
        cfg = gate.get(eid)
        st = (e.get("grader") or {}).get("type")
        if not cfg:
            fails.append(f"{eid}: no gate grader"); continue
        gt = cfg.get("type", "code")
        if gt != st:
            fails.append(f"{eid}: grader type {gt} differs from eval-spec ({st})")
        if str(e.get("criterion", "")).startswith("critical_error:") and gt == "model":
            fails.append(f"{eid}: critical error graded by a model")
        if "threshold" in cfg:
            fails.append(f"{eid}: thresholds live in eval-spec.yaml only, remove it from graders.yaml")
    for eid in set(gate) - set(evals):
        fails.append(f"gate grader {eid} has no eval in eval-spec.yaml")
    for eid, cfg in {**gate, **diag}.items():
        if cfg.get("type") == "model" and not (gp.parent / str(cfg.get("rubric", ""))).is_file():
            fails.append(f"{eid}: model grader rubric not found ({cfg.get('rubric')})")
    for eid, cfg in diag.items():
        if cfg.get("layer") not in LAYERS:
            fails.append(f"{eid}: diagnostic layer must be one of {sorted(LAYERS)}")
    if not 4 <= len(diag) <= 6:
        warns.append(f"{len(diag)} diagnostic evals: the metrics map recommends 4-6")

    # 2. null baselines
    ds = Path(a.dataset)
    cases = [json.loads(l) for l in (ds / "golden.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    match_cfgs = [c for c in {**gate, **diag}.values() if c.get("kind") in ("match", "count")]
    null_rows = []
    for kind in ("empty", "echo", "majority"):
        recs = null_results(kind, cases, match_cfgs)
        for eid, cfg in {**gate, **diag}.items():
            if cfg.get("kind") not in ("match", "count") or cfg.get("type", "code") != "code":
                continue
            res = gl.grade(eid, cfg, recs)
            m = res["metric"]
            th = (evals.get(eid) or {}).get("threshold") or {}
            passed = None
            if th and m is not None:
                passed = m >= th["value"] if th["op"] == ">=" else m <= th["value"]
            null_rows.append((kind, eid, m, passed))
            if cfg["kind"] == "match" and passed:
                (fails if eid in gate else warns).append(f"{eid}: the '{kind}' null agent passes ({m} vs {th['op']} {th['value']}): grader or threshold is meaningless")
            elif cfg["kind"] == "match" and th and m is not None and th["op"] == ">=" and m >= th["value"] - 0.10:
                warns.append(f"{eid}: the '{kind}' null agent scores {m}, within 10 points of the threshold {th['value']}: the bar is barely above a trivial agent")
            elif cfg["kind"] == "match" and eid in diag and m and m >= (cfg.get("target") or 1):
                warns.append(f"{eid}: the '{kind}' null agent reaches the diagnostic target ({m})")
            elif cfg["kind"] == "count" and passed:
                info.append(f"{eid}: a '{kind}' agent commits no {eid} violation by doing nothing; the gate relies on the accuracy evals too")

    # 3. calibration
    calib_rows = []
    model_cfgs = {eid: cfg for eid, cfg in {**gate, **diag}.items() if cfg.get("type") == "model"}
    pairs = {}
    if a.calibration and Path(a.calibration).exists():
        for r in csv.DictReader(Path(a.calibration).open(encoding="utf-8")):
            if r.get("sme_pass", "").strip() in ("0", "1"):
                pairs.setdefault(r["eval_id"], []).append((int(r["judge_pass"]), int(r["sme_pass"])))
    for eid, cfg in model_cfgs.items():
        cal = ((evals.get(eid) or {}).get("grader") or {}).get("calibration") or cfg.get("calibration") or {}
        need_n, need_a = cal.get("sample", 20), cal.get("sme_agreement_min", 0.8)
        agr, kap = kappa(pairs.get(eid, []))
        n = len(pairs.get(eid, []))
        calib_rows.append((eid, n, agr, kap, need_n, need_a))
        if n < need_n or agr is None or agr < need_a:
            (fails if eid in gate else warns).append(
                f"{eid}: judge not calibrated (agreement {agr} on {n} SME labels; need >= {need_a} on >= {need_n})")

    passed = not fails
    L = ["# Graders validation (FDE step 07)", "", f"Dataset `{ds.name}` ({len(cases)} golden cases) · {len(gate)} gate graders · {len(diag)} diagnostic graders", "",
         "## Null baselines", "| Null agent | Eval | Metric | Meets gate threshold? |", "|---|---|---|---|"]
    L += [f"| {k} | {e} | {m} | {'—' if p is None else ('⚠️ yes' if p else 'no')} |" for k, e, m, p in null_rows]
    L += ["", "## Judge calibration", "| Eval | SME labels | Agreement | Kappa | Required |", "|---|---|---|---|---|"]
    L += [f"| {e} | {n} | {ag} | {k} | ≥ {na} on ≥ {nn} |" for e, n, ag, k, nn, na in calib_rows] or ["| — | | | | |"]
    L += ["", f"**Graders validation: {'PASSED' if passed else 'NOT PASSED'}**"] + [f"- ❌ {f}" for f in fails] + [f"- ⚠️ {w}" for w in warns] + [f"- ℹ️ {i}" for i in info]
    if a.out:
        Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Graders validation: {'PASSED' if passed else 'NOT PASSED'}" + (f" · wrote {a.out}" if a.out else ""))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
