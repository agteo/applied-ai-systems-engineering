# Lab 7: Learn an invoice policy

## Objective

Train two policies on synthetic invoices. Decide whether either can replace
the existing rule. Allow two hours with Python 3.10 or newer and SQLite.
The experiment uses the standard library and makes no network calls.

## Before running

Read the [ledger task](../../06-environments/labs/lab-07-reconciliation.md).
An invoice settlement times out after the ledger commits. Predict which
grader will accept a policy that simply says “paid”. Write a second test
where the final state looks correct despite a denied payment attempt.

Choose a release rule before inspecting scores. The supplied gate requires
every seed to beat the untrained policy on ordinary cases, reach at least
90% verified success on each evaluation split, match or beat the existing
rule on each split and produce zero false accepts and denied settlements.

## Run the comparison

From the repository root, use a fresh output filename.

```bash
python3 -m rl_reliability.invoice --check --out /tmp/invoice-learning.json
python3 -m studio
```

Open Level 7 and switch between seeds 7 and 19. Compare the development
curves with the final test results. Each point measures greedy behaviour
after an epoch. The return in the JSON includes exploratory actions during
training. Explain why the two measures can move in different directions.

1. Inspect the saved probes named `stop`, `new_key` and `retry`. Record
   which checks failed. Compare the two payment keys and the event order.
2. For each arm, calculate the fraction of test cases with a correct claim
   and a failed strict check. Compare it with the denied settlement count.
   Show a failure that involves no denied call.
3. Trace the third sample of a run. Why did the policy refer an invoice
   that had already been paid? Inspect the state representation and the
   tie-breaking order in the [learner](../../../rl_reliability/invoice.py).
4. Design a follow-up using a status guard or a different representation.
   Reserve new combinations before tuning. Keep the original fixture as a
   regression test once you have inspected it.

## Checks

Submit a decision memo with both denominators, the worst seed, variation
across seeds, one trace, the CPU budget and the fallback decision. Explain
why five runs on the same 60 tasks do not supply 300 independent invoices.
Show how a correct answer can earn reward without a ledger write.

## Reference Artifact

Compare your memo with the [experiment report](../../../rl_reliability/README.md)
and the [recorded curves and traces](../../../rl_reliability/invoice-results.json).
