from evals.diagnosis import cases, probe, reversal, STAGES


def test_pack():
    pack = list(cases())
    assert len({c["id"] for c, _ in pack}) == 38
    assert sum(a["origin"] == "weak-no-tool" for _, a in pack) == 19
    for case, key in pack:
        assert "hypothesis" not in case
        assert key["evidence"] and key["evidence"][-1] == len(case["events"])
    for label in STAGES:
        events = probe(label)
        assert events[:-1] == probe()[:len(events)-1]
        assert events[-1] != probe()[len(events)-1]


def test_judge_disagrees():
    r = reversal()
    assert r["judge_delta"] == 2 and r["oracle_delta"] == -1
    assert not r["recommend"]
    assert r["a"]["false_reject"] == 2 and r["b"]["false_accept"] == 1
