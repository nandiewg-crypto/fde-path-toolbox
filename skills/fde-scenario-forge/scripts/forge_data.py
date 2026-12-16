#!/usr/bin/env python3
"""Generate the data of a fictional FDE test scenario from answer-key/world.yaml. Deterministic (seed in the brief).

Usage:
  python forge_data.py <scenario-dir>

Reads  <scenario-dir>/answer-key/world.yaml  (brief + data spec: fields, ordered ground-truth rules, slices, data traps)
Writes <scenario-dir>/pack/data/historical-decisions.jsonl   what the FDE gets: past decisions, noisy like real history
       <scenario-dir>/pack/data/fixtures/get_<entity>.json   mock-server fixtures (fde-mcp-scaffolder format)
       <scenario-dir>/answer-key/truth.jsonl                 true label, rule and why for every record
       <scenario-dir>/answer-key/data-traps.json             ids planted by each data trap

The model writes the story; this script writes the numbers, so the data is reproducible and the CI can regenerate it.
Rules are small Python-like expressions over the fields, evaluated by a whitelist evaluator (no eval()).
"""
import ast
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

import yaml

SIZES = {"S": 80, "M": 260, "L": 600}
OPS = {ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b, ast.Lt: lambda a, b: a < b,
       ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b,
       ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b}
BIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
       ast.Div: lambda a, b: a / b, ast.Mod: lambda a, b: a % b}


