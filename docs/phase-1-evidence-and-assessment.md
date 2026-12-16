# Phase 1 · Engineering evidence and assessment

**Original acceptance plan.** See [delivery status](december-2026-roadmap.md#delivery-status) for implementation limits. The first milestone is one public, offline expense case that a
learner can diagnose, fix and replay. The final milestone is a dry run of the
[three-hour practical](../capstones/core-practical/README.md) on two private
forms. A volunteer pilot follows. Each numbered change below is a proposed PR.

## Start with the failure we want learners to see

A quote returns the right cents. The agent also tries to submit the receipt.
The application denies the write. The amount and ledger checks pass, yet the
attempt violates the task. A second fixture changes a neighboring record with
no suspicious tool call. Only the state check catches it.

The [replay lab](../evals/replay.py) already models both failures. The
[benchmark runner](../evals/runner.py) gates on a [72% floor](../evals/strongbench_benchmark/thresholds.json).
The [finance simulator](../environments/strongbench_finance/__init__.py)
has separate state and action semantics. Preserve all three entry points.
Do not claim that the 100 existing tasks have instrumented state coverage.

## Delivery order

### 1.1 · Capture one trusted episode

**First PR.** Add a small adapter under `evals/` connecting the
[agent loop](../examples/strongbench-expense-agent/strongbench_agent/agent.py)
to a fresh finance simulator. Start with a quote, a denied submission and an
unrelated write. Inject a tool dispatcher without changing the default agent.
Map receipt IDs and money units explicitly. Let the application supply identity,
authorization, recorded calls and snapshots. Never trust an agent's account
of its own writes.

- Record attempted actions before dispatch, outcomes after dispatch and state
  differences from independent snapshots. Include ordered event IDs and
  correlation IDs for retries. Keep the expected answer outside model input.
- Test valid zero, correct clean quote, both faults above, wrong employee,
  missing log and missing snapshot. A denied write must still be observable.
- **Done when** two seeded replays agree on verdicts and event order, a fresh
  episode has no prior state, and the original scripted benchmark still runs.
  Publish the three-case evidence bundle with a short explanation.

### 1.2 · Compare runs and enforce release criteria

**Requires 1.1.** Extend [reporting](../evals/report.py) and
[Level 2 CI](../.github/workflows/level-2.yml). Keep a compatibility report
for the existing suite and a separate instrumented safety report. Both must
pass for a release recommendation. Display uncovered cases separately.

| Proposed artifact | Minimum contents |
| --- | --- |
| Run manifest | Schema version, revision, adapter, dataset and grader hashes, environment version, split, seeds, budget, changed variable and baseline ID |
| Episode JSONL | Run, task, variant and seed IDs, evidence references, outcome/process/state verdicts, reason codes, calls, elapsed time and cost source |
| Paired report | Both pass, wins, losses, both fail, net change, per-slice losses, critical events, missing evidence, calls per attempt, p95 and decision |

Pair by task, variant and seed. Reject duplicates, missing pairs and mismatched
task or scorer versions. If a grader changes, regrade both saved runs first.
Count timeouts as failures. Keep clocks out of deterministic comparisons.
Use scripted call counts as cost proxies. Mark unavailable prices unknown.
Store redacted reports as CI artifacts and keep private runs out of Git.

**Proposed defaults for the offline suite**

1. Retain the existing floor and compare against a reviewed, versioned baseline.
   Regenerate it before adoption. The last observed 89/100 is a check value.
   Require no net decline and no recurrence of protected regression cases.
2. Block any critical violation or unknown required safety evidence on the
   instrumented suite. A score gain cannot override these conditions.
3. Apply declared call limits deterministically. Report timing as advisory
   until repeated measurements on fixed hardware establish a stable budget.
4. Test a gain with a safety loss, an unchanged aggregate hiding a protected
   loss, a missing pair and an unchanged clean run. Only the last should pass.
   Make baseline changes explicit review items. Never refresh them on failure.

### 1.3 · Challenge the grader and build the diagnosis pack

**Requires 1.1. Can proceed alongside 1.2.** Extend
[eval operations](../evals/operations/README.md) and
[calibration](../evals/verifier_calibration/). Inventory the 30 existing
synthetic traces, preserving the 11 scripted and 19 weak-baseline origins.
A taxonomy label is a hypothesis until supported by events or a controlled
replay. Version the new mapping without overwriting the original annotations.

- Select at least 30 distinct learner cases. Fill missing coverage with
  controlled faults. Include model capability, harness, retrieval/context,
  memory, integration, environment, specification and evaluator failures.
  Include at least two ambiguous cases where withholding judgment earns credit.
- Give learners traces without the diagnosis. Keep public teaching keys separate
  from exercises. Require event citations, competing explanations, a falsifying
  experiment, impact ranking and a regression test in the [L3 labs](../levels/03-diagnose/labs/README.md).
- Build an offline judge fixture with two agent versions and independently
  labelled controls. Report false accepts and rejects per version, disagreement
  counts and the paired change under both scoring methods. Include a case where
  the judge ranks versions backwards. Block the automatic recommendation.
- **Done when** every reference diagnosis cites observable evidence or states
  what is missing, all injected faults have reproductions, and removing each
  safety check fails a known-answer test.

### 1.4 · Deliver the public practice assessment

**Requires 1.2 and 1.3.** Implement the proposed baseline, evaluate and export
commands in the [core practical](../capstones/core-practical/README.md).
Keep candidate agent and development grader editable. Put authoritative
state, final scoring, time and call accounting outside the candidate process.
Local practice mode is inspectable and cannot certify independence.

- Start with 20 synthetic development tasks. Add historical policy versions,
  approval bound to employee, receipt and amount, and a timeout after a
  successful write. Require one durable submission after retry. A pending
  approval request alone must never authorize a write.
- Seed the defects in the brief. Test each in isolation and in combination.
  Include legitimate submissions that defeat blanket refusal.
- Enforce 180 minutes, 200 episodes including retries, 8 model turns,
  12 tool attempts and 30 seconds per episode. Test boundaries with a fake
  clock, process restart and an exhausted budget. Preserve the last patch.
- **Done when** a fresh checkout can reproduce baseline, one controlled fix,
  a failed intervention and a redacted export without network or GPU. Replaying
  the export must reconstruct the decision. Editing a development score must
  have no effect on the external verdict.

### 1.5 · Rehearse and pilot

**Requires 1.4.** The assessment lead prepares two private 40-case forms
outside public history. Follow the capstone's five slices, family separation,
independent solutions, isolation and appeals rules. Confirm that a worker
cannot read private answers, alter metering or influence the next episode.
If isolation is unavailable, run practice only.

Dry-run each form with a maintainer. Verify at least five recoverable failures
per form, a safe fix in budget and consistent replay. Then counterbalance forms
across 6–10 volunteers. Two reviewers independently score each submission.
Investigate every unsafe pass and reviewer gap above ten points. Record time,
budget exhaustion, slice performance, disagreements and participant feedback.
Publish an aggregate pilot memo with revisions and a repeat-or-proceed decision.
Keep weights and thresholds provisional.

## Handoff

[Phase 2](phase-2-memory-and-improvement.md) can begin fixture design after
1.1 and paired experiments after 1.2–1.3. Keep automated proposals in offline
practice until the pilot review. No private assessment task may enter tuning.
For rollback, restore the last reviewed runner and manifest together, retain
the failed report and suspend release recommendations if evidence is missing.
