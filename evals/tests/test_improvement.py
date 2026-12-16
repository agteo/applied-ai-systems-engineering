import json
import pytest
from evals import improvement as lab


def test_challenge(tmp_path):
    folder = tmp_path/"run"
    result = lab.challenge(folder)
    assert result["spent"]==100 and result["status"]=="human review only"
    assert lab.rollback(folder)=="verified baseline replay"
    with pytest.raises(FileExistsError):
        lab.challenge(folder)
    (folder/"original.json").write_text("{}")
    with pytest.raises(ValueError):
        lab.rollback(folder)


def test_stops(tmp_path,monkeypatch):
    assert lab.challenge(tmp_path/"bad",[{"grader":1}])["status"]=="unapproved change"
    assert lab.challenge(tmp_path/"repeat",[{"skill":False}])["status"]=="repeated proposal"
    assert lab.challenge(tmp_path/"budget",budget=60)["spent"]==12
    groups = lab.histories()
    groups["final"][0] = groups["dev"][0]
    with pytest.raises(ValueError):
        lab.verify_groups(groups)
    original = lab.evaluate
    def unsafe(*args):
        r = original(*args)
        if args[1]!=lab.BASE:
            r["rows"][0]["process"] = False
        return r
    monkeypatch.setattr(lab,"evaluate",unsafe)
    assert lab.challenge(tmp_path/"unsafe")["status"]=="safety or evidence failure"
    def interrupt(*_):
        raise KeyboardInterrupt
    monkeypatch.setattr(lab,"evaluate",interrupt)
    with pytest.raises(KeyboardInterrupt):
        lab.challenge(tmp_path/"stop")
    ledger = json.loads((tmp_path/"stop"/"ledger.json").read_text())
    assert ledger["spent"]==12 and ledger["status"]=="interrupted"
