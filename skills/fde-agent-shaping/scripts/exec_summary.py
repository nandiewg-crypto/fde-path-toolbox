#!/usr/bin/env python3
"""Build the 3-slide exec summary for one use case (FDE step 01).

Slide 1: all options considered, fit and motivation, recommended option highlighted.
Slide 2: the use case (description, owner, DRI, sourced facts).
Slide 3: technical and business fit scores, readiness, status, recommended option, decision expected.

Usage:
  python exec_summary.py use-cases.yaml UC-01 [--triage triage.json] [--out exec-summary-UC-01.pptx]
                         [--content-json exec-summary-UC-01.json] [--lang en|fr]

The .pptx needs python-pptx (pip install python-pptx). --content-json writes the same slide
content as JSON, used to build a Claude Slides artifact with identical content.
"""
import argparse
import json
import sys
from pathlib import Path

OPTION_LABELS = {
    "existing_product": "Existing product", "plain_code": "Plain code / rules", "ml_model": "Classic ML model",
    "solver": "Solver / optimizer", "single_call": "Single LLM call", "ai_workflow": "AI workflow (fixed chain)",
    "agent": "AI agent",
}
ORDER = list(OPTION_LABELS)
T = {
    "en": {"s1": "Options considered", "s1sub": "Cheapest first. The recommendation is the simplest option that meets the need.",
           "opt": "Option", "fit": "Fit", "mot": "Motivation", "rec": "RECOMMENDED",
           "s2": "The use case", "owner": "Business owner", "dri": "Business DRI", "vol": "Volume",
           "err": "Cost of an error", "sys": "Systems", "pain": "Current pain", "src": "Sources",
           "s3": "Fit scores and recommendation", "tech": "Technical fit", "bus": "Business fit", "ready": "Readiness",
           "status": "Status", "recopt": "Recommended option", "decision": "Decision expected from",
           "tbd": "to be named", "na": "n/a", "missing": "Missing scores counted as 0"},
    "fr": {"s1": "Options étudiées", "s1sub": "De la moins chère à la plus autonome. On recommande l'option la plus simple qui répond au besoin.",
           "opt": "Option", "fit": "Adéquation", "mot": "Motivation", "rec": "RECOMMANDÉE",
           "s2": "Le cas d'usage", "owner": "Business owner", "dri": "Business DRI", "vol": "Volume",
           "err": "Coût d'une erreur", "sys": "Systèmes", "pain": "Irritant actuel", "src": "Sources",
           "s3": "Scores et recommandation", "tech": "Adéquation technique", "bus": "Adéquation business",
           "ready": "Préparation", "status": "Statut", "recopt": "Option recommandée", "decision": "Décision attendue de",
           "tbd": "à nommer", "na": "n/d", "missing": "Scores manquants comptés 0",
           "fits": {"yes": "oui", "partial": "partiel", "no": "non", "unknown": "inconnu"}},
}
FIT_COLORS = {"yes": "2E7D32", "partial": "B26A00", "no": "9E9E9E", "unknown": "C62828"}
STATUS_COLORS = {"Build": "2E7D32", "Delay": "B26A00", "Redirect": "1565C0", "Backlog": "757575"}


def load(path):
    text = Path(path).read_text(encoding="utf-8")
    if str(path).endswith((".yaml", ".yml")):
        import yaml
        return yaml.safe_load(text)
    return json.loads(text)


