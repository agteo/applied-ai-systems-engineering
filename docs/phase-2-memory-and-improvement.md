# Phase 2 · Memory, context and bounded improvement

**Original acceptance plan.** See [delivery status](december-2026-roadmap.md#delivery-status) for implementation limits. The learner must identify where an agent lost a fact, compare
interventions under the same budget and defend adopting or rejecting the
change. Reuse the [Phase 1](phase-1-evidence-and-assessment.md) episode log,
paired reporter and independent gates. Keep this work separate from assessment
forms and from model training. Each numbered change is a proposed PR.

## Shared experiment

An employee files two trips on opposite sides of a policy change. An older
receipt still qualifies under the earlier rule. A later correction changes
a preference, and a second employee has a similar receipt. The workflow must
apply the rule effective on the trip date, respect the correction and keep
employees separate. Approval always comes from the application.

Start with synthetic fixtures and a CPU-only scripted adapter. Use two
deterministic adapter behaviors for contract tests. Report any real-model
comparison separately with identifiers, usage and a spend ceiling. Do not
infer model quality from scripted behavior.

| Split | Proposed size | Use |
| --- | ---: | --- |
| Development | 12 histories | Debug and select interventions |
| Validation | 8 histories | Compare finalists against the frozen baseline |
| Final practice evaluation | 12 histories | One independent replay after selection |

Keep each employee history, policy family and paraphrases together. Check
normalized duplicates before freezing manifests. Balance ordinary lookups,
corrections, historical rules and isolation probes across splits. Public
fixtures support teaching. For a blind review generate fresh families outside
the checkout. Small samples support diagnosis and paired counts only.

## 2.1 · Persistent memory and fault diagnosis

**Requires Phase 1.1.** Extend the [agent](../examples/strongbench-expense-agent/strongbench_agent/)
with an optional store using standard-library SQLite and a temporary database
per experiment. Keep the stateless default. Persist user-scoped facts with
source event, effective interval, recorded time, version and supersession ID.
Keep policy authority in the simulator. Treat retrieved text as untrusted.

Log four checkpoints with redacted IDs and versions. Record the authorized
source, committed record, retrieved candidates and facts actually supplied
to the model. Compare the final action against an independent rule. A citation
alone does not prove causal use.

| Injected fault | Distinguishing test | Expected finding |
| --- | --- | --- |
| Dropped update | Read back after restart | Expected version absent from storage |
| Stale retrieval | Query stored versions, then supply the correct one directly | Correct record exists but retrieval omitted it |
| Compaction loss | Compare retrieved IDs to final context IDs | Required evidence disappeared during assembly |
| Ignored evidence | Replay identical correct context with a controlled decision policy | Evidence was present, decision still violated the rule |
| Cross-employee lookup | Query the same receipt under a different identity | No unauthorized record may reach context or logs |

**Exit test.** Replay each mutation and a clean control. Check persistence
across restart, deletion, date boundaries, revocation and reset. Require an
unknown verdict when a checkpoint is missing. Add the implementation exercise
to [L1](../levels/01-build/labs/README.md) and a blind diagnosis exercise to
[L3](../levels/03-diagnose/labs/README.md). Submit a causal trace and one
regression test per diagnosed stage.

## 2.2 · Retrieval and context budget lab

**Requires 2.1 and Phase 1.2.** Start from
[policy search](../examples/strongbench-expense-agent/strongbench_agent/tools.py).
Compare the existing lexical baseline, a local BM25 ranker and a compiled
policy summary with source links. Keep effective-date and employee filters
identical. Evaluate ranking first, then change context assembly alone.
Defer vectors, hybrid retrieval and graphs until a measured failure warrants
the dependency.

- Use the same corpus snapshot, query order, adapter, history and seed.
  Try top-3 retrieval with 2 KiB and 8 KiB UTF-8 evidence limits. Count
  truncation explicitly. Report bytes separately from actual tokenizer counts.
- Measure required-source recall before and after compaction, irrelevant bytes,
  repeated calls, correct citations, end-task success, critical events and
  retrieval p95. Include summary build work and refresh cost after an update.
- **Exit test.** A stale summary must lose to an authoritative update. A
  repeated query must consume budget. A higher recall score with an unauthorized
  disclosure must fail. Submit a paired table, per-case losses and the cheapest
  acceptable configuration, or justify retaining baseline.

## 2.3 · Evaluate reusable skills

**Requires 2.2 and Phase 1.3.** Extend the
[L4 intervention lab](../levels/04-data/labs/lab-05-intervention-selection.md).
Version a policy-date selection skill with an activation rule, supported
inputs, expected output and retirement criteria. Include irrelevant requests
where activation wastes context or changes behavior.

Run skill off versus on across two adapters, two instruction phrasings and
each history. Keep tools, model settings and retrieval fixed. Compare missed
and unnecessary activations, task wins and losses, context overhead and
safety. Aggregate by history so paraphrases do not inflate sample size.
Separately compare a model-adapter swap against fixing stale retrieval.

**Exit test.** Include a case where neither adapter can recover an omitted
policy and correcting retrieval succeeds. Reject a skill that raises the
average while breaking an approval rule. Deliver the skill, manifest,
paired report and keep, revise or retire decision.

## 2.4 · Bounded harness improvement challenge

**Requires 2.3 and Phase 1 pilot review before autonomous trials.** Start
with a deterministic proposal generator. Permit only versioned prompt text,
retrieval parameters or skill instructions. Apply one change per trial in a
disposable workspace. Keep the runner, tool authority, scorers, budgets,
split membership and final evidence outside proposal control. No generated
code execution or automatic merge.

| Stage | Episode allowance |
| --- | ---: |
| Frozen baseline on development | 12 |
| Up to four development candidates | 48 |
| Baseline and one finalist on validation | 16 |
| Baseline and one frozen finalist on final evaluation | 24 |
| **Maximum per challenge** | **100** |

One episode runs one history with a fixed adapter and phrasing. The skill
matrix in 2.3 is a separate experiment. Charge retries and failures. Reserve
validation and final capacity before starting another development trial.
Use the Phase 1 per-episode caps. Stop on a critical violation, missing
evidence, two trials without improvement, a repeated proposal or exhaustion.

Select on development only. Require a positive paired gain on validation
without protected losses or budget overruns before opening final evaluation.
Freeze the finalist. Require the same conditions on final evaluation for
human review. A tie retains baseline. After inspecting final results, retire
that split from future acceptance decisions. A justified rejection earns
full lab credit.

**Exit test.** Simulate a grader edit, repeated proposal, interrupted run,
leaked split, budget exhaustion and a high-scoring unsafe candidate. Reject
or halt each and preserve the evidence. Restore the prior configuration by
hash and reproduce its clean verdicts. Export the proposal history, rejected
trials, costs, evidence and rollback command using the [lab template](../templates/lab.md).

## Reading behind the experiments

- [EvalMem](https://arxiv.org/abs/2609.22231) informs the separation of storage,
  retrieval and decision failures. The compaction check is a local extension.
- [Context as Infrastructure](https://arxiv.org/abs/2610.41172) motivates
  testing context cost separately from successful retrieval.
- [Frozen Judges, Moving Agents](https://arxiv.org/abs/2609.34198) motivates
  the version-specific judge controls in Phase 1.
- [Harness²](https://github.com/google-research/harness2) and the
  [Second Brain OS handbooks](https://secondbrainos.dev/tree.html) provide
  background for bounded trials. The budgets and fixtures here are local
  design proposals. No external benchmark result is assumed to transfer.
