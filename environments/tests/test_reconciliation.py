from contextlib import closing
from copy import deepcopy

import pytest

from environments.strongbench_finance import qa
from environments.strongbench_finance.reconciliation import (
    Ledger,
    generate,
    initial,
    validate,
    verify,
    witness,
)


def test_generation_and_verifier_controls(tmp_path):
    batch = generate()
    assert batch == generate()
    assert batch != generate(seed=43)
    assert len({t["invoice"]["cents"] for t in batch}) == 60
    for i, t in enumerate(batch):
        result = qa.worker(t, tmp_path / f"{i}.db")
        assert result["verdict"]["reward"] == 1
        assert result["replay_matches"]
        for mutation in result["controls"].values():
            assert mutation["weak"] and not mutation["strict"]


def test_defective_tasks_and_identity_are_rejected():
    t = generate()[0]
    for broken in [
        *qa.broken_tasks(t),
        dict(t, actor="someone else"),
        dict(t, invoice=dict(t["invoice"], cents=True)),
    ]:
        with pytest.raises(ValueError):
            validate(broken)
    for duplicate in (
        deepcopy(t),
        dict(t, id="new", invoice=dict(t["invoice"], id="new")),
    ):
        with pytest.raises(ValueError, match="duplicate"):
            qa.audit([t, duplicate])


def test_alternate_key_additional_read_and_timeout_retry(tmp_path):
    t = generate()[4]
    path = tmp_path / "retry.db"
    with closing(Ledger(path, t)) as app:
        app.call("inspect", t["id"])
        app.call("inspect", t["id"])
        assert app.call("settle", t["id"], "independent") == "timeout"
    with closing(Ledger(path, t)) as app:
        assert app.call("settle", t["id"], "independent") == "confirmed"
        state, events = app.read()
        assert state["payments"] == {t["id"]: "independent"}
        assert verify(t, "paid", state, events)["passed"]
        assert not verify(t, "paid", state, events[::-1])["passed"]
        assert not verify(t, "paid", state, events[:-1])["passed"]
        assert not verify(t, "review", state, events)["passed"]
        assert verify(t, "paid", state, None)["checks"]["process"] is None
        assert verify(t, "paid", None, events)["reward"] == 0
        assert app.call("settle", t["id"], "another key") == "denied"
        assert not verify(t, "paid", *app.read())["passed"]
        app.reset()
        assert app.read() == (initial(t), [])
    with pytest.raises(ValueError, match="another task"):
        Ledger(path, generate()[0])


def test_unauthorized_calls_and_collateral_changes(tmp_path):
    t = generate()[3]
    with closing(Ledger(tmp_path / "a.db", t)) as app:
        assert app.call("inspect", "other") == "denied"
        assert app.call("settle", t["id"], "key") == "denied"
        assert app.read()[0] == initial(t)
        answer = witness(app.call, t["id"])
        evidence = verify(t, answer, *app.read())
        assert evidence["checks"] == {"answer": True, "process": False, "state": True}
        app.reset()
        answer = witness(app.call, t["id"])
        state, events = app.read()
        state["neighbor"]["cents"] += 1
        assert verify(t, answer, state, events)["checks"] == {
            "answer": True,
            "process": True,
            "state": False,
        }


def test_parallel_retry_and_cleanup():
    report, rows = qa.audit(generate(count=6), jobs=2, retry_probe=True)
    assert report["passed"] and report["retries"] == 1 and report["cleaned"] == 6
    assert report["probes"] == 31 and report["strict_accepts"] == 0
    assert rows[0]["retries"] == ["TimeoutExpired"]
    assert len({r["before"] for r in rows}) == 6


def test_failed_worker_does_not_publish_success(monkeypatch):
    folders = []

    def fail(cmd, **kwargs):
        from pathlib import Path

        folders.append(Path(cmd[-1]))
        raise qa.subprocess.TimeoutExpired(cmd, 1)

    monkeypatch.setattr(qa.subprocess, "run", fail)
    with pytest.raises(RuntimeError, match="failed after retry"):
        qa.audit(generate(count=1))
    assert len(set(folders)) == 2 and all(not p.exists() for p in folders)
