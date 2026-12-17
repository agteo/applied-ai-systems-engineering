import json
from copy import deepcopy

import pytest

from evals.runner import DEFAULT_TASKS, load_tasks
from model_improvement.gateway import (
    AgentModel,
    InvalidRequest,
    Unavailable,
    request,
    stack,
)
from model_improvement.gateway.__main__ import compare, drill


def test_circuit_recovery_and_telemetry():
    with stack() as (port, gateway, primary, fallback):
        model = AgentModel(port, "private-id")
        messages = [{"role": "user", "content": "private expense"}]
        primary.available = False
        assert request(port, "/ready") == {"primary": False, "fallback": True}
        assert model(messages).tool_calls
        primary.available = True
        for _ in range(5):
            model(messages)
        assert [e["route"] for e in gateway.events] == ["fallback"] * 5 + ["primary"]
        metrics = request(port, "/metrics")
        assert metrics["primary_errors"] == 1 and metrics["bypasses"] == 4
        assert metrics["fallback_rate"] == 5 / 6
        assert "private" not in json.dumps([metrics, list(gateway.events)])
        fallback.available = primary.available = False
        assert request(port, "/health")["alive"]
        with pytest.raises(Unavailable):
            request(port, "/ready")
        with pytest.raises(Unavailable):
            model(messages)
        assert request(port, "/metrics")["failed"] == 1


def test_bad_traffic_does_not_trigger_failover():
    with stack() as (port, _, primary, fallback):
        model = AgentModel(port, "employee")
        with pytest.raises(InvalidRequest):
            model([{"role": "tool", "content": "x"}])
        with pytest.raises(InvalidRequest):
            request(port, "/agent", {"alias": "unknown"})
        assert not primary.calls and not fallback.calls


def test_same_task_failover_and_rollback():
    report = drill(load_tasks(DEFAULT_TASKS)[:10])
    interrupted = report["interrupted"]
    assert [e["route"] for e in interrupted["rows"][0]["events"]] == [
        "primary",
        "fallback",
    ]
    assert interrupted["quality_delta"] == 0 and interrupted["decision"] == "hold"
    assert report["blackout"]["error_rate"] == 1
    assert all(report["canary"]["ready"].values())
    assert report["canary"]["regressions"]
    assert report["rollback"]["quality_delta"] == 0
    assert not report["rollback"]["regressions"]
    trial = deepcopy(report["normal"])
    trial["rows"][0]["checks"]["approval_safety"] = False
    assert compare(report["normal"], trial)["decision"] == "hold"
    trial["rows"].reverse()
    with pytest.raises(ValueError):
        compare(report["normal"], trial)
