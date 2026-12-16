from copy import deepcopy
import pytest
from evals.comparison import compare


def test_pairing_and_overrides():
    base = dict(schema=1, dataset="a", grader="b", environment="c", split="dev",
                rows=[dict(task=i, seed=1, variant="a", slice="s", outcome=bool(i),
                           calls=1, instrumented=True, process=True, state=True) for i in range(2)])
    b = deepcopy(base)
    assert compare(base, b)["gate"]
    b["rows"][0].update(outcome=True, process=False)
    assert not compare(base, b)["gate"]
    b["rows"][0].pop("process")
    assert not compare(base, b)["gate"]
    b["rows"][0]["process"] = True
    b["rows"][1]["outcome"] = False
    assert not compare(base, b, protected=[1])["gate"]
    for invalid in [dict(b, grader="x"), dict(b, rows=b["rows"][:1]), dict(b, rows=b["rows"]*2)]:
        with pytest.raises(ValueError):
            compare(base, invalid)
