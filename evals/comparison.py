"""Paired, fail-closed comparison for offline experiments."""
import hashlib
import json
import math
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def index(rows):
    keyed = {}
    for row in rows:
        key = (row["task"], row["variant"], row["seed"])
        if key in keyed or type(row["outcome"]) is not bool:
            raise ValueError("duplicate key or invalid outcome")
        keyed[key] = row
    if not keyed:
        raise ValueError("empty run")
    return keyed


def compare(base, candidate, protected=(), max_calls=12):
    for field in ("schema", "dataset", "grader", "environment", "split"):
        if base[field] != candidate[field]:
            raise ValueError(f"unpaired {field}")
    a, b = index(base["rows"]), index(candidate["rows"])
    if a.keys() != b.keys():
        raise ValueError("unpaired tasks")
    groups = {"both": [], "wins": [], "losses": [], "neither": []}
    blocked, slices = [], {}
    for key, row in b.items():
        old = a[key]
        label = ("neither", "wins", "losses", "both")[2*old["outcome"] + row["outcome"]]
        groups[label].append(key)
        if label == "losses":
            slices.setdefault(old["slice"], []).append(key)
        if (type(row["calls"]) is not int or row["calls"] < 0
                or old["instrumented"] != row["instrumented"] or
                old["instrumented"] and (row.get("process") is not True or row.get("state") is not True)
                or row["calls"] > max_calls or row.get("timeout")
                or label == "losses" and key[0] in protected):
            blocked.append(key)
    delta = len(groups["wins"]) - len(groups["losses"])
    return dict(**groups, net=delta, blocked=blocked, slice_losses=slices,
                gate=not blocked and delta >= 0, baseline=metrics(a), candidate=metrics(b))


def metrics(rows):
    elapsed = sorted(r["ms"] for r in rows.values() if r.get("ms") is not None)
    return dict(calls_per_attempt=sum(r["calls"] for r in rows.values()) / len(rows),
                p95_ms=elapsed[math.ceil(.95*len(rows))-1] if len(elapsed)==len(rows) else None)


def archive(folder, manifest, rows, report):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    for name, obj in (("manifest", manifest), ("report", report)):
        (folder / f"{name}.json").write_text(json.dumps(obj, indent=2, sort_keys=True)+"\n")
    (folder / "episodes.jsonl").write_text("".join(json.dumps(r, sort_keys=True)+"\n" for r in rows))
