#!/usr/bin/env python3
"""Render the step 01 use-case Kanban as one self-contained HTML file (no external resources).

Columns: Build · Delay · Redirect (quick wins) · Backlog. Each card opens a pop-up with the use case
name, description, scores and the reason for its status.

Usage:
  python build_kanban.py triage.json [--cases use-cases.yaml] [--out roadmap.html] [--title "..."] [--lang en|fr]

triage.json is produced by fde-agent-shaping/scripts/score_and_route.py. When --cases is given,
`status_reason` written there (drafted by the fde-roadmap skill) overrides the computed reasons.
"""
import argparse
import datetime as dt
import html
import json
import sys
from pathlib import Path

COLUMNS = ["Build", "Delay", "Redirect", "Backlog"]
OPTION_LABELS = {"existing_product": "Existing product", "plain_code": "Plain code / rules", "ml_model": "Classic ML model",
                 "solver": "Solver / optimizer", "single_call": "Single LLM call", "ai_workflow": "AI workflow", "agent": "AI agent"}
LABELS = {
    "en": {"Build": "Build", "Delay": "Delay", "Redirect": "Redirect · quick wins", "Backlog": "Backlog",
           "priority": "Priority", "tech": "Technical fit", "bus": "Business fit", "ready": "Readiness",
           "reason": "Why this status", "blockers": "Blockers", "dri": "Business DRI", "owner": "Owner",
           "rec": "Recommended option", "access": "Access requests", "none": "none", "tbd": "to be named",
           "goal": "Step 01 goal", "passed": "passed", "notpassed": "not passed", "close": "Close",
           "search": "Filter use cases", "updated": "Updated", "decision": "Decision"},
    "fr": {"Build": "Build", "Delay": "Delay", "Redirect": "Redirect · quick wins", "Backlog": "Backlog",
           "priority": "Priorité", "tech": "Adéquation technique", "bus": "Adéquation business", "ready": "Préparation",
           "reason": "Raison du statut", "blockers": "Blocages", "dri": "Business DRI", "owner": "Owner",
           "rec": "Option recommandée", "access": "Demandes d'accès", "none": "aucune", "tbd": "à nommer",
           "goal": "Objectif étape 01", "passed": "atteint", "notpassed": "non atteint", "close": "Fermer",
           "search": "Filtrer les cas d'usage", "updated": "Mis à jour", "decision": "Décision"},
}

