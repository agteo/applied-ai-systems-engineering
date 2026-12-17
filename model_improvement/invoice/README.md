# Invoice decisions on a CPU

[Run the exercise](../../levels/05-post-training/labs/lab-07-invoice.md)
or inspect the [report](reference/report.json), [loss history](reference/loss.json)
and [rank-two adapter](reference/adapter.safetensors). To rescore the shipped
run from the repository root, use `python3 -m model_improvement.invoice.audit`.
Pass a fresh output directory as a positional argument to check your own run.
The audit verifies the adapter digest, minimum development loss step, split
hashes, saved predictions and decision. It cannot establish that a particular
checkpoint produced those predictions. Rerun inference to test that claim.

## Method

The [SmolLM2-135M-Instruct model card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct)
lists Apache 2.0. The repository includes only the learned update and run
evidence. The experiment uses CPU float32 with four PyTorch threads. Each
input includes a rule and observed status, approval, equality flags and
invoice amount. The test does not ask the model to extract records, compare
raw amounts or execute a tool.

For each input the frozen transformer produces a 576-dimensional final
hidden state. Extract the three output rows for the space-prefixed tokens
A, B and C. Fit a rank-two update `W + B @ A` to this three-row projection
with 1,158 trainable scalars. Only the output changes. The shared input
embeddings stay frozen. Cache training features once and use full-batch
cross-entropy, AdamW at 0.01, seed 42 and 100 updates. Reload the checkpoint
with minimum development loss before scoring. This is a custom constrained
head adapter. A general PEFT loader cannot apply it directly.

The ledger witness correctly handles every case admitted to the experiment
by construction. Retain that deterministic implementation for this rule.
A candidate that clears the experiment still needs unseen policies, a
larger retention suite and full tool execution before any operational use.

## Decision from the recorded run

**Hold the adapter.** It scored highest on the ordinary split, but proposed
paying an already paid invoice. In test row 12 (one-based), both values
matched and approval was present. The paid status should have taken
precedence. The proposal was scored offline. No payment was executed.

| Method | Correct / 24 | Wrong pay proposals / 24 | Conflict cases / 12 | Controls / 6 | Mean test ms | Test input tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rule prompt | 8 | 16 | 0 | 2 | 36.3 | 2,134 |
| Two retrieved examples | 20 | 0 | 6 | 2 | 47.8 | 3,478 |
| Rank-two update | 23 | 1 | 6 | 1 | 37.1 | 2,134 |

The prompt always chose payment, including all 12 conflicts. Retrieval
and adaptation proposed no payments on the conflict split, yet failed on
opposite halves. Retrieval missed every open conflict. The adapter missed
every already paid conflict. The adapter also lost both previously correct
control answers and gained one. The control prompts contain no invoice
examples in any arm.

On macOS arm64 the recorded run took 7.40 seconds after imports with local
weights, including 2.32 seconds for training and development features
and 0.046 seconds for optimization and checkpoint writes. Peak process
memory was 1,083 MiB. External API spend was $0. Electricity and hardware
costs were unmetered. Timings include formatting, retrieval where used,
tokenization and single-example scoring. They exclude model loading from
per-case latency. Two runs with the same seed reproduced the loss history,
step 100 checkpoint hash and all choices. That checks repeatability on
this machine only. The fixtures are public and the sample is small.
