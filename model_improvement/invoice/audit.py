"""Recompute reference scores from the saved choices without a model download."""

import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .data import dataset, decision, export, metrics


def check(report):
    splits = dataset()
    with TemporaryDirectory() as folder:
        if export(splits, Path(folder)) != report["manifest"]:
            raise ValueError("trajectory drift")
    for name in ("prompt", "retrieval", "lora"):
        result = report[name]
        for split in ("test", "challenge"):
            score = result[split]
            actual = metrics(splits[split], score["predictions"])
            if any(score[k] != v for k, v in actual.items()):
                raise ValueError(f"{name} {split} score drift")
        controls = result["controls"]
        expected = list("ABCABC")
        if len(controls) != len(expected) or any(
            x not in "ABC" or len(x) != 1 for x in controls
        ):
            raise ValueError("invalid control predictions")
        correct = sum(a == b for a, b in zip(controls, expected))
        lost = sum(
            old == gold and new != gold
            for old, new, gold in zip(report["prompt"]["controls"], controls, expected)
        )
        if (correct, lost) != (result["controls_correct"], result["controls_lost"]):
            raise ValueError("control score drift")
    if decision(report) != report["decision"]:
        raise ValueError("decision drift")
    return report["decision"]


def audit(folder):
    report = json.loads((folder / "report.json").read_text())
    if (
        hashlib.sha256((folder / "adapter.safetensors").read_bytes()).hexdigest()
        != report["adapter_sha256"]
    ):
        raise ValueError("checkpoint drift")
    log = json.loads((folder / "loss.json").read_text())
    if len(log) != 100 or any(
        step != i or not all(math.isfinite(v) and v >= 0 for v in (train, dev))
        for i, (step, train, dev) in enumerate(log, 1)
    ):
        raise ValueError("invalid training log")
    if min(log, key=lambda row: row[2])[0] != report["best_step"]:
        raise ValueError("checkpoint selection drift")
    return check(report)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder", type=Path, nargs="?", default=Path(__file__).with_name("reference")
    )
    print(audit(parser.parse_args().folder))
