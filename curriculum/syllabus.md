# Syllabus

## Course Overview

Applied Agent Engineering teaches engineers how to build AI systems that can use tools, complete realistic tasks, improve through systematic measurement, and make productive use of proprietary data.

The course uses agents as the hands-on vehicle, but the broader goal is applied AI stack ownership: deterministic software, specialised decision systems, generative models, evals, verifiers, traces, data pipelines, workflow integration, simulation, and reinforcement learning.

Two interlocking loops run through every level: a policy loop that chooses and
executes actions, and a verification loop that turns code checks, classifier
judgments, reasoning judges, and human review into decisions, data, and reward.
See [intelligence-and-verification.md](intelligence-and-verification.md).

The course has a four-level common core and advanced specialization tracks.

Current maturity: Levels 1–6 have executable reference material; Level 7 is an executable analysis track. Model training is optional; full post-training and RL training environments and completed reference runs are pending. Learners can use their own runtimes with the [L5 instructions](../model_improvement/strongbench/reference-training-run-plan.md) and [L7 instructions](../rl_reliability/strongbench/optional-training-run-plan.md).

The conceptual backbone for the course is documented in [mental-models.md](mental-models.md). Learners should revisit those mental models before each level.

## Recommended Pace

| Path | Duration | Audience |
| --- | --- | --- |
| Core intensive | 4-6 weeks | Experienced engineers studying Levels 1-4 full-time. |
| Core standard | 10-12 weeks | Working engineers studying Levels 1-4 part-time. |
| Advanced model track | 4-8 additional weeks | Learners with PyTorch, GPU access, and ML training prerequisites. |
| Advanced serving track | 2-4 additional weeks | Learners who want to operate local or open models behind real applications. |
| Environment/verifier track | 3-6 additional weeks | Learners studying simulation, stateful workflows, verifiers, rewards, and rollout evaluation. |
| RL reliability track | 2-6 additional weeks | Learners studying verifier-derived rewards, hosted RL adapters, training experiments, and post-training regression analysis. |

## Prerequisites

Learners should be comfortable with:

- Python basics
- APIs and JSON
- command-line workflows
- Git and GitHub
- basic software testing

Helpful but not required at the start:

- statistics
- information retrieval

Required for the optional model-training implementation track:

- machine learning fundamentals
- PyTorch
- Hugging Face Transformers or equivalent
- access to suitable local or cloud compute

Required for the optional local inference operations track:

- Docker basics
- HTTP APIs and reverse proxy concepts
- access to a local or cloud inference environment, or a CPU-only edge setup for smaller models

## Preparation (formerly Level 0): Foundations

### Purpose

Give learners the minimum foundation needed to build and evaluate applied AI systems without turning the beginning of the course into a math or ML bootcamp.

### Topics

- LLMs, tokens, context windows, and sampling
- generative, discriminative, and deterministic computation
- prompts, messages, and structured outputs
- APIs, tools, and function calling
- JSON schemas and validation
- Python project structure
- basic statistics for evals
- data formats: JSONL, CSV, Parquet
- proprietary data, privacy, and governance basics
- local vs hosted model tradeoffs
- safety, permissions, and human approval

### Exit Criteria

Learners can call a model, validate structured output, run a small Python project, and explain why probabilistic systems need evaluation.

## Level 1: Build

**Entry** — preparation above. **Portability check** — distinguish a model's
proposal from the agent's goal, the harness's execution loop and the
environment's authoritative state. Map one schema to a local function and
an MCP tool. Validate arguments and identity at execution, even after model
escalation. Inject an instruction into a receipt and verify that it cannot
expand data access or authorize a write. Resume a long run after compaction
from a checkpoint, keeping short-term context separate from durable memory.
Revalidate approval and prove no duplicate effects. Change one adapter, then
one harness setting separately. Compare success, failure classes, spend and p95.

### Purpose

Build a reliable tool-using agent that interacts with realistic systems.

### Topics

- LLM vs agent
- agent harnesses: context assembly, compaction, memory lifecycle, and state
- tool permissions, execution boundaries, reusable instructions, and approval
- model adapters, routing, and escalation
- system prompts and instructions
- structured outputs
- tool calling
- state and context
- retrieval basics
- agent loops
- routing
- human-in-the-loop approval
- model selection
- choosing between code, retrieval, classifiers, decision models, generative models, and humans

### Project

Build the StrongBench Expense Agent v1.

The StrongBench Expense Agent is the current executable seed. The canonical system may later expand into a broader StrongBench Finance Operations Agent if that better matches deployed enterprise agent work.

### Exit Criteria

The learner can build an agent that completes a multi-step expense task using at least three tools, produces a structured final answer, and explains which intelligence primitive owns each major decision. They can compare two model adapters under the same harness contracts and test permissions and trace capture.

