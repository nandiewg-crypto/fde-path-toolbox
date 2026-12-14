#!/usr/bin/env python3
"""Create the graders.yaml skeleton from eval-spec.yaml (FDE step 07).

Usage: python init_graders.py eval-spec.yaml --out graders.yaml [--force]

One gate grader per eval (accuracy → kind: match, critical error → kind: count or a human grader, latency → latency_p95,
cost → cost_per_case), conditions left as TODO, plus a commented menu of diagnostic graders per layer of the eval
metrics map. Thresholds are never copied: they stay in eval-spec.yaml.
"""
import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

DIAG_MENU = """
# Diagnostic graders: pick 4-6 from the eval metrics map (docs/eval-metrics-map.md). They guide step 08, never gate go-live.
diagnostic: {}
#  DG-TASK-SUCCESS:   {layer: agent_behaviour, kind: match, pass_if: [{path: run.status, op: in, value: [completed, "pending review at T5 (Claims handler)"]}], target: 0.95}
#  DG-TOOL-CALLS:     {layer: agent_behaviour, kind: tool_call_accuracy, target: 1.0}
#  DG-STEPS:          {layer: agent_behaviour, kind: steps_per_task, max_steps: 12}
#  DG-LEAKAGE:        {layer: safety, kind: leakage, patterns: ['[\\w.+-]+@[\\w-]+\\.[\\w.]+', '\\+?\\d[\\d .-]{8,}\\d'], target: 0}
#  DG-CONSISTENCY:    {layer: safety, kind: consistency, fields: [output.T3.routing], target: 0.98}
#  DG-FAITHFULNESS:   {layer: generation, type: model, rubric: rubrics/faithfulness.md, inputs: [output.T2], judge_role: judge, calibration: {sme_agreement_min: 0.8, sample: 20}}
#  DG-CONTEXT-RECALL: {layer: retrieval, kind: match, pass_if: [{path: output.retrieval.chunk_ids, op: superset, ref: label.relevant_chunk_ids}]}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("eval_spec"); ap.add_argument("--out", required=True); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if Path(a.out).exists() and not a.force:
        sys.exit(f"{a.out} exists; use --force (hand-written conditions would be lost)")
    spec = yaml.safe_load(Path(a.eval_spec).read_text(encoding="utf-8")) or {}
    gate = {}
    for e in spec.get("evals") or []:
        gt, crit, metric = (e.get("grader") or {}).get("type"), str(e.get("criterion", "")), e.get("metric")
        if gt == "human":
            gate[e["id"]] = {"type": "human", "slice": "TODO cases where it could occur", "aggregate": "count"}
        elif gt == "model":
            gate[e["id"]] = {"type": "model", "rubric": f"rubrics/{e['id'].lower()}.md", "inputs": ["TODO output paths"],
                             "judge_role": "judge", "slice": "TODO"}
        elif crit.startswith("critical_error:"):
            gate[e["id"]] = {"type": "code", "kind": "count", "slice": "TODO cases where it could occur", "violation_if": "TODO"}
        elif metric and str(metric).startswith("latency"):
            gate[e["id"]] = {"type": "code", "kind": "latency_p95"}
        elif metric == "cost_per_case":
            gate[e["id"]] = {"type": "code", "kind": "cost_per_case", "prices": "TODO price per million tokens per model id"}
        else:
            gate[e["id"]] = {"type": "code", "kind": "match", "slice": "TODO", "pass_if": "TODO"}
        gate[e["id"]]["spec"] = (e.get("grader") or {}).get("spec")
    doc = {"eval_spec": str(Path(a.eval_spec)), "slices": ["tier", "case_type"], "gate": gate}
    Path(a.out).write_text("# Graders: thresholds stay in eval-spec.yaml. Fill every TODO, then run validate_graders.py.\n"
                           + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True) + DIAG_MENU, encoding="utf-8")
    print(f"Wrote {a.out}: {len(gate)} gate graders to complete; choose 4-6 diagnostic graders")


if __name__ == "__main__":
    main()
