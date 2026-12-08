# References and Tooling Anchors

## Reading pathway · checked 2026-12-08

The essential work is the [syllabus](syllabus.md), local labs and evidence
checks. All external material is optional. Times below are suggested study
windows for the linked material, not vendor course lengths. Dates identify
the source or announcement. A dash means no confirmed publication date.
Access describes the linked page. Free previews do not establish free course
access. Use one relevant source to challenge a design, then test it locally.

| Source and provider | Date | Level · prerequisite · time | Access | Apply it and identify the limit |
| --- | --- | --- | --- | --- |
| [Engineering AI Agents, Stanford CS329Z](https://cs329z.stanford.edu/) | Fall 2026 | L1–4 · Python · 30 min | Free schedule | Map execution and evaluation to separate components. Course enrollment is separate. |
| [Systems and Toolchains for AI Engineers, CMU lecture 19](https://kitchingroup.cheme.cmu.edu/f26-06763/course/schedule.html) | 2026-11-04 | L1 · APIs · 30 min | Free schedule | Diagram tool boundaries. Coding examples need translation to finance. |
| [Agent Harness Engineering, DeepLearning.AI](https://community.deeplearning.ai/t/new-course-agent-harness-engineering-build-an-agent-by-wrapping-an-llm-with-a-harness/896782) | 2026-12-02 | L1 · Python · 10 min | Free overview | Identify OpenWorker-specific decisions and sketch a portable adapter. |
| [Loop Engineering with LangChain Deep Agents, DeepLearning.AI](https://community.deeplearning.ai/t/new-course-enroll-in-loop-engineering-with-langchain-deep-agents/895960) | 2026-10-28 | L1/4 · tool loops · 10 min | Free overview | Separate execution and verification. LangChain abstractions are optional. |
| [Evaluating and Improving Agentic Applications, DeepLearning.AI](https://community.deeplearning.ai/t/new-course-enroll-in-evaluating-and-improving-agentic-applications/896149) | 2026-11-04 | L2/4 · tests · 10 min | Free overview | Choose code checks versus validated judges. Supply local ground truth. |
| [AI Evals For Engineers & PMs, Maven / Parlance Labs](https://maven.com/parlance-labs/evals) | — | L2/3 · traces · 20 min | Paid cohort, free outline | Compare error analysis to your clusters. Cohort feedback is external. |
| [Build Your First Simulation Environment for Evals & RL, Maven](https://maven.com/p/eb33bf) | 2026-10-16 | L6 · L2 · 30 min | Free lesson listing | Draft a reset contract. Past event, replay access uncertain. |
| [Post-Training Foundation Models: Environments, Rewards, and Verifiers, Maven / Jazmia Henry](https://maven.com/jazmia-henry/post-training-foundation-models-environments-rewards-and-verifiers) | — | L5–7 · ML basics · 20 min | Free outline, tuition unconfirmed | Trace environment to training signal. Requires separate compute for reproduction. |
| [RL in Production, Vizuara](https://vizuara.ai/course-bundle/rl-in-production-phase-1-phase-2) | — | L7 · policy gradients · 15 min | Paid bundle | Compare PPO and GRPO project scope. Course descriptions cannot establish training outcomes. |

### Research to reproduce in miniature

| Primary reading | Date | Level · prerequisite · time | Free reading exercise and limitation |
| --- | --- | --- | --- |
| [The Art of Building Verifiers for Computer Use Agents, Microsoft Research](https://www.microsoft.com/en-us/research/articles/the-art-of-building-verifiers-for-computer-use-agents/) | 2026-04-21 | L2/3 · replay · 30 min | Label a side effect independently of success. Human labels still require calibration. |
| [SkillCT, authors via arXiv](https://arxiv.org/abs/2610.38147) | 2026-10-28 | L4 · skills · 30 min | Contrast specification quality with robustness. Static review cannot establish runtime safety. |
| [Post-Training NVIDIA Nemotron to Increase Accuracy in Your Scientific Domain, NVIDIA](https://developer.nvidia.com/blog/post-training-nvidia-nemotron-to-increase-accuracy-in-your-scientific-domain/) | 2026-12-02 | L5/6 · ML basics · 35 min | Extract a domain reward contract. Model stack and hardware are vendor-specific. |
| [Sandman: A Sandbox Service for Production Agentic Reinforcement Learning, Amazon](https://arxiv.org/abs/2610.39711) | 2026-10-31 v2 | L6 · containers · 40 min | Design cancellation and cleanup probes. Shared cluster results cannot size a laptop. |
| [Introducing DR Tulu 2, Ai2](https://allenai.org/blog/dr-tulu2) | 2026-12-01 | L2/5/6/7 · simulator · 35 min | Map DR-Anything environment generation to reward validation. No local replication claim. |
| [Mini-Frontier-Lab, Meta / facebookresearch](https://github.com/facebookresearch/Mini-Frontier-Lab) | 2026 | L7 · training logs · 30 min | Review one agent experiment and grader boundary. Repository verified, training claims not independently reproduced. |

**Proposed Ai2 case study.** On CPU, write a synthetic corpus of ten expense
policies. L2 reserves two unseen policy families and labels required evidence.
L5 prepares corrected trajectories and a no-training comparator. L6 generates
answerable questions plus missing-document controls and checks citation IDs
against retrieved documents. L7 rescores the same trajectories with answer-only
and evidence-aware reward. Report shortcut wins and independent success.
This illustrates the design without training DR Tulu 2.

**Credential verification hold.** The [Anthropic partner catalog](https://anthropic-partners.skilljar.com/page/partner-certifications)
lists Developer Foundations and Architect Professional. We could not verify
Claude Certified Developer – Professional or its official blueprint. Do not
transfer another exam's domains or weights. See the [research backlog](../docs/december-2026-roadmap.md).

## Benchmark literacy

Free primary sources checked 2026-12-08. After L2 task design, allow 15 minutes
each. Save the version, harness and scorer before comparing any results.

| Source | What to check | What remains untested |
| --- | --- | --- |
| [BFCL v4, Berkeley Gorilla](https://gorilla.cs.berkeley.edu/leaderboard.html) · 2026-04-12 | Function selection and argument correctness across call settings | Local identity and approval boundaries |
| [τ-bench, Yao et al.](https://arxiv.org/abs/2406.12045) · 2024 | Policy adherence in tool interactions with simulated users and final database checks | Simulator realism and unauthorized intermediate actions |
| [GAIA, Mialon et al.](https://arxiv.org/abs/2311.12983) · 2023 | Multi-step assistant questions involving tools and information retrieval | Persistent business state and repeatable web conditions |
| [SWE-bench, Jimenez et al.](https://arxiv.org/abs/2310.06770) · 2023 | Issue resolution via repository tests | Behaviors outside test coverage and leakage from public patches |
| [IFEval, Zhou et al.](https://arxiv.org/abs/2311.07911) · 2023 | Machine-checkable instruction constraints | Factual quality and authorization |

## Existing lesson companions

The following are optional technical references. Public pages were checked
for reachability on 2026-12-08. Allow 20 minutes per linked excerpt after
the named lesson's prerequisites. Documentation is rolling unless versioned.
Reading is free. Running hosted services or training can incur charges.

| Reference | Read it during |
| --- | --- |
| Inspect | [Level 2, Lesson 1: Why evals matter](../levels/02-evaluate/lessons/01-why-evals-matter.md) and [Lesson 4: Rubrics and LLM judges](../levels/02-evaluate/lessons/04-rubrics-and-llm-judges.md) |
| OpenAI Evals | [Level 2, Lesson 1: Why evals matter](../levels/02-evaluate/lessons/01-why-evals-matter.md) |
| SWE-bench | [Level 2, Lesson 3: Deterministic graders](../levels/02-evaluate/lessons/03-deterministic-graders.md) |
| WebArena-Verified | [Level 2, Lesson 3: Deterministic graders](../levels/02-evaluate/lessons/03-deterministic-graders.md) |
| tau2-bench | [Level 3, Lesson 2: Failure taxonomies](../levels/03-diagnose/lessons/02-failure-taxonomies.md) and [Level 6, Lesson 1: Environment thinking](../levels/06-environments/lessons/01-environment-thinking.md) |
| WebArena | [Level 6, Lesson 1: Environment thinking](../levels/06-environments/lessons/01-environment-thinking.md) |
| TRL and PEFT | [Level 5, Lesson 4: LoRA and QLoRA](../levels/05-post-training/lessons/04-lora-and-qlora.md) and [Level 7, Lesson 5: PPO and GRPO](../levels/07-reinforcement-learning/lessons/05-ppo-and-grpo.md) |
| ML prerequisite courses | [Level 5, Lesson 2: ML foundations](../levels/05-post-training/lessons/02-ml-foundations.md) |
| Microsoft verifier design | [Level 6, Lesson 5: Rewards and success checks](../levels/06-environments/lessons/05-rewards-and-success-checks.md) |
| RLCR | [Level 2, Lesson 5: Metrics and confidence](../levels/02-evaluate/lessons/05-metrics-and-confidence.md) |
| AgentV-RL | [Level 7, Lesson 2: Rewards and reward hacking](../levels/07-reinforcement-learning/lessons/02-rewards-and-reward-hacking.md) |

## Evaluation Frameworks

- [Inspect](https://inspect.aisi.org.uk/?lang=en-US): an open-source framework for large language model evaluations with datasets, agents, tools, scorers, sandboxing, and agent evaluation support.
- [OpenAI Evals](https://github.com/openai/evals): a framework and benchmark registry for evaluating LLMs and LLM systems, including custom evals.

## Agent And Environment Benchmarks

- [tau2-bench](https://github.com/sierra-research/tau2-bench): a benchmark for tool-agent-user interaction in real-world domains, with policies, tools, tasks, and evaluation criteria.
- [SWE-bench](https://github.com/princeton-nlp/SWE-bench): a benchmark for evaluating LLMs on real software issues using reproducible Docker-based evaluation.
- [WebArena](https://github.com/web-arena-x/webarena): a self-hostable web environment for evaluating autonomous agents on realistic web tasks.
- [WebArena-Verified](https://servicenow.github.io/webarena-verified/): a verified release emphasizing audited tasks, deterministic scoring, and offline evaluation from traces.

## Post-Training Tooling

- [TRL](https://huggingface.co/docs/trl/en/index): a Hugging Face library for training transformer language models with methods such as SFT, DPO, GRPO, reward modeling, and related post-training workflows.
- [PEFT](https://huggingface.co/docs/peft/en/index): parameter-efficient fine-tuning methods, including the LoRA implementation Track 5B uses.

## Decision And Verifier Systems

The course calls this category **constrained decision models** and teaches it
provider-neutrally. Hosted products in the category are optional comparison
candidates, and their launch materials date quickly: treat any speed, cost, or
comparative performance figure as a vendor claim until it is reproduced on the
course benchmark. No lesson depends on one being available.

- [Microsoft Research: The Art of Building Verifiers for Computer Use Agents](https://www.microsoft.com/en-us/research/articles/the-art-of-building-verifiers-for-computer-use-agents/): evidence for specific rubric design, separating process and outcome, and evaluating verifier quality against human labels.
- [RLCR: Beyond Binary Rewards](https://arxiv.org/abs/2507.16806): calibration-aware reinforcement learning using a proper scoring rule, relevant to confidence-aware reward design. Note that it trains for calibration, which is a different intervention from selecting a threshold after the fact.
- [AgentV-RL](https://arxiv.org/abs/2604.16004): an example of multi-turn, tool-augmented verification for tasks too complex for a narrow classifier.

## ML Prerequisites

Track 5B requires a real training run, and Level 5's ML foundations lesson is a prerequisite gate rather than a course. Complete one of these first:

- [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1): the closest fit to this curriculum's library stack.
- [fast.ai Practical Deep Learning for Coders](https://course.fast.ai/): best if you have never trained a model.
- [Karpathy, Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html): best for making backpropagation concrete.

## How These Influence The Course

This repo should not ask learners to reinvent prior art blindly.

The StrongBench curriculum intentionally starts smaller than these systems, but it should borrow their discipline:

- explicit task schemas
- reproducible environments
- deterministic scoring where possible
- clear grader limitations
- task quality review
- trace capture
- benchmark versioning
- cost-aware evaluation
- held-out test sets
- model comparisons on the same benchmark
