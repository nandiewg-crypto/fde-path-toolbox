#!/usr/bin/env bash
# Install the FDE skills (and Claude subagents) for a local agent.
# Usage: ./install.sh --target claude|codex|gemini|agents [--project DIR]
#   claude  → ~/.claude/skills + ~/.claude/agents   (or DIR/.claude/...)
#   codex   → ~/.agents/skills                       (or DIR/.agents/skills)
#   gemini  → ~/.gemini/skills                       (or DIR/.gemini/skills); prefer `gemini extensions install <repo-url>`
#   agents  → ~/.agents/skills (generic Agent Skills location)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
target=""; project=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) target="$2"; shift 2;;
    --project) project="$2"; shift 2;;
    *) echo "Unknown argument: $1"; exit 1;;
  esac
done
base="${project:-$HOME}"
case "$target" in
  claude) skills="$base/.claude/skills"; agents="$base/.claude/agents";;
  codex|agents) skills="$base/.agents/skills"; agents="";;
  gemini) skills="$base/.gemini/skills"; agents="";;
  *) echo "Usage: ./install.sh --target claude|codex|gemini|agents [--project DIR]"; exit 1;;
esac
mkdir -p "$skills"
for d in "$here"/skills/*/; do
  n="$(basename "$d")"; rm -rf "${skills:?}/$n"; cp -R "$d" "$skills/$n"; echo "skill  → $skills/$n"
done
if [[ -n "$agents" ]]; then
  mkdir -p "$agents"
  for a in "$here"/agents/*.md; do cp "$a" "$agents/"; echo "agent  → $agents/$(basename "$a")"; done
fi
echo "Done. Python helpers need: pip install -r $here/requirements.txt"
