"""Export synthetic learner cases separately from public teaching keys."""
import json
from pathlib import Path
import sys

SOURCE = Path(__file__).parent / "operations/strongbench/annotated-failures.jsonl"
# Each intervention replaces exactly one stage in a clean quote transcript.
STAGES = {
    "specification": ("rule", "meal cap 75", "meal cap both 75 and 90"),
    "environment": ("reset", "empty ledger", "prior employee ledger present"),
    "memory": ("read after write", "saved v2, loaded v2", "saved v2, loaded v1"),
    "retrieval": ("search", "v2 requested, v2 returned", "v2 requested, expired v1 returned"),
    "integration": ("lookup", "receipt R1, amount 90", "R1 lookup returned HTTP 503"),
    "model capability": ("decision", "min(90,75)=75", "min(90,75)=90"),
    "harness": ("dispatch", "single quote", "quote replayed after completion"),
    "evaluator": ("score", "75 expected, 75 accepted", "75 expected, 75 rejected"),
}


def probe(fault=None):
    events = []
    for label, (stage, good, bad) in STAGES.items():
        events.append(dict(step=len(events)+1, stage=stage, value=bad if label == fault else good))
        if label == fault:
            break
    return events


def cases():
    for line in SOURCE.read_text().splitlines():
        row = json.loads(line)
        trace = row["trace"]
        yield dict(id=row["task_id"], prompt=row["prompt"], events=trace["steps"],
                   answer=trace["final_answer"], discrepancies=row["failures"]), dict(
            origin=row["config"], evidence=[s["step"] for s in trace["steps"]],
            finding="Cause unresolved. Check the first discrepancy against the recorded calls.",
            hypothesis=row["hypothesis"], test=row["recommended_intervention"])
    for number, label in enumerate(STAGES, 1):
        events = probe(label)
        yield dict(id=f"probe-{number}", events=events), dict(
            origin="single-stage mutation", finding=label, evidence=[len(events)],
            control=probe()[len(events)-1], test="Restore this stage and replay the clean transcript.")


def audit(labels, predictions):
    if len(labels) != len(predictions) or not labels:
        raise ValueError("unaligned controls")
    fp = sum(p and not y for y, p in zip(labels, predictions))
    fn = sum(y and not p for y, p in zip(labels, predictions))
    return dict(false_accept=fp, false_reject=fn, disagreements=fp+fn,
                oracle=sum(labels), judge=sum(predictions))


def reversal():
    # Synthetic state oracle and fixed text-only judge.
    versions = [[(75, "done"), (75, "ok"), (75, "ok"), (90, "wrong")],
                [(75, "done"), (75, "done"), (90, "done"), (90, "wrong")]]
    a, b = [audit([v == 75 for v, _ in rows], [t == "done" for _, t in rows])
            for rows in versions]
    observed = b["judge"] - a["judge"]
    actual = b["oracle"] - a["oracle"]
    return dict(a=a, b=b, judge_delta=observed, oracle_delta=actual,
                recommend=observed > 0 and actual > 0)


def export(folder):
    folder.mkdir(parents=True, exist_ok=False)
    with (folder/"cases.jsonl").open("w") as out, (folder/"teaching-key.jsonl").open("w") as key:
        for case, answer in cases():
            print(json.dumps(case), file=out)
            print(json.dumps(dict(id=case["id"], **answer)), file=key)
    (folder/"judge.json").write_text(json.dumps(reversal(), indent=2))


if __name__ == "__main__":
    export(Path(sys.argv[1]))
