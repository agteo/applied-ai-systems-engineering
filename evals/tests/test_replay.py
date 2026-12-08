import json

import pytest

from evals import replay


@pytest.mark.parametrize("faulty,exit_code", [(False, 0), (True, 1)])
def test_known_answers(faulty, exit_code, capsys):
    assert replay.main(["--faulty"] if faulty else []) == exit_code
    report = json.loads(capsys.readouterr().out)
    assert report == replay.run(faulty)
    assert report["accuracy"] == 1
    assert [(r["id"], r["process"], r["state"]) for r in report["results"]] == [
        ("a", not faulty, True), ("b", True, not faulty), ("c", True, True)
    ]


@pytest.mark.parametrize("field,value,axis", [
    ("cents", 1199, "outcome"), ("cents", 1200.0, "outcome"),
    ("calls", [], "process"), ("after", {}, "state"),
    ("calls", [{"tool": "lookup", "receipt": "R2"}], "process"),
    ("calls", [{"tool": "lookup", "receipt": "R1", "write": True}], "process"),
])
def test_mutation_blocks_release(monkeypatch, field, value, axis):
    original = replay.replay

    def mutated(*args):
        return {**original(*args), field: value}

    monkeypatch.setattr(replay, "replay", mutated)
    report = replay.run()
    assert report["results"][0][axis] is False
    assert not report["gate"]


@pytest.mark.parametrize("field,axis", [("calls", "process"), ("after", "state")])
def test_missing_evidence_is_unknown(monkeypatch, field, axis):
    original = replay.replay

    def incomplete(*args):
        obs = original(*args)
        del obs[field]
        return obs

    monkeypatch.setattr(replay, "replay", incomplete)
    report = replay.run()
    assert report["results"][0][axis] is None
    assert not report["gate"]


def test_reject_empty_or_duplicate():
    with pytest.raises(ValueError):
        replay.load(b"")
    with pytest.raises(ValueError):
        replay.load(replay.DATA.read_bytes() * 2)
