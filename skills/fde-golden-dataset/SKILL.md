---
name: fde-golden-dataset
description: >-
  Builds, freezes and versions the golden eval dataset of an enterprise AI agent and its held-out set (FDE step 07, Evaluate). Assembles real cases from production snapshots or sanitized history plus SME-approved demo cases, checks every case has a frozen input, a label and the rationale behind it, checks coverage against the eval specification (cases per risk tier, cases where each critical error could occur), flags personal data left in inputs, splits a stratified held-out set, and fingerprints the version so evals compare like with like; corrections create a new version with a changelog. Use when the user says "golden dataset", "eval set", "build the eval data", "held-out set", "freeze the dataset", "new dataset version", or prepares step 07. Recommended model: Claude Sonnet 5.5.
license: Apache-2.0
compatibility: >-
  Python 3.10+ with PyYAML. Requires eval-spec.yaml from fde-eval-bridge. Recommended model Claude Sonnet 5.5 (Claude Code subagent agents/fde-golden-dataset.md).
metadata:
  fde-step: "07"
  fde-phase: "build-evaluate"
  recommended-model: "claude-sonnet-5-5"
  version: "0.1.0"
---

# Golden dataset (FDE step 07)

The closer the eval data is to production, the better. Freeze it, version it, never tune on the held-out set.

## 0. Before any data moves
Confirm with the FDE that **sensitive data handling is agreed and signed** by security and the data owner (masking, storage location, retention, who can read). If not, stop. See [data guide](references/data-guide.md).

## 1. Collect the cases
In order of preference ([data guide](references/data-guide.md)):
1. **Snapshot of every production system the agent reads, covering all cases in a period** (read access through the client's data platform or case system).
2. **Sanitized, masked historical cases** that keep the real mess, with SMEs annotating the reasoning.
3. **Synthetic cases** only for first prototypes; tag them `synthetic` (the builder warns).
Write them as JSON lines with `id`, `tier`, `case_type`, `tags` (`critical_error_prone:<CE>`, `hard`, `exception`…), `input` (frozen as the agent sees it, no pre-cleaning), `label` (fields the graders check), `rationale` (why this label), `source`. See [the case template](assets/case.template.json).
Add SME demo candidates from step 06 (`candidate-eval-cases.jsonl`) only once an SME set `status: approved`.

## 2. Build and freeze
```bash
python scripts/build_dataset.py --eval-spec engagement/02-design/eval-spec.yaml \
  --sources engagement/03-build/evals/sources/*.jsonl --candidates engagement/03-build/candidate-eval-cases.jsonl \
  --out engagement/03-build/evals/datasets --version v1
```
Fails on missing labels or rationale, duplicate IDs, too few cases per tier or per critical error versus the eval spec. Splits the held-out share (stratified by tier), writes `golden.jsonl`, `heldout.jsonl` and `manifest.json` with fingerprints. A version folder is never overwritten.

## 3. Corrections make a new version
When a case turns out wrong (bad label, broken input), never edit the frozen files: write `corrections.yaml` (`id`, `action: remove | relabel`, `new_label`, `reason`) and build `v2` with `--previous …/v1 --corrections corrections.yaml`. The changelog lets step 08 tell an agent change from an eval-set change. Hillclimb on a frozen version; new cases go to the next one.

## 4. Hand-off
Close with: counts per tier and per critical error versus the spec, proportions by case type, sources (and share of synthetic), warnings (possible personal data), fingerprints, and what the next version should add. The harness (`fde-eval-harness`) refuses a dataset whose files no longer match their fingerprints. See [harness](references/harness.md).
