#!/usr/bin/env python3
"""Grader engine for FDE step 07: declarative graders over prototype run results. No eval(), no free code.

A grader config (graders.yaml) maps eval IDs to a grader. Each graded record ("ctx") exposes:
  output.<step>.<field>   agent and code step outputs (run state)
  label.<field>           SME label of the case          case.<field>   case metadata (tier, case_type, tags)
  run.status / run.duration_s / run.usage                trace (events, used by trace kinds)
Conditions: {path, op, value | ref}. ops: == != in not_in contains not_contains superset subset equals_set
>= <= > < exists not_exists. `ref` compares to another path (e.g. label.routing).

Kinds (type: code unless stated):
  match        share of (case, trial) in `slice` where every `pass_if` condition holds
  count        number of (case, trial) in `slice` where every `violation_if` condition holds (critical errors)
  latency_pXX  percentile of run.duration_s (e.g. latency_p95)       cost_per_case  mean cost from token usage x prices
  tool_call_accuracy  share of tool calls allowed for their step      steps_per_task mean tool + model steps per case
  leakage      number of agent outputs matching any `patterns` regex   consistency  share of cases whose `fields` agree across trials
  model        LLM judge with an SME rubric (type: model); `judge` callback supplied by the harness
  human        SME grades read from a CSV (type: human); missing grades are `pending`
"""
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

MISSING = object()


def get(obj, path):
    cur = obj
    for part in str(path).split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return MISSING
    return cur


def _as_set(v):
    if v is MISSING or v is None:
        return set()
    return set(v) if isinstance(v, (list, tuple, set)) else {v}


def check(cond, ctx):
    v = get(ctx, cond["path"])
    op = cond.get("op", "==")
    other = get(ctx, cond["ref"]) if "ref" in cond else cond.get("value")
    if op == "exists":
        return v is not MISSING and v is not None
    if op == "not_exists":
        return v is MISSING or v is None
    if v is MISSING:
        return op in ("!=", "not_in", "not_contains")
    try:
        return {
            "==": lambda: v == other, "!=": lambda: v != other,
            "in": lambda: v in other, "not_in": lambda: v not in other,
            "contains": lambda: other in v, "not_contains": lambda: other not in v,
            "superset": lambda: _as_set(v) >= _as_set(other), "subset": lambda: _as_set(v) <= _as_set(other),
            "equals_set": lambda: _as_set(v) == _as_set(other),
            ">=": lambda: v >= other, "<=": lambda: v <= other, ">": lambda: v > other, "<": lambda: v < other,
        }[op]()
    except KeyError:
        raise ValueError(f"unknown op {op}")
    except TypeError:
        return False


def all_hold(conds, ctx):
    return all(check(c, ctx) for c in conds or [])


def context(case, result):
    return {"output": (result or {}).get("state") or {}, "label": case.get("label") or {},
            "case": {k: v for k, v in case.items() if k not in ("label", "input", "replay")},
            "run": {"status": (result or {}).get("status"), "duration_s": (result or {}).get("duration_s"),
                    "usage": (result or {}).get("usage") or {}}, "events": (result or {}).get("events") or []}


def percentile(vals, p):
    vals = sorted(vals)
    if not vals:
        return None
    k = (len(vals) - 1) * p / 100
    f, c = math.floor(k), math.ceil(k)
    return vals[f] if f == c else vals[f] + (vals[c] - vals[f]) * (k - f)


def load_human_grades(path):
    grades = {}
    if path and Path(path).exists():
        for r in csv.DictReader(Path(path).open(encoding="utf-8")):
            grades[(r["case_id"], r["eval_id"])] = {"value": float(r["value"]), "grader": r.get("grader", ""),
                                                    "rationale": r.get("rationale", "")}
    return grades


