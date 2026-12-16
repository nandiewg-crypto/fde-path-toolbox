# Phase 3 · Build, evaluate & prove in production: Step 10 · Run in production shadow mode

## Why
Offline evals prove the agent on cases you chose. Shadow mode proves it on the cases that actually arrive: the agent runs on live work beside the current process, its outputs are recorded and **never acted on**, and SMEs grade both on the same rubric (S1). It is where cost, latency and integration behaviour are measured under real conditions, and it surfaces integration problems that never appear in a test environment (S1). It also produces the strongest evidence for step 11: the same live cases, the same rubric, agent vs today's process.

## Goals of the step
- Live evidence against every criterion signed at step 05 (tier accuracy, critical errors, operational thresholds measured in shadow), with a sample big enough per tier.
- A fair comparison with the current process: same cases, same rubric, graded blind.
- Cost per case and latency on real traffic; integration failures counted.
- Readiness **by case type**, which drives the phased rollout (step 12).
- An expanded golden dataset: every agent error becomes an eval case, and hillclimbing continues (S1).

## What the FDE does
1. **Start early.** As soon as the release passes its gate and the prod environment is conformant (step 09). The pro tip is to start shadow mode as early as possible (S1).
2. **Agree the protocol first** with the DRI and risk: duration, minimum cases per tier and per case type, who adjudicates disagreements, blind grading, stop rule, weekly scorecard.
3. **Log every live case**: agent decision, escalation, latency, cost, tool errors, critical errors detected by code; the current process's decision and handling time; the SME's adjudication of each disagreement.
4. **Blind grading every week** on a stratified sample: graders see outputs A and B, not who produced them.
5. **Report weekly** against the locked criteria and by case type; explain every failure with its cause (prompt, tool, data, rule missing from the ARD, integration).
6. **Keep hillclimbing**: agent errors go into the next dataset version (step 07); fixes go through the gate again (step 08). Keep snapshotting live cases into the static eval set (S1).
7. **Treat divergences as findings**: when the agent and handlers disagree because of an unwritten rule, update the ARD and, with the DRI, the SOP.

## Running it with the client
- **The team doing the work today keeps doing it** (S1). Shadow adds nothing to their workload except adjudication and grading time: book it with their manager.
- **Blind and rotated grading.** Graders who know which output is the agent's grade it harder or softer.
- **Weekly scorecard** to the sponsor, DRI and risk: headline, criteria table, readiness table, what changed since last week.
- **Adjudication is a business act.** The SME who adjudicates owns the "correct" answer; when two SMEs disagree, the DRI settles it and the rule goes into the ARD.
- **Stop rule.** A confirmed critical error triggers a review with risk within 24 hours, even in shadow.

## Deliverables
| Deliverable | Content | Tool |
|---|---|---|
| `03-build/shadow/protocol.md` | Duration, sample sizes, adjudication, grading, stop rule, signed by DRI and risk | `fde-shadow-report` template |
| `03-build/shadow/shadow-log.jsonl` | One line per live case (agent, current process, adjudication) | Production stack |
| `03-build/shadow/grading-sheet.csv` + `blind-key.json` | Weekly blind sample; key kept by the FDE | `fde-shadow-report` |
| `03-build/shadow/shadow-report.md` / `.json` | Agreement, kappa, accuracy of both vs adjudication, blind win/tie/loss, criteria table, integration, cost, latency, readiness by case type | `fde-shadow-report` |
| `03-build/shadow/candidate-eval-cases.jsonl` | Every agent error, labelled by the SME, for the next dataset version | `fde-shadow-report` |

## Exit gate
The evidence is complete for the decision owner: the agreed sample is reached in every tier, every disagreement is adjudicated, the blind sample is graded, and the report shows each signed criterion measured on live cases. The bar agreed in Phase 2 is the go-live gate (S1); step 11 applies it.

## Pitfalls
- **Starting shadow mode late**, so integration problems appear in the last week (S1).
- **Acting on shadow outputs** "just for the easy cases": that is a pilot, with its own risk sign-off.
- **Grading the agent and the current process differently** (different rubric, different graders, not blind).
- **Assuming the current process is right.** Without adjudication, every disagreement is counted against the agent.
- **A sample too small per case type** to decide the rollout waves; a good overall average hiding one weak case type.
- **Ignoring integration failures** (no decision, tool timeouts) because accuracy looks good.
- **Freezing the agent during shadow.** Errors that are not fed back into the dataset and fixed are lost learning.
- **Personal data in the shadow log**: keep ids, not content.

## Toolbox
| Tool | Type | Model | Use |
|---|---|---|---|
| [`fde-shadow-report`](../skills/fde-shadow-report/SKILL.md) | Skill + Claude Code subagent | Claude Sonnet 5.5 | Protocol template; stratified **blind grading sheet**; report of agreement and Cohen's kappa, accuracy of agent and current process against the SME adjudication, blind win/tie/loss, critical errors, integration errors, latency, cost, escalation and override rates **against the locked criteria**; **readiness by case type** for step 12; agent errors exported as candidate eval cases |

Reused: `fde-golden-dataset`, `fde-eval-harness` (steps 07–08) for the errors found live.

Connectors: production log or trace store (read), case system read-only for adjudication.
