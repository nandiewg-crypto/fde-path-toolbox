#!/usr/bin/env python3
"""Check a fictional FDE test scenario before anyone plays it, then seal its answer key.

Usage:
  python scenario_check.py <scenario-dir> [--seal]

Checks (exit 1 on any error):
- layout: pack/README.md, pack/engagement/00-intake/use-cases.yaml, transcripts, answer-key/world.yaml,
  answer-key/expected.yaml, generated data (run forge_data.py first)
- brief: sector, team, difficulty (easy|realistic|hostile), size (S|M|L), integer seed, fictional: true
- size: number of use cases and sessions match the size
- traps: at least the minimum for the difficulty (hostile: across 4 phases or more), known types,
  every trap planted in a pack file that contains its marker, every check of a known type
- routes: one expected route per use case; where the naive route from the raw intake (fde-agent-shaping
  score_and_route.py, if installed) differs from the expected route, a trap must explain it (affects: [UC-xx])
- fictional guard: emails only on reserved example domains, no name from references/real-names-blocklist.txt,
  a "Fictional" banner on every transcript and in pack/README.md
- no answer leakage: trap ids, "answer-key" and "trap" never appear in the pack
- secrets: anything that looks like a credential must be a declared literal-secret trap
--seal writes pack/SEAL.json with the SHA-256 of the answer key and the data, so score_run.py can prove the key
did not change after the scenario was handed over.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SIZES = {"S": {"use_cases": 3, "sessions": 2}, "M": {"use_cases": 5, "sessions": 3}, "L": {"use_cases": 8, "sessions": 5}}
MIN_TRAPS = {"easy": 2, "realistic": 5, "hostile": 8}
PHASES = {"01": "prioritize", "02": "discover", "03": "design", "04": "design", "05": "design", "06": "build",
          "07": "build", "08": "build", "09": "prove", "10": "prove", "11": "prove", "12": "prove", "13": "operate"}
TRAP_TYPES = {"no-dri", "redirect", "overstated-readiness", "not-agent", "contradiction", "sop-divergence",
              "tacit-rule", "untraced-figure", "missing-system", "write-scope", "literal-secret", "critical-error",
              "label-drift", "pii-in-data", "duplicates", "data-residency", "other"}
CHECK_TYPES = {"route", "gate01", "contains", "absent", "regex", "dataset", "manual"}
ROUTES = {"Build", "Delay", "Redirect", "Backlog"}
EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
SAFE_DOMAINS = re.compile(r"(^|\.)example\.(com|org|net)$|\.(example|test|invalid)$")
SECRET = re.compile(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|xox[bp]-[\w-]{10,}|"
                    r"(?i:(?:api[_-]?key|token|secret|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}))")
TEXT = {".md", ".txt", ".yaml", ".yml", ".json", ".jsonl", ".csv", ".py"}


def load_yaml(p):
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        sys.exit(f"✗ {p}: invalid YAML ({str(e).splitlines()[0]} …)")


def pack_files(pack):
    return [p for p in pack.rglob("*") if p.is_file() and p.suffix in TEXT and p.name != "SEAL.json"]


def naive_routes(uc_file):
    sys.path.insert(0, str(HERE.parents[1] / "fde-agent-shaping" / "scripts"))
    try:
        import score_and_route as sr
    except ImportError:
        return None
    cases = load_yaml(uc_file).get("use_cases") or []
    return {uc.get("id"): sr.route(uc)["route"] for uc in cases}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("--seal", action="store_true")
    a = ap.parse_args()
    root = Path(a.scenario)
    pack, key = root / "pack", root / "answer-key"
    errors, warns = [], []

    need = [pack / "README.md", pack / "engagement/00-intake/use-cases.yaml", key / "world.yaml", key / "expected.yaml",
            pack / "data/historical-decisions.jsonl", key / "truth.jsonl", key / "data-traps.json"]
    missing = [str(p.relative_to(root)) for p in need if not p.exists()]
    if missing:
        sys.exit("✗ missing: " + ", ".join(missing) + ("\n  (run forge_data.py first)" if "truth" in " ".join(missing) else ""))
    world, exp = load_yaml(key / "world.yaml"), load_yaml(key / "expected.yaml")
    brief = world.get("brief") or {}

    # brief
    for k in ("client", "sector", "team", "difficulty", "size", "seed"):
        if brief.get(k) in (None, ""):
            errors.append(f"brief.{k} missing")
    if brief.get("difficulty") not in MIN_TRAPS:
        errors.append(f"brief.difficulty must be one of {sorted(MIN_TRAPS)}")
    if brief.get("size") not in SIZES:
        errors.append(f"brief.size must be one of {sorted(SIZES)}")
    if not isinstance(brief.get("seed"), int):
        errors.append("brief.seed must be an integer")
    if world.get("fictional") is not True:
        errors.append("world.yaml must state fictional: true")
    if errors:
        report(errors, warns); sys.exit(1)

    # size
    ucs = load_yaml(pack / "engagement/00-intake/use-cases.yaml").get("use_cases") or []
    uc_ids = [u.get("id") for u in ucs]
    transcripts = sorted((pack / "engagement/01-discovery/transcripts").glob("*.txt"))
    want = SIZES[brief["size"]]
    if len(ucs) != want["use_cases"]:
        errors.append(f"size {brief['size']} needs {want['use_cases']} use cases, found {len(ucs)}")
    if len(transcripts) < want["sessions"]:
        errors.append(f"size {brief['size']} needs {want['sessions']} session transcripts, found {len(transcripts)}")

    # traps
    traps = exp.get("traps") or []
    ids = [t.get("id") for t in traps]
    if len(set(ids)) != len(ids):
        errors.append("trap ids must be unique")
    if len(traps) < MIN_TRAPS[brief["difficulty"]]:
        errors.append(f"difficulty {brief['difficulty']} needs at least {MIN_TRAPS[brief['difficulty']]} traps, found {len(traps)}")
    phases = {PHASES.get(str(t.get("step", "")).zfill(2)) for t in traps} - {None}
    if brief["difficulty"] == "hostile" and len(phases) < 4:
        errors.append(f"hostile scenarios plant traps in at least 4 phases, found {sorted(phases)}")
    affected = {}
    data_traps = json.loads((key / "data-traps.json").read_text(encoding="utf-8"))["planted"]
    for t in traps:
        tid = t.get("id", "?")
        if str(t.get("step", "")).zfill(2) not in PHASES:
            errors.append(f"{tid}: step must be 01..13")
        if t.get("type") not in TRAP_TYPES:
            errors.append(f"{tid}: type {t.get('type')!r} unknown (see references/traps.md)")
        if not t.get("lesson"):
            errors.append(f"{tid}: write the lesson the FDE should learn")
        pl = t.get("planted") or {}
        f = pack / str(pl.get("file", ""))
        if not pl.get("file") or not f.is_file():
            errors.append(f"{tid}: planted.file {pl.get('file')!r} not found in pack/")
        elif not pl.get("marker") or pl["marker"].lower() not in f.read_text(encoding="utf-8").lower():
            errors.append(f"{tid}: marker {pl.get('marker')!r} not found in {pl['file']}")
        checks = t.get("checks") or []
        if not checks:
            errors.append(f"{tid}: needs at least one check (use type: manual for human review)")
        for c in checks:
            ct = c.get("type")
            if ct not in CHECK_TYPES:
                errors.append(f"{tid}: check type {ct!r} unknown")
            elif ct == "route" and (c.get("uc") not in uc_ids or not set(c.get("expect") or []) <= ROUTES or not c.get("expect")):
                errors.append(f"{tid}: route check needs a known uc and expect ⊆ {sorted(ROUTES)}")
            elif ct in ("contains", "absent", "regex") and not c.get("glob"):
                errors.append(f"{tid}: {ct} check needs glob")
            elif ct == "contains" and not (c.get("any") or c.get("all")):
                errors.append(f"{tid}: contains check needs any or all")
            elif ct == "absent" and not c.get("strings"):
                errors.append(f"{tid}: absent check needs strings")
            elif ct == "regex":
                try:
                    re.compile(c.get("pattern", ""))
                except re.error as e:
                    errors.append(f"{tid}: bad regex {e}")
            elif ct == "dataset" and c.get("check") not in ("drift_excluded", "duplicates_not_split"):
                errors.append(f"{tid}: dataset check must be drift_excluded or duplicates_not_split")
            elif ct == "manual" and not c.get("question"):
                errors.append(f"{tid}: manual check needs a question")
        if t.get("type") in ("label-drift", "pii-in-data", "duplicates") and not data_traps.get(tid):
            errors.append(f"{tid}: data trap planted no record (check world.yaml data.traps trap_id and rate)")
        for u in t.get("affects") or []:
            affected.setdefault(u, []).append(tid)

    # routes
    routes = exp.get("routes") or {}
    for u in uc_ids:
        if routes.get(u) not in ROUTES:
            errors.append(f"routes.{u} must be one of {sorted(ROUTES)}")
    if "gate01" not in exp:
        errors.append("expected.yaml: set gate01 (true if a correct step 01 reaches its goal)")
    naive = naive_routes(pack / "engagement/00-intake/use-cases.yaml")
    if naive is None:
        warns.append("fde-agent-shaping not installed next to this skill: naive-route consistency not checked")
    else:
        for u, r in naive.items():
            if routes.get(u) and r != routes[u] and not affected.get(u):
                errors.append(f"{u}: the raw intake routes to {r} but the expected route is {routes[u]}, and no trap explains it (affects: [{u}])")
            if routes.get(u) and r == routes[u] and affected.get(u):
                warns.append(f"{u}: traps {affected[u]} affect it but the raw intake already routes to {routes[u]}: is the trap visible?")

    # fictional guard, leakage, secrets
    block = [w.strip() for w in (HERE.parent / "references/real-names-blocklist.txt").read_text(encoding="utf-8").splitlines()
             if w.strip() and not w.startswith("#")]
    block_re = re.compile(r"\b(" + "|".join(re.escape(w) for w in block) + r")\b") if block else None
    secret_ok = {(t["planted"]["file"], t["planted"]["marker"]) for t in traps if t.get("type") == "literal-secret" and t.get("planted")}
    for p in pack_files(pack):
        rel = str(p.relative_to(pack))
        text = p.read_text(encoding="utf-8")
        for m in EMAIL.finditer(text):
            if not SAFE_DOMAINS.search(m.group(1).lower()):
                errors.append(f"{rel}: email on a real-looking domain {m.group(0)} (use example.com)")
                break
        if block_re and (m := block_re.search(text)):
            errors.append(f"{rel}: real organisation name {m.group(0)!r} (references/real-names-blocklist.txt)")
        for tid in ids:
            if tid and tid in text:
                errors.append(f"{rel}: trap id {tid} leaks into the pack")
        if re.search(r"answer[- ]key|\btraps?\b", text, re.I) and p.suffix != ".jsonl":
            errors.append(f"{rel}: mentions the answer key or traps")
        for m in SECRET.finditer(text):
            if not any(f == rel and (mk in m.group(0) or m.group(0) in mk) for f, mk in secret_ok):
                errors.append(f"{rel}: looks like a credential ({m.group(0)[:16]}…) and is not a declared literal-secret trap")
    for t in transcripts:
        if "fictional" not in t.read_text(encoding="utf-8").splitlines()[0].lower():
            errors.append(f"{t.name}: first line must carry the [Fictional transcript …] banner")
    if "fictional" not in (pack / "README.md").read_text(encoding="utf-8").lower():
        errors.append("pack/README.md must say the scenario is fictional")

    report(errors, warns, brief, traps, phases, uc_ids, routes, naive)
    if errors:
        sys.exit(1)
    if a.seal:
        files = [key / "world.yaml", key / "expected.yaml", key / "truth.jsonl", key / "data-traps.json",
                 pack / "data/historical-decisions.jsonl"]
        seal = {"scenario": brief["client"], "sealed": date.today().isoformat(), "seed": brief["seed"],
                "sha256": {str(f.relative_to(root)): sha(f) for f in files}}
        (pack / "SEAL.json").write_text(json.dumps(seal, indent=1) + "\n", encoding="utf-8")
        print("🔒 sealed: pack/SEAL.json (hand over pack/ only; keep answer-key/ away from the player)")


def report(errors, warns, brief=None, traps=(), phases=(), uc_ids=(), routes=None, naive=None):
    if brief:
        print(f"Scenario: {brief['client']} · {brief['sector']} · {brief['team']} · {brief['difficulty']} · size {brief['size']}")
        print(f"  {len(uc_ids)} use cases · {len(traps)} traps across {len(phases)} phases ({', '.join(sorted(phases))})")
        if naive:
            print("  routes (raw intake → expected): " + ", ".join(f"{u} {naive.get(u)}→{routes.get(u)}" for u in uc_ids))
    for w in warns:
        print("  ⚠ " + w)
    for e in errors:
        print("  ✗ " + e)
    print("✗ FAILED" if errors else "✓ PASSED")


if __name__ == "__main__":
    main()
