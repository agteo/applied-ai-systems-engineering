"""Loopback serving lab for the scripted StrongBench expense agent."""

import json
from collections import Counter, deque
from contextlib import contextmanager
from dataclasses import asdict
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import ceil
from pathlib import Path
from threading import Thread
from time import perf_counter

from evals.runner import get_model

ALIASES = json.loads(
    (Path(__file__).parents[1] / "strongbench/gateway-plan.json").read_text()
)["aliases"]
HOST = "127.0.0.1"
LIMIT = 131072


class InvalidRequest(Exception):
    pass


class Unavailable(Exception):
    pass


def request(port, path, body=None):
    conn = HTTPConnection(HOST, port, timeout=3 if path == "/agent" else 1)
    try:
        conn.request(
            "GET" if body is None else "POST",
            path,
            None if body is None else json.dumps(body),
            {"Content-Type": "application/json"},
        )
        response = conn.getresponse()
        if response.status == 400:
            raise InvalidRequest
        if response.status != 200:
            raise Unavailable
        return json.loads(response.read(LIMIT + 1))
    except (HTTPException, OSError, ValueError) as exc:
        raise Unavailable from exc
    finally:
        conn.close()


@contextmanager
def serve(app, port=0):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def setup(self):
            super().setup()
            self.connection.settimeout(4)

        def handle_request(self):
            try:
                body = None
                if self.command == "POST":
                    size = int(self.headers.get("Content-Length", "0"))
                    if (
                        not 0 < size <= LIMIT
                        or self.headers.get_content_type() != "application/json"
                    ):
                        raise ValueError
                    body = json.loads(self.rfile.read(size))
                    if not isinstance(body, dict):
                        raise ValueError
                status, payload = app(self.path, body)
            except Unavailable:
                status, payload = 503, {"error": "unavailable"}
            except (
                InvalidRequest,
                ValueError,
                KeyError,
                IndexError,
                TypeError,
                AttributeError,
                RecursionError,
                StopIteration,
                OverflowError,
            ):
                status, payload = 400, {"error": "invalid request"}
            raw = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        do_GET = do_POST = handle_request

    with HTTPServer((HOST, port), Handler) as server:
        thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


class Worker:
    """Failure controls are local Python attributes, never HTTP endpoints."""

    def __init__(self):
        self.available = True
        self.fail_after = None
        self.calls = 0
        self.candidate = False

    def __call__(self, path, body):
        if not self.available:
            raise Unavailable
        if path == "/health" and body is None:
            return 200, {"ready": True}
        if path != "/turn" or body is None:
            return 404, {}
        if self.fail_after is not None and self.calls >= self.fail_after:
            self.available = False
            raise Unavailable
        self.calls += 1
        response = get_model("scripted", employee_id=body["employee_id"])(
            body["messages"]
        )
        if self.candidate and response.final_answer is not None:
            response.final_answer["total_reimbursable"] = 999999
        return 200, asdict(response)


class Gateway:
    def __init__(self, primary, fallback):
        self.ports = {"primary": primary, "fallback": fallback}
        self.events = deque(maxlen=10000)
        self.counts = Counter()
        self.cooldown = 0

    def __call__(self, path, body):
        if path == "/health" and body is None:
            return 200, {"alive": True}
        if path == "/metrics" and body is None:
            times = sorted(event["latency_ms"] for event in self.events)
            n = self.counts["turns"]
            return 200, {
                **self.counts,
                "turns": n,
                "window": len(times),
                "p95_ms": times[ceil(0.95 * len(times)) - 1] if times else None,
                "fallback_rate": self.counts["fallback"] / n if n else 0,
                "error_rate": self.counts["failed"] / n if n else 0,
                "cooldown": self.cooldown,
            }
        if path == "/ready" and body is None:
            ready = {}
            for name, port in self.ports.items():
                try:
                    ready[name] = request(port, "/health")["ready"]
                except Unavailable:
                    ready[name] = False
            return (200 if any(ready.values()) else 503), ready
        if path != "/agent" or body is None:
            return 404, {}
        if (
            body.get("alias") != ALIASES["agent"]
            or not isinstance(body.get("messages"), list)
            or not body["messages"]
            or not isinstance(body.get("employee_id"), str)
        ):
            return 400, {"error": "invalid model request"}
        messages = body["messages"]
        if (
            any(
                not isinstance(m, dict) or "role" not in m or "content" not in m
                for m in messages
            )
            or messages[0]["role"] != "user"
            or not isinstance(messages[0]["content"], str)
        ):
            return 400, {"error": "invalid conversation"}
        start = perf_counter()
        route = "failed"
        error = False
        if self.cooldown:
            self.cooldown -= 1
            self.counts["bypasses"] += 1
        else:
            try:
                reply = request(self.ports["primary"], "/turn", body)
                route = "primary"
            except Unavailable:
                error = True
                self.counts["primary_errors"] += 1
                self.cooldown = 4
        if route == "failed":
            try:
                reply = request(self.ports["fallback"], "/turn", body)
                route = "fallback"
            except Unavailable:
                self.cooldown = 0
        self.counts["turns"] += 1
        self.counts[route] += 1
        self.events.append(
            {
                "turn": self.counts["turns"],
                "route": route,
                "primary_error": error,
                "latency_ms": round((perf_counter() - start) * 1000, 3),
            }
        )
        if route == "failed":
            raise Unavailable
        return 200, reply


class AgentModel:
    name = ALIASES["agent"]

    def __init__(self, port, employee_id):
        self.port = port
        self.employee_id = employee_id

    def __call__(self, messages):
        # evals.runner registers the course agent package on import.
        from strongbench_agent.models import ModelResponse, ToolCall

        result = request(
            self.port,
            "/agent",
            {"alias": self.name, "messages": messages, "employee_id": self.employee_id},
        )
        result["tool_calls"] = [ToolCall(**item) for item in result["tool_calls"]]
        return ModelResponse(**result)


@contextmanager
def stack(port=0):
    primary, fallback = Worker(), Worker()
    with serve(primary) as a, serve(fallback) as b:
        gateway = Gateway(a, b)
        with serve(gateway, port) as endpoint:
            yield endpoint, gateway, primary, fallback
