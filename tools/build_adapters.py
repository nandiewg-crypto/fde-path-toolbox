#!/usr/bin/env python3
"""Generate the per-platform entry points from skills/ (single source of truth).

Usage: python tools/build_adapters.py [--root .]

Writes:
  .claude-plugin/plugin.json        Claude Code plugin (skills/ and agents/ auto-discovered)
  .claude-plugin/marketplace.json   lets `/plugin marketplace add <owner>/fde-path-toolbox` work
  gemini-extension.json + GEMINI.md Gemini CLI extension (skills/ auto-discovered)
  AGENTS.md                         index for Codex and other AGENTS.md-aware tools
  dist/<skill>.zip                  one zip per skill, for upload in Claude apps or ChatGPT
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

import yaml

PLUGIN = "fde-toolbox"
DESC = "Forward Deployed Engineer path and toolbox: step-by-step skills to take an enterprise AI agent from idea to production."


def skills(root):
    out = []
    for d in sorted((root / "skills").iterdir()):
        if (d / "SKILL.md").exists():
            fm = yaml.safe_load(re.match(r"^---\n(.*?)\n---", (d / "SKILL.md").read_text(encoding="utf-8"), re.S).group(1))
            md = fm.get("metadata") or {}
            out.append({"name": fm["name"], "description": fm["description"], "step": md.get("fde-step", ""),
                        "model": md.get("recommended-model", "host default"), "dir": d})
    return sorted(out, key=lambda s: (s["step"], s["name"]))


def index_md(sk, title, intro):
    L = [f"# {title}", "", intro, "",
         "Method: `path/README.md`. Each step guide in `path/` says which tools to use. Engagement files live in `engagement/`.", "",
         "| Step | Skill | Recommended model | When to use |", "|---|---|---|---|"]
    for s in sk:
        when = s["description"].split(". Use when")[0].replace("|", "/")
        L.append(f"| {s['step']} | `{s['name']}` (`skills/{s['name']}/SKILL.md`) | {s['model']} | {when}. |")
    L += ["", "Rules for every skill: read-only on client systems; facts carry their source; deterministic results (scores, routes, statistics) come from the skill's scripts, never computed by hand.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    root = Path(ap.parse_args().root).resolve()
    version = (root / "VERSION").read_text().strip()
    sk = skills(root)

    cp = root / ".claude-plugin"; cp.mkdir(exist_ok=True)
    (cp / "plugin.json").write_text(json.dumps({
        "name": PLUGIN, "version": version, "description": DESC,
        "author": {"name": "FDE Path & Toolbox contributors"}, "license": "Apache-2.0",
        "keywords": ["forward-deployed-engineer", "agents", "evals", "enterprise-ai"]}, indent=2) + "\n")
    (cp / "marketplace.json").write_text(json.dumps({
        "name": "fde-path-toolbox", "owner": {"name": "FDE Path & Toolbox contributors"},
        "plugins": [{"name": PLUGIN, "source": "./", "description": DESC, "version": version}]}, indent=2) + "\n")

    (root / "gemini-extension.json").write_text(json.dumps({
        "name": PLUGIN, "version": version, "description": DESC, "contextFileName": "GEMINI.md"}, indent=2) + "\n")
    (root / "GEMINI.md").write_text(index_md(sk, "FDE Path & Toolbox (Gemini CLI)",
        "Skills in `skills/` are loaded by this extension. Claude-specific subagents in `agents/` do not apply here; use the recommended model when you can."))
    (root / "AGENTS.md").write_text(index_md(sk, "FDE Path & Toolbox (Codex and AGENTS.md tools)",
        "Install the skills with `./install.sh --target codex` (copies to ~/.agents/skills) or copy `skills/*` into `.agents/skills/` of your project."))

    dist = root / "dist"; dist.mkdir(exist_ok=True)
    for s in sk:
        z = dist / f"{s['name']}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(s["dir"].rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    zf.write(f, Path(s["name"]) / f.relative_to(s["dir"]))
    print(f"Built adapters for {len(sk)} skills (v{version}): .claude-plugin/, gemini-extension.json, GEMINI.md, AGENTS.md, dist/*.zip")


if __name__ == "__main__":
    main()
