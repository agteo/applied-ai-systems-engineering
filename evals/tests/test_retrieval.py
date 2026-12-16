from evals.retrieval import histories, retrieve, experiment


def test_split_budget_refresh():
    groups = histories()
    assert list(map(len,groups.values())) == [12,8,12]
    assert len({h["user"] for group in groups.values() for h in group})==32
    h = histories()["dev"][0]
    cache = {}
    a = retrieve(h,1,"summary",2048,cache=cache,repeats=2)
    assert a["calls"]==2 and a["builds"]==3 and a["bytes"]<=2048
    assert all(d["owner"]==h["user"] and d["year"]==1 for d in a["items"])
    h["docs"][0]["cents"] += 1
    b = retrieve(h,1,"summary",2048,cache=cache)
    assert b["builds"]==1 and b["items"][0]["cents"]==a["items"][0]["cents"]+1
    for method in ("lexical","bm25"):
        assert experiment(groups["dev"],method,2048)["correct"] < 24
        assert experiment(groups["dev"],method,8192)["correct"] == 24