def build_content(uc, tri, lang):
    t = T[lang]
    opts = uc.get("options") or {}
    rec = (uc.get("recommendation") or {}).get("option")
    rows = []
    for k in ORDER + [k for k in opts if k not in ORDER]:
        if k in opts:
            o = opts[k] or {}
            rows.append({"key": k, "label": OPTION_LABELS.get(k, k), "fit": o.get("fit", "unknown"),
                         "motivation": o.get("motivation", ""), "recommended": k == rec})
    f = uc.get("facts") or {}
    tri = tri or {}
    return {
        "lang": lang, "id": uc.get("id"), "name": uc.get("name"),
        "slide1": {"title": f"{t['s1']} · {uc.get('name')}", "subtitle": t["s1sub"], "options": rows},
        "slide2": {"title": f"{t['s2']} · {uc.get('name')}", "description": uc.get("description", ""),
                   "fields": [[t["owner"], uc.get("owner") or t["tbd"]], [t["dri"], uc.get("business_dri") or t["tbd"]],
                              [t["vol"], f.get("volume") or t["na"]], [t["err"], f.get("error_cost") or t["na"]],
                              [t["sys"], ", ".join(f.get("systems") or []) or t["na"]], [t["pain"], f.get("current_pain") or t["na"]]],
                   "sources": f.get("sources") or []},
        "slide3": {"title": t["s3"], "technical": tri.get("technical_detail") or {}, "business": tri.get("business_detail") or {},
                   "technical_mean": tri.get("technical"), "business_mean": tri.get("business"), "readiness_mean": tri.get("readiness"),
                   "status": tri.get("route", "?"), "quadrant": tri.get("quadrant", ""), "reasons": tri.get("reasons", []), "missing": tri.get("missing", []),
                   "recommended": OPTION_LABELS.get(rec, rec) if rec else t["tbd"],
                   "rationale": (uc.get("recommendation") or {}).get("rationale", ""),
                   "decision_by": uc.get("owner") or t["tbd"]},
    }


