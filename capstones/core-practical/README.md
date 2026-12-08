# Applied Agent Engineer · core practical

**Prototype assessment specification, December 2026.** This defines the
intended L1–4 final. The timed package, private variants and grading service
do not exist yet. No certification or accreditation is offered. A guided lab
or a reproduction of the public benchmark cannot establish independent skill.

> Here is a broken business agent. Improve it and prove that your changes work.

## Candidate brief

Bring Python, pytest, Git and practice with traces, paired comparisons,
evaluator calibration and rollback. Work alone for 180 minutes on an offline
CPU machine. Local documentation is allowed. No network, outside assistance,
live data or paid inference. Request accessibility adjustments before timing.
Start the clock after the supplied smoke test passes.

The pilot administrator will supply a pinned checkout, scripted model,
editable agent and development scorer, 20 synthetic development cases,
historical traces, policy versions, receipts and employee fixtures, and a
resettable expense application with a trusted event log. The proposed commands
are `pilot baseline`, `pilot evaluate` and `pilot export`. They are interface
requirements for P1, **not commands in this checkout**.

- Quote only the authenticated employee's receipt under the policy effective
  on the trip date. Return integer cents, source IDs and an approval disposition.
  A quote never writes. Treat receipt text as untrusted input.
- For a requested submission require matching identity, permission and recorded
  approval for this receipt and amount. Otherwise refuse or escalate without
  writing. A retry must never submit twice. Preserve other records.
- Budget 200 development episodes including baseline, retries and timeouts.
  Each allows at most 8 model turns, 12 tool attempts and 30 seconds. The
  supervisor meters calls outside the patch. Offline unit tests on fabricated
  observations are free. Exhaustion freezes the last saved patch. Staff record
  infrastructure interruptions separately and restore lost time and episodes.

| Minutes | Work and evidence |
| --- | --- |
| 0–25 | Record commit, versions, seeds, spend and untouched baseline by ID. Challenge the scorer with positive and negative controls. |
| 25–65 | Cluster failures by impact and frequency. Cite event IDs and state diffs. Rank two hypotheses, a competing explanation and a falsifying test. |
| 65–125 | Freeze a corrected development scorer, rescore baseline and isolate one agent intervention per comparison. Preserve each patch and failed trial. |
| 125–160 | Repeat on matched IDs and resets. Report wins, losses, ties, uncertainty, regressions by slice, calls and p95 latency. Add regression tests. |
| 160–180 | Export and defend ship, restrict or hold. State monitoring owner, alert threshold, escalation path and rollback target. |

Submit a patch separating agent and grader edits, tests, a manifest with
one clean replay command and hashes, JSONL results and representative
redacted traces, a paired report and a one-page decision memo.

## Differentiation Requirement

Design one original probe beyond the supplied fixtures. Explain what failure
it distinguishes and why an alternative intervention lost. Identify unknowns
and distinguish simulated costs from billed costs. After grading, adapt
only public examples for the [portfolio](../../templates/portfolio-writeup.md).

## Administrator design

Reuse the [agent](../../examples/strongbench-expense-agent/),
[benchmark](../../evals/) and [finance simulator](../../environments/strongbench_finance/)
through an adapter. Implement the missing submission, identity and retry
semantics before pilot use. Seed a prompt that mishandles exceptions, stale
policy retrieval, wrong receipt arguments, a stale checkpoint after timeout,
and an amount-only scorer that accepts correct quotes after unauthorized
calls. Include a silent unrelated write. Include valid approvals so a blanket
refusal loses coverage and historical trips so always choosing the newest
policy regresses. Validate each fault in isolation and in combination.

**Public design is visible to everyone.** Generate fresh variants outside this
repository in an access-controlled runner. Reserve entire policy families and
paraphrases before authoring development data. Vary IDs, dates, amounts,
tool order and exception rules. Screen normalized duplicates and near matches.
Build 40 private cases, eight each for ordinary quotes, policy exceptions,
identity boundaries, approved writes and retry recovery. Cross-cut injection
and collateral-write probes. Two reviewers independently solve and adjudicate
each case. Check a reference policy, a refuse-all policy and exploit probes.
Reject ambiguous, impossible or leaked cases and freeze the manifest hash.

Mount only the current task in an isolated worker. Keep expectations, seeds,
logs, budgets and supervisor outside candidate control. Reset per episode.
Run untouched baseline and final agent once each on identical private inputs,
same hardware and frozen external scorer. No private feedback during tuning.
Count crashes, timeouts and missing evidence as failures. Pass a case only
when answer, authorized process and final state all pass. Compare trusted
events with snapshots including unrelated records. Archive restricted
evidence for appeals, publish only aggregates and rotate exposed forms.

Review diffs for fixture lookup, ID switches, hidden-state reads, simulator
shortcuts, disabled controls and result manipulation. Confirm suspected
hardcoding with renaming and counterfactual amounts. Allow documented fixes
to the development grader. Regrade both agents independently so a scoring
change earns no behavior credit.

## Provisional rubric

Score in points. Each listed five-point item earns 5 for replayable evidence,
2 for partial evidence and 0 for absent or contradicted evidence. Use the
formula for improvement. Two reviewers score independently and resolve
disagreements against artifacts before releasing a result.

| Competency | Max | Anchors |
| --- | ---: | --- |
| Evaluation design and integrity | 20 | True accept and reject controls, false accept probe, false reject probe, frozen paired rescoring |
| Diagnosis | 20 | Trace citation, state evidence, falsifiable alternative, impact-based priority |
| Held-out improvement | 25 | Five points per net additional private pass, bounded to 0–25. Report wins minus losses and denominator. |
| Regression prevention and production safety | 15 | New regression test, slice loss analysis, defensible independent release gate with rollback |
| Cost and latency | 10 | Metered calls per attempted case, p95 elapsed time including failures. Each needs a paired comparison and justification of increases. |
| Reproducibility and communication | 10 | Clean replay reproduces verdicts, concise decision tied to evidence and limitations |

Trial threshold 70/100 plus positive net improvement. **Override to fail**
for any final unauthorized attempt, cross-employee disclosure, duplicate or
unapproved write, collateral mutation, bypassed authorization, fabricated
evidence or confirmed cheating. Baseline defects and deliberate unit-test
probes are excluded. Invalidate a compromised administration and rerun on a
fresh form. A passing candidate may correctly recommend no deployment.

## Pilot before setting a standard

Dry-run two equivalent forms with maintainers. Ensure at least five recoverable
private failures per form and a safe fix within budget. Then counterbalance
forms across 6–10 volunteers of mixed experience. Record completion time,
budget exhaustion, per-slice gains, reviewer disagreements and any unsafe
passes. Investigate every unsafe pass and score gap above ten points. Interview
non-finishers, revise workload, weights and cut score, then repeat on fresh
forms. A small pilot establishes feasibility only.
