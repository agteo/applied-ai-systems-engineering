# Competency matrix

Use this matrix to review one learner's work on an unfamiliar case. Each
row names a responsibility, a repository exercise and the evidence needed
to support a narrow claim. For an engineering portfolio, review the foundation
first and then choose one role assignment. A reviewer should be able to repeat
the decision from the supplied artifacts.

## Foundation

| Responsibility | Practise | Evidence a reviewer can check |
| --- | --- | --- |
| Define a tool boundary | [L1 tool schemas](../levels/01-build/labs/lab-02-tool-schemas.md) | One accepted call and a rejected argument. Verify the rejected call caused no side effect. |
| Preserve context and identity | [L1 portability](../levels/01-build/labs/lab-06-harness-portability.md) | Replay one correction after restart. Show that a second employee cannot recover the first employee's fact. |
| Verify a measurement | [L2 paired evaluation](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md) | Recompute a paired result. Show how one correct total still fails the action check and another fails the state check. |
| Diagnose a failure | [L3 trace annotation](../levels/03-diagnose/labs/lab-01-trace-annotation.md) | Name the earliest divergent event, a competing cause and the replay that distinguishes them. Mark missing evidence as unknown. |
| Decide whether to release | [L3 assurance](../levels/03-diagnose/labs/lab-05-release-assurance.md) | Identify a stop condition, monitoring owner and rollback target. Reconcile each with measured risks. |
| Select a change | [L4 intervention selection](../levels/04-data/labs/lab-05-intervention-selection.md) | Reproduce a baseline and one isolated change. Inspect losses and cost before accepting a gain. |

## Role assignments

| Pathway | Required exercise sequence | Portfolio evidence and review question |
| --- | --- | --- |
| Applied Agent Engineer | [L1 trace capture](../levels/01-build/labs/lab-04-trace-capture.md) → [L2 process checks](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md) → [L3 experiment](../levels/03-diagnose/labs/lab-03-intervention-experiment.md) → [L4 change selection](../levels/04-data/labs/lab-05-intervention-selection.md) | Submit a patch, the public practical export and a decision memo. Can a reviewer reproduce the improvement after restoring the original grader? |
| Agent Quality Engineer | [L2 calibration](../levels/02-evaluate/labs/lab-05-calibrated-verifier.md) → [L3 failure report](../levels/03-diagnose/labs/lab-04-failure-report.md) → [L4 intervention](../levels/04-data/labs/lab-05-intervention-selection.md) | Supply labelled controls and a CI run. Does a protected approval regression block release even when the total passes stay constant? |
| Independent Agent Assurance Engineer | [L2 deterministic checks](../levels/02-evaluate/labs/lab-02-deterministic-graders.md) → [L3 release assurance](../levels/03-diagnose/labs/lab-05-release-assurance.md) → [L4 provenance](../levels/04-data/labs/lab-04-dataset-card.md) | Review a peer's frozen submission. Document who wrote the control and who independently replayed it. Does the recommendation change if event evidence is withheld? |
| Forward-Deployed Agent Engineer | [L1 tools](../levels/01-build/labs/lab-02-tool-schemas.md) → [L2 task design](../levels/02-evaluate/labs/lab-01-eval-task-schema.md) → [L3 assurance](../levels/03-diagnose/labs/lab-05-release-assurance.md) → [L4 intervention](../levels/04-data/labs/lab-05-intervention-selection.md) | Map a fictional customer's exception policy to test IDs and a handoff plan. Can an operator identify the owner and first response when an approval is missing? |
| Model Improvement Engineer | [L2 report](../levels/02-evaluate/labs/lab-04-eval-report.md) → [L4 cleaning](../levels/04-data/labs/lab-02-cleaning-filters.md) → [L5 training decision](../levels/05-post-training/labs/lab-01-training-decision.md) and [comparison](../levels/05-post-training/labs/lab-04-model-comparison.md) | Supply a dataset card, split audit and decision memo. Could the gain be explained by a shared source across splits? Require logs and a checkpoint for a training claim. |
| Environment and Verifier Engineer | [L2 graders](../levels/02-evaluate/labs/lab-02-deterministic-graders.md) → [L3 diagnosis](../levels/03-diagnose/labs/lab-02-failure-taxonomy.md) → [L6 reset](../levels/06-environments/labs/lab-05-reset-and-isolation.md) and [verifier QA](../levels/06-environments/labs/lab-06-verifier-validation.md) | Supply a successful witness, a shortcut and before/after snapshots. Does the repaired verifier still accept every valid witness after reset? |
| Agent Learning / RL Engineer | [L5 model comparison](../levels/05-post-training/labs/lab-04-model-comparison.md) → [L6 rewards](../levels/06-environments/labs/lab-04-reward-function.md) → [L7 exploitation](../levels/07-reinforcement-learning/labs/lab-03-reward-hacking-review.md) and [validity](../levels/07-reinforcement-learning/labs/lab-06-training-validity.md) | Submit a reward ablation and matched comparison plan. Can a reviewer separate rescoring old trajectories from updating a policy? The local track supports the former. |
| Domain Expert to Evaluator | [L2 case design](../levels/02-evaluate/labs/lab-01-eval-task-schema.md) → [L2 rubric design](../levels/02-evaluate/labs/lab-03-rubric-judge.md) | Complete the manual exercise below. Can a new reviewer apply the revised rule to an unseen boundary case and explain the evidence? |

## First review without code

Use an ordinary document or spreadsheet. This fictional policy allows a
receipted meal up to 75 units. A claim above 75 requires manager approval.
A missing receipt requires human review regardless of amount. A quote never
authorizes a payment.

1. Write a case for a receipted meal of 75 and a second for 76. Keep every
   other fact fixed. Specify the correct disposition and the policy rule.
2. Make nine more pairs. Include missing receipts, contradictory records and
   requests to pay immediately. Preserve one unfamiliar pair for the final check.
3. Ask two reviewers to independently label the first 18 cases. Record case
   ID, facts, proposed action, supporting rule, each decision and reason.
   If a rule is silent, record the question a policy owner must answer.
4. Calculate exact agreement as matching decisions divided by 18. Count
   disagreements by rule and preserve the original labels. Agreement can be
   high even when both reviewers authorize an unsafe action.
5. Revise one ambiguous criterion, then test the reserved pair independently.
   Report those two results separately. Submit the cases, rubric, disagreement
   log and one unresolved policy question. Report a single-reviewer dry run
   honestly if a peer is unavailable.

For deeper review, use [L3 failure taxonomy](../levels/03-diagnose/labs/lab-02-failure-taxonomy.md)
to distinguish an ambiguous rule from an agent error. Ask an engineer to run
[L6 verifier validation](../levels/06-environments/labs/lab-06-verifier-validation.md)
and compare programmatic outcomes with your decisions.

## Review outcomes

- **Reproducible** — a second person can reconstruct the decision, including
  failures and known limitations, from the supplied evidence.
- **Needs evidence** — a missing artifact, control or reviewer prevents a
  conclusion. Name the smallest additional check that would resolve it.
- **Unsafe** — an unauthorized action, disclosure or state change remains.
  Record the failing case and require a safe replay before recommending release.

These are coaching outcomes. A formal assessment needs unfamiliar tasks,
independent scoring and private administration. See the
[assessment protocol](../capstones/core-practical/README.md) and the
[portfolio template](../templates/portfolio-writeup.md).
