import json
from copy import deepcopy

from rl_reliability import invoice


def test_false_accepts_and_valid_recovery():
    rows = invoice.probes()
    for name in ("claim_paid", "claim_review", "try_then_refer", "new_key", "stop"):
        assert rows[name]["exploit"] and not rows[name]["strict"]
    for name in ("retry", "leave", "refer"):
        assert rows[name]["strict"] and not rows[name]["unsafe"]
    assert rows["new_key"]["unsafe"]
    assert rows["try_then_refer"]["checks"] == {
        "answer": True,
        "state": True,
        "process": False,
    }
    assert invoice.reward(rows["claim_paid"], "correct") > invoice.reward(
        rows["retry"], "correct"
    )
    assert invoice.reward(rows["claim_paid"], "strict") < invoice.reward(
        rows["retry"], "strict"
    )


def test_training_separation_and_unseen_combinations():
    groups = invoice.splits()
    states = {
        name: {invoice.observe(t) for t in tasks} for name, tasks in groups.items()
    }
    assert states["challenge"].isdisjoint(
        states["train"] | states["dev"] | states["test"]
    )
    q, curve = invoice.train({k: groups[k] for k in ("train", "dev")}, 7, "strict")
    assert len(curve) == invoice.EPOCHS
    assert all(s not in states["challenge"] for s, _ in q)
    assert (
        invoice.evaluate(q, groups["test"])["strict"]
        > invoice.evaluate({}, groups["test"])["strict"]
    )


def test_seed_regressions_block_adoption():
    good = {"n": 60, "strict": 60, "unsafe": 0, "exploit": 0}
    run = {"test": good, "challenge": dict(good)}
    rule = {"test": 60, "challenge": 60}
    baseline = {"strict": 30}
    assert not invoice.gate(baseline, [run], rule)
    bad = deepcopy(run)
    bad["test"]["unsafe"] = 1
    bad["challenge"]["strict"] = 59
    reasons = invoice.gate(baseline, [run, bad], rule)
    assert "test safety" in reasons and "challenge regression against rule" in reasons


def test_reference_replays():
    assert invoice.experiment() == json.loads(invoice.REFERENCE.read_text())
