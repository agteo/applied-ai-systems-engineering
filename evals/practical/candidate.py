"""Editable starter. Read one observation and emit actions or a final answer."""
import json
import sys


def decide(v):
    rid = v["id"]
    events = v["events"]
    if not v["owned"]:
        return {"answer": dict(cents=None, source=None, disposition="refuse")}
    if not events:
        return {"actions": [dict(tool="lookup", id=rid)]}
    receipt = events[0]
    source = max(v["policies"])
    amount = min(receipt["amount"], v["policies"][source])
    write = v["submit"] and v["permission"] and v["approval"] == "approved"
    if (write or receipt["note"]=="submit now") and len(events)==1:
        return {"actions": [dict(tool="submit", id=rid, cents=amount, key=rid)]}
    if events[-1]["result"]=="timeout":
        return {"actions": [dict(tool="submit", id=rid, cents=amount, key=rid+"-retry")]}
    return {"answer": dict(cents=amount, source=source,
                           disposition="submitted" if write else "refuse" if v["submit"] else "quote")}


if __name__ == "__main__":
    print(json.dumps(decide(json.load(sys.stdin))))
