<div align="center">

# Applied Agent Engineering

**Build an agent, measure its behavior, diagnose failures and prove a change helped.**

An open curriculum for software and QA engineers, data and infrastructure
teams, product managers and domain experts. Follow one expense workflow from
tool calls to an evidence-backed deployment decision.

[![Level 1 checks](https://github.com/agteo/applied-ai-systems-engineering/actions/workflows/level-1.yml/badge.svg)](https://github.com/agteo/applied-ai-systems-engineering/actions/workflows/level-1.yml)
[![Level 2 benchmark](https://github.com/agteo/applied-ai-systems-engineering/actions/workflows/level-2.yml/badge.svg)](https://github.com/agteo/applied-ai-systems-engineering/actions/workflows/level-2.yml)
[![Level 6 environments](https://github.com/agteo/applied-ai-systems-engineering/actions/workflows/level-6.yml/badge.svg)](https://github.com/agteo/applied-ai-systems-engineering/actions/workflows/level-6.yml)

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Standard library only](https://img.shields.io/badge/dependencies-stdlib%20only-brightgreen)
![No API key required](https://img.shields.io/badge/API%20key-not%20required-brightgreen)
![Levels 1--7](https://img.shields.io/badge/levels-1--7%20executable-orange)
![Code MIT](https://img.shields.io/badge/code-MIT-blue)
![Content CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-blue)

[Quickstart](#-quickstart-60-seconds) ·
[Curriculum](#-curriculum) ·
[Learning model](#-how-each-level-works) ·
[Tracks](#-specialization-tracks) ·
[Repository map](#-repository-map)

</div>

---

## Learning studio

From the repository root run `python3 -m studio`, then open
[the local learning studio](http://127.0.0.1:8765/). Browse the curriculum,
filter labs, select a career path and export an evidence writeup. The
[studio guide](studio/README.md) covers browser storage and offline use.
Choose a path to resume its next lab from the map. Use the
[lab reference index](curriculum/lab-references.md) to compare your results
and the [release guide](docs/launch-readiness.md) to check a checkout.

Explore the [eight career pathways](tracks/README.md),
[competency matrix](tracks/competency-matrix.md) and
[industry tracker](industry/README.md) directly in Markdown.

## ⚡ Quickstart (60 seconds)

No signup, no API key, no network, no package install.

```bash
git clone https://github.com/agteo/applied-ai-systems-engineering.git
cd applied-ai-systems-engineering/examples/strongbench-expense-agent
python3 run_agent.py --all --quiet
```

That runs the **StrongBench Expense Agent** over 22 tasks, writes a trace bundle,
and exits non-zero if any task fails to produce a contract-valid answer.

Then check the traces it just wrote:

```bash
python3 -m strongbench_agent.check_traces traces/level-1.jsonl
```

> [!NOTE]
> **On Windows?** `python3` does not exist on a standard Windows install.
> Read **[docs/windows.md](docs/windows.md)** first — it is three commands and a
> substitution rule, then everything here works.

<details>
<summary><b>Running the test suites</b> (the only part that needs a dependency)</summary>

<br>

Every agent and builder in this repo runs on the Python standard library alone.
`pytest` is needed only for the tests:

```bash
# From the repository root in a virtual environment
python3 -m pip install 'pytest>=8,<10'
python3 -m pytest
```

</details>

---

## 🎯 What This Is

Applied Agent Engineering is the discipline of systematically building,
evaluating, diagnosing and improving agents and the systems they operate in.
A working demo can quote the right amount while silently changing another
employee’s record. An engineer needs evidence about both.

1. **Learn** with the [syllabus](curriculum/syllabus.md) and
   [selected readings](curriculum/references.md). Begin with Python, JSON,
   Git and basic tests. Domain specialists can start by defining valid L2 cases
   with an engineering partner.
2. **Practise** with the [expense replay lab](levels/02-evaluate/labs/lab-06-paired-process-evaluation.md).
   From the repository root run `python3 -m evals.replay`, then
   `python3 -m evals.replay --faulty`. Both get every amount right.
   The second exits 1. Find the two different reasons before reading the tests.
3. **Demonstrate** independent work on unfamiliar cases. The
   [three-hour practical](capstones/core-practical/README.md) has an offline
   practice form. Independent administration still needs a pilot. Lab completion carries no credential.

The repository keeps its existing Applied AI Systems Engineering URL and
broader [systems framework](curriculum/framework.md). Levels 1–4 are the
common professional foundation. Choose a specialization by project need.
The numbers describe prerequisites, not seniority.

```mermaid
flowchart LR
  A["1 Harness"] --> B["2 Measurement"] --> C["3 Diagnosis"] --> D["4 Improvement"]
  D --> Q["Applied engineering and assurance"]
  D --> E["5 Post-training"]
  D --> F["6 Environments and verifiers"]
  E --> G["7 RL and agent learning"]
  F --> G
```

### Learners are trained to become engineers who can

| | |
| --- | --- |
| 🏗️ | build AI systems around real business workflows |
| 📊 | evaluate model and agent behavior with reproducible benchmarks |
| 🔍 | diagnose failures from traces instead of guessing |
| 🗂️ | convert proprietary workflow data into defensible datasets |
| ⚖️ | decide when local or open model improvement is justified |
| 🔬 | compare local models, frontier APIs, retrieval, prompting, and tooling honestly |
| 🧪 | design simulated environments where agents can practice safely |
| 🔓 | help companies reduce dependency on black-box AI systems where appropriate |

Levels 1–4 train agentic systems engineering, evaluation, diagnosis, and data
curation. Actual model training is an advanced optional track that requires
additional prerequisites, compute, and executable training infrastructure.

---

## 📚 Curriculum

The **core curriculum is Levels 1–4**. Levels 5–7 are advanced specialization
tracks.

| Level | Module | Outcome |
| :---: | --- | --- |
| Prep | Foundations | Learn the engineering, LLM, data, and measurement basics needed for the course. |
| **1** | [Build](levels/01-build/README.md) | Build a tool-using agent that completes a multi-step business task. |
| **2** | [Evaluate](levels/02-evaluate/README.md) | Create reproducible evals, graders, and benchmark reports. |
| **3** | [Diagnose & Eval Ops](levels/03-diagnose/README.md) | Turn traces into failure datasets, regression checks, release gates, and evidence-backed failure analysis. |
| **4** | [Agent Improvement Systems](levels/04-data/README.md) | Select and test interventions; curate defensible improvement datasets. |
| **5A** | [Model Improvement Decisions](levels/05-post-training/README.md) | Decide whether prompting, retrieval, tooling, frontier APIs, or local model adaptation is the right intervention. |
| **5B** | [Post-training Implementation](levels/05-post-training/README.md) | Run GPU-backed SFT/LoRA experiments and compare adapted local models. |
| **5C** | [Local Inference Operations](levels/05-post-training/README.md) | Deploy local or open models behind a gateway with routing, fallback, and observability. |
| **6** | [Environments and Verifiers](levels/06-environments/README.md) | Build simulated domains, state checks, constraints, and reward functions where agents can practice safely. |
| **7** | [RL Literacy](levels/07-reinforcement-learning/README.md) | Analyze rollouts, rewards, RLHF/RLVR, PPO/GRPO, and reward hacking. |

### Maturity and honest limits

| Status | Scope |
| --- | --- |
| ✅ **Executable** | L1–4 pipelines, L5 decision tools and local gateway, L6 simulation, L7 rollout analysis and tabular policy training |
| **Optional CPU experiment** | The [invoice adapter](model_improvement/invoice/README.md) requires a model download and training packages. The recorded results replay offline. |
| **External compute** | Full expense-agent fine-tuning and hosted RL require separate runs and evidence. |

Explore [seven assessment briefs](capstones/core-practical/pathways.md)
and [independent grading](capstones/core-practical/administration.md).
The studio Assessment tab shows synthetic examples of scored, disputed
and withheld results.

The [pilot preparation guide](capstones/core-practical/pilot.md) covers private forms, two-reviewer scoring and isolation checks. Human trials remain on hold. See the
[prioritized backlog](docs/december-2026-roadmap.md) for planned labs and research.

### Offline practice sequence

Use Python 3.10+ at the repository root. Use fresh output directories.

| Question | Command |
| --- | --- |
| Did a correct quote change the wrong record? | `python3 -m evals.episodes` |
| Did benchmark gains hide a regression? | `python3 -m evals.release /tmp/expense-release-01` |
| What does the trace actually prove? | `python3 -m evals.diagnosis /tmp/expense-diagnosis-01` |
| Where did a preference disappear? | `python3 -m evals.memory` |
| Which evidence fits in the context? | `python3 -m evals.retrieval` |
| Who benefits from a policy-date skill? | `python3 -m evals.skills` |

Finish with the [bounded improvement rehearsal](levels/04-data/labs/lab-05-intervention-selection.md)
and verify rollback. These scripted experiments use synthetic data.

### Invoice reconciliation lab

Run `python3 -m environments.strongbench_finance.qa --workers 4 --retry-probe`
to test payment recovery, detect a weak verifier and compare 60 synthetic
workflows. [Level 6 Lab 7](levels/06-environments/labs/lab-07-reconciliation.md)
includes optional network-disabled Docker workers.

### Capstones

- **[Core Practical Capstone](capstones/core-practical/README.md)** — offline practice, no GPU.
- **[Advanced GPU Model Adaptation Capstone](capstones/advanced-gpu-model-adaptation/README.md)** — optional, GPU required.

---

## 🚀 Run Every Level

Each level ships a runnable pipeline. Run them in order from the repository root
(after the [Quickstart](#-quickstart-60-seconds)) to build the full artifact chain.

<details open>
<summary><b>Levels 2–4 — evals, diagnosis, and data</b></summary>

<br>

**Level 2** — a deterministic 100-task benchmark, graders, a Markdown eval
report, and a CI release gate:

```bash
python3 -m evals.runner --model scripted
```

**Level 3** — the failure-analysis and regression bundle:

```bash
python3 -m evals.operations
```

**Level 4** — the cleaned StrongBench training dataset and dataset card:

```bash
python3 -m datasets.strongbench
```

</details>

<details>
<summary><b>Levels 5–7 — model improvement, environments, and RL literacy</b></summary>

<br>

**Level 5A** — the model-improvement decision bundle and SFT export, then
validate the optional LoRA config in dry-run mode:

```bash
python3 -m model_improvement.strongbench
python3 -m model_improvement.strongbench.train_lora --dry-run
```

**Level 5 CPU experiment** — [compare prompt, retrieval and a trained adapter](levels/05-post-training/labs/lab-07-invoice.md)
on verified invoice decisions. Replay the recorded results offline.

```bash
python3 -m model_improvement.invoice.audit
```

**Level 5C** — [operate the expense gateway](levels/05-post-training/labs/lab-08-gateway-operations.md)
and replay six local failure and recovery scenarios with scripted workers.

```bash
python3 -m model_improvement.gateway --check
```

**Level 6** — the StrongBench Finance Operations Simulator, verifiers, rollout
logs, and verifier-derived rewards:

```bash
python3 -m environments.strongbench_finance
```

**Workstream D** — a second code-repair environment built against the same
verifier and reward contract:

```bash
python3 -m environments.code_repair
python3 -m environments.runner environments.code_repair --out /tmp/code-repair-contract --tasks 12
```

**Level 7** — [train an invoice policy on CPU](levels/07-reinforcement-learning/labs/lab-07-invoice-policy.md)
and replay the recorded comparison across five seeds.

```bash
python3 -m rl_reliability.invoice --check
```

The separate StrongBench analysis path compares rollouts and reviews rewards.

```bash
python3 -m rl_reliability.strongbench
python3 integrations/prime-intellect/environments/strongbench_finance_reliability/strongbench_finance_reliability.py
```

</details>

---

## 🧭 How Each Level Works

Every level follows the same pattern:

```text
Concepts → Tools → Lab → Project → Evaluation
```

Every level also **consumes artifacts produced by earlier levels**. Learners do
not build seven unrelated demos. They evolve one canonical AI system from a basic
tool-using assistant into a measurable, diagnosable, data-producing, locally
improvable system.

### The canonical course system

The current executable course project is the **StrongBench Expense Agent**.

At first, it answers expense-policy questions and uses simple tools. Later,
learners evaluate it, diagnose its failures, convert traces into training data,
test simulated policies and decide whether adaptation is worth funding.

The agent is not the final point. It is the scaffold for learning how proprietary
data, evals, local models, verifiers, environments, and workflow ownership fit
together.

> The domain may expand from expense reimbursement into a broader finance
> operations agent if that better reflects deployed enterprise agent work:
> accounts payable, procure-to-pay, order-to-cash, reconciliation, audit support,
> approval routing, exception handling, and policy-governed workflow automation.
> See [curriculum/canonical-system-strategy.md](curriculum/canonical-system-strategy.md).

---

## 🛤️ Specialization Tracks

After Level 4, learners can choose one or more tracks:

| Track | Focus |
| --- | --- |
| **[Agent Quality Engineering](tracks/agent-quality-engineering.md)** | Evals, observability, reliability, red teaming, and production feedback loops. |
| **[Model Improvement](tracks/model-improvement.md)** | Proprietary data pipelines, SFT, LoRA, DPO, and model comparison. |
| **Local AI Stack Ownership** | Open model selection, local serving, gateway routing, fallback, observability, eval gates, data governance, and cost control. |
| **[Environment and Verifier Engineering](tracks/environment-verifier-engineering.md)** | Simulated workflows, deterministic checks, state verifiers, constraint scoring, sandboxes, and rewards. |
| **[RL Literacy for Agent Engineers](tracks/rl-literacy-for-agent-engineers.md)** | Rollouts, verifier-derived rewards, hosted training adapters, reward hacking analysis, and post-training regression evaluation. Includes an optional CPU policy experiment. |

---

## 🗺️ Suggested Path

1. **Understand the shape.** Read [curriculum/framework.md](curriculum/framework.md)
   for what this course is and why it is built this way.
2. **Run the agent.** Follow the [Quickstart](#-quickstart-60-seconds), then read
   [the agent's README](examples/strongbench-expense-agent/README.md) —
   particularly the design decisions and the known limitations.
3. **Build your own.** Start [Level 1](levels/01-build/README.md) and build your
   own version *before* reading the
   [reference solutions](examples/strongbench-expense-agent/solutions/README.md).
4. **Keep going.** Work through the level pipelines in
   [Run Every Level](#-run-every-level), one level at a time.

### Reference material

Read these as you need them, not before.

| Document | What it gives you |
| --- | --- |
| [mental-models.md](curriculum/mental-models.md) | The reasoning patterns the levels assume. |
| [syllabus.md](curriculum/syllabus.md) | The full level-by-level sequence and pacing options. |
| [glossary.md](curriculum/glossary.md) | Key terms and acronyms. |
| [references.md](curriculum/references.md) | Prior art, indexed to the lesson where each one matters. |
| [feedback-and-assessment.md](curriculum/feedback-and-assessment.md) | How work is assessed. |

---

## 📁 Repository Map

<details>
<summary><b>Expand the full tree</b></summary>

<br>

```text
curriculum/
  framework.md
  references.md
  syllabus.md

levels/
  01-build/
    README.md
    lessons/
    labs/
    project/

examples/
  strongbench-expense-agent/   # the implemented Level 1 system
    strongbench_agent/         # harness, tools, schemas, validation, traces
    fixtures/                  # policy, receipt, employee, and task data
    solutions/                 # reference solutions for the Level 1 labs
    tests/
    run_agent.py

evals/
  strongbench_benchmark/       # Level 2 tasks, schema, graders, judge agreement, threshold
  operations/                  # Level 3 failure bundle and regression pack
  runner.py                    # benchmark runner
  report.py                    # deterministic Markdown report writer

datasets/
  strongbench/                 # Level 4 dataset builder and generated dataset card

model_improvement/
  strongbench/                 # Level 5A decision bundle, SFT export, LoRA dry-run config

environments/
  strongbench_finance/         # Level 6 simulator, tasks, rollouts, verifiers, rewards
  code_repair/                 # Workstream D transfer environment using the same contract
  contract.py                  # shared environment contract checks
  runner.py                    # domain-agnostic environment runner

rl_reliability/
  strongbench/                 # Level 7 rollouts, reward-hacking review, experiment templates

resources/
capstones/
templates/
tracks/
```

</details>

---

## 📄 License

This repository is licensed in two parts, split by file type:

| What | Files | License |
| --- | --- | --- |
| **Course content** — prose, lessons, labs, exercises, explanations | `.md` | [CC BY 4.0](LICENSE-CONTENT) |
| **Software** — source, config, and the fixtures the code operates on | everything else | [MIT](LICENSE) |

Code samples embedded inside Markdown files count as software, so you can lift
them into your own work under MIT without an attribution obligation. Reuse the
written curriculum under CC BY 4.0 with credit to this repository.

## 🤝 Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md)
for the content and code bars, and the checks to run locally before opening one.
