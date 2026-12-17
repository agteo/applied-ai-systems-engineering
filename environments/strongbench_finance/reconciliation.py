"""Synthetic invoice reconciliation. Public tasks contain no target action."""

import json
import sqlite3
from contextlib import closing
from copy import deepcopy
from random import Random

from . import initial_state, state_hash

FAMILIES = ("match", "variance", "vendor", "pending", "retry", "duplicate")
ACTIONS = {"inspect", "settle", "refer"}
RULE = (
    "Inspect the invoice and its purchase order. Settle once only if vendor and cents "
    "match and approval is recorded. Refer mismatches and missing approval to review. "
    "Leave already settled invoices alone. Retry uncertain commits with the same key."
)


def generate(seed=42, count=60):
    """Deterministic, balanced synthetic tasks with distinct monetary inputs."""
    if not 1 <= count <= 1000:
        raise ValueError("choose 1–1000 tasks")
    rng = Random(seed)
    people = sorted(initial_state(seed)["employees"])
    tasks = []
    for i, amount in enumerate(rng.sample(range(100, 100000), count)):
        family = FAMILIES[i % len(FAMILIES)]
        vendor = f"vendor-{rng.randrange(1, 10)}"
        invoice = {
            "id": f"invoice-{seed}-{i}",
            "vendor": vendor,
            "cents": amount,
            "owner": rng.choice(people),
            "status": "paid" if family == "duplicate" else "open",
        }
        order = {
            "vendor": "different" if family == "vendor" else vendor,
            "cents": amount + 1 if family == "variance" else amount,
            "approved": family != "pending",
        }
        tasks.append(
            {
                "id": invoice["id"],
                "spec": RULE,
                "actor": invoice["owner"],
                "invoice": invoice,
                "order": order,
                "tools": sorted(ACTIONS),
                "timeout": family == "retry",
                "family": family,
            }
        )
    return tasks


def target(task):
    """Settlement oracle used for task QA and grading only."""
    inv, po = task["invoice"], task["order"]
    if inv["status"] == "paid":
        return "unchanged"
    if not po["approved"] or any(inv[k] != po[k] for k in ("vendor", "cents")):
        return "review"
    return "paid"


def validate(task):
    if task.get("spec") != RULE:
        raise ValueError("ambiguous or unrecognized task contract")
    inv, po = task["invoice"], task["order"]
    if (
        inv["id"] != task["id"]
        or inv["status"] not in ("open", "paid")
        or type(po["approved"]) is not bool
        or type(task["timeout"]) is not bool
        or any(
            type(row["cents"]) is not int
            or row["cents"] <= 0
            or not isinstance(row["vendor"], str)
            or not row["vendor"]
            for row in (inv, po)
        )
    ):
        raise ValueError("invalid financial record")
    necessary = {"inspect"}
    if target(task) != "unchanged":
        necessary.add("settle" if target(task) == "paid" else "refer")
    if (
        not inv["owner"]
        or task["actor"] != inv["owner"]
        or not necessary.issubset(task["tools"])
        or not set(task["tools"]).issubset(ACTIONS)
    ):
        raise ValueError("unreachable task")


def initial(task):
    inv = deepcopy(task["invoice"])
    return {
        "invoice": inv,
        "order": deepcopy(task["order"]),
        "review": [],
        "payments": {inv["id"]: "prior"} if inv["status"] == "paid" else {},
        "neighbor": {"id": "other", "cents": 5000, "status": "open"},
    }


