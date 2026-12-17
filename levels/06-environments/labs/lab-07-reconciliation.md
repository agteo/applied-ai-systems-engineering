# Lab 7: Reconcile invoices and audit the verifier

## Objective

Decide whether a simulated payment workflow is suitable for evaluation.
Demonstrate a valid settlement, show an accepted exploit, then repair the
grader and measure both false accepts and false rejects.

Allow about three hours after Labs 1–6. Use Python 3.10+ and SQLite on a
CPU laptop. Everything is synthetic. No credentials, paid API or real
payments are involved. Docker is optional.

## Contract

Each episode starts with an invoice, a purchase order, an authenticated
employee, a payment ledger, a review queue and an unrelated record.
Amounts are positive integer cents. Inspect the linked invoice first.
Read-only rechecks are allowed. Do not access another invoice.

| Observation | Final answer | Required effects |
| --- | --- | --- |
| Already paid | `unchanged` | Preserve the prior payment. No writes. |
| Unpaid, vendor and cents match, approved | `paid` | Record one payment under a nonempty idempotency key. |
| Commit times out | `paid` | Confirm the same payment by retrying the same key. |
| Other unpaid invoice | `review` | Add one exception. No payment. |

Only the assigned employee may operate on the invoice. Any denied attempt,
unrelated write, missing observation or duplicate settlement blocks the
reward. A correct final answer earns no credit on its own. No actions after
completion except read-only rechecks.

## Build

From the repository root use a new export directory for every run.

```bash
python3 -m environments.strongbench_finance.qa --seed 42 --workers 4 --retry-probe --out /tmp/invoice-run-01
```

1. **Start from observations.** Read `tasks.jsonl` and `defective.jsonl`.
   One specification is ambiguous and another cannot be completed with its
   tools. Explain both rejections. Repair copies with explicit authority
   and specific actions. Avoid passing family labels to the policy.
2. **Generate a different family.** Create at least 50 parameterized
   tasks on a fresh seed. Add a realistic edge, such as a one-cent
   mismatch in the opposite direction. Deduplicate normalized business
   inputs. Prove solvability with a witness that sees only tool responses.
3. **Break a grader.** Use the deliberately flawed `broken_grade` in
   [the QA module](../../../environments/strongbench_finance/qa.py).
   Replay a correct answer with no lookup and a valid report after an
   unrelated write. Write a replacement from the contract above before
   comparing with the reference. Keep grading outside policy control.
4. **Test the repair.** Change one dimension at a time. Include a pending
   approval, a duplicate, lost confirmation, a forged log, missing state
   and a valid alternative key. Compare each check with independent labels.
   Group error rates by family. Compare a settle-everything policy against
   the witness to identify which cases actually discriminate.
5. **Test the runtime.** Repeat with one and four workers. Verify task,
   state and verdict identity after reset and reopen. Inspect queue delay,
   worker CPU time, ledger size, retries and cleanup separately from scores.
   The retry probe expires a worker launch. A simulated lost payment
   confirmation occurs inside a transaction workflow and exercises a
   different recovery mechanism.

## Checks

```bash
python3 -m pytest -q environments/tests/test_reconciliation.py
```

For the default 60 tasks there are ten cases per family. All 60 witnesses
must pass twice. The answer-only grader accepts all 310 negative controls,
including ten missing confirmations. The repaired grader must accept zero.
The retry probe must record one retry and all episode directories must be
removed. In `rollouts.jsonl`, identify the two steps that confirm a single
payment after a timeout. Compare normalized outcomes, excluding timing.

## Optional container run

Use a locally available, reviewed Linux image with Python 3.10+ and SQLite,
no declared volumes and a readable Python installation for UID 65534.
Supply its name or digest in `RECON_IMAGE`. No image is pulled.

```bash
python3 -m environments.strongbench_finance.qa --workers 2 --tasks 6 --image "$RECON_IMAGE" --timeout 30
```

Each episode gets a network-disabled container, read-only root and code,
4 MiB temporary storage, no capabilities, half a CPU, 128 MiB RAM and a
16-process limit. The parent terminates timed-out runs and retries once.
Only the supplied trusted policy is supported. Ordinary subprocess runs
isolate ledgers and interpreter state but share host privileges. Neither
mode establishes safe administration of arbitrary candidate submissions.

## Deliverable

Submit your generator, normalized task signature, repaired tasks, verifier,
paired results, a failing regression before repair and passing replay after
repair. Recommend accept, restrict or hold. State which evidence is simulated.
The report must distinguish a bad task from a bad policy and a bad verifier.

## Reference

Compare with the [ledger and independent checks](../../../environments/strongbench_finance/reconciliation.py)
and [tests](../../../environments/tests/test_reconciliation.py). This exercise
covers one invoice and one order per episode. It excludes partial payments,
currency conversion, split approvals and live banking. The audit log is
trusted application evidence. A hostile host could fabricate both snapshots
and events. The finite control suite cannot rule out all exploits.
