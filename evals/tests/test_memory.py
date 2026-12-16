import pytest
from evals.memory import Memory, STAGES, diagnose, probe


def test_stages():
    for fault in ("clean", *STAGES[1:]):
        assert diagnose(probe(fault)) == fault
    assert diagnose({"source":2}) == "unknown"


def test_scope_and_revocation(tmp_path):
    m = Memory(tmp_path/"memory")
    m.save("a","x","private","s",1,1,3)
    assert m.read("a","x",1)["value"] == "private"
    assert m.read("a","x",3) is None
    tool = m.tools("b")["recall"]
    assert tool("x",1) is None
    with pytest.raises(TypeError):
        tool("x",1,employee="a")
    m.forget("a","x")
    assert m.read("a","x",1) is None
    m.close()