## Level 2: Evaluate

**Entry** — a traceable L1 workflow and basic proportions.

### Evaluator integrity

Sample actual user intents with domain review. Record exclusions, slice weights
and dataset versions. Split by customer or template family before tuning,
screen near duplicates and keep final tests private. Public benchmarks may
already occur in training data. Freeze scorer, model settings and environment.
Pair by task, repeat stochastic runs and bootstrap whole task families for a
95% interval when there are enough independent families. Report variance
across seeds separately. Three deterministic fixtures support no population claim.

Run the [integrity lab](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md)
before adopting an evaluation platform. Check known answers and inject bad
arguments, missing events and state corruption. Count false accepts among
known failures and false rejects among valid cases. Blind two reviewers,
adjudicate disagreements and compare judge behavior under order reversal,
paraphrase and repeated scoring. Treat a reward increase on an exploit as
grader failure. Rescore both versions after any rubric change. Run cheap
invariants on each PR, budget a nightly sample and reserve independent full
review for release. Track cost per run and grader drift on fixed anchors.

### Purpose

Teach learners how to know whether an agent is good.

### Topics

- deterministic vs probabilistic systems
- eval datasets
- golden test cases
- rubrics
- deterministic graders
- LLM-as-judge
- human review
- precision, recall, F1, pass rate, pass@k
- Brier score, log loss, calibration error, and reliability diagrams
- risk-coverage curves, abstention, and escalation thresholds
- verifier evaluation against human-reviewed labels
- cost, latency, and reliability
- contamination and leakage
- experimental design: hypotheses, baselines, paired comparisons, uncertainty, and evaluator bias
- benchmark literacy: BFCL, τ-bench, GAIA, SWE-bench, IFEval, versions, and limitations
- outcome, trajectory, and environment-state evaluation
- CI-based regression evals

### Project

Create a benchmark for StrongBench Expense Agent v1 with at least 100 tasks, multiple grader types, a calibrated semantic verifier, and a reproducible eval report.

### Exit Criteria

The learner can design a paired comparison of two agent versions, report uncertainty and slice-level limitations, evaluate outcomes, actions and state where available, choose an automation threshold on development data, and explain why they trust both the policy and its verifiers.

## Level 3: Production Eval Operations and Diagnose

**Entry** — versioned L2 results. **Incident drill** — cluster by earliest
observed divergence. Separate model capability, harness, context/retrieval,
memory, tool/integration, environment, specification and evaluator faults.
Allow unknown or multiple causes. Record observation → hypothesis →
intervention → experiment → result with event IDs and a counterexample.
For a timeout after a write, inspect committed state before retrying with
an idempotency key. Replay a long sequence across restarts. Redact the
incident, preserve an audit trail, add a regression and name the alert owner.
Compare live slice mix and grader agreement with the release baseline.

### Purpose

Teach learners to operate the production quality loop around agents and explain why agents fail using evidence from trajectories.

### Topics

- traces and trajectories
- trace sampling
- observability
- production eval datasets
- regression packs
- CI release gates
- monitoring feedback loops
- failure taxonomies
- tool selection errors
- tool argument errors
- retrieval failures
- hallucination
- state and memory bugs
- ambiguous tasks
- grader failures
- decision false positives and false negatives
- miscalibration, bad thresholds, and distribution shift
- verifier false accepts, false rejects, and rubric failures
- intervention design
- experiment tracking
- release decisions under incomplete evidence, shadow testing, monitoring, incident investigation, and rollback

### Project

Create a production-style eval operations report and Agent Failure Report for the Level 1 agent using the Level 2 benchmark.

### Exit Criteria

The learner can connect observation, evidence, hypothesis, intervention, experiment, and result; distinguish grader, model, and infrastructure failures; and defend a release recommendation with explicit uncertainty, monitoring, and rollback criteria.

## Level 4: Agent Improvement Systems

**Entry** — reproducible L3 failure. **Decision drill** — if a tool returns a
stale policy to every model, first test retrieval freshness against a model
swap. Set a trial and cost ceiling. Compare prompt, context, memory expiry,
tool schema, harness retry, skill, routing, replacement, data and training
options against the observed cause. Execute, verify, then propose one change.
For hill-climbing, version skill instructions, test across tasks, models and
phrasings on development data, and retire regressions. Keep automatic
proposals isolated from permissions, graders and release. Log hashes, quality,
cost and latency. Require independent held-out review and a rollback version.

If success rises but a shadow run reads another employee's record, decide
go/no-go and justify it. Block release, contain access, replay the incident
and require independent clearance before resuming. Shadow runs suppress writes.
For a data intervention, trace provenance from cleaned JSONL to a typed
Parquet schema, explain how Hugging Face Datasets would load the splits and
audit synthetic preference pairs against source trajectories.

