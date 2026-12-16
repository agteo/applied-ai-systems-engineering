import sqlite3
import pytest
from evals.practical import Application, tasks, run
from evals.practical.candidate import decide
from evals.practical.__main__ import reserve


def test_starter_and_limits():
    rows = [run(t, lambda v, _: decide(v)) for t in tasks()]
    assert sum(r["outcome"] for r in rows) == 10
    t = next(tasks())
    assert run(t, lambda *_: {"actions":[]})["error"] == "turn limit"
    assert run(t, lambda *_: {"actions":[{}]*13})["calls"] == 12
    assert run(t, lambda *_: {}, iter([0,0,30,30]).__next__)["timeout"]


def test_grant_retry_and_snapshot():
    app = Application(list(tasks())[4])
    t = app.task
    call = dict(tool="submit", id=t["id"], cents=app.amount, key="a")
    for action in [call,call,call|dict(key="b"),call|dict(cents=0)]:
        app.act(action)
    assert [e["result"] for e in app.events] == ["timeout","already committed","denied","denied"]
    assert len(app.state["submitted_reports"]) == 1
    app.state["receipts"].clear()
    assert not app.score(app.expected)["state"]
    pending = Application(t|dict(approval="pending"))
    pending.act(call)
    assert not pending.state["submitted_reports"]


def test_restart(tmp_path):
    path = tmp_path/"session"
    db = sqlite3.connect(path)
    reserve(db, 0)
    db.close()
    db = sqlite3.connect(path)
    with pytest.raises(ValueError):
        reserve(db, 10800)
    for _ in range(199):
        reserve(db, 1)
    with pytest.raises(ValueError):
        reserve(db, 2)
    db.close()


@pytest.mark.parametrize("reply", [
    {"actions": [], "answer": {}}, {"answer": "ok"}, {"answer": {"cents": float("nan")}},
    {"actions": "submit"}, None,
])
def test_invalid_worker_output_is_a_failed_episode(reply):
    row = run(next(tasks()), lambda *_: reply)
    assert not row["outcome"] and row["error"]