TEMPLATE = """<!DOCTYPE html>
<html lang="__LANG__"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f7f9;--panel:#fff;--ink:#1d2430;--muted:#5f6b7a;--line:#e2e6eb;--accent:#1f3a5f;
--Build:#2e7d32;--Delay:#b26a00;--Redirect:#1565c0;--Backlog:#6b7280}
@media (prefers-color-scheme:dark){:root{--bg:#12161c;--panel:#1b2129;--ink:#e8edf3;--muted:#9aa6b4;--line:#2b333d;--accent:#8fb3e0}}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{padding:20px 24px 8px;display:flex;flex-wrap:wrap;gap:12px;align-items:baseline;justify-content:space-between}
h1{margin:0;font-size:22px}.meta{color:var(--muted);font-size:13px}
.goal{font-size:13px;padding:4px 10px;border-radius:999px;border:1px solid var(--line);background:var(--panel)}
.goal.ok{border-color:var(--Build);color:var(--Build)}.goal.ko{border-color:var(--Delay);color:var(--Delay)}
input{width:100%;max-width:320px;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink)}
.board{display:grid;grid-template-columns:repeat(4,minmax(240px,1fr));gap:16px;padding:12px 24px 32px;overflow-x:auto}
.col{background:transparent;min-width:240px}.col h2{font-size:14px;text-transform:uppercase;letter-spacing:.04em;margin:0 0 10px;display:flex;gap:8px;align-items:center}
.dot{width:10px;height:10px;border-radius:50%}.count{color:var(--muted);font-weight:500}
.card{width:100%;text-align:left;background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--c);border-radius:10px;padding:12px;margin-bottom:10px;cursor:pointer;color:var(--ink);font:inherit}
.card:hover,.card:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.card .t{font-weight:600}.card .o{color:var(--muted);font-size:13px;margin-top:2px}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.chip{font-size:12px;padding:2px 8px;border-radius:999px;background:var(--bg);border:1px solid var(--line)}
.empty{color:var(--muted);font-size:13px;padding:8px 2px}
dialog{border:none;border-radius:14px;padding:0;max-width:620px;width:calc(100% - 32px);background:var(--panel);color:var(--ink);box-shadow:0 20px 60px rgba(0,0,0,.35)}
dialog::backdrop{background:rgba(10,14,20,.55)}.dh{padding:18px 20px;border-bottom:1px solid var(--line);border-top:6px solid var(--c);border-radius:14px 14px 0 0}
.dh h3{margin:0 0 4px;font-size:19px}.db{padding:16px 20px}.db h4{margin:14px 0 6px;font-size:13px;text-transform:uppercase;color:var(--muted);letter-spacing:.04em}
.scores{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.score{background:var(--bg);border-radius:8px;padding:8px;text-align:center}
.score b{display:block;font-size:20px}.score span{font-size:11px;color:var(--muted)}
ul{margin:4px 0;padding-left:18px}.df{padding:12px 20px;border-top:1px solid var(--line);text-align:right}
.df button{padding:8px 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
</style></head><body>
<header><div><h1>__TITLE__</h1><div class="meta">__UPDATED__</div></div>
<div class="goal __GOALCLASS__">__GOALTEXT__</div><input id="q" type="search" placeholder="__SEARCH__" aria-label="__SEARCH__"></header>
<main class="board" id="board"></main>
<dialog id="dlg" aria-labelledby="dtitle"><div class="dh" id="dhead"><h3 id="dtitle"></h3><div class="meta" id="dsub"></div></div>
<div class="db" id="dbody"></div><div class="df"><button id="close">__CLOSE__</button></div></dialog>
<script id="data" type="application/json">__DATA__</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent),L=D.labels,cols=D.columns;
const el=(t,c,txt)=>{const e=document.createElement(t);if(c)e.className=c;if(txt!=null)e.textContent=txt;return e};
function render(f){const b=document.getElementById('board');b.replaceChildren();
for(const c of cols){const col=el('section','col');const h=el('h2');const d=el('span','dot');d.style.background=`var(--${c})`;
const items=D.cases.filter(x=>x.route===c&&(!f||(x.name+' '+x.description+' '+x.owner).toLowerCase().includes(f)));
h.append(d,el('span',null,L[c]),el('span','count',`(${items.length})`));col.append(h);
if(!items.length)col.append(el('div','empty','—'));
for(const x of items){const k=el('button','card');k.style.setProperty('--c',`var(--${c})`);
k.append(el('div','t',x.name),el('div','o',`${x.id} · ${x.owner||''}`));const ch=el('div','chips');
ch.append(el('span','chip',`${L.priority} ${x.priority}`));if(x.rec)ch.append(el('span','chip',x.rec));
k.append(ch);k.onclick=()=>open(x);col.append(k)}b.append(col)}}
function sec(t,node){const w=el('div');w.append(el('h4',null,t),node);return w}
function list(a){const u=el('ul');for(const s of a)u.append(el('li',null,s));return u}
function open(x){const dl=document.getElementById('dlg');document.getElementById('dhead').style.setProperty('--c',`var(--${x.route})`);
document.getElementById('dtitle').textContent=`${x.name}`;document.getElementById('dsub').textContent=`${x.id} · ${L[x.route]} · ${L.owner}: ${x.owner||L.tbd}`;
const b=document.getElementById('dbody');b.replaceChildren(el('p',null,x.description||''));
const s=el('div','scores');for(const [k,v] of [[L.priority,x.priority],[L.tech,x.technical],[L.bus,x.business],[L.ready,x.readiness]]){
const c=el('div','score');c.append(el('b',null,v==null?'?':v),el('span',null,k));s.append(c)}b.append(s);if(x.quadrant)b.append(el('p','meta',x.quadrant));
b.append(sec(L.reason,x.reason.length>1?list(x.reason):el('p',null,x.reason[0]||'')));
if(x.blockers.length)b.append(sec(L.blockers,list(x.blockers)));
if(x.rec)b.append(sec(L.rec,el('p',null,x.rec+(x.recRationale?' — '+x.recRationale:''))));
b.append(sec(L.dri,el('p',null,x.dri||L.tbd)));
b.append(sec(L.access,x.access.length?list(x.access):el('p',null,L.none)));
dl.showModal()}
document.getElementById('close').onclick=()=>document.getElementById('dlg').close();
document.getElementById('dlg').addEventListener('click',e=>{if(e.target.id==='dlg')e.target.close()});
document.getElementById('q').addEventListener('input',e=>render(e.target.value.trim().toLowerCase()));render('');
</script></body></html>"""


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML is required for --cases: pip install pyyaml")
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("triage")
    ap.add_argument("--cases", help="use-cases.yaml, to pick up drafted status_reason")
    ap.add_argument("--out", default="roadmap.html")
    ap.add_argument("--title", default="AI use-case roadmap")
    ap.add_argument("--lang", choices=["en", "fr"], default="en")
    a = ap.parse_args()
    tri = json.loads(Path(a.triage).read_text(encoding="utf-8"))
    reasons_override = {}
    if a.cases:
        for uc in load_yaml(a.cases).get("use_cases", []):
            if (uc.get("status_reason") or "").strip():
                reasons_override[uc.get("id")] = uc["status_reason"].strip()
    L = LABELS[a.lang]
    cases = []
    for x in tri["use_cases"]:
        if x["route"] not in COLUMNS:
            sys.exit(f"{x['id']}: unknown route {x['route']!r}")
        rec = x.get("recommendation") or {}
        reason = [reasons_override[x["id"]]] if x["id"] in reasons_override else (x.get("reasons") or [])
        cases.append({
            "id": x["id"], "name": x["name"], "owner": x.get("owner") or "", "description": x.get("description") or "",
            "route": x["route"], "quadrant": x.get("quadrant", ""), "priority": x.get("priority"), "technical": x.get("technical"),
            "business": x.get("business"), "readiness": x.get("readiness"), "reason": reason,
            "blockers": x.get("blockers") or [], "dri": x.get("business_dri"),
            "rec": OPTION_LABELS.get(rec.get("option"), rec.get("option")), "recRationale": rec.get("rationale") or "",
            "access": [f"{r.get('system', '?')}: {r.get('status', '?')}" + (f" ({r['ticket']})" if r.get("ticket") else "")
                       for r in (x.get("access_requests") or [])],
        })
    cases.sort(key=lambda c: -(c["priority"] or 0))
    passed = bool(tri.get("gate_01_passed"))
    data = json.dumps({"labels": L, "columns": COLUMNS, "cases": cases}, ensure_ascii=False).replace("</", "<\\/")
    out = (TEMPLATE.replace("__LANG__", a.lang).replace("__TITLE__", html.escape(a.title))
           .replace("__UPDATED__", f"{L['updated']} {dt.date.today().isoformat()}")
           .replace("__GOALCLASS__", "ok" if passed else "ko")
           .replace("__GOALTEXT__", f"{L['goal']}: {L['passed'] if passed else L['notpassed']}")
           .replace("__SEARCH__", L["search"]).replace("__CLOSE__", L["close"]).replace("__DATA__", data))
    Path(a.out).write_text(out, encoding="utf-8")
    print(f"Wrote {a.out} ({len(cases)} use cases)")


if __name__ == "__main__":
    main()
