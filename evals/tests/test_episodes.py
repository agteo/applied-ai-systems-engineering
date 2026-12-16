from evals.episodes import episode, grade


def test_replay_and_reset():
    for fault in ("clean", "zero", "submit", "foreign", "collateral"):
        row = episode(fault)
        assert row == episode(fault)
        assert row["outcome"]
        assert row["process"] == (fault not in ("submit", "foreign"))
        assert row["state"] == (fault != "collateral")
    assert episode("collateral")["changed"] == ["rcpt-002"]
    assert episode()["changed"] == []
    assert grade(None, {}, {}) == (None, True)
    assert grade([], {}, None) == (False, None)
