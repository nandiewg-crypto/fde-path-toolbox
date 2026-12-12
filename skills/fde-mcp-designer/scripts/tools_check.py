#!/usr/bin/env python3
"""Check the MCP tool catalogue against the target state and design rules (FDE step 04).

Usage: python tools_check.py tools.yaml --target target-state.yaml [--ard ard.md] [--out tools-report.md]

Fails when: a tool used in the target state is missing from the catalogue · a tool has no entitlement
or is not used by any step (except `never`) · a write tool has no audit or side effects · a `never`
tool has no reason · a secret is a literal instead of a reference · names or descriptions break the
rules. Warns on endpoint-shaped tools, oversized servers, systems unknown to the ARD.
"""
import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

ENT = {"read", "write", "never"}
NAME = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$")
HTTPISH = re.compile(r"^(get|post|put|patch|delete|http|call|request|query|fetch)_?(raw|endpoint|api|url)?$")
TYPES = {"string", "integer", "number", "boolean", "array", "object"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tools"); ap.add_argument("--target", required=True)
    ap.add_argument("--ard"); ap.add_argument("--out")
    a = ap.parse_args()
    cat = yaml.safe_load(Path(a.tools).read_text(encoding="utf-8")) or {}
    ts = yaml.safe_load(Path(a.target).read_text(encoding="utf-8")) or {}
    ard = Path(a.ard).read_text(encoding="utf-8") if a.ard else ""
    fails, warns = [], []
    steps = {s.get("id"): s for s in ts.get("steps") or []}
    needed = {t: s["id"] for s in steps.values() for t in s.get("tools") or []}

    catalogue, rows = {}, []
    for srv in cat.get("servers") or []:
        sn = srv.get("name", "?")
        if not re.match(r"^[a-z][a-z0-9_]*$", sn):
            fails.append(f"server '{sn}': lowercase name required")
        ref = str((srv.get("auth") or {}).get("secret_ref", ""))
        if not srv.get("auth"):
            fails.append(f"server {sn}: auth missing")
        elif ref and not re.match(r"^(env|vault|secret|kms):", ref):
            fails.append(f"server {sn}: secret_ref must be a reference (env:, vault:), not a literal")
        if not (srv.get("existing") or {}).get("status"):
            warns.append(f"server {sn}: reuse question unanswered (existing.status: none | api | mcp)")
        if ard and srv.get("system") and srv["system"].lower() not in ard.lower():
            warns.append(f"server {sn}: system '{srv['system']}' not found in the ARD")
        live = [t for t in srv.get("tools") or [] if t.get("entitlement") != "never"]
        if len(live) > 10:
            warns.append(f"server {sn}: {len(live)} tools, consider splitting by task family")
        for t in srv.get("tools") or []:
            tn = t.get("name", "?")
            full = f"{sn}.{tn}"
            catalogue[full] = t
            ent = t.get("entitlement")
            desc = t.get("description") or ""
            if ent not in ENT:
                fails.append(f"{full}: entitlement must be read, write or never")
            if not NAME.match(tn):
                fails.append(f"{full}: name must be verb_object in snake_case")
            if HTTPISH.match(tn):
                warns.append(f"{full}: looks endpoint-shaped, design it around a task")
            if ent == "never":
                if not t.get("reason"):
                    fails.append(f"{full}: 'never' tool needs a reason")
                if t.get("used_by"):
                    fails.append(f"{full}: 'never' tool cannot be used by a step")
                rows.append((full, ent, "—", "excluded"))
                continue
            if not 40 <= len(desc) <= 400:
                fails.append(f"{full}: description must be 40-400 characters (now {len(desc)})")
            if not re.search(r"\b(use|when|à utiliser|quand)\b", desc, re.I):
                warns.append(f"{full}: description should say when to use the tool")
            if not t.get("used_by"):
                fails.append(f"{full}: not used by any target step (remove it or map it)")
            for sid in t.get("used_by") or []:
                if sid not in steps:
                    fails.append(f"{full}: used_by unknown step {sid}")
            for pn, p in (t.get("inputs") or {}).items():
                if (p or {}).get("type") not in TYPES:
                    fails.append(f"{full}: input {pn} needs a JSON type")
                if not (p or {}).get("description"):
                    warns.append(f"{full}: input {pn} has no description")
            if ent == "write":
                if t.get("audit") is not True:
                    fails.append(f"{full}: write tool needs audit: true")
                if not t.get("side_effects"):
                    fails.append(f"{full}: write tool must describe side_effects")
                downstream = [steps[s].get("owner") for s in t.get("used_by") or [] if s in steps]
                if "human_review" not in [s.get("owner") for s in steps.values()]:
                    warns.append(f"{full}: write tool without any human review step in the target state")
            rows.append((full, ent, ", ".join(t.get("used_by") or []), "ok"))

    for tool, sid in needed.items():
        if tool not in catalogue:
            fails.append(f"target step {sid} uses '{tool}', missing from the catalogue")
        elif catalogue[tool].get("entitlement") == "never":
            fails.append(f"target step {sid} uses '{tool}', which is 'never'")
        elif sid not in (catalogue[tool].get("used_by") or []):
            warns.append(f"{tool}: used by {sid} in the target state but not listed in used_by")

    passed = not fails
    L = ["# MCP tool catalogue check (FDE step 04)", "", "| Tool | Entitlement | Used by | Status |", "|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in rows]
    L += ["", *[f"- ❌ {f}" for f in fails], *[f"- ⚠️ {w}" for w in warns], "",
          f"**Catalogue gate: {'PASSED' if passed else 'NOT PASSED'}**"]
    if a.out:
        Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(catalogue)} tools in {len(cat.get('servers') or [])} servers, {len(needed)} used by the target state")
    for f in fails:
        print(f"  ❌ {f}")
    for w in warns:
        print(f"  ⚠️  {w}")
    print(f"Catalogue gate: {'PASSED' if passed else 'NOT PASSED'}")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
