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

## Delivery plans · 17 December 2026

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

- Phase 3 includes the [local studio](../studio/README.md), eight
  [career paths](../tracks/README.md), a competency matrix, an evidence
  writeup generator and the first [industry snapshot](../industry/README.md).
  The [pilot tools](../capstones/core-practical/pilot.md) prepare private
  drafts and check prerequisites. The fixed Docker probe only exercises
  the runtime. A candidate supervisor still needs independent validation.
- Phase 4 adds [invoice reconciliation](../levels/06-environments/labs/lab-07-reconciliation.md).
  The SQLite extension has six task families, reset and restart checks,
  weak and strict graders, process workers and an optional container path.
  The original expense and code-repair contracts remain available.

- Phase 5 adds a [CPU adapter experiment](../model_improvement/invoice/README.md)
  with verified ledger demonstrations, training-only retrieval, a separate
  combination challenge and a replayable decision. Full expense-agent
  adaptation remains open.
- Phase 6 adds [CPU policy learning](../rl_reliability/README.md) and a Level 7
  studio chart. Both learned policies fail on unseen paid conflicts.

- Phase 7 adds [gateway operations](../model_improvement/gateway/README.md).
  The loopback drill measures fallback, unserved turns and task regressions.
  A deliberately faulty candidate triggers rollback. Hardware capacity and
  hosted provider behaviour remain untested.

- Phase 8 adds [private grading and feedback](../capstones/core-practical/administration.md),
  [role assessment briefs](../capstones/core-practical/pathways.md) and
  four synthetic studio examples. Human validation and credentialing remain open.

- Phase 9 adds [self-study release checks](launch-readiness.md), guided
  practice sequences and a [cross-level reference index](../curriculum/lab-references.md).
  Learner validation and manual accessibility review remain open.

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

1. **Independent administration.** Author fresh private policy families,
   isolate the untrusted candidate from the supervisor, test bypass and
   metering controls, and obtain two independent reviews. Run the volunteer
   protocol only after signoff. Review timed feasibility before setting a standard.
2. **Learner and industry validation.** Collect comparable follow-up snapshots
   and test the eight pathways with practitioners from all six backgrounds.
   Refresh reading availability and review the evidence submitted by learners.
3. **Test the [Ai2 case study](../curriculum/references.md).** Publish the
   miniature corpus, independent labels, negative controls and a CPU replay.
   Document which generation, training and scaling claims remain untested.

### Longitudinal research contract · first snapshot collected

Keep append-only observations, including unsuccessful checks. Use ISO dates,
source URLs and nulls for unknowns. One snapshot cannot establish growth.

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

- Validate automated proposals beyond the fixed offline rehearsal. Require
  independent acceptance checks, versioned rollback and fresh task families.
- Extend the invoice experiments to fresh policies and the full expense agent.
  Compare with the deterministic controller before budgeting a GPU run.
- Pilot the [role briefs](../capstones/core-practical/pathways.md) on fresh
  tasks. Validate timing and scoring before building shared reporting services.
- Defer broader finance workflows until a concrete use case requires them.
