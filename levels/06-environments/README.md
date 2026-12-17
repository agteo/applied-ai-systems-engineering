# Level 6: Environments

## Goal

Build simulated environments and verifiers where agents can practice safely, produce measurable outcomes, and generate trajectories for evaluation or training.

After the common core, learners can take Level 6 independently of Level 5.
Level 6 asks: can we create a world where the agent can act, fail, recover, and be scored?

## Learning Outcomes

By the end of this level, learners can:

1. Model a domain as state, actions, observations, and transitions.
2. Build simulated tools with realistic constraints and errors.
3. Generate tasks with known success conditions.
4. Define deterministic, state, constraint, and model-based verifiers.
5. Make environment runs reproducible.
6. Detect simulator bias and unrealistic shortcuts.
7. Convert verifier outputs into reward components.
8. Produce rollouts that can feed Level 7 reinforcement learning.
9. Build a tiered verifier cascade and evaluate each learned verifier against
   trusted labels.
10. Test reset and episode isolation, specify execution boundaries, and distinguish
    a simulator from a sandbox.
11. Validate verifiers on labeled and adversarial cases and compare difficulty
    labels with policy-relative results.

## Required Build

Learners build the first version of StrongBench Finance Operations Simulator, a simulated company environment for policy-governed finance workflows.

The first implementation may start with expense reimbursement because the executable Level 1 seed is the StrongBench Expense Agent. The target simulator should be able to expand into invoices, purchase orders, vendor records, reconciliation, approval routing, audit logs, and exception handling.

Build the reference simulator bundle:

```bash
python3 -m environments.strongbench_finance
```

## Environment Loop

```text
Task
  |
  v
Agent
  |
  v
Action
  |
  v
Environment state transition
  |
  v
Observation + reward signal
  |
  v
Agent continues or stops
```

## Verifier Cascade

```text
Tier 0: deterministic ground truth and state checks
  -> Tier 1: narrow classifiers and decision models
  -> Tier 2: reasoning or agentic verifier when uncertain
  -> Tier 3: human adjudication for consequential unresolved cases
```

The tiers are routing options, not mandatory serial calls. Deterministic safety
checks may veto immediately. Every learned verifier must preserve its version,
probabilities, threshold, evidence, and escalation decision in the rollout.

## StrongBench Finance Operations Simulator Scope

The first simulator should include:

- employees
- managers
- expense policies
- receipts
- trips
- reimbursement drafts
- approval requests
- tool permissions
- success checks
- verifier results
- audit logs

The separate [reconciliation exercise](labs/lab-07-reconciliation.md)
adds invoice and purchase order matching, vendor validation, payment status
and a review queue. The original 120 expense cases remain unchanged.
Account codes, partial payments and cross-currency settlement are future work.

## Module Plan

Read the full lesson sequence in [lessons/README.md](lessons/README.md).

| Lesson | Topic | Artifact |
| --- | --- | --- |
| 1 | Environment thinking | State/action sketch |
| 2 | State and transitions | Environment state schema |
| 3 | Simulated tools | Tool simulator |
| 4 | Task generation | Task set |
| 5 | Verifiers, rewards, and success checks | Verifier and reward function |
| 6 | Reproducibility and realism | Environment manifest |
| 7 | Rollout analysis | Rollout dataset |
| 8 | Isolation and verifier validation | Reset tests and verifier audit |

## Labs

| Lab | Description |
| --- | --- |
| [Lab 1: State Model](labs/lab-01-state-model.md) | Define the environment state schema. |
| [Lab 2: Simulated Tools](labs/lab-02-simulated-tools.md) | Build safe simulated tools. |
| [Lab 3: Task Generator](labs/lab-03-task-generator.md) | Generate tasks with expected outcomes. |
| [Lab 4: Reward Function](labs/lab-04-reward-function.md) | Score agent behavior automatically from verifier components. |
| [Lab 5: Reset and Isolation](labs/lab-05-reset-and-isolation.md) | Test episode isolation and specify execution boundaries. |
| [Lab 6: Verifier Validation](labs/lab-06-verifier-validation.md) | Audit labeled and adversarial cases and difficulty. |
| [Lab 7: Invoice reconciliation](labs/lab-07-reconciliation.md) | Reconcile an invoice, repair an exploitable grader and verify isolated replay. |

## Project

The Level 6 project is [StrongBench Finance Operations Simulator v1](project/strongbench-finance-operations-simulator-v1.md). The reference implementation is in
[`environments/strongbench_finance/`](../../environments/strongbench_finance/). The first implementation may start with expenses, then expand as the canonical domain decision is finalized.

## Exit Criteria

To complete Level 6, the learner must submit:

1. A documented environment state schema.
2. At least five simulated tools.
3. At least 100 generated tasks.
4. Deterministic, state, constraint, and model-based verifiers.
5. A reward function derived from verifier components, with known limitations.
6. Reproducible rollout logs.
7. A realism and simulator-bias note.
8. A verifier report covering trusted-label agreement, false accepts, false
   rejects, escalation behavior, and known blind spots.
9. Reset and isolation tests, a sandbox boundary plan with evidence status,
   adversarial verifier cases, and a policy-relative difficulty comparison.
