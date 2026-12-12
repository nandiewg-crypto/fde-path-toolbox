#!/usr/bin/env python3
"""Validate every skill and subagent against the Agent Skills spec and repo conventions.

Usage: python tools/validate_skills.py [--root .]
Exit code 1 on any error. Checks:
- SKILL.md exists with YAML frontmatter; name matches folder, 1-64 chars, [a-z0-9-], no leading/trailing/double hyphen
- description 1-1024 chars; compatibility <= 500 chars; metadata values are strings
- SKILL.md body under 500 lines; every relative file link in SKILL.md exists
- references/harness.md exists (repo convention)
- scripts/*.py compile
- agents/*.md have name, description, model frontmatter and reference an existing skill
"""
import argparse
import py_compile
import re
import sys
from pathlib import Path

import yaml

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return None, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def check_skill(d, errors):
    sk = d / "SKILL.md"
    if not sk.exists():
        errors.append(f"{d}: missing SKILL.md"); return
    fm, body = frontmatter(sk)
    if fm is None:
        errors.append(f"{sk}: missing YAML frontmatter"); return
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name != d.name:
        errors.append(f"{sk}: name '{name}' must match folder '{d.name}'")
    if not (1 <= len(name) <= 64 and NAME_RE.match(name or "")):
        errors.append(f"{sk}: invalid name '{name}'")
    if not (1 <= len(desc) <= 1024):
        errors.append(f"{sk}: description length {len(desc)} not in 1..1024")
    if "compatibility" in fm and not (1 <= len(str(fm["compatibility"])) <= 500):
        errors.append(f"{sk}: compatibility must be 1..500 chars")
    for k, v in (fm.get("metadata") or {}).items():
        if not isinstance(v, str):
            errors.append(f"{sk}: metadata.{k} must be a string (quote it)")
    if body.count("\n") > 500:
        errors.append(f"{sk}: body over 500 lines")
    for link in re.findall(r"\]\(([^)#]+)\)", body):
        if not link.startswith(("http", "mailto:")) and not (d / link).exists():
            errors.append(f"{sk}: broken link {link}")
    if not (d / "references" / "harness.md").exists():
        errors.append(f"{d}: missing references/harness.md")
    for py in (d / "scripts").glob("*.py") if (d / "scripts").exists() else []:
        try:
            py_compile.compile(str(py), doraise=True)
        except py_compile.PyCompileError as e:
            errors.append(f"{py}: {e.msg}")


def check_agent(p, skills, errors):
    fm, body = frontmatter(p)
    if not fm:
        errors.append(f"{p}: missing frontmatter"); return
    for k in ("name", "description", "model"):
        if not fm.get(k):
            errors.append(f"{p}: missing {k}")
    if not any(f"`{s}`" in body for s in skills):
        errors.append(f"{p}: does not reference any skill in skills/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    root = Path(ap.parse_args().root)
    errors = []
    skill_dirs = sorted(p for p in (root / "skills").iterdir() if p.is_dir())
    for d in skill_dirs:
        check_skill(d, errors)
    for a in sorted((root / "agents").glob("*.md")) if (root / "agents").exists() else []:
        check_agent(a, [d.name for d in skill_dirs], errors)
    if errors:
        print("\n".join("✗ " + e for e in errors)); sys.exit(1)
    print(f"✓ {len(skill_dirs)} skills and {len(list((root / 'agents').glob('*.md')))} subagents valid")


if __name__ == "__main__":
    main()
