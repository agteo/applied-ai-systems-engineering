import pytest
from evals.practical.rehearse import audit, tasks


def test_rehearsal_controls():
    form = list(tasks(888,8))
    assert audit(form)["passes"] == dict(starter=20, reference=40, refuse=4, shortcut=0)
    with pytest.raises(ValueError):
        audit(form[:-1]+form[:1])
