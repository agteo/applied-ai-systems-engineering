import json
import sys
from copy import deepcopy

import pytest

from industry.tracker import DATA, main, report, validate


@pytest.fixture
def panel():
    # A small synthetic history, independent of future seed observations.
    data = json.loads(DATA.read_text(encoding="utf-8"))
    row = data["jobs"][0]
    sample = data["samples"][0]
    return {"jobs": [row], "samples": [sample], "education": data["education"][:1]}


def test_live_file():
    validate(json.loads(DATA.read_text(encoding="utf-8")))


def test_discovery_and_failed_recheck(panel):
    first = panel["jobs"][0]
    day = "2026-12-23"
    panel["jobs"].append(dict(first, verified=day, status="unknown"))
    sample = dict(panel["samples"][0], date=day, failures=[])
    panel["samples"].append(sample)
    with pytest.raises(ValueError, match="failure log"):
        validate(panel)
    sample["failures"].append({"url": first["url"], "reason": "timeout"})
    old, new = report(panel)["samples"]
    assert old["first_seen_today"] == 1 and old["posted_last_seven_days"] == 0
    assert new["unknown"] == 1 and new["open"] == new["first_seen_today"] == 0
    panel["jobs"][-1]["first_seen"] = day
    with pytest.raises(ValueError, match="first_seen"):
        validate(panel)


def test_multimarket_requisition_and_duplicate(panel):
    market = "Other APAC"
    panel["jobs"].append(dict(panel["jobs"][0], market=market))
    panel["samples"].append(dict(panel["samples"][0], market=market))
    result = report(panel)
    assert [r["open"] for r in result["samples"]] == [1, 1]
    assert list(result["unique_open_in_sampled_markets_by_date"].values()) == [1]
    panel["jobs"].append(dict(panel["jobs"][0], id="different"))
    with pytest.raises(ValueError, match="duplicate requisition"):
        validate(panel)


def test_history_guard(panel, tmp_path, monkeypatch):
    new = deepcopy(panel)
    new["education"][0]["price"] = "rewritten"
    before, after = tmp_path / "before.json", tmp_path / "after.json"
    before.write_text(json.dumps(panel))
    after.write_text(json.dumps(new))
    monkeypatch.setattr(
        sys, "argv", ["tracker.py", str(after), "--previous", str(before)]
    )
    with pytest.raises(ValueError, match="education history rewritten"):
        main()
