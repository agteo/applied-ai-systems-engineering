# Self-study release checks

Use this checklist before publishing a curriculum revision. The release
scope is local self-study. The [independent practical](../capstones/core-practical/pilot.md)
has separate readiness requirements. A green build grants no credential.

## Rehearse a clean checkout

Run from the repository root in a clean Python 3.10+ environment with
SQLite, Git and pytest. Gateway integration tests use temporary loopback
ports. The curriculum checks and reference runs use synthetic data.

```bash
python3 -m scripts.check_launch --solutions
python3 scripts/check_lesson_depth.py
python3 scripts/check_lab_depth.py
python3 scripts/check_portfolio_surface.py
python3 -m pytest -q
```

The launch check reads the tracked Markdown files and verifies relative
inline links and ordinary heading fragments. It checks lab ordering, level
overview links, role sequences, the generated [reference index](../curriculum/lab-references.md)
and whether studio documents are tracked. The six introductory solutions
run in a temporary copy because some write traces. External sites, arbitrary
HTML and the pedagogical correctness of every linked artifact require
separate review.

When adding a lab, update its two indexes, the studio metadata and any
affected practice sequences. Run `python3 -m scripts.check_launch --write`,
review the generated diff, stage new public files and rerun the checks.

## Browser rehearsal

Use Node 22, Chrome and Playwright. The first command installs the browser
driver under a temporary directory. The test intercepts browser requests
and serves the four studio routes from memory. It never starts a listener.

```bash
DRIVER_DIR=$(mktemp -d)
npm install --prefix "$DRIVER_DIR" --ignore-scripts --no-save playwright@1.62.1
NODE_PATH="$DRIVER_DIR/node_modules" node scripts/check_studio.cjs
```

The test follows each of eight role sequences at 390 and 1280 pixels.
It selects a role, completes a lab, reloads, resumes the next assignment,
saves a claim and inspects the downloaded Markdown. It exercises the skip
link and keyboard search and opens every lab self-check. Also conduct a
manual screen reader and zoom review before making accessibility claims.

## Release decision

Record the commit, environments, commands, failures, skips and reviewer.
Inspect one real learner journey with someone new to the course. Ask them
to locate the next lab and explain what evidence would support a portfolio
claim. Record where they got stuck. Use the
[worked review](../examples/strongbench-expense-agent/solutions/level-2/paired-review.md)
to calibrate feedback.

Hold publication for a broken journey, missing artifact, private material,
unexplained regression or failed required check. Restore the last verified
revision if a published change blocks access or corrupts saved work.
Preserve local drafts and rerun the affected journeys before retrying.
