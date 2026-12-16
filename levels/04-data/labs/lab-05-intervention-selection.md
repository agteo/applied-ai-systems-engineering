# Lab 5: Intervention Selection

Use Level 3 evidence to choose and test an improvement without assuming model
training is the answer. Work against the StrongBench agent or an equivalent
runnable system.

## Tasks

1. Select a failure supported by a trace, grader output or state evidence.
   Compare at least three candidate interventions across harness, tools,
   retrieval, instructions, routing, data or model. State the expected effect,
   owner, implementation effort, risk, and cost/latency implications of each.
2. Choose one intervention and write a pre-run experiment: baseline and candidate
   versions, hypothesis and alternative explanation, task IDs and frozen graders,
   safety invariants, paired metric, cost/latency budget and decision rule.
3. Implement the change and run the same tasks on both configurations. Report
   paired counts and slice results, the measurement method, regressions, cost and
   latency. If a measurement cannot be collected, mark it unknown rather than
   inventing a value. Protect final held-out cases from iteration.
4. Make a ship, restrict, or delay recommendation, including shadow testing,
   monitoring, incident owner, human escalation and rollback triggers. Explain
   what evidence would change the decision.
5. Describe whether the existing Level 4 dataset could help this or a later
   intervention. Do not claim a trained model improved without a training run
   and an independent evaluation.

## Deliverables

An intervention matrix, experiment record and reproducible before/after results,
a regression case tied to the failure, and a release recommendation. Link the
Level 4 dataset card and describe its intended use and limitations.

## Checks

- The chosen intervention addresses an evidenced cause and is compared with at
  least two alternatives; the decision is justified under stated constraints.
- Same-task results and safety checks are reproducible, or the limitations are
  disclosed. Aggregate improvements do not hide a critical regression.
- The release recommendation has concrete monitoring and rollback conditions,
  and the dataset and any unrun training remain accurately described.

## Reference

Use the [failure report](../../../evals/operations/strongbench/failure-report.md),
[experiment record](../../../evals/operations/strongbench/intervention-experiment.md),
[dataset card](../../../datasets/strongbench/dataset-card.md), and
[Level 5 decision materials](../../../model_improvement/strongbench/).

## Retrieval experiment · one hour

Run `python3 -m evals.retrieval` from the root. Use the synthetic development
histories only. Compare keyword overlap, BM25 and source-linked summaries.
Each query requests three documents. Compare 2048 and 8192 UTF-8 bytes,
source hits before and after dropping oversized documents, incorrect limits,
irrelevant bytes and p95. Byte counts cover serialized evidence objects,
excluding message envelopes. Timing varies locally. The synthetic keyword
ranker adapts the original policy scoring to dated fixtures.

Change one source, replay a repeated query and check cache refresh with
`python3 -m pytest evals/tests/test_retrieval.py`. Explain which intervention
fixes the first lost fact. These toy rankings do not establish a production
winner. Keep the validation and final families closed during selection.

## Skill ablation · 45 minutes

Run `python3 -m evals.skills`. The [versioned skill](../../../evals/skills.py)
takes a meal request and trip year and selects the effective policy. Compare
on and off with two scripted adapters and two phrasings on each of 12
development histories. Report the 12 grouped changes alongside the 48 pairs.
Identify one adapter already selecting the correct year. Compare overhead,
missed historical activations and unnecessary activations on unrelated prompts.
Retire a version that violates authorization or fails to improve the paired
result. Try a third phrasing before recommending adoption. Check with
`python3 -m pytest evals/tests/test_skills.py`. Scripted behavior gives no
estimate of real model quality.

## Bounded improvement rehearsal · 60 minutes

From the root, use a new directory and only the public synthetic histories.

```bash
python3 -m evals.improvement rehearse /tmp/expense-trials-01
python3 -m evals.improvement rollback /tmp/expense-trials-01
python3 -m pytest evals/tests/test_improvement.py
```

Read the [proposal sequence](../../../evals/improvement.py). Predict which
changes will help before opening the ledger. Trial batches reserve episodes
before execution. A clean run spends 12 on baseline, 48 on four development
trials, 16 on paired validation and 24 on paired final replay. Rollback is a
separate verification run. A logged empty context is a valid observation.
A missing evidence record blocks the run.

Submit the ledger, one rejected proposal, grouped wins and losses, the frozen
configuration hash and the restored verdicts. Explain whether the change
merits review. The rehearsal writes artifacts only and never updates the
live agent. Filesystem permissions belong to the caller. Keep the public
final split retired after inspection and use fresh families for blind work.
No generated code, external models or unattended deployments are involved.
