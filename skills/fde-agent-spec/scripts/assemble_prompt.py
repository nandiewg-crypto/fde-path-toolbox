#!/usr/bin/env python3
"""Generate one system prompt per agent step from the agent spec (FDE step 06).

Usage: python assemble_prompt.py agent-spec.yaml --out prompts/

Writes prompts/<step>.md (system prompt) and prompts/manifest.json (spec version, prompt hashes) so every
prototype run and eval run records which prompt version produced it. Never edit generated prompts: edit the
spec and regenerate.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")


def render(spec, step, base):
    L = [f"<!-- Generated from agent-spec.yaml v{spec.get('version')} · step {step['id']} · do not edit -->", "",
         "# Role", spec.get("role", "").strip(), "", "# Context", spec.get("context", "").strip(), "",
         f"# Your task in this step ({step['id']})", step.get("instructions", "").strip(), ""]
    rules = list(spec.get("global_rules") or []) + list(step.get("rules") or [])
    if rules:
        L += ["# Rules (always apply)"] + [f"- [{r.get('id')}] {r.get('rule')} _(source: {r.get('source')})_" for r in rules] + [""]
    if step.get("tools"):
        L += ["# Tools", "Use only these tools, and only when the procedure calls for them:"] + [f"- `{t.split('.', 1)[1]}`" for t in step["tools"]] + [""]
    for k in spec.get("knowledge") or []:
        p = base / k.get("path", "")
        if p.exists():
            L += [f"# Reference: {k.get('name')} ({k.get('source')})", p.read_text(encoding="utf-8").strip(), ""]
    L += ["# When to stop and escalate", step.get("escalate_when", "").strip(),
          "If you escalate, set `escalate` to true and explain why in `reasons`. Never guess missing information.", "",
          "# Output", "Answer with a single JSON object and nothing else, with these fields:", "```json",
          json.dumps({**{k: f"<{v}>" for k, v in (step.get("output_schema") or {}).items()},
                      "escalate": "<boolean>", "reasons": "<short explanation an expert can check>"}, indent=2), "```"]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sp = Path(a.spec)
    spec = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    manifest = {"spec_version": spec.get("version"),
                "spec_sha": hashlib.sha256(sp.read_bytes()).hexdigest()[:12], "prompts": {}}
    for st in spec.get("steps") or []:
        if st.get("owner") != "agent":
            continue
        text = render(spec, st, sp.parent)
        (out / f"{st['id']}.md").write_text(text, encoding="utf-8")
        manifest["prompts"][st["id"]] = hashlib.sha256(text.encode()).hexdigest()[:12]
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {len(manifest['prompts'])} prompts to {out} (spec v{spec.get('version')}, sha {manifest['spec_sha']})")


if __name__ == "__main__":
    main()
