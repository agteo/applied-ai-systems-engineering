# Lab references

Attempt the lab first. Follow its checks, then inspect the linked implementation,
report or design artifact. Some exercises have multiple valid solutions.
The lab's reference section includes additional evidence and limitations.

See the [worked review](../examples/strongbench-expense-agent/solutions/level-2/paired-review.md)
for an example of a correct answer that still blocks release.

To refresh this index, run `python3 -m scripts.check_launch --write`.

## Level 1

Agent & harness engineering

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. Minimal Agent Loop](../levels/01-build/labs/lab-01-minimal-agent-loop.md) | [Check](../levels/01-build/labs/lab-01-minimal-agent-loop.md#checks) | [lab_01_minimal_agent_loop.py](../examples/strongbench-expense-agent/solutions/lab_01_minimal_agent_loop.py) |
| [2. Tool Schemas](../levels/01-build/labs/lab-02-tool-schemas.md) | [Check](../levels/01-build/labs/lab-02-tool-schemas.md#checks) | [lab_02_tool_schemas.py](../examples/strongbench-expense-agent/solutions/lab_02_tool_schemas.py) |
| [3. Policy Search](../levels/01-build/labs/lab-03-policy-search.md) | [Check](../levels/01-build/labs/lab-03-policy-search.md#checks) | [lab_03_policy_search.py](../examples/strongbench-expense-agent/solutions/lab_03_policy_search.py) |
| [4. Trace Capture](../levels/01-build/labs/lab-04-trace-capture.md) | [Check](../levels/01-build/labs/lab-04-trace-capture.md#checks) | [lab_04_trace_capture.py](../examples/strongbench-expense-agent/solutions/lab_04_trace_capture.py) |
| [5. Intelligence Primitive Benchmark](../levels/01-build/labs/lab-05-intelligence-primitive-benchmark.md) | [Check](../levels/01-build/labs/lab-05-intelligence-primitive-benchmark.md#checks) | [lab_05_intelligence_primitive_benchmark.py](../examples/strongbench-expense-agent/solutions/lab_05_intelligence_primitive_benchmark.py) |
| [6. Harness Portability](../levels/01-build/labs/lab-06-harness-portability.md) | [Check](../levels/01-build/labs/lab-06-harness-portability.md#checks) | [lab_06_harness_portability.py](../examples/strongbench-expense-agent/solutions/lab_06_harness_portability.py) |

## Level 2

Measurement & evaluation

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. Eval Task Schema](../levels/02-evaluate/labs/lab-01-eval-task-schema.md) | [Check](../levels/02-evaluate/labs/lab-01-eval-task-schema.md#checks) | [tasks.jsonl](../evals/strongbench_benchmark/tasks.jsonl) |
| [2. Deterministic Graders](../levels/02-evaluate/labs/lab-02-deterministic-graders.md) | [Check](../levels/02-evaluate/labs/lab-02-deterministic-graders.md#checks) | [deterministic.py](../evals/strongbench_benchmark/graders/deterministic.py) |
| [3. Rubric Judge](../levels/02-evaluate/labs/lab-03-rubric-judge.md) | [Check](../levels/02-evaluate/labs/lab-03-rubric-judge.md#checks) | [rubric.md](../evals/strongbench_benchmark/graders/rubric.md) |
| [4. Eval Report](../levels/02-evaluate/labs/lab-04-eval-report.md) | [Check](../levels/02-evaluate/labs/lab-04-eval-report.md#checks) | [sample-report.md](../evals/reports/sample-report.md) |
| [5. Calibrated Verifier](../levels/02-evaluate/labs/lab-05-calibrated-verifier.md) | [Check](../levels/02-evaluate/labs/lab-05-calibrated-verifier.md#checks) | [calibration-report.md](../evals/verifier_calibration/strongbench/calibration-report.md) |
| [6. Paired and Process Evaluation](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md) | [Check](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md#checks) | [replay.py](../evals/replay.py) |

## Level 3

Failure analysis & reliability

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. Trace Annotation](../levels/03-diagnose/labs/lab-01-trace-annotation.md) | [Check](../levels/03-diagnose/labs/lab-01-trace-annotation.md#checks) | [annotated-failures.jsonl](../evals/operations/strongbench/annotated-failures.jsonl) |
| [2. Failure Taxonomy](../levels/03-diagnose/labs/lab-02-failure-taxonomy.md) | [Check](../levels/03-diagnose/labs/lab-02-failure-taxonomy.md#checks) | [taxonomy.md](../evals/operations/strongbench/taxonomy.md) |
| [3. Intervention Experiment](../levels/03-diagnose/labs/lab-03-intervention-experiment.md) | [Check](../levels/03-diagnose/labs/lab-03-intervention-experiment.md#checks) | [intervention-experiment.md](../evals/operations/strongbench/intervention-experiment.md) |
| [4. Failure Report](../levels/03-diagnose/labs/lab-04-failure-report.md) | [Check](../levels/03-diagnose/labs/lab-04-failure-report.md#checks) | [failure-report.md](../evals/operations/strongbench/failure-report.md) |
| [5. Release Assurance](../levels/03-diagnose/labs/lab-05-release-assurance.md) | [Check](../levels/03-diagnose/labs/lab-05-release-assurance.md#checks) | [release-recommendation.md](../evals/operations/strongbench/release-recommendation.md) |

## Level 4

Agent improvement systems

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. Trace To Dataset](../levels/04-data/labs/lab-01-trace-to-dataset.md) | [Check](../levels/04-data/labs/lab-01-trace-to-dataset.md#checks) | [schema.json](../datasets/strongbench/schema.json) |
| [2. Cleaning Filters](../levels/04-data/labs/lab-02-cleaning-filters.md) | [Check](../levels/04-data/labs/lab-02-cleaning-filters.md#checks) | [rejected.jsonl](../datasets/strongbench/rejected.jsonl) |
| [3. Synthetic Examples](../levels/04-data/labs/lab-03-synthetic-examples.md) | [Check](../levels/04-data/labs/lab-03-synthetic-examples.md#checks) | [synthetic-generation.md](../datasets/strongbench/synthetic-generation.md) |
| [4. Dataset Card](../levels/04-data/labs/lab-04-dataset-card.md) | [Check](../levels/04-data/labs/lab-04-dataset-card.md#checks) | [dataset-card.md](../datasets/strongbench/dataset-card.md) |
| [5. Intervention Selection](../levels/04-data/labs/lab-05-intervention-selection.md) | [Check](../levels/04-data/labs/lab-05-intervention-selection.md#checks) | [failure-report.md](../evals/operations/strongbench/failure-report.md) |

## Level 5

Model improvement & post-training

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. Training Decision](../levels/05-post-training/labs/lab-01-training-decision.md) | [Check](../levels/05-post-training/labs/lab-01-training-decision.md#checks) | [decision.json](../model_improvement/strongbench/decision.json) |
| [2. Prepare SFT Data](../levels/05-post-training/labs/lab-02-prepare-sft-data.md) | [Check](../levels/05-post-training/labs/lab-02-prepare-sft-data.md#checks) | [sft-schema.json](../model_improvement/strongbench/sft-schema.json) |
| [3. LoRA Experiment](../levels/05-post-training/labs/lab-03-lora-experiment.md) | [Check](../levels/05-post-training/labs/lab-03-lora-experiment.md#checks) | [lora-config.template.json](../model_improvement/strongbench/lora-config.template.json) |
| [4. Model Comparison](../levels/05-post-training/labs/lab-04-model-comparison.md) | [Check](../levels/05-post-training/labs/lab-04-model-comparison.md#checks) | [comparison-report.md](../model_improvement/strongbench/comparison-report.md) |
| [5. Gateway Failover Drill](../levels/05-post-training/labs/lab-05-gateway-failover-drill.md) | [Check](../levels/05-post-training/labs/lab-05-gateway-failover-drill.md#checks) | [gateway-plan.json](../model_improvement/strongbench/gateway-plan.json) |
| [6. Failure-to-Distillation Experiment](../levels/05-post-training/labs/lab-06-distillation-experiment.md) | [Check](../levels/05-post-training/labs/lab-06-distillation-experiment.md#checks) | [sft-train.jsonl](../model_improvement/strongbench/sft-train.jsonl) |
| [7. Should we adapt the invoice decision model?](../levels/05-post-training/labs/lab-07-invoice.md) | [Check](../levels/05-post-training/labs/lab-07-invoice.md#checks) | [invoice](../model_improvement/invoice/README.md) |
| [8. Operate the expense gateway](../levels/05-post-training/labs/lab-08-gateway-operations.md) | [Check](../levels/05-post-training/labs/lab-08-gateway-operations.md#checks) | [gateway](../model_improvement/gateway/README.md) |

## Level 6

Environments & verifiers

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. State Model](../levels/06-environments/labs/lab-01-state-model.md) | [Check](../levels/06-environments/labs/lab-01-state-model.md#checks) | [state-schema.json](../environments/strongbench_finance/state-schema.json) |
| [2. Simulated Tools](../levels/06-environments/labs/lab-02-simulated-tools.md) | [Check](../levels/06-environments/labs/lab-02-simulated-tools.md#checks) | [tool-schemas.json](../environments/strongbench_finance/tool-schemas.json) |
| [3. Task Generator](../levels/06-environments/labs/lab-03-task-generator.md) | [Check](../levels/06-environments/labs/lab-03-task-generator.md#checks) | [strongbench_finance](../environments/strongbench_finance/__init__.py) |
| [4. Reward Function](../levels/06-environments/labs/lab-04-reward-function.md) | [Check](../levels/06-environments/labs/lab-04-reward-function.md#checks) | [reward-design.md](../environments/strongbench_finance/reward-design.md) |
| [5. Reset and Isolation](../levels/06-environments/labs/lab-05-reset-and-isolation.md) | [Check](../levels/06-environments/labs/lab-05-reset-and-isolation.md#checks) | [strongbench_finance](../environments/strongbench_finance/__init__.py) |
| [6. Verifier Validation and Difficulty](../levels/06-environments/labs/lab-06-verifier-validation.md) | [Check](../levels/06-environments/labs/lab-06-verifier-validation.md#checks) | [verifier-report.md](../environments/strongbench_finance/verifier-report.md) |
| [7. Reconcile invoices and audit the verifier](../levels/06-environments/labs/lab-07-reconciliation.md) | [Check](../levels/06-environments/labs/lab-07-reconciliation.md#checks) | [reconciliation.py](../environments/strongbench_finance/reconciliation.py) |

## Level 7

RL & agent learning

| Lab | Self-check | Reference |
| --- | --- | --- |
| [1. MDP Framing](../levels/07-reinforcement-learning/labs/lab-01-mdp-framing.md) | [Check](../levels/07-reinforcement-learning/labs/lab-01-mdp-framing.md#checks) | [mdp-framing.md](../rl_reliability/strongbench/mdp-framing.md) |
| [2. Rollout Dataset](../levels/07-reinforcement-learning/labs/lab-02-rollout-dataset.md) | [Check](../levels/07-reinforcement-learning/labs/lab-02-rollout-dataset.md#checks) | [rl-rollouts.jsonl](../rl_reliability/strongbench/rl-rollouts.jsonl) |
| [3. Reward Hacking Review](../levels/07-reinforcement-learning/labs/lab-03-reward-hacking-review.md) | [Check](../levels/07-reinforcement-learning/labs/lab-03-reward-hacking-review.md#checks) | [reward-hacking-review.md](../rl_reliability/strongbench/reward-hacking-review.md) |
| [4. RL Experiment Report](../levels/07-reinforcement-learning/labs/lab-04-rl-experiment-report.md) | [Check](../levels/07-reinforcement-learning/labs/lab-04-rl-experiment-report.md#checks) | [experiment-plan.md](../rl_reliability/strongbench/experiment-plan.md) |
| [5. RL Against a Flawed Verifier](../levels/07-reinforcement-learning/labs/lab-05-flawed-verifier.md) | [Check](../levels/07-reinforcement-learning/labs/lab-05-flawed-verifier.md#checks) | [calibration-report.md](../evals/verifier_calibration/strongbench/calibration-report.md) |
| [6. Training Infrastructure and Reward Validity](../levels/07-reinforcement-learning/labs/lab-06-training-validity.md) | [Check](../levels/07-reinforcement-learning/labs/lab-06-training-validity.md#checks) | [experiment-plan.md](../rl_reliability/strongbench/experiment-plan.md) |
| [7. Learn an invoice policy](../levels/07-reinforcement-learning/labs/lab-07-invoice-policy.md) | [Check](../levels/07-reinforcement-learning/labs/lab-07-invoice-policy.md#checks) | [rl_reliability](../rl_reliability/README.md) |
