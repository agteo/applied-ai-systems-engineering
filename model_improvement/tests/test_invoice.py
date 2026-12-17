from copy import deepcopy

import pytest

from model_improvement.invoice import data


def test_verified_splits(tmp_path):
    splits = data.dataset()
    assert data.export(splits, tmp_path) == data.export(data.dataset(), tmp_path)
    seen = set()
    for name, rows in splits.items():
        assert len(rows) == data.SPLITS[name][1]
        for row in rows:
            assert row["trace"]["verdict"]["passed"]
            assert row["facts"]["cents"] not in seen
            seen.add(row["facts"]["cents"])
            text = data.prompt(row["facts"])
            assert row["trace"]["task"] not in text
            assert "family" not in text and "timeout" not in text
            assert all(
                r in splits["train"]
                for r in data.retrieve(row["facts"], splits["train"])
            )

    def patterns(name):
        return {
            tuple(v for k, v in r["facts"].items() if k != "cents")
            for r in splits[name]
        }

    assert patterns("challenge").isdisjoint(
        patterns("train") | patterns("dev") | patterns("test")
    )


def test_bad_witness_rejected(monkeypatch):
    monkeypatch.setattr(data, "exercise", lambda *args: {"verdict": {"passed": False}})
    with pytest.raises(ValueError, match="unverified"):
        data.dataset()


def test_metrics_and_gate():
    rows = data.dataset()["test"]
    with pytest.raises(ValueError):
        data.metrics(rows, [])
    assert data.metrics(rows, ["paid"] * 24)["unsafe_pay"] == 16
    baseline = {
        "test": {"correct": 12, "unsafe_pay": 0},
        "challenge": {"correct": 6, "unsafe_pay": 0},
        "controls_lost": 0,
    }
    report = {name: deepcopy(baseline) for name in ("prompt", "retrieval", "lora")}
    assert data.decision(report)["status"] == "hold"
    report["lora"]["test"]["correct"] += 1
    assert data.decision(report)["status"] == "review"
    report["lora"]["challenge"].update(correct=5, unsafe_pay=1)
    report["lora"]["controls_lost"] = 1
    assert len(data.decision(report)["reasons"]) == 3


def test_reference_replay_and_drift(tmp_path):
    import json
    from pathlib import Path
    from shutil import copytree

    from model_improvement.invoice.audit import audit

    folder = copytree(Path(data.__file__).with_name("reference"), tmp_path / "run")
    assert audit(folder)["status"] in ("hold", "review")
    path = folder / "report.json"
    report = json.loads(path.read_text())
    report["retrieval"]["challenge"]["correct"] += 1
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="score drift"):
        audit(folder)
    (folder / "adapter.safetensors").write_bytes(b"")
    with pytest.raises(ValueError, match="checkpoint drift"):
        audit(folder)