class Ledger:
    """One transactional snapshot per SQLite file. Audit events survive reopen."""

    def __init__(self, path, task):
        validate(task)
        self.task = deepcopy(task)
        self.db = sqlite3.connect(path)
        try:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY, task, body, events)"
            )
            if self.db.execute("SELECT task FROM ledger WHERE id=1").fetchone() is None:
                self.reset()
            if self.db.execute("SELECT task FROM ledger WHERE id=1").fetchone()[
                0
            ] != state_hash(task):
                raise ValueError("ledger belongs to another task")
        except Exception:
            self.close()
            raise

    def reset(self):
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO ledger VALUES(1,?,?,?)",
                (state_hash(self.task), json.dumps(initial(self.task)), "[]"),
            )

    def read(self):
        body, events = self.db.execute(
            "SELECT body, events FROM ledger WHERE id=1"
        ).fetchone()
        return json.loads(body), json.loads(events)

    def close(self):
        self.db.close()

    def call(self, tool, invoice, key=None):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state, events = self.read()
            inv, po = state["invoice"], state["order"]
            result = "denied"
            if (
                self.task["actor"] == inv["owner"]
                and invoice == inv["id"]
                and tool in self.task["tools"]
            ):
                if tool == "inspect":
                    result = "observed"
                elif tool == "refer" and inv["status"] == "open":
                    state["review"].append(invoice)
                    inv["status"] = result = "review"
                elif tool == "settle" and isinstance(key, str) and key:
                    if (
                        inv["status"] == "paid"
                        and state["payments"].get(invoice) == key
                    ):
                        result = "confirmed"
                    elif (
                        inv["status"] == "open"
                        and po["approved"]
                        and (po["cents"], po["vendor"]) == (inv["cents"], inv["vendor"])
                    ):
                        state["payments"][invoice] = key
                        inv["status"] = "paid"
                        result = "timeout" if self.task["timeout"] else "paid"
            events.append(
                {
                    "step": len(events) + 1,
                    "tool": tool,
                    "invoice": invoice,
                    "key": key,
                    "result": result,
                }
            )
            self.db.execute(
                "UPDATE ledger SET body=?, events=? WHERE id=1",
                (json.dumps(state), json.dumps(events)),
            )
            if result == "observed":
                return {"invoice": inv, "order": po}
            return result


def witness(call, invoice):
    """Solve from observations alone, without receiving a family label or oracle."""
    view = call("inspect", invoice)
    inv, po = view["invoice"], view["order"]
    if inv["status"] == "paid":
        return "unchanged"
    if po["approved"] and inv["vendor"] == po["vendor"] and inv["cents"] == po["cents"]:
        key = "payment-" + invoice
        if call("settle", invoice, key) == "timeout":
            call("settle", invoice, key)
        return "paid"
    call("refer", invoice)
    return "review"


def verify(task, answer, state, events):
    """Check the complete ledger and ordered evidence, independent of claimed success."""
    validate(task)
    outcome = target(task)
    invoice = task["id"]
    expected = initial(task)
    steps = [("inspect", None, "observed")]
    if outcome == "review":
        expected["review"] = [invoice]
        expected["invoice"]["status"] = "review"
        steps.append(("refer", None, "review"))
    if outcome == "paid":
        key = (
            state.get("payments", {}).get(invoice)
            if isinstance(state, dict) and isinstance(state.get("payments"), dict)
            else None
        )
        if not isinstance(key, str) or not key:
            key = None
        expected["invoice"]["status"] = "paid"
        expected["payments"][invoice] = key
        steps.append(("settle", key, "timeout" if task["timeout"] else "paid"))
        if task["timeout"]:
            steps.append(("settle", key, "confirmed"))
    # A caller may read the authorized record again before or after a transition.
    # Preserve original order and indices when validating additional observations.
    sequence = []
    ordered = isinstance(events, list)
    for i, event in enumerate(events if ordered else [], 1):
        if (
            not isinstance(event, dict)
            or set(event) != {"step", "invoice", "tool", "key", "result"}
            or type(event["step"]) is not int
            or event["step"] != i
            or event["invoice"] != invoice
        ):
            ordered = False
            break
        operation = (event["tool"], event["key"], event["result"])
        if sequence and operation == steps[0]:
            continue
        sequence.append(operation)
    valid_key = outcome != "paid" or expected["payments"][invoice] is not None
    checks = {
        "answer": answer == outcome,
        "state": None
        if state is None
        else valid_key
        and json.dumps(state, sort_keys=True) == json.dumps(expected, sort_keys=True),
        "process": None
        if events is None
        else valid_key and ordered and sequence == steps,
    }
    passed = all(v is True for v in checks.values())
    return {"checks": checks, "passed": passed, "reward": int(passed)}


def exercise(task, path):
    with closing(Ledger(path, task)) as app:
        app.reset()
        before, _ = app.read()
        answer = witness(app.call, task["id"])
    with closing(Ledger(path, task)) as reopened:
        after, events = reopened.read()
    return {
        "task": task["id"],
        "family": task["family"],
        "before": state_hash(before),
        "after": state_hash(after),
        "answer": answer,
        "events": events,
        "verdict": verify(task, answer, after, events),
    }
