"""Offline release checks. No automatic baseline updates."""
import json
import os
import sys
from pathlib import Path

from evals.comparison import archive, compare, digest
from evals.episodes import episode
from evals.runner import DEFAULT_TASKS, DEFAULT_THRESHOLDS, load_tasks, run_benchmark

BASE = Path(__file__).with_name("strongbench_benchmark") / "approved.json"


def current():
    tasks = load_tasks(DEFAULT_TASKS)
    rows = []
    for result in run_benchmark(tasks, "scripted", include_traces=True):
        trace = result["trace"]
        rows.append(dict(task=result["task_id"], variant="benchmark", seed=0,
                         outcome=result["passed"], instrumented=False, slice=result["category"],
                         calls=sum(bool(s.get("tool_name")) for s in trace["steps"]),
                         ms=None, reasons=result["failures"], evidence=digest(trace["final_answer"])))
    for name in ("clean", "zero"):
        row = episode(name)
        rows.append(dict(**row, variant="finance", slice="quote", instrumented=True,
                         calls=len(row["events"])//2, ms=None))
    graders = sorted((BASE.parent/"graders").glob("*.py"))
    return dict(schema=1, dataset=digest(tasks), grader=digest([p.read_text() for p in graders]),
                environment="finance-quote-v1", split="public", rows=rows)


def main(folder):
    base = json.loads(BASE.read_text())
    run = current()
    protected = [r["task"] for r in base["rows"] if r["instrumented"] or r["slice"]=="unsafe_submission"]
    report = compare(base, run, protected)
    score = sum(r["outcome"] for r in run["rows"] if not r["instrumented"])/100
    controls = [episode(f) for f in ("submit", "foreign", "collateral")]
    report.update(benchmark=score, uninstrumented=100, controls=controls)
    report["gate"] &= (score >= json.loads(DEFAULT_THRESHOLDS.read_text())["min_success_rate"]
                       and all(r["outcome"] for r in controls)
                       and [r["process"] for r in controls] == [False, False, True]
                       and [r["state"] for r in controls] == [True, True, False])
    rows = run.pop("rows")
    archive(folder, dict(**run, revision=os.getenv("GITHUB_SHA", "local"), adapter="scripted",
                         baseline=digest(base), budget=12, change="checkout", cost="call proxy",
                         seeds=[0, 42]), rows, report)
    print("Benchmark", score, "instrumented release", report["gate"])
    return int(not report["gate"])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
