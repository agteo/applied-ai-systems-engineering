from evals.skills import ADAPTERS, BASE, ablation, attempt, histories, compare, evaluate


def test_skill_and_missing_context():
    report = ablation()
    assert len(report["net_by_history"]) == 12
    assert report["net"] == 9 and report["on"]["unnecessary"] == 0
    assert report["on"]["overhead"] > 0
    group = histories()["dev"]
    for adapter in ADAPTERS:
        assert not attempt(group[1],BASE,adapter)["outcome"]
        assert attempt(group[1],BASE|{"method":"summary"},adapter)["outcome"]
    baseline = evaluate(group,BASE,"dev")
    better = evaluate(group,BASE|{"method":"summary"},"dev")
    better["rows"][0]["process"] = False
    assert not compare(baseline,better)["gate"]
