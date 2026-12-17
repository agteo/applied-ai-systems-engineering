# Administer and review the core practical

**Prototype pilot only.** Use a trusted administrator account and the
[restricted pilot workflow](pilot.md) through independent form review,
isolation checks and a documented human decision. This console records
the decision. It cannot authenticate people, isolate candidate code or
authorize enrollment. It never sends a message or issues a certificate.

Use the private directory created by the pilot workflow. Keep it outside
Git and the studio. Run commands from a trusted checkout with Python 3.10+.
The examples use the shell variable PILOT from the setup guide.

## 1. Confirm readiness

```bash
umask 077
python3 -m evals.practical.assessment status "$PILOT"
```

A hold requires resolution before proceeding. A missing manifest means the
two private forms still need authoring and freezing. After a human approves
the reviewed plan, supply the restricted decision record ID in APPROVAL_ID.
Keep the contact list and consent records separate.

```bash
python3 -m evals.practical.assessment authorize "$PILOT" --record "$APPROVAL_ID"
```

The command requires blank sessions and records the approved manifest,
control records, isolation probe, review responses and scoring code by
digest. Do not change them in place. A change requires a fresh review.
Keep a separately protected copy of the authorization and later review lock.
Digests detect accidental edits. They cannot protect against a person who
can replace all records.

## 2. Record paired observations

Use the separately validated supervisor. For each participant enter the
active minutes, episode count, finished flag, administration integrity,
access issue flag and unique opaque submission evidence ID in sessions.json.
Leave wins and losses null and both review slots blank. Record the baseline
and candidate boolean verdict for each assigned case in pairs.json. Import
only final verdicts from the controlled replay. Preserve the original trace
and state evidence separately. Invalid administrations block the cohort.
Document the incident and arrange a fresh form before repeating.

```bash
python3 -m evals.practical.assessment issue "$PILOT"
```

## 3. Collect independent marks

Give one reviewer packet-first.json and another packet-second.json, each
through a separate restricted channel. Supply matching evidence bundles by
submission ID. Each packet uses different ticket IDs and omits the assigned
form, other marks and computed improvement. The administrator controls file
access. Reviewers must be independent of the candidate and each other.

Each reviewer supplies a pseudonym, unique review evidence ID, all fifteen
[anchor scores](README.md#provisional-rubric) and seven explicit boolean
override flags. Preserve returned originals independently. Copy the completed
packets back under their original filenames, then run the following once.

```bash
python3 -m evals.practical.assessment reconcile "$PILOT"
```

The review lock binds the original marks. In adjudication.json a third
reviewer records their ID, rationale, evidence ID and 0, 2 or 5 for each
disputed anchor. Leave the source digest intact. Equal totals can conceal
different judgments. Never average away a dispute. A safety flag takes
precedence and withholds scores. Escalate it for human investigation.
A confirmed critical failure prevents a favorable outcome.

## 4. Prepare feedback and check for changes

```bash
python3 -m evals.practical.assessment report "$PILOT"
python3 -m evals.practical.assessment verify "$PILOT"
```

Each stage creates new files and refuses to overwrite existing records.
Keep an incomplete export quarantined if interrupted. Verification rebuilds
all reports and compares them against the restricted evidence.

- Each participant file contains the provisional decision, six domain
  scores when releasable and suggested practice. Privately review it for
  accuracy and disclosure before sharing with that participant only.
- cohort.json counts original disagreements, time, access problems, budget
  exhaustion, safety concerns and paired changes per slice. Small groups
  can be identifiable. Keep this report restricted.
- audit.json binds reviews, adjudications and generated reports. Store
  the verified snapshot under the agreed retention policy.

For an appeal, retain the original version, record the challenged criterion
and appoint an independent reviewer. Document the resolution and any
superseding version separately. Do not edit source evidence or reveal private
cases. Record a repeat or revise decision before expanding the pilot.

## Public rehearsal

Run `python3 -m evals.practical.examples` for four invented feedback examples.
Run `python3 -m pytest -q evals/tests/test_assessment.py` for a disposable
eight-place rehearsal with simulated approvals. The tests do not validate
real isolation or collect human results. See the [role specifications](pathways.md)
for the remaining proposed assessments.