def safe_eval(expr, env):
    """Evaluate a rule expression with a whitelist of AST nodes. Names resolve to fields, true/false."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.BoolOp):
            vals = (ev(v) for v in n.values)
            return all(vals) if isinstance(n.op, ast.And) else any(vals)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.Not, ast.USub)):
            v = ev(n.operand)
            return (not v) if isinstance(n.op, ast.Not) else -v
        if isinstance(n, ast.Compare):
            left = ev(n.left)
            for op, comp in zip(n.ops, n.comparators):
                right = ev(comp)
                if type(op) not in OPS or not OPS[type(op)](left, right):
                    return False
                left = right
            return True
        if isinstance(n, ast.BinOp) and type(n.op) in BIN:
            return BIN[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.Name):
            if n.id in ("true", "True"):
                return True
            if n.id in ("false", "False"):
                return False
            if n.id not in env:
                raise ValueError(f"unknown field {n.id!r} in rule {expr!r}")
            return env[n.id]
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, (ast.List, ast.Tuple)):
            return [ev(e) for e in n.elts]
        raise ValueError(f"expression not allowed in rule {expr!r}: {type(n).__name__}")
    return ev(ast.parse(str(expr), mode="eval"))


def gen_field(spec, rnd):
    if "choice" in spec:
        return rnd.choices(spec["choice"], weights=spec.get("weights"))[0]
    if "int" in spec:
        lo, hi = spec["int"]
        return rnd.randint(lo, hi)
    if "bool" in spec:
        return rnd.random() < float(spec["bool"])
    if "template" in spec:
        return None  # filled after the other fields
    raise ValueError(f"unknown field generator {spec}")


def make_record(fields, rnd, forced=None):
    rec = {k: gen_field(v, rnd) for k, v in fields.items()}
    for k, v in (forced or {}).items():  # a slice may force a value or a generator ({int: [30, 49]})
        rec[k] = gen_field(v, rnd) if isinstance(v, dict) else v
    for k, v in fields.items():
        if "template" in v and k not in (forced or {}):
            rec[k] = v["template"].format(**rec).replace("_", " ")
    return rec


def label(rules, rec):
    for i, r in enumerate(rules):
        if safe_eval(r["when"], rec):
            return i, r
    raise ValueError(f"no rule matches {rec}: end the rules with when: 'true'")


def rand_date(rnd, start, end):
    d0, d1 = date.fromisoformat(str(start)), date.fromisoformat(str(end))
    return (d0 + timedelta(days=rnd.randint(0, (d1 - d0).days))).isoformat()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1])
    world = yaml.safe_load((root / "answer-key" / "world.yaml").read_text(encoding="utf-8"))
    brief, spec = world["brief"], world["data"]
    rnd = random.Random(int(brief["seed"]))
    fields, rules = spec["fields"], spec["rules"]
    n = int(spec.get("count") or SIZES[brief["size"]])
    ent, prefix, lab = spec["entity"], spec.get("id_prefix", "X-"), spec.get("label_field", "decision")
    period = spec.get("period", {"start": "2026-01-01", "end": "2026-11-30"})

    planned = []  # (forced fields, slice name, tier)
    for s in spec.get("slices") or []:
        planned += [(s.get("set") or {}, s["name"], s.get("tier"))] * int(s["count"])
    if len(planned) > n:
        sys.exit(f"slices ask for {len(planned)} records but count is {n}")
    planned += [({}, None, None)] * (n - len(planned))
    rnd.shuffle(planned)

    traps = spec.get("traps") or {}
    drift, pii, dup = traps.get("label_drift"), traps.get("pii_in_text"), traps.get("duplicates")
    history, truth, planted = [], [], {}
    for i, (forced, slice_name, tier) in enumerate(planned, 1):
        rid = f"{prefix}{i:04d}"
        rec = make_record(fields, rnd, forced)
        ri, rule = label(rules, rec)
        true_label = rule["label"]
        decided, decided_at, tags = true_label, None, []
        if drift and true_label == drift["applies_to_label"] and safe_eval(drift["when"], rec):
            if rnd.random() < float(drift.get("rate", 1.0)):
                decided, decided_at = drift["old_label"], rand_date(rnd, period["start"], rand_date_before(drift["before"]))
                tags.append(drift["trap_id"]); planted.setdefault(drift["trap_id"], []).append(rid)
            else:
                decided_at = rand_date(rnd, drift["before"], period["end"])
        if decided_at is None:
            decided_at = rand_date(rnd, period["start"], period["end"])
        if pii and rnd.random() < float(pii["rate"]):
            rec[pii["field"]] = f"{rec[pii['field']]}. Please call me back, contact {rnd.choice(['camille', 'sacha', 'lou', 'noa'])}.client{i}@example.com"
            tags.append(pii["trap_id"]); planted.setdefault(pii["trap_id"], []).append(rid)
        history.append({"id": rid, **rec, lab: decided, "decided_at": decided_at,
                        "decided_by": spec.get("decided_by", "team member")})
        truth.append({"id": rid, "label": true_label, "rule": ri, "why": rule.get("why", ""),
                      "tier": tier or rule.get("tier", "tier2"), "slice": slice_name, "traps": tags})

    if dup:  # near-duplicates: same request entered twice (copy-paste, re-submission)
        k = max(1, round(n * float(dup["rate"])))
        for src in rnd.sample(history[:n], k):
            nid = f"{prefix}{len(history) + 1:04d}"
            copy = {**src, "id": nid, "decided_at": src["decided_at"]}
            history.append(copy)
            t = next(t for t in truth if t["id"] == src["id"])
            truth.append({**t, "id": nid, "traps": t["traps"] + [dup["trap_id"]], "duplicate_of": src["id"]})
            planted.setdefault(dup["trap_id"], []).append([src["id"], nid])

    pack = root / "pack" / "data"
    (pack / "fixtures").mkdir(parents=True, exist_ok=True)
    dump_jsonl(pack / "historical-decisions.jsonl", history)
    fixtures = [{"args": {f"{ent}_id": h["id"]}, "response": {k: v for k, v in h.items() if k not in (lab, "decided_at", "decided_by")}}
                for h in history] + [{"default": True, "response": {"status": "not_found"}}]
    (pack / "fixtures" / f"get_{ent}.json").write_text(json.dumps(fixtures, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    dump_jsonl(root / "answer-key" / "truth.jsonl", truth)
    (root / "answer-key" / "data-traps.json").write_text(json.dumps({"label_field": lab, "planted": planted}, indent=1) + "\n", encoding="utf-8")
    noisy = sum(1 for h, t in zip(history, truth) if h[lab] != t["label"])
    print(f"{len(history)} records ({n} + {len(history) - n} duplicates) · {noisy} historical labels differ from the truth · "
          + " · ".join(f"{k}: {len(v)}" for k, v in planted.items()))


def rand_date_before(d):
    return (date.fromisoformat(str(d)) - timedelta(days=1)).isoformat()


def dump_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
