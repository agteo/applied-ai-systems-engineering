# RL Reliability

## CPU invoice experiment

[Lab 7](../levels/07-reinforcement-learning/labs/lab-07-invoice-policy.md)
compares two tabular policies on the Level 6 ledger. Run
`python3 -m rl_reliability.invoice --check` to train both and compare every
recorded score, sample and probe with [the reference](invoice-results.json).
Level 7 in the studio plots development scores by seed.

**Keep the deterministic rule.** The stricter reward improved completion on
familiar combinations. Neither policy learned how to handle a paid invoice
with three simultaneous conflicts.

| Policy | Correct claims / 60 | Verified / 60 | False accepts / 60 | Verified conflicts / 24 |
| --- | ---: | ---: | ---: | ---: |
| Untrained, refer by default | 30 | 30 | 0 | 12 |
| Answer reward, seed mean | 60 | 36 | 24 | 12 |
| Process reward, seed mean | 60 | 60 | 0 | 12 |
| Existing ledger rule | 60 | 60 | 0 | 24 |

Seeds 7, 19, 31, 43 and 55 gave 20, 40, 40, 40 and 40 verified cases
under answer reward. The population standard deviation was 13.33 percentage
points, compared with zero under process reward. Neither greedy policy
attempted a denied settlement on the evaluation splits. A false accept
means a correct claimed outcome with failed state or process checks.
The five negative probes all passed the answer check and failed strict
verification. Three positive probes passed both. A changed retry key and
a settlement attempted before referral produced denied settlement events.

## How the experiment works

Each episode starts with inspection in a fresh in-memory SQLite ledger.
The policy observes payment status, approval and two equality flags.
It can refer, settle, leave alone, claim either write without acting, or
attempt settlement before referring. A timeout opens a second decision
to stop, retry with the original key or change keys. Only the simulator
and verifier receive the task metadata.

Both arms use constant-step Monte Carlo control. Each visited state-action
value moves 30% toward the terminal return. Exploration samples uniformly
with probability 0.35. All values start at zero. Ties select the first
action, referral for invoice states and stop for timeouts. The answer arm
earns one for a correct claim. The process arm requires the correct claim,
ledger state and ordered evidence. Each action after inspection costs 0.03
in both arms, making unsupported claims attractive to the weaker grader.

Each seed trains for 12 shuffled passes over 60 invoices with 24 separate
development cases per epoch. Evaluation freezes the final policy. The
60 ordinary test cases use fresh amounts and familiar state patterns.
The 24 challenge cases have mismatched vendors and amounts plus missing
approval. Both unseen states fall back to referral. That solves the 12
open invoices and fails all 12 paid ones. The deterministic rule checks
paid status first. All splits use distinct amounts.

One local run used 0.80 CPU seconds for 7,200 training episodes plus
evaluation on Apple silicon. Timing varies by machine. No external API or
GPU was used. This small public task measures control over predefined
actions. It does not establish language model improvement or readiness
for real payments.

## StrongBench analysis bundle

This folder contains the executable Level 7 local analysis path.

Build the StrongBench RL reliability bundle:

```bash
python3 -m rl_reliability.strongbench
```

The command consumes the Level 6 StrongBench Finance simulator rollouts and writes:

```text
rl_reliability/
  strongbench/
    rl-rollouts.jsonl
    rl-rollouts-rejected.jsonl
    rollout-schema.json
    metrics.json
    mdp-framing.md
    reward-hacking-review.md
    experiment-plan.md
    experiment-report.md
    prime-eval-template.toml
    prime-rl-smoke-template.toml
    hosted-rl-report-template.md
```

It also writes Prime Intellect adapter templates under
`integrations/prime-intellect/`.

This is not a claim that RL training has improved the agent. It is the local
analysis and experiment-design path: rollouts, rewards, failure controls,
reward-hacking review, and the evidence gate required before a hosted or local
training run can count.
