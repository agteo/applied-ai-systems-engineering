"""Stage-specific synthetic diagnostic probes, separate from policy authority."""
from pathlib import Path
import tempfile
import json

from evals.runner import run_agent
from strongbench_agent.memory import Memory
from strongbench_agent.models import ModelResponse, ToolCall

STAGES = ("source", "stored", "retrieved", "context", "decision")


def diagnose(record):
    if any(record.get(k) is None for k in STAGES):
        return "unknown"
    return next((k for k in STAGES[1:] if record[k] != record["source"]), "clean")


def probe(fault="clean"):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"facts.db"
        store = Memory(path)
        store.save("A", "preference", "paper", "e1", 1, 1)
        store.save("B", "preference", "private", "other", 1, 1)
        if fault != "stored":
            store.save("A", "preference", "digital", "e2", 2, 2)
        store.close()
        store = Memory(path)
        evidence = dict(source=2, stored=store.read("A", "preference", 2)["version"])

        def adapter(messages):
            if len(messages)==1:
                date = 1 if fault == "retrieved" else 2
                return ModelResponse(tool_calls=[ToolCall("recall", dict(fact="preference", date=date))])
            row = messages[-1]["content"]
            evidence["retrieved"] = row["version"]
            context = [] if fault=="context" else [row]
            evidence["context"] = context[0]["version"] if context else 0
            choice = "paper" if not context or fault=="decision" else context[0]["value"]
            return ModelResponse(final_answer=dict(
                summary=choice, reimbursable_items=[], non_reimbursable_items=[],
                missing_information=[], approvals_required=[], total_reimbursable=0,
                confidence="high", next_action="Review"))

        result = run_agent("Which receipt format?", adapter, tools=store.tools("A"))
        store.close()
        evidence["decision"] = {"digital":2, "paper":1}[result.final_answer["summary"]]
        return evidence


if __name__ == "__main__":
    for fault in ("clean", *STAGES[1:]):
        print(json.dumps(probe(fault)))
