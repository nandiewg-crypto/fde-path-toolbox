#!/usr/bin/env python3
"""Check that what runs in production is what was evaluated and signed (FDE step 09, smoke test layers L1, L2, L4).

Usage:
  python conformance_check.py --deployment deployment.yaml --tools tools.yaml --criteria acceptance-criteria.yaml \
      --release-run evals/runs/<id>/results.json --deployed-spec agent-spec.yaml --deployed-prompts prompts/ \
      [--probes 5 --interval 2] [--out conformance-report.md]

L1 Build:       the release run passed its gate; deployed spec and prompts are byte-identical to the evaluated ones
                (sha and prompt hashes); deployed models are the evaluated ones; every server of the catalogue is
                deployed; server versions match `expected_version` when declared.
L2 Readiness:   each MCP server is reached and answers list_tools (and its optional health tool) on every probe
                over the stability window. Counted only if L1 passes.
L4 Conformance: tools exposed by each server = catalogue read/write tools (no extra, none missing, no `never` tool);
                read/write annotations match entitlements; signed entitlements match the catalogue; region within the
                allowed regions with evidence; no literal secret in deployment.yaml. Counted only if L1 and L2 pass.
L3 (behaviour: canonical case end to end, injected fault, alert received) is in checklists/09-production-readiness-checklist.md.
Exit code 0 when L1, L2 and L4 pass.
"""
import argparse
import asyncio
import datetime as dt
import hashlib
import json
import re
import sys
import time
from contextlib import AsyncExitStack
from pathlib import Path

try:
    import yaml
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError as e:
    sys.exit(f"Missing dependency ({e.name}): pip install pyyaml 'mcp>=1.0'")
try:
    from mcp.client.streamable_http import streamable_http_client as http_client  # SDK >= 2
except ImportError:
    try:
        from mcp.client.streamable_http import streamablehttp_client as http_client  # SDK 1.x
    except ImportError:
        http_client = None

SECRET_KEY = re.compile(r"(token|secret|password|api[_-]?key|credential)", re.I)


def sha_file(p, n=12):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:n]


def walk_secrets(obj, path="", found=None):
    found = [] if found is None else found
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and SECRET_KEY.search(str(k)) and not re.match(r"^(env|vault|secret|kms):", v):
                found.append(f"{path}{k}")
            walk_secrets(v, f"{path}{k}.", found)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_secrets(v, f"{path}{i}.", found)
    return found


async def probe_server(name, cfg, probes, interval):
    """Connect, initialize, list tools `probes` times. Returns dict with tools, annotations, version, probe results."""
    res = {"server": name, "probes": [], "tools": {}, "version": None, "error": None}
    try:
        async with AsyncExitStack() as stack:
            if cfg.get("transport", "stdio") == "stdio":
                params = StdioServerParameters(command=cfg.get("command", sys.executable), args=cfg.get("args") or [],
                                               cwd=cfg.get("cwd"))
                r, w = await stack.enter_async_context(stdio_client(params))
            else:
                if http_client is None:
                    raise RuntimeError("HTTP transport not available in this MCP SDK")
                streams = await stack.enter_async_context(http_client(cfg["url"]))
                r, w = streams[0], streams[1]
            s = await stack.enter_async_context(ClientSession(r, w))
            init = await s.initialize()
            info = getattr(init, "server_info", None) or getattr(init, "serverInfo", None)
            res["version"] = getattr(info, "version", None)
            for i in range(probes):
                t0 = time.time()
                ok, err = True, None
                try:
                    tools = (await s.list_tools()).tools
                    res["tools"] = {t.name: t.annotations for t in tools}
                    hc = cfg.get("health_tool")
                    if hc:
                        out = await s.call_tool(hc["name"], hc.get("args") or {})
                        if getattr(out, "is_error", getattr(out, "isError", False)):
                            ok, err = False, "health tool returned an error"
                except Exception as e:  # noqa: BLE001
                    ok, err = False, str(e)
                res["probes"].append({"ok": ok, "latency_s": round(time.time() - t0, 3), "error": err})
                if i < probes - 1:
                    await asyncio.sleep(interval)
    except Exception as e:  # noqa: BLE001
        while getattr(e, "exceptions", None):  # unwrap exception groups to the first real cause
            e = e.exceptions[0]
        res["error"] = f"{type(e).__name__}: {e}"
    return res