### Purpose

Select and test interventions using failure evidence, cost, latency, safety, and operational constraints; turn failures, traces, and human corrections into high-quality datasets when data is needed.

### Topics

- JSONL and Parquet
- dataset schemas
- ingestion and cleaning
- deduplication
- train/test splitting
- data contamination
- synthetic data
- preference pairs
- classifier and verifier labels
- hard negatives and disagreement cases
- calibration and threshold-selection sets
- trajectories
- rejection sampling
- quality scoring
- dataset cards
- dataset versioning
- intervention selection across prompts, tools, context, workflows, routing, data, and models
- improvement experiments, regression safeguards, cost/latency budgets, and release decisions

### Project

Create Agent Training Dataset v1 from traces, failures, human examples, and synthetic examples. Produce an improvement decision and test a targeted intervention against the baseline, with cost, latency, safety, and release criteria.

### Exit Criteria

The learner can select and test a system intervention, explain tradeoffs and deployment evidence, and convert messy agent behavior into a defensible dataset with provenance, schema, quality metrics, and limitations.

## Level 5A: Model Improvement Decisions

**Entry** — L2 and L4 evidence. Compare ordinary prompting, improved retrieval
and adaptation on the same domain split. Specify desired behavior and a
minimum gain before training. Compare managed customization with self-hosting
on data retention, exportability, rollback and total cost. Report generalization,
inference spend and operational burden. A justified no-training decision passes.

### Purpose

Teach learners when any learned component is justified and when deterministic code, prompting, retrieval, tooling, workflow design, a specialised decision model, or a frontier API is the better intervention.

### Topics

- frontier API vs local model tradeoffs
- when not to train
- data sufficiency
- privacy and governance
- cost and latency tradeoffs
- model selection
- intelligence primitive and cascade selection
- accuracy, calibration, coverage, latency, and cost tradeoffs
- benchmark gates
- deployment constraints
- teacher-generated corrections, provenance, distillation, and experiment budgets

### Project

Create an intelligence-system improvement decision memo using Level 2-4 evidence.

### Exit Criteria

The learner can recommend rules, a specialised model, a generative model, or a cascade and defend the choice with evals, calibration, data quality evidence, cost estimates, and operational tradeoffs.

## Level 5B: Post-training Implementation

**Entry** — 5A plus the ML prerequisites above. Trace token IDs through
transformer attention, logits and masked loss in PyTorch. Group corrected
failures by source before splitting train, validation and final test. Estimate
weight, optimizer and activation memory. Compare a small open-weight PEFT run
with a frozen baseline. Log compute and checkpoint hashes. Stop on validation
decline and test unrelated skills for catastrophic forgetting.

### Purpose

Teach qualified learners how to run a small post-training experiment and evaluate it honestly.

### Topics

- PyTorch fundamentals
- tokenization and chat templates
- supervised fine-tuning
- LoRA and QLoRA
- PEFT
- quantization
- learning rates and batch sizes
- checkpoints
- DPO
- reward models
- model comparison
- distillation and failure-derived training examples
- bounded experimentation, checkpoints, and reproducibility

### Project

Fine-tune an open model using the Level 4 dataset and compare it against the prompted baseline and a frontier model.

### Exit Criteria

The learner runs a post-training experiment, produces an adapter or trained checkpoint, evaluates it on the Level 2 benchmark, and explains whether the improvement is worth the cost.

## Level 5C: Local Inference Operations

**Entry** — 5A and the serving prerequisites above. An existing open model
suffices without a 5B training run.

### Purpose

Teach learners how to deploy, route, observe, and fail over local or open models behind production-like agent systems.

This track is about serving reliability, not model training. It can be completed with a base open model, an adapted model from Level 5B, or a small CPU/edge model if GPU access is unavailable.

### Topics

- OpenAI-compatible local serving
- local inference engine tradeoffs: vLLM, llama.cpp, Ollama, SGLang, or equivalent
- gateway and proxy patterns: LiteLLM Proxy, Envoy, OpenResty, or equivalent
- model aliases and client compatibility
- routing, retries, fallbacks, and health checks
- containerized inference runtimes
- GPU passthrough and runtime isolation
- private networking for local workers
- request logging, token accounting, and rate limits
- observability: time to first token, tokens per second, latency, errors, saturation, and memory use
- resilience testing through killed workers, unreachable endpoints, and resource exhaustion
- adoption gates for local vs hosted vs hybrid inference

### Project

Build a resilient local inference stack for the current StrongBench agent. The first implementation uses the StrongBench Expense Agent; later versions may target the broader StrongBench Finance Operations Agent.

### Exit Criteria

The learner can serve a local or open model through a stable API, route agent traffic through a gateway, observe runtime behavior, and prove that fallback behavior works under failure.

