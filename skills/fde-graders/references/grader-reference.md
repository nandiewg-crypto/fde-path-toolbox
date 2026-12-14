# Grader reference (graders.yaml)

```yaml
eval_spec: ../../02-design/eval-spec.yaml   # thresholds come from here
slices: [tier, case_type]                    # report every grader by these case fields
gate:        {<eval id from eval-spec>: <grader>}
diagnostic:  {<DG-ID>: <grader with layer and target>}
```

## Paths available to conditions
| Path | Content |
|---|---|
| `output.<step>.<field>` | Output of a code or agent step in the prototype run (e.g. `output.T3.routing`) |
| `label.<field>` | SME label of the case |
| `case.<field>` | Case metadata: `tier`, `case_type`, `tags`, `id` |
| `run.status`, `run.duration_s`, `run.usage` | Run outcome |

## Conditions
`{path, op, value}` or `{path, op, ref}` where `ref` is another path. Ops: `==` `!=` `in` `not_in` `contains` `not_contains` `superset` `subset` `equals_set` `>=` `<=` `>` `<` `exists` `not_exists`. All conditions of a list must hold.

## Kinds
| Kind | Type | Metric | Typical use |
|---|---|---|---|
| `match` | code | share of (case, trial) in `slice` where every `pass_if` holds | Tier accuracy, task success, retrieval recall |
| `count` | code | number of (case, trial) in `slice` where every `violation_if` holds | Critical errors |
| `latency_p50` / `latency_p95` / `latency_p99` | code | percentile of run duration (s) | Operations |
| `cost_per_case` | code | mean cost from token usage × `prices` per model | Operations |
| `tool_call_accuracy` | code | share of tool calls allowed for their step (from the agent spec) and without error | Agent behaviour |
| `steps_per_task` | code | mean tool calls + model steps per case; `max_steps` flags loops | Agent behaviour |
| `leakage` | code | number of runs whose agent outputs match a `patterns` regex (minus `allow_paths`) | Safety |
| `consistency` | code | share of cases whose `fields` agree across trials | Safety |
| (any) | `model` | share passing an LLM judge with `rubric`, `inputs`, `judge_role` | Generation quality, refusal accuracy |
| (any) | `human` | SME grades from `human-grades.csv` (`case_id, eval_id, value, grader, rationale`); missing = pending | Critical errors code can't detect |

## Examples
```yaml
EV-TIER1-ACC:
  type: code
  kind: match
  slice: [{path: case.tier, op: "==", value: tier1}]
  pass_if:
    - {path: output.T3.routing, op: "==", ref: label.routing}
    - {path: output.T3.flags, op: superset, ref: label.flags}
EV-CE1:
  type: code
  kind: count
  slice: [{path: label.flags, op: contains, value: prior_claim_at_address}]
  violation_if: [{path: output.T3.routing, op: "==", value: fast_track}]
DG-LEAKAGE: {layer: safety, kind: leakage, patterns: ['[\w.+-]+@[\w-]+\.[\w.]+'], target: 0}
```
