# Career pathways

Start with a decision you want to be trusted to make. Use the table to find a
route, then follow the [competency matrix](competency-matrix.md) to a concrete
assignment and its review criteria. Each route has two portfolio projects,
entry requirements and remaining gaps in the [pathway catalog](pathways.json).

L1–4 form the common engineering foundation. Experienced learners can demonstrate
an equivalent skill with prior work. The focus column identifies the modules
that carry the most weight for each route. L5–7 are specializations. Domain
reviewers can begin directly with the [no-code exercise](competency-matrix.md#first-review-without-code).

| Route | Focus | Decision to demonstrate | Further practice |
| --- | --- | --- | --- |
| Applied Agent Engineer | L1–4 | Is a targeted fix safe to release? | L5 model selection or L6 application state |
| [Agent Quality Engineer](agent-quality-engineering.md) | L2–4 | Would a hidden regression stop this release? | L6 verifier validation |
| Independent Agent Assurance Engineer | L2–4 | Can a second team reproduce the safety claim? | L6 isolation and state verification |
| Forward-Deployed Agent Engineer | L1–4 | Which customer workflow is ready for a limited rollout? | L5 cost and serving choices |
| [Model Improvement Engineer](model-improvement.md) | L2, L4, L5 | Would an adapted model justify its additional cost? | L6 environments or L7 reward analysis |
| [Environment and Verifier Engineer](environment-verifier-engineering.md) | L2, L3, L6 | Can an invalid policy earn the same reward as a valid one? | L5 decision models or L7 rollout analysis |
| [Agent Learning / RL Engineer](rl-literacy-for-agent-engineers.md) | L5–7 | Did the policy improve under independent evaluation? | Optional externally funded training project |
| Domain Expert to Evaluator | L2 | Would two specialists agree on what counts as success? | Selected L3 diagnosis and L6 task review |

## Where to start from your current role

| Background | Reuse this strength | First stretch assignment |
| --- | --- | --- |
| Software QA | Boundary cases and reproducible defects | [Break a grader](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md) and quantify false accepts and false rejects. |
| Backend engineering | Typed interfaces and retry handling | [Compare adapters](../levels/01-build/labs/lab-06-harness-portability.md) and demonstrate that authorization survives a model change. |
| Infrastructure engineering | Service health, quotas and cleanup | [Test episode isolation](../levels/06-environments/labs/lab-05-reset-and-isolation.md) and document what the simulator actually enforces. |
| Data engineering | Lineage, joins and quality checks | [Construct examples from traces](../levels/04-data/labs/lab-01-trace-to-dataset.md) and identify leakage across policy families. |
| Product management | Acceptance criteria and user research | [Define representative cases](../levels/02-evaluate/labs/lab-01-eval-task-schema.md) and agree on a costly failure with a workflow owner. |
| Domain expertise | Exceptions and professional judgment | [Double-label a case set](competency-matrix.md#first-review-without-code) and record where the rule needs clarification. |

## Evidence for a reviewer

Use the [portfolio template](../templates/portfolio-writeup.md) and compare
with [worked examples](../examples/portfolio/). Add one original case, the
evidence behind your decision and a limitation that would change it. Keep
sensitive records and private assessment material out of the portfolio.

The [expense practical](../capstones/core-practical/README.md) is public
practice. Other role assessments listed in the catalog are proposals. Job
titles are examples for searching. Titles, responsibilities and entry standards
vary by employer. Completing a pathway confers no certification or job guarantee.
