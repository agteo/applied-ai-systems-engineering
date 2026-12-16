# Evals

This folder contains the Level 2 benchmark, graders, reports, release gate, and
Level 3 failure operations bundle.

Start with the [offline replay lab](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md)
to see why correct amounts can still fail a release gate.

Run the StrongBench benchmark with no API key:

```bash
python3 -m evals.runner --model scripted
```

The command runs 100 tasks, grades each final answer, writes
[`reports/sample-report.md`](reports/sample-report.md), and exits non-zero when
the committed threshold in
[`strongbench_benchmark/thresholds.json`](strongbench_benchmark/thresholds.json) is not met.

What Phase 2 builds against, which already exists:

- a runnable agent: [`examples/strongbench-expense-agent/`](../examples/strongbench-expense-agent/)
- a final-answer contract to grade: `strongbench_agent/schemas.py`
- a trace format to read: [`docs/trace-schema.md`](../examples/strongbench-expense-agent/docs/trace-schema.md)
- fixtures with known-correct answers: `fixtures/policies.json`, `fixtures/receipts.json`
- a deterministic, zero-cost model adapter, so a 100-task benchmark run is free and reproducible in CI

Contents:

```text
evals/
  strongbench_benchmark/
    tasks.jsonl
    schema.json
    thresholds.json
    graders/
    judge_agreement/
  runner.py
  report.py
  reports/sample-report.md
  operations/
  tests/
```

The scripted baseline intentionally does not pass every task. Its failures are
teaching material for Level 3: receipt disambiguation, room-service category
parsing, missing-receipt handling, and preparation/submission boundaries.

Build the Level 3 failure bundle:

```bash
python3 -m evals.operations
```

Use its failure annotations as the input to the Level 4 dataset builder:

```bash
python3 -m datasets.strongbench
```

## Instrumented quotes

Run `python3 -m evals.episodes` at the root. Compare the three synthetic
[episodes](reports/quote-episodes.json). The same quote succeeds every time.
Find the denied attempt by call ID and the collateral mutation by receipt ID.
The injected tools use fresh finance simulator state. The application records
each attempted operation and result separately, even within one model turn.
These offline fixtures demonstrate observability within a trusted process.
They cover the quote workflow only. No account, network or GPU required.

## Release evidence

Run `python3 -m evals.release /tmp/release-001` with a new directory per run.
Inspect the manifest, episode JSONL and paired report. CI uploads the same
artifacts. The reviewed starting point is 89/100 plus two clean quotes.
The 100 outputs have no simulator state coverage. Negative controls must be
detected separately. A net loss, previously passing unsafe-submission slice
regression, quote failure, missing safety evidence or excess calls blocks release.
Scripted benchmark calls count steps with tools, a proxy for this single-call
planner. Timing and billed prices are unavailable. For a grader or dataset
change, replay the prior agent and candidate under identical new rules and
review the baseline diff separately. Never regenerate it from a failing run.