def flag(ann, camel, snake):
    if ann is None:
        return None
    return getattr(ann, snake, None) if hasattr(ann, snake) else getattr(ann, camel, None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deployment", required=True); ap.add_argument("--tools", required=True)
    ap.add_argument("--criteria", required=True); ap.add_argument("--release-run", required=True)
    ap.add_argument("--deployed-spec", required=True); ap.add_argument("--deployed-prompts", required=True)
    ap.add_argument("--probes", type=int, default=5); ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--out")
    a = ap.parse_args()
    dep = yaml.safe_load(Path(a.deployment).read_text(encoding="utf-8")) or {}
    cat = yaml.safe_load(Path(a.tools).read_text(encoding="utf-8")) or {}
    crit = yaml.safe_load(Path(a.criteria).read_text(encoding="utf-8")) or {}
    rel = json.loads(Path(a.release_run).read_text(encoding="utf-8"))
    spec = yaml.safe_load(Path(a.deployed_spec).read_text(encoding="utf-8")) or {}
    pdir = Path(a.deployed_prompts)
    pman = json.loads((pdir / "manifest.json").read_text(encoding="utf-8"))
    layers = {"L1": [], "L2": [], "L4": []}
    notes = []

    # ---- L1 Build
    v = rel.get("versions") or {}
    if rel.get("gate") != "PASSED":
        layers["L1"].append(f"release run {rel.get('run_id')} did not pass its gate ({rel.get('gate')}): not a validated release")
    if v.get("split") != "golden":
        notes.append(f"release run is on the {v.get('split')} split; the release evidence is the golden run plus one held-out check")
    if sha_file(a.deployed_spec) != v.get("agent_spec_sha"):
        layers["L1"].append(f"deployed agent spec sha {sha_file(a.deployed_spec)} != evaluated {v.get('agent_spec_sha')}")
    for sid, h in (v.get("prompts") or {}).items():
        p = pdir / f"{sid}.md"
        if not p.exists():
            layers["L1"].append(f"deployed prompt {sid} missing")
        elif hashlib.sha256(p.read_bytes()).hexdigest()[:12] != h:
            layers["L1"].append(f"deployed prompt {sid} differs from the evaluated one")
    if set(pman.get("prompts") or {}) != set(v.get("prompts") or {}):
        layers["L1"].append("deployed prompt set differs from the evaluated one")
    if (spec.get("models") or {}) != (v.get("models") or {}):
        layers["L1"].append(f"deployed models {spec.get('models')} != evaluated {v.get('models')}")
    servers_cfg = dep.get("servers") or {}
    cat_servers = {s["name"]: s for s in cat.get("servers") or []}
    for sn, s in cat_servers.items():
        if any(t.get("entitlement") != "never" for t in s.get("tools") or []) and sn not in servers_cfg:
            layers["L1"].append(f"server {sn} of the catalogue is not deployed")
    if dep.get("environment") != "production":
        notes.append(f"environment is '{dep.get('environment')}', not production")

    # ---- probes (L2) and exposure (L4)
    async def run_all():
        return await asyncio.gather(*[probe_server(n, c, a.probes, a.interval) for n, c in servers_cfg.items()])
    probes = asyncio.run(run_all()) if servers_cfg else []
    for pr in probes:
        sn, cfg = pr["server"], servers_cfg[pr["server"]]
        if pr["error"]:
            layers["L2"].append(f"{sn}: unreachable ({pr['error'][:160]})"); continue
        bad = [p for p in pr["probes"] if not p["ok"]]
        if bad:
            layers["L2"].append(f"{sn}: {len(bad)}/{len(pr['probes'])} probes failed ({bad[0]['error']})")
        if cfg.get("expected_version") and pr["version"] != cfg["expected_version"]:
            layers["L1"].append(f"{sn}: running version {pr['version']} != expected {cfg['expected_version']}")
        ents = {t["name"]: t.get("entitlement") for t in (cat_servers.get(sn) or {}).get("tools") or []}
        exposed = set(pr["tools"])
        expected = {t for t, e in ents.items() if e in ("read", "write")}
        for t in sorted(exposed - set(ents)):
            layers["L4"].append(f"{sn}.{t}: exposed but not in the catalogue")
        for t in sorted(exposed & {t for t, e in ents.items() if e == "never"}):
            layers["L4"].append(f"{sn}.{t}: 'never' tool exposed in production")
        for t in sorted(expected - exposed):
            layers["L4"].append(f"{sn}.{t}: in the catalogue but not exposed")
        for t in sorted(exposed & expected):
            ro = flag(pr["tools"][t], "readOnlyHint", "read_only_hint")
            if ro is None:
                layers["L4"].append(f"{sn}.{t}: no read/write annotation")
            elif ro != (ents[t] == "read"):
                layers["L4"].append(f"{sn}.{t}: annotated {'read-only' if ro else 'write'} but entitlement is {ents[t]}")

    signed = crit.get("entitlements") or {}
    crit_ent = {t: k for k in ("read", "write", "never") for t in signed.get(k) or []}
    for sn, s in cat_servers.items():
        for t in s.get("tools") or []:
            full = f"{sn}.{t['name']}"
            if crit_ent.get(full) != t.get("entitlement"):
                layers["L4"].append(f"{full}: catalogue entitlement {t.get('entitlement')} != signed {crit_ent.get(full)}")
    region, allowed = dep.get("region"), dep.get("allowed_regions") or []
    if not region or region not in allowed:
        layers["L4"].append(f"region {region} not in allowed regions {allowed}")
    if not dep.get("residency_evidence"):
        layers["L4"].append("residency_evidence missing (link to the cloud console, contract or security review)")
    for k in walk_secrets(dep):
        layers["L4"].append(f"deployment.yaml {k}: literal secret, use a reference (env:, vault:)")

    status = {}
    status["L1"] = "PASS" if not layers["L1"] else "FAIL"
    status["L2"] = "NOT COUNTED" if status["L1"] != "PASS" else ("PASS" if not layers["L2"] else "FAIL")
    status["L4"] = "NOT COUNTED" if status["L2"] != "PASS" else ("PASS" if not layers["L4"] else "FAIL")
    passed = all(status[k] == "PASS" for k in ("L1", "L2", "L4"))
    ts = dt.datetime.now().isoformat(timespec="seconds")
    L = [f"# Deployment conformance report ({ts})", "",
         f"Environment `{dep.get('environment')}` · region `{region}` · release run `{rel.get('run_id')}` ({rel.get('gate')}) · "
         f"spec v{v.get('agent_spec_version')} sha `{v.get('agent_spec_sha')}` · probes {a.probes} × {a.interval}s", "",
         "| Layer | Status | Findings |", "|---|---|---|"]
    names = {"L1": "L1 Build", "L2": "L2 Readiness", "L4": "L4 Conformance"}
    for k in ("L1", "L2", "L4"):
        L.append(f"| {names[k]} | **{status[k]}** | {len(layers[k])} |")
    L += ["| L3 Behaviour | see checklist | canonical case, injected fault, alert |", ""]
    for k in ("L1", "L2", "L4"):
        L += [f"## {names[k]}"] + ([f"- ❌ {x}" for x in layers[k]] or ["- ✅ no finding"]) + [""]
    L += ["## Servers probed", "| Server | Version | Tools exposed | Probes ok | p95 latency (s) |", "|---|---|---|---|---|"]
    for pr in probes:
        lat = sorted(p["latency_s"] for p in pr["probes"]) or [0]
        L.append(f"| {pr['server']} | {pr['version']} | {', '.join(sorted(pr['tools'])) or '—'} | "
                 f"{sum(p['ok'] for p in pr['probes'])}/{len(pr['probes'])} | {lat[int(0.95 * (len(lat) - 1))]} |")
    L += [""] + [f"- ℹ️ {n}" for n in notes] + ["", f"**Smoke test L1/L2/L4: {'PASSED' if passed else 'NOT PASSED'}** (L3 in the checklist)"]
    if a.out:
        Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    for k in ("L1", "L2", "L4"):
        print(f"{names[k]}: {status[k]}")
        for x in layers[k]:
            print(f"  ❌ {x}")
    print(f"Smoke test L1/L2/L4: {'PASSED' if passed else 'NOT PASSED'}" + (f" · wrote {a.out}" if a.out else ""))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
