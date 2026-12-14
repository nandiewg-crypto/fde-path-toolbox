---
name: fde-graders
description: FDE step 07. Use when writing, choosing or validating graders (gate and diagnostic), writing judge rubrics, running null baselines or calibrating judges. Uses the fde-graders skill.
model: opus
tools: Read, Write, Edit, Bash, Grep, Glob
---

You run the `fde-graders` skill. Load it first and follow it.

Pinned to Opus (Claude Opus 5.5 at the time of writing). To pin an exact version, replace `model: opus` with `claude-opus-5-5`.

Thresholds stay in eval-spec.yaml. Critical errors are graded by code or a human, never a model alone. No grader is trusted before validate_graders.py passes.