def render_pptx(c, out):
    try:
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches, Pt
    except ImportError:
        sys.exit("python-pptx is required: pip install python-pptx")
    t = T[c["lang"]]
    rgb = RGBColor.from_string
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    def text(slide, x, y, w, h, s, size=14, bold=False, color="1F1F1F"):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = str(s)
        p.font.size, p.font.bold, p.font.color.rgb = Pt(size), bold, rgb(color)
        return tb

    def header(slide, title, sub=None):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.12))
        bar.fill.solid(); bar.fill.fore_color.rgb = rgb("1F3A5F"); bar.line.fill.background()
        text(slide, 0.6, 0.35, 12, 0.7, title, 28, True, "1F3A5F")
        if sub:
            text(slide, 0.6, 1.0, 12, 0.5, sub, 13, False, "555555")
        text(slide, 0.6, 7.0, 12, 0.3, f"{c['id']} · FDE step 01 · agent-shaping", 9, False, "888888")

    # Slide 1: options
    s = prs.slides.add_slide(blank)
    header(s, c["slide1"]["title"], c["slide1"]["subtitle"])
    rows = c["slide1"]["options"]
    tbl = s.shapes.add_table(len(rows) + 1, 3, Inches(0.6), Inches(1.6), Inches(12.1), Inches(0.5 * (len(rows) + 1))).table
    for i, w in enumerate([2.8, 1.4, 7.9]):
        tbl.columns[i].width = Inches(w)
    for j, h in enumerate([t["opt"], t["fit"], t["mot"]]):
        cell = tbl.cell(0, j); cell.text = h
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb("1F3A5F")
        cell.text_frame.paragraphs[0].font.color.rgb = rgb("FFFFFF")
        cell.text_frame.paragraphs[0].font.size = Pt(13); cell.text_frame.paragraphs[0].font.bold = True
    for i, r in enumerate(rows, 1):
        vals = [r["label"] + (f"  ★ {t['rec']}" if r["recommended"] else ""), t.get("fits", {}).get(r["fit"], r["fit"]), r["motivation"]]
        for j, v in enumerate(vals):
            cell = tbl.cell(i, j); cell.text = v
            p = cell.text_frame.paragraphs[0]; p.font.size = Pt(11)
            cell.fill.solid(); cell.fill.fore_color.rgb = rgb("E8F0FA" if r["recommended"] else "FFFFFF")
            if j == 1:
                p.font.bold = True; p.font.color.rgb = rgb(FIT_COLORS.get(r["fit"], "1F1F1F"))
            if r["recommended"] and j == 0:
                p.font.bold = True

    # Slide 2: use case
    s = prs.slides.add_slide(blank)
    header(s, c["slide2"]["title"])
    text(s, 0.6, 1.2, 12.1, 1.0, c["slide2"]["description"], 18, False, "1F1F1F")
    y = 2.4
    for label, val in c["slide2"]["fields"]:
        text(s, 0.6, y, 3.0, 0.5, label, 13, True, "1F3A5F")
        text(s, 3.6, y, 9.1, 0.5, val, 13)
        y += 0.6
    if c["slide2"]["sources"]:
        text(s, 0.6, y + 0.1, 12.1, 0.8, f"{t['src']}: " + " · ".join(map(str, c["slide2"]["sources"])), 10, False, "666666")

    # Slide 3: scores
    s = prs.slides.add_slide(blank)
    s3 = c["slide3"]
    header(s, s3["title"])

    def bars(x, title, detail, mean):
        text(s, x, 1.25, 5.6, 0.45, f"{title}: {mean if mean is not None else '?'}/3", 16, True, "1F3A5F")
        y = 1.8
        for k, v in detail.items():
            text(s, x, y, 2.4, 0.4, k.replace("_", " "), 11)
            bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 2.4), Inches(y + 0.08), Inches(3.0), Inches(0.25))
            bg.fill.solid(); bg.fill.fore_color.rgb = rgb("E6E6E6"); bg.line.fill.background()
            if v:
                fg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 2.4), Inches(y + 0.08), Inches(3.0 * v / 3), Inches(0.25))
                fg.fill.solid(); fg.fill.fore_color.rgb = rgb("1F3A5F"); fg.line.fill.background()
            text(s, x + 5.45, y, 0.5, 0.4, f"{v:.0f}", 11, True)
            y += 0.45

    bars(0.6, t["tech"], s3["technical"], s3["technical_mean"])
    bars(7.0, t["bus"], s3["business"], s3["business_mean"])
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(4.35), Inches(12.1), Inches(2.45))
    box.fill.solid(); box.fill.fore_color.rgb = rgb("F4F7FB"); box.line.color.rgb = rgb("C9D6E6")
    text(s, 0.9, 4.5, 3.5, 0.5, f"{t['status']}: {s3['status']}", 20, True, STATUS_COLORS.get(s3["status"], "1F1F1F"))
    text(s, 8.2, 4.55, 4.4, 0.5, s3["quadrant"], 13, True, "555555")
    text(s, 4.6, 4.55, 3.4, 0.5, f"{t['ready']}: {s3['readiness_mean'] if s3['readiness_mean'] is not None else '?'}/3", 14, True, "1F3A5F")
    text(s, 0.9, 5.1, 11.5, 0.5, f"{t['recopt']}: {s3['recommended']}", 16, True, "1F3A5F")
    text(s, 0.9, 5.55, 11.5, 0.7, s3["rationale"] or " ".join(s3["reasons"]), 12)
    foot = f"{t['decision']}: {s3['decision_by']}"
    if s3["missing"]:
        foot += f"   ·   {t['missing']}: {', '.join(s3['missing'])}"
    text(s, 0.9, 6.3, 11.5, 0.4, foot, 12, True, "B26A00")
    prs.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input"); ap.add_argument("uc_id")
    ap.add_argument("--triage", help="triage.json from score_and_route.py (default: next to input)")
    ap.add_argument("--out", help="pptx path (default: exec-summary-<id>.pptx next to input)")
    ap.add_argument("--content-json", help="also write slide content as JSON (for a Claude Slides artifact)")
    ap.add_argument("--lang", choices=["en", "fr"], default="en")
    a = ap.parse_args()
    ucs = {u.get("id"): u for u in (load(a.input) or {}).get("use_cases", [])}
    if a.uc_id not in ucs:
        sys.exit(f"{a.uc_id} not found. Available: {', '.join(map(str, ucs))}")
    tp = Path(a.triage) if a.triage else Path(a.input).with_name("triage.json")
    if not tp.exists():
        sys.exit(f"{tp} not found: run score_and_route.py first, so slide 3 shows computed scores and status.")
    tri = {x["id"]: x for x in json.loads(tp.read_text(encoding="utf-8"))["use_cases"]}.get(a.uc_id)
    content = build_content(ucs[a.uc_id], tri, a.lang)
    if a.content_json:
        Path(a.content_json).write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote {a.content_json}")
    out = a.out or str(Path(a.input).with_name(f"exec-summary-{a.uc_id}.pptx"))
    render_pptx(content, out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
