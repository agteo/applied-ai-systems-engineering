"""Local practice supervisor. Only run trusted submissions on this machine."""
import argparse
import json
from pathlib import Path
import sqlite3
import time

from evals.comparison import archive, compare, digest
from . import Application, ROOT, process, run, tasks
from .development import grade


def reserve(db, now):
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS attempts(start REAL)")
        count, start = db.execute("SELECT count(*),min(start) FROM attempts").fetchone()
        if count >= 200 or (count and now-start >= 10800):
            raise ValueError("practice budget exhausted")
        db.execute("INSERT INTO attempts VALUES (?)", (now,))
        return min(30, 10800 - (now-start if count else 0))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["baseline","evaluate","export"])
    p.add_argument("folder", type=Path)
    p.add_argument("--candidate", type=Path, default=ROOT/"candidate.py")
    args = p.parse_args()
    folder = args.folder
    folder.mkdir(exist_ok=True, parents=True)
    baseline = folder/"baseline.json"
    data = list(tasks())
    if args.action == "export":
        saved = json.loads((folder/"latest.json").read_text())
        a = json.loads(baseline.read_text())
        b = saved["run"]
        if digest(b)[:16] != saved["id"] or digest(a) != saved["baseline"]:
            raise ValueError("saved run drift")
        report = compare(a, b)
        if digest(report) != saved["decision"]:
            raise ValueError("decision drift")
        archive(folder/("export-"+saved["id"]), {k:v for k,v in b.items() if k!="rows"} |
                dict(baseline=digest(a), decision=saved["decision"]), b["rows"], report)
        return
    if (args.action=="baseline") == baseline.exists():
        p.error("use baseline once before evaluate")
    source = ROOT/"candidate.py" if args.action=="baseline" else args.candidate
    code = source.read_bytes()
    version = digest(code.hex())
    patch = folder/(version+".py")
    patch.write_bytes(code)
    db = sqlite3.connect(folder/"budget.sqlite")
    worker = process(patch)
    rows = []
    for task in data:
        limit = reserve(db, time.time())
        result = run(task, worker, limit=limit)
        rows.append(result)
    db.close()
    current = dict(schema=1, environment="practice-v1", dataset=digest(data),
                   grader=digest((ROOT/"__init__.py").read_text()), split="development",
                   adapter=version, rows=rows)
    if args.action=="baseline":
        baseline.write_text(json.dumps(current))
    a = json.loads(baseline.read_text())
    report = compare(a, current)
    trial = digest(current)[:16]
    payload = json.dumps(dict(id=trial, run=current, baseline=digest(a), decision=digest(report)))
    (folder/(trial+".json")).write_text(payload)
    (folder/"latest.json").write_text(payload)
    print("Trial", trial, "independent passes", sum(r["outcome"] for r in rows),
          "net", report["net"], "gate", report["gate"])
    for label, run_data in (("baseline",a), ("current",current)):
        print(label, "development passes", sum(grade(r,Application(t).expected)
                                               for r,t in zip(run_data["rows"],data)))


if __name__ == "__main__":
    main()
