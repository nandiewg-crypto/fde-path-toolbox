# Installation

The skills follow the open [Agent Skills](https://agentskills.io/specification) format: one folder per skill with a `SKILL.md`. The same folders work in every client below. Python helpers need `pip install -r requirements.txt` (PyYAML, python-pptx).

## Claude Code (plugin: skills + subagents pinned to a model)
```bash
/plugin marketplace add nandiewg-crypto/fde-path-toolbox
/plugin install fde-toolbox@fde-path-toolbox
```
Installs the skills and the subagents in `agents/` (`agent-shaping` on Opus, `fde-roadmap` on Sonnet). Alternative without the plugin: `./install.sh --target claude`.

## Claude apps (claude.ai, desktop, mobile)
Build the zips with `python tools/build_adapters.py`, then upload `dist/<skill>.zip` as a skill in the Claude app settings (if your organization allows it). Subagents do not apply: pick the recommended model in the model selector before using the skill.

## OpenAI Codex CLI / IDE
```bash
./install.sh --target codex              # user scope: ~/.agents/skills
./install.sh --target codex --project .  # repo scope: ./.agents/skills
```
Invoke with `$fde-agent-shaping` or let Codex pick the skill from its description. Recommended models are listed in `AGENTS.md`.

## ChatGPT
Upload `dist/<skill>.zip` as a skill where your workspace allows it, or package the skills in an OpenAI plugin.

## Gemini CLI
```bash
gemini extensions install https://github.com/nandiewg-crypto/fde-path-toolbox
```
The repository root is the extension (`gemini-extension.json`); skills in `skills/` are discovered automatically. Agent Skills may need to be enabled in Gemini CLI settings depending on your version. Alternative: `./install.sh --target gemini`.

## Keeping adapters in sync
`skills/` is the only source. After any change:
```bash
python tools/validate_skills.py && python tools/build_adapters.py
```
CI runs the validator on every push.
