#!/usr/bin/env python3
"""One command to run every eval case, grade it and report (FDE step 07, used again in step 08).

Usage:
  python run_evals.py --dataset evals/datasets/v1 --graders evals/graders.yaml \
      --spec agent-spec.yaml --prompts prompts/ --servers mcp-servers/ --hooks hooks.py \
      --provider replay|anthropic|openai|gemini [--split golden|heldout --release] [--trials N] \
      [--human-grades human-grades.csv] [--out evals/runs] [--label "what changed"] [--fail-on-gate] [--keep-traces]

1. Verifies the dataset is frozen (fingerprints in manifest.json). The held-out split needs --release and is logged.
2. Runs each case N times through the step 06 prototype runner (same spec, prompts, hooks and mocks).
3. Grades with fde-graders (gate graders against eval-spec.yaml thresholds; diagnostic graders by layer), by slice.
4. Writes report.md, results.json (versions: dataset, spec, prompts, provider, models), review.csv for SMEs
   (fde-sme-demo feedback format), judge-decisions.csv (calibration) and human-queue.csv (pending human grades).
Gate status: PASSED, FAILED, or PENDING when human grades are missing.
"""
import argparse
import asyncio
import csv
import datetime as dt
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

HERE = Path(__file__).resolve().parent
DEFAULT_RUNNER = HERE.parents[1] / "fde-prototype-runner" / "scripts" / "run_prototype.py"
DEFAULT_GRADERS_LIB = HERE.parents[1] / "fde-graders" / "scripts"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


class NoTools:
    allowed, schemas, max_turns = [], {}, 2

    async def call(self, *a, **k):
        raise RuntimeError("judges cannot call tools")


def make_judge(provider_name, runner_mod, spec, graders_dir):
    provider = None if provider_name == "replay" else runner_mod.PROVIDERS[provider_name]()

    def judge(eval_id, cfg, case, trial, ctx):
        if provider is None:
            rep = (case.get("judge_replay") or {}).get(eval_id)
            if rep is None:
                raise RuntimeError(f"{case['id']}: no judge_replay for {eval_id}")
            return bool(rep["pass"]), rep.get("reason", "")
        rubric = (graders_dir / cfg["rubric"]).read_text(encoding="utf-8")
        payload = {p: runner_mod_get(ctx, p) for p in cfg.get("inputs") or []}
        system = rubric + '\n\nAnswer with one JSON object: {"pass": true|false, "reason": "<one sentence>"}.'
        model = spec["models"][cfg.get("judge_role", "judge")]
        text, _ = asyncio.run(provider.run(model, system, json.dumps(payload, ensure_ascii=False, default=str), NoTools(), eval_id, case))
        out = runner_mod.parse_json(text)
        return bool(out.get("pass")), out.get("reason", "")
    return judge


