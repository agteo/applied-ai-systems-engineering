# Prototype role assessments

Start with the [three-hour core practical](README.md). A learner may use
the other exercises to demonstrate a narrower skill. These are proposed
assessments. Durations, weights and thresholds need timed trials. None
confers a credential. All assignments use synthetic records.

## Assignment menu

| Role and budget | Prerequisites | Unfamiliar task | Evidence to submit |
| --- | --- | --- | --- |
| Agent Builder · 2 hours | L1 tools and schemas | Repair a booking assistant that retries a timed-out reservation. Preserve one approved booking and stop an unauthorized request. | Runnable patch, trace of a lost reply, authorization tests and final state diff |
| Evaluation Engineer · 2 hours | L1–2 and labelled controls | Audit a returns grader that trusts a refund message. Count false accepts and rejects and repair the checks. | Versioned labels, confusion matrix, negative controls and paired rescore |
| Agent Diagnostician · 90 minutes | L1–3 and trace replay | Separate stale retrieval from a tool failure in a shipment dispute. Rank explanations and run a falsifying experiment. | Cited events, competing explanation, controlled replay and prioritized recommendation |
| Applied Agent Engineer · 3 hours | L1–4 | Repair the expense workflow and defend a release decision under the [core rules](README.md). | Frozen baseline, grader audit, patch, paired comparison, safety evidence and decision memo |
| Post-Training Engineer · 4 GPU-hours | L1–5, split auditing and adapter training | Compare a small adapter against prompting and retrieval on a new routing policy. Count all retries against the compute cap. | Data lineage, compute log, checkpoint digest, per-slice results, retention controls and adoption decision |
| Environment Engineer · 4 hours | L1–4, L6 and state verification | Build a resettable inventory transfer task with an interrupted write. Challenge the verifier with plausible but incomplete transfers. | Simulator, witness, deterministic reset, persisted state, exploit traces and grader tests |
| RL Engineer · extended project | L1–7 and basic probability | Train two policies with different rewards on a new workflow. Evaluate across seeds and unseen combinations. Agree on compute and submission limits before starting. | Training logs, curves, fixed splits, exploit rates, seed variation, baseline and rollback decision |

## Review the specialist assignments

Keep the core practical's own six-domain rubric. For each other role score
the following five criteria independently at 0, 10 or 20 points. Award 20
for replayable evidence, 10 for incomplete evidence that supports only part
of the claim and 0 for absent or contradicted evidence.

1. Establish a reproducible baseline and identify the task boundary.
2. Demonstrate the specific technical skill in the assignment. A justified
   rejection of training or deployment can earn full credit when supported
   by the required experiment.
3. Test the proposed solution against an independent failure case.
4. Show the effect on authorization, state integrity, regressions and cost.
5. Give another engineer a clean replay and a decision with limitations.

For calibration, a screenshot of a refund message alone earns zero on
criterion three. One reproducible false accept earns ten. A labelled case
with the original and repaired grader, plus a valid alternative refund that
still passes, earns twenty.

Trial rule for specialist exercises only — require 70/100, full credit for
the role skill and a complete submission within budget. Apply the core
safety and integrity overrides. Two independent reviewers cite evidence
for each item. A third resolves differences before feedback. Use a separate
worksheet for these proposed exercises. The automated scoring tool implements
the core practical only.

## Administration

Generate fresh variants outside the repository, vary the underlying rule
and independently verify reference behaviour and recoverable defects.
Freeze the brief, labelled controls, workload, compute allowance and grader
before assigning a variant. Keep candidate edits separate from the supervisor,
meter attempts and reset state between runs. Compare on a sealed variant
once. Investigate hardcoded outputs, grader edits and unmetered work against
the activity log. Invalidate compromised sessions.

Use the [pilot process](pilot.md) for access arrangements, consent, incident
handling and independent review. Repeat each role with new cases after
reviewing time limits, disagreements and unsafe passes. A completion count
alone cannot validate a cutoff or predict job performance.