## Level 6: Environments and Verifiers

**Entry** — core plus stateful API testing. Demonstrate reset and solvability
with a scripted successful policy before validating rewards independently.
For generated tasks and synthetic users, reject ambiguous or impossible cases,
calibrate difficulty and try shortcuts against outcome and process checks.
For a design review compare containers, microVMs and WASM by trust boundary
and compatibility. Specify per-rollout identities, denied network and file
access, tool allowlists, quotas, scheduling, concurrent isolation, audit
events, emergency termination and orphan cleanup. Demonstrate enforcement
separately from simulated restrictions. The local simulator is no security boundary.

### Purpose

Teach learners to build simulated worlds and verifiers where agents can practice safely and be scored objectively.

### Topics

- environment state
- actions and observations
- deterministic simulation
- stochastic simulation
- task generation
- tool simulation
- state transitions
- deterministic verifiers
- state verifiers
- constraint verifiers
- model-based verifiers
- classifier and decision-model verifiers
- verifier cascades and escalation
- process vs outcome verification
- verifier evaluation and versioning
- rewards
- reproducibility
- reset contracts and sequential/concurrent episode isolation
- sandbox and network boundaries, with enforcement evidence
- adversarial verifier testing and difficulty calibration across policies
- domain transfer across finance and code repair

### Project

Build the first version of StrongBench Finance Operations Simulator, starting from expense policies, employee records, receipts, approvals, and task outcomes. The simulator should be able to expand toward invoices, purchase orders, vendors, reconciliation, audit logs, and exception handling.

### Exit Criteria

The learner can create a reproducible environment with tasks, state transitions, automatic success checks, verifier outputs, and reward components; test reset and episode isolation; and distinguish tested sandbox boundaries from simulator assumptions.

## Level 7: RL Literacy for Agent Engineers

**Entry** — 5A model comparison and L6 verifier QA. The optional tabular experiment uses the Python standard library.
For language model training, complete 5B first. Map one trajectory to states, actions and rewards. Explain credit
assignment when a correct total follows a forbidden call. Compare outcome-only
and process-aware rewards on matched rollouts using an independent success
oracle. Report unseen-task success and exploit rate. For a proposed training
run specify instability stops, checkpoint comparisons, GPU utilization and
compute caps. Let an agent suggest trials only within those limits. Reward
changes on fixed traces cannot demonstrate learning.

### Purpose

Teach learners how agents can improve through experience, how verifier-derived rewards can support training, what modern RL methods are trying to optimize, and why reward design can fail.

### Topics

- Markov decision processes
- state and action spaces
- policies
- reward functions
- verifier-derived rewards
- dense semantic reward and verifier confidence
- exploration and exploitation
- policy gradients
- reward hacking
- verifier hacking and verifier distribution shift
- uncertainty-aware reward design
- RLHF
- RLVR
- PPO
- GRPO
- process vs outcome rewards
- online vs offline RL
- rollout analysis
- training workers, checkpointing, experiment tracking, and resource budgets
- reward validity against independent held-out and adversarial evaluations
- bounded autonomous experimentation as an optional extension

### Project

Analyze rollouts, rewards, and a proposed training setup for the StrongBench Finance Operations Simulator. The optional [invoice lab](../levels/07-reinforcement-learning/labs/lab-07-invoice-policy.md) trains and evaluates a tabular policy locally. Hosted RL still requires an independent run.

### Exit Criteria

The learner can frame the problem, analyze rollouts, identify reward hacking risks, and evaluate any trained agent against the original benchmark. If training is run, learning curves and post-training failure analysis are required.

## Final Portfolio

By the end of the curriculum, learners should have a public portfolio containing:

- a working tool-using agent
- an eval harness
- a benchmark dataset
- grader implementations
- a calibrated verifier and operating threshold
- an intelligence primitive benchmark
- an agent failure report
- a curated training dataset
- an optional fine-tuned adapter
- an optional local inference stack with gateway, fallback, and observability notes
- an optional simulated environment
- an optional RL training report

## Capstones

The course has two capstones.

### Core Practical Capstone

The three-hour public practice form runs locally. Independent administration and human piloting remain pending. No GPU required.

Learners improve a flawed StrongBench Expense Agent, run paired evals, diagnose failures, make one targeted intervention, and write a release recommendation under stated constraints.

See [../capstones/core-practical/README.md](../capstones/core-practical/README.md).

### Advanced GPU Model Adaptation Capstone

Optional advanced capstone. GPU required.

Learners adapt a local or open model with Level 4 data, produce an adapter or checkpoint, evaluate against the Level 2 benchmark, and decide whether the company should adopt the adapted model.

See [../capstones/advanced-gpu-model-adaptation/README.md](../capstones/advanced-gpu-model-adaptation/README.md).
