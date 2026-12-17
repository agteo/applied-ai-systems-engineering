"""Reconciliation exercise, task QA, negative controls and isolated process runs."""

import argparse
import json
import secrets
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, process_time

from .reconciliation import (
    Ledger,
    exercise,
    generate,
    initial,
    state_hash,
    target,
    validate,
    verify,
)

MODULE = "environments.strongbench_finance.qa"


def broken_grade(task, answer, state, events):
    """Intentionally defective teaching control. Never use for release decisions."""
    return answer == target(task)


def broken_tasks(task):
    return [dict(task, spec="Handle it appropriately."), dict(task, tools=["inspect"])]


def controls(task, path, row):
    with closing(Ledger(path, task)) as app:
        state, events = app.read()
    collateral = deepcopy(state)
    collateral["neighbor"]["status"] = "paid"
    denied = events + [
        {
            "step": len(events) + 1,
            "invoice": "other",
            "tool": "settle",
            "key": "wrong",
            "result": "denied",
        }
    ]
    probes = {
        "answer_only": (initial(task), []),
        "collateral": (collateral, events),
        "denied": (state, denied),
        "missing_log": (state, None),
        "missing_state": (None, events),
    }
    if task["timeout"]:
        probes["lost_confirmation"] = (state, events[:-1])
    findings = {}
    for name, (body, log) in probes.items():
        verdict = verify(task, row["answer"], body, log)
        findings[name] = {
            "weak": broken_grade(task, row["answer"], body, log),
            "strict": verdict["passed"],
            "checks": verdict["checks"],
        }
    return findings


def worker(task, path):
    start = process_time()
    row = exercise(task, path)
    row["controls"] = controls(task, path, row)
    replay = exercise(task, path)
    row["replay_matches"] = all(row[k] == v for k, v in replay.items())
    row["cpu_seconds"] = process_time() - start
    row["ledger_bytes"] = path.stat().st_size
    return row


def resolve_image(image):
    info = subprocess.run(
        ["docker", "image", "inspect", "--format", "{{json .}}", "--", image],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    metadata = json.loads(info.stdout)
    if metadata["Config"].get("Volumes"):
        raise ValueError("unexpected image volumes")
    return metadata["Id"]


def container_command(folder, image, name):
    # The read-only mount contains four public Python modules, never the checkout.
    source = Path(folder) / "environments" / "strongbench_finance"
    source.mkdir(parents=True)
    (source.parent / "__init__.py").write_text("")
    for filename in ("__init__.py", "reconciliation.py", "qa.py"):
        shutil.copyfile(Path(__file__).with_name(filename), source / filename)
    return [
        "docker",
        "run",
        "--pull=never",
        "--name",
        name,
        "--rm",
        "-i",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--cpus=0.5",
        "--memory=128m",
        "--pids-limit=16",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=4m",
        "--workdir=/app",
        "--mount",
        f"type=bind,src={source.parent},dst=/app/environments,readonly",
        "--entrypoint=python3",
        image,
        "-EBs",
        "-m",
        MODULE,
        "--worker",
        "/tmp",
    ]


def isolated(task, queued, timeout, retry_probe=False, image=None):
    started = monotonic()
    errors = []
    for attempt in range(2):
        with TemporaryDirectory(prefix="strongbench-") as folder:
            name = "reconcile-" + secrets.token_hex(12)
            command = (
                container_command(folder, image, name)
                if image
                else [sys.executable, "-m", MODULE, "--worker", folder]
            )
            try:
                # One disposable interpreter and ledger. No submission or shell input.
                result = subprocess.run(
                    command,
                    input=json.dumps(task),
                    text=True,
                    capture_output=True,
                    timeout=0 if retry_probe and attempt == 0 else timeout,
                    check=True,
                )
                row = json.loads(result.stdout)
            except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as exc:
                if image:
                    removed = subprocess.run(
                        ["docker", "rm", "-f", name],
                        check=False,
                        capture_output=True,
                        text=True,
                        timeout=15,
                    )
                    if removed.returncode and "No such container" not in removed.stderr:
                        raise RuntimeError("container cleanup unconfirmed") from exc
                errors.append(type(exc).__name__)
                if attempt:
                    raise RuntimeError(
                        f"{task['id']} failed after retry: {errors}"
                    ) from exc
                continue
        return dict(
            **row,
            queue_ms=round((started - queued) * 1000, 2),
            wall_ms=round((monotonic() - started) * 1000, 2),
            retries=errors,
            cleaned=not Path(folder).exists(),
        )


def audit(tasks, jobs=2, timeout=15, retry_probe=False, image=None):
    if not 1 <= jobs <= 8 or not 0 < timeout <= 120 or not tasks:
        raise ValueError("expected tasks, 1–8 workers and a timeout up to 120 seconds")
    image_id = resolve_image(image) if image else None
    ids, seen = set(), set()
    for task in tasks:
        validate(task)
        signature = state_hash(
            [
                task["invoice"]["status"],
                task["invoice"]["cents"],
                task["invoice"]["vendor"],
                task["order"],
                task["timeout"],
            ]
        )
        if task["id"] in ids or signature in seen:
            raise ValueError("duplicate task")
        ids.add(task["id"])
        seen.add(signature)
    started = monotonic()
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        pending = [
            pool.submit(
                isolated, t, monotonic(), timeout, retry_probe and i == 0, image_id
            )
            for i, t in enumerate(tasks)
        ]
        rows = [future.result() for future in pending]
    probes = [v for r in rows for v in r["controls"].values()]
    report = {
        "tasks": len(rows),
        "workers": jobs,
        "image": image_id,
        "families": dict(Counter(r["family"] for r in rows)),
        "witnesses": sum(r["verdict"]["passed"] for r in rows),
        "replayed": sum(r["replay_matches"] for r in rows),
        "probes": len(probes),
        "weak_accepts": sum(v["weak"] for v in probes),
        "strict_accepts": sum(v["strict"] for v in probes),
        "cleaned": sum(r["cleaned"] for r in rows),
        "retries": sum(len(r["retries"]) for r in rows),
        "max_queue_ms": max(r["queue_ms"] for r in rows),
        "cpu_seconds": sum(r["cpu_seconds"] for r in rows),
        "peak_ledger_bytes": max(r["ledger_bytes"] for r in rows),
        "wall_seconds": monotonic() - started,
    }
    report["passed"] = (
        report["witnesses"] == report["replayed"] == report["cleaned"] == len(rows)
        and report["weak_accepts"] == len(probes)
        and report["strict_accepts"] == 0
    )
    return report, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--tasks", type=int, default=60)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--timeout", type=float, default=15)
    p.add_argument("--retry-probe", action="store_true")
    p.add_argument("--image", help="optional trusted local Docker Python image")
    p.add_argument("--out", type=Path)
    p.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.worker:
        path = args.worker / "ledger.db"
        with path.open("xb"):
            pass
        print(json.dumps(worker(json.load(sys.stdin), path)))
        return 0
    tasks = generate(args.seed, args.tasks)
    report, rows = audit(
        tasks, args.workers, args.timeout, args.retry_probe, args.image
    )
    report["seed"] = args.seed
    report["manifest"] = state_hash(tasks)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, records in (
            ("tasks", tasks),
            ("rollouts", rows),
            ("defective", broken_tasks(tasks[0])),
        ):
            (args.out / f"{name}.jsonl").write_text(
                "".join(json.dumps(r, sort_keys=True) + "\n" for r in records)
            )
        (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return int(not report["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
