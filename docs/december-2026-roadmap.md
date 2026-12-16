# December 2026 implementation ledger

## P0 · what changed

The audit found seven existing levels, 52 numbered lessons, 40 guided labs,
four specialization writeups, a 100-task benchmark, calibration and incident
artifacts, data preparation, two simulator domains and rollout analysis.
The existing portability lab and paired study already cover much of the
foundation. Local planning notes have inconsistent counts and are excluded
from Git. Use the content checks for current counts.

| Gap | Implementation and boundary |
| --- | --- |
| Core versus specialist progression | [README](../README.md) and [syllabus](../curriculum/syllabus.md) preserve paths and 5A–C. Security and release decisions span the core. |
| Unsafe outcomes left to learner-created fixtures | [L2 Lab 6](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md) now runs synthetic replays. These do not execute a live application. |
| Capstone lacked independent administration | [Core practical](../capstones/core-practical/README.md) sets provisional rules. [Lab](../templates/lab.md) and [assessment](../templates/assessment.md) templates separate practice from assessment. |
| Stale links and missing reading context | [References](../curriculum/references.md) maps primary readings and flags credential uncertainty. No external code or datasets imported. |

## Delivery plans · 16 December 2026

The original P0–P2 labels describe priority. The phases below sequence the
engineering work across those priorities. The public exercises now run locally. See the delivery status below.
They supersede the ordering below for assessment and improvement work.

| Plan | First deliverable | Completion evidence |
| --- | --- | --- |
| [Phase 1 · Engineering evidence and assessment](phase-1-evidence-and-assessment.md) | Replay a correct quote with an unauthorized attempt against the simulator | Independent release checks, practice CLI, two private dry runs and a pilot decision |
| [Phase 2 · Memory, context and bounded improvement](phase-2-memory-and-improvement.md) | Diagnose a missing policy update across sessions | Paired retrieval and skill comparisons, bounded trial record and verified rollback |

### Delivery status

- 1.1–1.3 include [instrumented quotes, paired release evidence](../evals/README.md)
  and [38 diagnosis cases](../levels/03-diagnose/labs/lab-01-trace-annotation.md).
  The 100-task benchmark remains output-only for application state.
- 1.4–1.5 include a [public practical and two automated rehearsals](../capstones/core-practical/README.md).
  The human pilot is on hold pending isolated workers, private policy families
  and independent reviewers. No certification claims.
- 2.1–2.4 include [scoped memory](../levels/01-build/labs/lab-06-harness-portability.md)
  and [retrieval, skill and bounded improvement exercises](../levels/04-data/labs/lab-05-intervention-selection.md).
  The proposal sequence is fixed for offline rehearsal. Autonomous trials,
  live models and adoption remain outside this release.

For every implementation PR, run the relevant focused tests, then the full
offline suite and content checks from the repository root in a test environment.

```bash
python3 -m pytest -q
python3 -m evals.runner --model scripted --report /tmp/strongbench-plan-check.md
python3 scripts/check_lesson_depth.py
python3 scripts/check_lab_depth.py
python3 scripts/check_portfolio_surface.py
git diff --check
```

## P1 · priority backlog

1. **Package the pilot.** Implement the candidate CLI and supervisor described
   in the practical. Connect the existing simulator to the agent with an
   independent event log. Demonstrate reset, retry, metering, clean export and
   tamper detection on a public practice form. Generate two fresh forms privately.
   Run the dry run and volunteer protocol before adopting any pass threshold.
2. **Collect trajectory evidence.** Extend replay into instrumented application
   runs with denied calls and collateral changes. Audit the 30 existing annotated traces and fill coverage gaps.
   Publish at least 30 synthetic traces across all eight L3 failure classes. Include ambiguous cases. Require
   independent labels, cited events, intervention priority and a regression test.
3. **Extend L6.** Reuse the 120-task finance simulator. Have learners author
   at least 50 parameterized tasks with persistent state, seeded reset, a
   successful witness, automated checks and documented limits. Ship a separate
   defective fixture with ambiguous and impossible tasks, shortcuts and
   exploitable graders. Require repairs to pass good controls and reject probes.
   Optional concurrency work measures scheduling, utilization and orphan cleanup.
4. **Develop the research records below and extend [tracks](../tracks/README.md).**
   Map applied and forward-deployed roles to L1–4, quality to L2–4, assurance
   to L2–4 plus L6, model improvement to L2/4/5, environment work to L2/3/6,
   RL to L5–7 and domain evaluation to L2 plus selected L3/6. For each include
   entry skills, electives, portfolio, assessment, job titles, evidence and
   hiring gaps. Test navigation with QA, backend, infrastructure, data, PM
   and non-programming domain entrants.
5. **Test the [Ai2 case study](../curriculum/references.md).** Publish the
   miniature corpus, independent labels, negative controls and a CPU replay.
   Document which generation, training and scaling claims remain untested.

### Longitudinal research contract · collection pending

Keep append-only observations, including unsuccessful checks. Use ISO dates,
source URLs and nulls for unknowns. No job counts or growth claims yet.

- **Sampling log** — weekly UTC snapshot, market (Singapore, APAC excluding
  Singapore, US), fixed employer panel, source, query, coverage failures and
  protocol version. Track panel changes separately. Compare like-for-like
  windows only. Report unique open roles, employers and competency shares
  with denominators. One week's discoveries cannot establish market growth.
- **Job identity** — employer plus requisition ID, else normalized employer,
  title, location and canonical URL with manual duplicate review. Keep aliases
  and multi-location eligibility. Count one role per market and deduplicate
  global totals. Prefer employer postings over mirrors.
- **Job observation** — key, employer, title, location, market, employment
  type, verified original posting date, first observed, checked date, source,
  required skills, levels, published compensation with currency and period,
  open/closed/unknown, confidence and supporting evidence. Preserve first
  observation across checks. Mark newly posted only on a verified in-window
  date. Access failure means unknown. Classify specialist permanent evaluation,
  applied agent work, environments, contract/domain task writing, post-training
  or RL research, training/rollout infrastructure and independent assurance.
- **Education observation** — provider, offering and edition, URL, audience,
  coverage, duration, published amount/currency, assessment format, dependency,
  dated enrollment/outcome evidence, checked date and confidence. Distinguish
  provider claims from demonstrated performance. Start from the reading guide.
- **Crosswalk** — require the exact official exam title, blueprint revision,
  source and verified domains before mapping anything. For each domain record
  L1–4 evidence, exam format and gaps such as implementing a fix, replaying
  a held-out comparison and defending a rollback. Publish no equivalence claim.

## P2 · conditional on pilot evidence

- Add the fixed-budget L4 improvement challenge. Seed a retrieval failure
  unaffected by a model swap. Require a held-out win, regression accounting
  and rollback of an automatically proposed skill. Validate generated L6 tasks
  against solvability and exploit controls before use.
- Compare prompt, retrieval and small-model PEFT on identical splits. Publish
  actual memory, cost, logs and forgetting checks. Then compare outcome and
  process rewards with a CPU policy learner and optional capped GPU run.
  Measure unseen success, exploit rate, stability and compute across seeds.
- Use the assessment template for Builder (2 h), Evaluation Engineer (2 h),
  Diagnostician (90 min), Post-Training Engineer (4 GPU-hours), Environment
  Engineer (4 h) and RL Engineer (extended project). Pilot each duration and
  require reproducible evidence before building shared reporting services.
- Defer broader finance workflows until a concrete use case requires them.