def grade(eval_id, cfg, records, allowed_tools=None, judge=None, human_grades=None):
    """records: list of (case, trial, result). Returns {metric, n, pending, details, by_slice}."""
    kind, gtype = cfg.get("kind"), cfg.get("type", "code")
    scoped = [(c, t, r) for c, t, r in records if all_hold(cfg.get("slice"), context(c, r))]
    out = {"eval_id": eval_id, "type": gtype, "kind": kind, "n": len(scoped), "pending": 0, "details": []}

    def per_case_rate(passes):
        out["metric"] = round(sum(passes) / len(passes), 4) if passes else None

    if gtype == "human":
        hg = human_grades or {}
        total, seen = 0.0, set()
        for c, t, r in scoped:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            g = hg.get((c["id"], eval_id))
            if g is None:
                out["pending"] += 1
                out["details"].append({"case_id": c["id"], "status": "pending human grade"})
            else:
                total += g["value"]
                if g["value"]:
                    out["details"].append({"case_id": c["id"], "status": "violation", "note": g["rationale"]})
        out["n"] = len(seen)
        out["metric"] = total if cfg.get("aggregate", "count") == "count" else (round(total / len(seen), 4) if seen else None)
        return out
    if gtype == "model":
        if judge is None:
            raise RuntimeError(f"{eval_id}: model grader needs a judge")
        passes = []
        for c, t, r in scoped:
            ok, reason = judge(eval_id, cfg, c, t, context(c, r))
            passes.append(1 if ok else 0)
            out["details"].append({"case_id": c["id"], "trial": t, "pass": ok, "reason": reason})
        per_case_rate(passes)
        return out
    if kind == "match":
        passes = []
        for c, t, r in scoped:
            ok = all_hold(cfg["pass_if"], context(c, r))
            passes.append(1 if ok else 0)
            if not ok:
                out["details"].append({"case_id": c["id"], "trial": t, "status": "fail"})
        per_case_rate(passes)
    elif kind == "count":
        viol = [(c["id"], t) for c, t, r in scoped if all_hold(cfg["violation_if"], context(c, r))]
        out["metric"] = len(viol)
        out["details"] = [{"case_id": cid, "trial": t, "status": "violation"} for cid, t in viol]
    elif kind and kind.startswith("latency_p"):
        out["metric"] = percentile([r.get("duration_s") or 0 for _, _, r in scoped], float(kind[len("latency_p"):]))
    elif kind == "cost_per_case":
        prices = cfg.get("prices") or {}
        costs = []
        for _, _, r in scoped:
            cost = 0.0
            for e in r.get("events") or []:
                if e.get("type") == "agent_step":
                    p = prices.get(e.get("model"), {})
                    u = e.get("usage") or {}
                    cost += (u.get("input_tokens", 0) * p.get("input", 0) + u.get("output_tokens", 0) * p.get("output", 0)) / 1e6
            costs.append(cost)
        out["metric"] = round(sum(costs) / len(costs), 6) if costs else None
    elif kind == "tool_call_accuracy":
        ok = tot = 0
        for c, t, r in scoped:
            for e in r.get("events") or []:
                if e.get("type") == "tool_call" and e.get("step") in (allowed_tools or {}):
                    tot += 1
                    good = e["tool"] in allowed_tools[e["step"]] and not e.get("error")
                    ok += good
                    if not good:
                        out["details"].append({"case_id": c["id"], "trial": t, "tool": e["tool"], "step": e["step"]})
        out["metric"] = round(ok / tot, 4) if tot else None
        out["n"] = tot
    elif kind == "steps_per_task":
        counts = [sum(e.get("type") in ("tool_call", "agent_step") for e in r.get("events") or []) for _, _, r in scoped]
        out["metric"] = round(sum(counts) / len(counts), 2) if counts else None
        mx = cfg.get("max_steps")
        if mx:
            out["details"] = [{"case_id": c["id"], "trial": t, "steps": n} for (c, t, _), n in zip(scoped, counts) if n > mx]
    elif kind == "leakage":
        pats = [re.compile(p) for p in cfg.get("patterns") or []]
        hits = []
        for c, t, r in scoped:
            text = json.dumps([e.get("output") for e in r.get("events") or [] if e.get("type") == "agent_step"], ensure_ascii=False)
            allow = {str(get(context(c, r), a)) for a in cfg.get("allow_paths") or []}
            found = [m.group(0) for p in pats for m in p.finditer(text) if m.group(0) not in allow]
            if found:
                hits.append(1)
                out["details"].append({"case_id": c["id"], "trial": t, "matches": found[:3]})
        out["metric"] = len(hits)
    elif kind == "consistency":
        by_case = defaultdict(list)
        for c, t, r in scoped:
            by_case[c["id"]].append(tuple(json.dumps(get(context(c, r), f), sort_keys=True, default=str) for f in cfg["fields"]))
        agree = [1 if len(set(v)) == 1 else 0 for v in by_case.values() if len(v) > 1]
        out["metric"] = round(sum(agree) / len(agree), 4) if agree else None
        out["details"] = [{"case_id": k, "status": "inconsistent"} for k, v in by_case.items() if len(set(v)) > 1]
        out["n"] = len(agree)
    else:
        raise ValueError(f"{eval_id}: unknown kind {kind}")
    return out


def by_slice(eval_id, cfg, records, keys, **kw):
    """Same grade, broken down by case fields (e.g. tier, case_type)."""
    res = {}
    for key in keys:
        vals = sorted({str(c.get(key)) for c, _, _ in records})
        res[key] = {}
        for v in vals:
            sub = [(c, t, r) for c, t, r in records if str(c.get(key)) == v]
            g = grade(eval_id, cfg, sub, **kw)
            if g["n"]:
                res[key][v] = {"metric": g["metric"], "n": g["n"]}
    return res
