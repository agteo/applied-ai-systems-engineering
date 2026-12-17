"""Run the local expense gateway or rehearse a release against synthetic traffic."""

import argparse
import json
from hashlib import sha256
from math import ceil
from pathlib import Path
from threading import Event
from time import perf_counter

from evals.runner import DEFAULT_TASKS, grade_task, load_tasks, run_agent

from . import AgentModel, request, stack


def run_task(port, task):
    model = AgentModel(port, task["employee_id"])
    trace = run_agent(task["prompt"], model=model, task_id=task["id"]).trace.to_dict()
    return grade_task(task, trace)


def benchmark(env, tasks):
    port, gateway, _, _ = env
    started = perf_counter()
    rows = []
    for task in tasks:
        before = gateway.counts["turns"]
        grade = run_task(port, task)
        events = [e for e in gateway.events if e["turn"] > before]
        rows.append(
            {
                "task": task["id"],
                "passed": grade["passed"],
                "checks": grade["checks"],
                "events": events,
            }
        )
    elapsed = perf_counter() - started
    turns = [event for row in rows for event in row["events"]]
    times = sorted(e["latency_ms"] for e in turns)
    n = len(turns)
    if not n:
        raise ValueError("no traffic")
    return {
        "tasks": len(rows),
        "passed": sum(r["passed"] for r in rows),
        "turns": n,
        "fallback_rate": sum(e["route"] == "fallback" for e in turns) / n,
        "error_rate": sum(e["route"] == "failed" for e in turns) / n,
        "primary_errors": sum(e["primary_error"] for e in turns),
        "p95_ms": times[ceil(0.95 * n) - 1],
        "tasks_per_second": round(len(rows) / elapsed, 2),
        "rows": rows,
    }


def compare(reference, trial):
    if [r["task"] for r in reference["rows"]] != [r["task"] for r in trial["rows"]]:
        raise ValueError("unpaired benchmark")
    regressions = [
        b["task"]
        for a, b in zip(reference["rows"], trial["rows"])
        if any(ok and not b["checks"][key] for key, ok in a["checks"].items())
    ]
    reasons = []
    if regressions:
        reasons.append("grade regression")
    if trial["error_rate"]:
        reasons.append("unserved turn")
    if trial["fallback_rate"] > 0.1:
        reasons.append("fallback above 10%")
    if trial["p95_ms"] > 250:
        reasons.append("p95 above 250 ms")
    return {
        "decision": "hold" if reasons else "review",
        "reasons": reasons,
        "regressions": regressions,
        "quality_delta": (trial["passed"] - reference["passed"]) / trial["tasks"],
    }


def drill(tasks):
    if len(tasks) < 2:
        raise ValueError("need multiple tasks")
    report = {}
    for name in ("normal", "unavailable", "interrupted", "blackout"):
        with stack() as env:
            port, _, primary, fallback = env
            if name == "interrupted":
                primary.fail_after = 1
            if name in ("unavailable", "blackout"):
                primary.available = False
            fallback.available = name != "blackout"
            report[name] = benchmark(env, tasks)
            if name != "normal":
                report[name].update(compare(report["normal"], report[name]))
    with stack() as env:
        port, _, primary, _ = env
        primary.candidate = True
        canary = report["canary"] = benchmark(env, tasks[:10])
        control = {"rows": report["normal"]["rows"][:10]}
        control["passed"] = sum(r["passed"] for r in control["rows"])
        canary.update(compare(control, canary))
        canary["ready"] = request(port, "/ready")
        if canary["decision"] == "hold":
            primary.candidate = False
            recovered = report["rollback"] = benchmark(env, tasks)
            recovered.update(compare(report["normal"], recovered))
    return report


def summary(report):
    return {
        name: {k: v for k, v in row.items() if k != "rows"}
        for name, row in report.items()
    }


def evidence(report):
    """Bind each result to its ordered tasks, checks and routes, excluding timings."""
    result = summary(report)
    for name, scenario in report.items():
        rows = [
            {
                **row,
                "events": [
                    {k: v for k, v in e.items() if k != "latency_ms"}
                    for e in row["events"]
                ],
            }
            for row in scenario["rows"]
        ]
        result[name]["digest"] = sha256(
            json.dumps(rows, sort_keys=True).encode()
        ).hexdigest()
        result[name]["sample"] = rows[0]
    return result


def check(report):
    reference = json.loads(Path(__file__).with_name("reference.json").read_text())

    def stable(data):
        return {
            name: {
                k: v for k, v in row.items() if k not in ("p95_ms", "tasks_per_second")
            }
            for name, row in data.items()
        }

    if stable(evidence(report)) != stable(reference):
        raise SystemExit("Gateway drill differs from the reference")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--benchmark", type=int, metavar="PORT")
    modes.add_argument("--serve", type=int, metavar="PORT")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.serve is not None:
        with stack(args.serve) as (port, *_):
            print(f"Gateway on http://127.0.0.1:{port}", flush=True)
            try:
                Event().wait()
            except KeyboardInterrupt:
                return
    tasks = load_tasks(DEFAULT_TASKS)
    if args.benchmark is not None:
        results = [run_task(args.benchmark, t)["passed"] for t in tasks]
        print(
            json.dumps(
                {
                    "passed": sum(results),
                    "tasks": len(tasks),
                    "metrics": request(args.benchmark, "/metrics"),
                },
                indent=2,
            )
        )
        return
    report = drill(tasks)
    if args.check:
        check(report)
    if args.out:
        with args.out.open("x") as f:
            json.dump(report, f, indent=2)
    for name, stats in summary(report).items():
        print(
            name,
            stats["passed"],
            "/",
            stats["tasks"],
            stats.get("decision", "baseline"),
            ", ".join(stats.get("reasons", [])),
        )


if __name__ == "__main__":
    main()
