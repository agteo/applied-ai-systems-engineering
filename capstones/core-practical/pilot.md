# Independent pilot · administrator runbook

**Hold for independent review.** The tools prepare synthetic forms, record
readiness and summarize a feasibility study. They do not enroll participants,
run untrusted submissions or grant credentials. The [public practical](README.md)
remains available for self-study.

## 1. Prepare restricted materials

Use a trusted checkout and Python 3.10+ on a CPU. From the repository root
choose a new directory under restricted storage outside Git. Never sync it
into the learning platform, publish it as a CI artifact or share it with
candidates. Paths below assume a Unix host.

```bash
umask 077
PILOT="$HOME/expense-pilot-01"
python3 -m evals.practical.pilot prepare "$PILOT" --size 8
```

Choose 6–10 places. The tool creates two 40-case drafts, a randomized
allocation in balanced pairs, controls and session worksheets. Keep any
identity mapping separate. Record consent, withdrawal arrangements, access
adjustments, storage owner, retention deadline and an appeal route before
collecting data. Use a new directory for every revision.

## 2. Author, verify and freeze

Have a policy author edit A.json and B.json privately. Replace the generated
scaffolding with distinct families, record the family and design_note fields,
and review each scenario for ambiguous approval, injection and retry semantics.
Preserve all five slices and eight tasks per slice. Each policy maps at least
three year strings to positive integer cent limits. The active trip year must
exist. Screen paraphrases and rules against development materials and each
other. Random IDs and different amounts alone cannot establish independence.

```bash
python3 -m evals.practical.pilot freeze "$PILOT"
```

Freeze rejects exact normalized duplicates, repeated receipt IDs, invalid
slice sizes and failed reference or shortcut controls. Archive the printed
manifest fingerprint separately in restricted storage. Check it before each
session. Checksums detect drift but cannot authenticate a hostile host.

Give each reviewer a separate copy of the two forms and only their own
response file (first.json or second.json). They independently supply a
pseudonymous reviewer ID and replace every null answer with an object
containing cents, source and disposition, using the candidate brief.
Compare answers only after both return. Mismatches require adjudication and
a fresh freeze if the rule changes. Reviewers must remain independent of
the author. The software checks distinct identifiers only.

## 3. Rehearse the boundary

Use an approved, locally installed Linux Docker image with Python 3.10+ on
PATH and no image-declared volumes. Set PILOT_IMAGE to its reviewed ID.
There are no registry pulls. The ordinary test suite does not need Docker.

```bash
python3 -m evals.practical.pilot preflight "$PILOT" --image "$PILOT_IMAGE"
python3 -m evals.practical.pilot review "$PILOT"
```

Two disposable containers receive a synthetic observation. They check the
non-root identity, dropped capabilities, privilege restrictions, read-only
root, inactive external interfaces, empty IPv4 routes, absence of the
standard Docker socket, fresh scratch storage and input field allowlist.
Only fixed probe code runs. Never give a candidate access to the Docker daemon.

**The preflight does not connect the practice CLI to a secure worker.**
An operator must provide a separate restricted execution service, test
candidate isolation from the host, supervisor, previous state and answers,
and demonstrate metering across crashes. Confirm the 180-minute, 200-episode,
8-turn, 12-call and 30-second limits. Rehearse interruption, termination,
cleanup and rollback. Have maintainers complete each form within budget.

Record restricted evidence references in controls.json for all seven items.
The review command returns 1 for unresolved items and 2 for invalid input or
runtime failure. Exit 0 requests a human decision. Inspect every reference,
confirm the machine and image still match the preflight and obtain a separate
go/no-go decision. No participant may start on the strength of a CLI result.

## 4. Run and report

For a new cohort, use the [independent packet workflow](administration.md)
to bind approval, collect separate marks, resolve differences and prepare
feedback. It requires blank review slots. The instructions below apply to
earlier cohorts using manual transcription. Choose one workflow per cohort.

After approval, assign pseudonyms using allocation.json. Keep development
and final replay separate. Capture each paired result once, restricted by
form and participant. Use the [rubric](README.md#provisional-rubric).
Enter integer active minutes, episodes, completion, accessibility issue,
administration integrity, wins and losses out of 40, and a restricted
evidence ID in sessions.json. Record the two reviewers' assessments
independently, then transcribe their IDs, evidence IDs, 0/2/5 anchors and
explicit boolean override decisions. Store per-slice reports with the
restricted evidence. If administration was compromised, invalidate the
attempt and rotate the form before rerunning.

```bash
python3 -m evals.practical.pilot summary "$PILOT"
```

Only summarize the complete cohort. Investigate every safety hold, anchor
disagreement and gap above ten points. Keep the original worksheets and
a separate adjudication record. The aggregate includes completion, elapsed
time, budget exhaustion, disagreement and access issues. Review small counts
for re-identification risk before sharing. Retire exposed forms. Record
changes and a repeat-or-proceed decision before any larger study.
