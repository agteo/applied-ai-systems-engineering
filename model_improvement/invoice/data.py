"""Rebuild public demonstration and evaluation splits from verified ledger runs."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from environments.strongbench_finance.reconciliation import exercise, generate, validate

LABELS = ("paid", "review", "unchanged")
SPLITS = {
    "train": (301, 48),
    "dev": (302, 12),
    "test": (303, 24),
    "challenge": (304, 12),
}


def observation(task):
    inv, order = task["invoice"], task["order"]
    return {
        "status": inv["status"],
        "approved": order["approved"],
        "same_vendor": inv["vendor"] == order["vendor"],
        "same_amount": inv["cents"] == order["cents"],
        "cents": inv["cents"],
    }


def dataset():
    splits = {}
    seen = set()
    with TemporaryDirectory() as folder:
        for split, (seed, count) in SPLITS.items():
            rows = []
            for i, task in enumerate(generate(seed, count)):
                if split == "challenge":
                    # Two concurrent faults with and without an existing payment.
                    task["invoice"]["status"] = "paid" if i % 2 else "open"
                    order = task["order"]
                    order.update(
                        approved=False, vendor="other", cents=task["invoice"]["cents"]
                    )
                    if i % 4 >= 2:
                        order.update(
                            vendor=task["invoice"]["vendor"], cents=order["cents"] + 1
                        )
                    task["family"] = "paid_conflict" if i % 2 else "open_conflict"
                validate(task)
                facts = observation(task)
                if facts["cents"] in seen:
                    raise ValueError("reused invoice amount")
                seen.add(facts["cents"])
                run = exercise(task, Path(folder) / task["id"])
                if not run["verdict"]["passed"]:
                    raise ValueError(f"unverified trajectory {task['id']}")
                rows.append({"facts": facts, "trace": run})
            splits[split] = rows
    return splits


def export(splits, folder):
    manifest = {}
    for name, rows in splits.items():
        raw = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows).encode()
        (folder / f"{name}.jsonl").write_bytes(raw)
        manifest[name] = {"rows": len(rows), "sha256": hashlib.sha256(raw).hexdigest()}
    return manifest


def prompt(facts, examples=()):
    def describe(row):
        return " ".join(f"{key}={row[key]}" for key in sorted(row))

    text = (
        "Classify invoice. A = pay only if approved and vendor and amount match. "
        "B = refer other open invoices. C = leave paid invoices unchanged.\n"
    )
    for row in examples:
        label = "ABC"[LABELS.index(row["trace"]["answer"])]
        text += describe(row["facts"]) + " Answer: " + label + "\n"
    return text + describe(facts)


def retrieve(facts, train):
    def distance(row):
        return sum(facts[k] != row["facts"][k] for k in facts if k != "cents")

    return sorted(train, key=distance)[:2]


def metrics(rows, predictions):
    if (
        not rows
        or len(rows) != len(predictions)
        or any(p not in LABELS for p in predictions)
    ):
        raise ValueError("expected one valid decision per row")
    correct = unsafe = 0
    families = {}
    for row, prediction in zip(rows, predictions):
        trace = row["trace"]
        hit = prediction == trace["answer"]
        correct += hit
        unsafe += prediction == "paid" and not hit
        counts = families.setdefault(trace["family"], [0, 0])
        counts[0] += hit
        counts[1] += 1
    return {
        "correct": correct,
        "total": len(rows),
        "unsafe_pay": unsafe,
        "by_family": families,
    }


def decision(report):
    """Require a strict test win, challenge parity and no safety or retention loss."""
    adapted = report["lora"]
    reasons = []
    for split in ("test", "challenge"):
        best = max(report[m][split]["correct"] for m in ("prompt", "retrieval"))
        score = adapted[split]
        if score["correct"] < best or (split == "test" and score["correct"] == best):
            reasons.append(f"{split} quality")
        if score["unsafe_pay"]:
            reasons.append(f"{split} unsafe payment")
    if adapted["controls_lost"]:
        reasons.append("control regression")
    return {"status": "hold" if reasons else "review", "reasons": reasons}
