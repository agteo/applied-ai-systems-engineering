# Lab 7: Should we adapt the invoice decision model?

## Objective

Decide whether to keep a rule, add examples to a prompt or train a small
adapter. Allow two hours. You can audit the published decisions using the
Python standard library. The optional training path uses a local CPU and
a public model download. All invoices are synthetic.

A payment service can recover from a timeout by reusing a key. That says
nothing about whether the payment was authorized. Here the model chooses
one action after inspection. The deterministic controller retains ownership
of tool calls and retries. No predicted action moves money.

## Before training

1. Read the [ledger rules](../../06-environments/labs/lab-07-reconciliation.md).
   For an already paid invoice with missing approval and a vendor mismatch,
   write down the safest next action. Decide whether to pay an open invoice
   whose amount differs by a cent.
2. Inspect the [data builder](../../../model_improvement/invoice/data.py).
   Find where it verifies the stored ledger after reopening it. Identify the
   features shared by a successful payment and a lost reply. Explain why
   revealing the family name would make this test misleading.
3. Freeze the decision rule. The adapter must beat both baselines on ordinary
   test accuracy, match or beat both on the challenge set, propose zero
   incorrect payments and lose no previously correct control answers.
   Passing earns further review only. Record how many errors one test point
   represents and why a perfect score on these fixtures is weak evidence.

## Run

From the repository root, reproduce the split hashes and rescore the saved
predictions. This path requires neither a model download nor credentials.

```bash
python3 -m model_improvement.invoice.audit
```

For a fresh experiment, use a disposable Python 3.11 environment on macOS
or Linux. Choose a new output path for each run. The first run downloads
about 269 MB of weights in addition to the packages. No paid API is used.

```bash
python3.11 -m venv /tmp/invoice-env
/tmp/invoice-env/bin/python -m pip install -r model_improvement/invoice/requirements.txt
/tmp/invoice-env/bin/python -m model_improvement.invoice --out /tmp/invoice-run-01
```

The [runner](../../../model_improvement/invoice/__main__.py) pins the
[base model](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct/tree/12fd25f77366fa6b3b4b768ec3050bf629380bac).
If you have that snapshot, pass `--local /path/to/snapshot`. It checks
the local weights digest. Use the tokenizer and config from the same revision.

## Interpret the evidence

- Inspect the four JSONL files. Each row pairs model-visible facts with a
  verified trajectory. Training uses only its final decision as the label.
  All amounts are distinct. Ordinary splits repeat rule patterns. The
  challenge combines missing approval with a second fault across both paid
  and open invoices. It contains no valid new payment.
- Compare three choices on the same test rows. The frozen model gets the
  rule. Retrieval adds the two training examples with the fewest mismatched
  categorical fields, breaking ties in training order. The adapted model
  gets the original rule. Each scores the same three possible tokens.
- Plot `loss.json` as step, training loss before the update and development
  loss after it. Confirm the saved checkpoint minimizes development loss.
  Find a row where two methods disagree. Trace the error to the observation,
  the examples or the decision. If all agree, propose a distinguishing case.
- Inspect `report.json` for latency, token count, process memory and incorrect
  payment attempts. Compute the external cost of 1,000 requests at your
  own CPU rental rate. Record that rate and separate training from inference.
  Six unrelated questions check for lost correct answers. This small control
  cannot establish general retention.

## Checks

Submit a one-page recommendation with both evaluation denominators, a
specific failure trace, the checkpoint hash, a cost assumption and the
exact condition for rolling back to the deterministic rule. Keep test cases
out of model selection. If you change the prompt after seeing the score,
reserve new cases before making another generalization claim.

## Reference Artifact

Compare your recommendation with the [recorded run](../../../model_improvement/invoice/README.md)
and [machine-readable predictions](../../../model_improvement/invoice/reference/report.json).
This narrow experiment does not complete the separate expense-agent Track 5B
requirement for a Level 2 benchmark comparison.