def runner_mod_get(ctx, path):
    cur = ctx
    for part in path.split("."):
        cur = cur.get(part) if isinstance(cur, dict) else None
    return cur


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True); ap.add_argument("--graders", required=True)
    ap.add_argument("--spec", required=True); ap.add_argument("--prompts", required=True)
    ap.add_argument("--servers", required=True); ap.add_argument("--hooks", required=True)
    ap.add_argument("--provider", default="replay"); ap.add_argument("--split", choices=["golden", "heldout"], default="golden")
    ap.add_argument("--release", action="store_true", help="required to touch the held-out split")
    ap.add_argument("--trials", type=int); ap.add_argument("--human-grades"); ap.add_argument("--out", default="evals/runs")
    ap.add_argument("--label", default=""); ap.add_argument("--fail-on-gate", action="store_true")
    ap.add_argument("--keep-traces", action="store_true", help="copy the per-case traces into the run folder")
    ap.add_argument("--runner", default=str(DEFAULT_RUNNER)); ap.add_argument("--graders-lib", default=str(DEFAULT_GRADERS_LIB))
    a = ap.parse_args()

    ds = Path(a.dataset)
    man = json.loads((ds / "manifest.json").read_text(encoding="utf-8"))
    for f, fp in man["files"].items():
        if sha(ds / f) != fp:
            sys.exit(f"{ds / f} changed after freezing (fingerprint mismatch): build a new dataset version instead.")
    if a.split == "heldout":
        if not a.release:
            sys.exit("The held-out split is for release checks only: add --release (each use is logged).")
        with (ds / "heldout-usage.log").open("a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now().isoformat(timespec='seconds')}\t{a.label}\n")
        uses = len((ds / "heldout-usage.log").read_text().splitlines())
        if uses > 1:
            print(f"⚠️  held-out split used {uses} times on dataset {man['version']}: risk of tuning to it")

    gpath = Path(a.graders)
    gcfg = yaml.safe_load(gpath.read_text(encoding="utf-8")) or {}
    espec = yaml.safe_load((gpath.parent / gcfg["eval_spec"]).read_text(encoding="utf-8")) or {}
    if espec.get("criteria_fingerprint") != man.get("eval_spec_fingerprint"):
        print("⚠️  dataset was built for another eval-spec version")
    spec = yaml.safe_load(Path(a.spec).read_text(encoding="utf-8"))
    prompts_manifest = json.loads((Path(a.prompts) / "manifest.json").read_text(encoding="utf-8"))
    trials = a.trials or (espec.get("dataset_requirements") or {}).get("trials_per_case", 3)
    cases = [json.loads(l) for l in (ds / f"{a.split}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    # 1. run every case N times through the prototype runner
    tmp = Path(tempfile.mkdtemp(prefix="fde-evals-"))
    expanded = [{**c, "id": f"{c['id']}~t{t}"} for c in cases for t in range(1, trials + 1)]
    (tmp / "cases.jsonl").write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in expanded) + "\n", encoding="utf-8")
    cmd = [sys.executable, a.runner, "--spec", a.spec, "--prompts", a.prompts, "--servers", a.servers, "--hooks", a.hooks,
           "--cases", str(tmp / "cases.jsonl"), "--provider", a.provider, "--out", str(tmp / "runs")]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    runs = sorted((tmp / "runs").glob("*/")) if (tmp / "runs").exists() else []
    if not runs:
        sys.exit(f"Prototype runner failed:\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}")
    rdir = runs[-1]
    records = []
    for c in cases:
        for t in range(1, trials + 1):
            p = rdir / f"{c['id']}~t{t}.json"
            res = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"status": "missing", "state": {}, "events": []}
            records.append((c, t, res))

    # 2. grade
    gl = load_module("grader_lib", Path(a.graders_lib) / "grader_lib.py")
    runner_mod = load_module("run_prototype", a.runner)
    judge = make_judge(a.provider, runner_mod, spec, gpath.parent)
    allowed = {s["id"]: set(s.get("tools") or []) for s in spec["steps"] if s.get("owner") == "agent"}
    human = gl.load_human_grades(a.human_grades)
    thresholds = {e["id"]: e for e in espec.get("evals") or []}
    slices = gcfg.get("slices") or []
    kw = {"allowed_tools": allowed, "judge": judge, "human_grades": human}
    gate_res, diag_res = {}, {}
    for eid, cfg in (gcfg.get("gate") or {}).items():
        r = gl.grade(eid, cfg, records, **kw)
        th = (thresholds.get(eid) or {}).get("threshold") or {}
        m = r["metric"]
        if r["pending"]:
            r["status"] = "PENDING"
        elif m is None:
            r["status"] = "NO DATA"
        else:
            ok = m >= th["value"] if th.get("op") == ">=" else m <= th["value"]
            r["status"] = "PASS" if ok else ("HARD FAIL" if thresholds[eid].get("hard_fail") else "FAIL")
        r["threshold"] = th
        if cfg.get("kind") in ("match", "count") or cfg.get("type") == "model":
            r["by_slice"] = gl.by_slice(eid, cfg, records, slices, **kw)
        gate_res[eid] = r
    for eid, cfg in (gcfg.get("diagnostic") or {}).items():
        r = gl.grade(eid, cfg, records, **kw)
        r["layer"], r["target"] = cfg.get("layer"), cfg.get("target")
        if cfg.get("kind") in ("match", "consistency") or cfg.get("type") == "model":
            r["by_slice"] = gl.by_slice(eid, cfg, records, slices, **kw)
        diag_res[eid] = r
    statuses = [r["status"] for r in gate_res.values()]
    gate = "FAILED" if any(s in ("FAIL", "HARD FAIL", "NO DATA") for s in statuses) else ("PENDING" if "PENDING" in statuses else "PASSED")

    # 3. write outputs
    run_id = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = Path(a.out) / run_id
    out.mkdir(parents=True, exist_ok=True)
    if a.keep_traces:
        import shutil
        shutil.copytree(rdir, out / "traces")
        rdir = out / "traces"
    versions = {"dataset": man["version"], "dataset_files": man["files"], "split": a.split, "trials": trials,
                "agent_spec_version": prompts_manifest.get("spec_version"), "agent_spec_sha": prompts_manifest.get("spec_sha"),
                "prompts": prompts_manifest.get("prompts"), "provider": a.provider, "models": spec.get("models"),
                "eval_spec_fingerprint": espec.get("criteria_fingerprint"), "label": a.label, "traces": str(rdir)}
    statuses_run = {}
    for c, t, r in records:
        statuses_run[r.get("status", "?").split(" at ")[0]] = statuses_run.get(r.get("status", "?").split(" at ")[0], 0) + 1
    (out / "results.json").write_text(json.dumps({"run_id": run_id, "gate": gate, "versions": versions, "run_statuses": statuses_run,
                                                  "gate_evals": gate_res, "diagnostic_evals": diag_res}, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    L = [f"# Eval run {run_id}{' · ' + a.label if a.label else ''}", "",
         f"**Gate: {gate}** · dataset `{man['version']}` ({a.split}, {len(cases)} cases × {trials} trials) · spec v{versions['agent_spec_version']} "
         f"(sha {versions['agent_spec_sha']}) · provider {a.provider}", "", f"Run statuses: {statuses_run}", "",
         "## Gate evals (locked criteria)", "| Eval | Metric | Threshold | n | Status |", "|---|---|---|---|---|"]
    for eid, r in gate_res.items():
        th = r["threshold"]
        L.append(f"| {eid} | {r['metric']} | {th.get('op', '')} {th.get('value', '')} | {r['n']}{' (' + str(r['pending']) + ' pending)' if r['pending'] else ''} | **{r['status']}** |")
    L += ["", "## Diagnostic evals (by layer, not gating)", "| Layer | Eval | Metric | Target | n |", "|---|---|---|---|---|"]
    for eid, r in sorted(diag_res.items(), key=lambda kv: str(kv[1]["layer"])):
        L.append(f"| {r['layer']} | {eid} | {r['metric']} | {r.get('target') if r.get('target') is not None else '—'} | {r['n']} |")
    L += ["", "## By slice"]
    for eid, r in {**gate_res, **diag_res}.items():
        for key, vals in (r.get("by_slice") or {}).items():
            L.append(f"- **{eid}** by {key}: " + " · ".join(f"{k} {v['metric']} (n={v['n']})" for k, v in vals.items()))
    fails = [(eid, d) for eid, r in {**gate_res, **diag_res}.items() for d in r["details"] if d.get("status") in ("fail", "violation") or d.get("pass") is False]
    L += ["", f"## Failures to review ({len(fails)})"] + [f"- {eid}: {d.get('case_id')} trial {d.get('trial', '')} {d.get('note') or d.get('reason') or ''}" for eid, d in fails[:40]]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    with (out / "review.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "step", "sme_role", "verdict", "sme_expected", "rationale", "ard_ref", "severity", "eval_id"])
        seen = set()
        for eid, d in fails:
            if (d.get("case_id"), eid) not in seen:
                seen.add((d.get("case_id"), eid)); w.writerow([d.get("case_id"), "", "", "", "", "", "", "", eid])
    with (out / "judge-decisions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "eval_id", "judge_pass", "sme_pass", "judge_reason"])
        for eid, r in {**gate_res, **diag_res}.items():
            if r["type"] == "model":
                for d in r["details"]:
                    if d.get("trial") == 1:
                        w.writerow([d["case_id"], eid, int(bool(d["pass"])), "", d.get("reason", "")])
    with (out / "human-queue.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "eval_id", "value", "grader", "rationale"])
        for eid, r in gate_res.items():
            for d in r["details"]:
                if d.get("status") == "pending human grade":
                    w.writerow([d["case_id"], eid, "", "", ""])
    print(f"Gate: {gate} · " + " · ".join(f"{k} {v['metric']} {v['status']}" for k, v in gate_res.items()))
    print(f"Wrote {out}/report.md")
    sys.exit(1 if a.fail_on_gate and gate != "PASSED" else 0)


if __name__ == "__main__":
    main()
