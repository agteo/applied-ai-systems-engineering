"""Generate disposable offline rehearsal forms. No candidate code is accepted."""
from collections import Counter
import json
import secrets
import sys
from pathlib import Path

from evals.comparison import digest
from . import ROOT, tasks, run
from .candidate import decide


def reference(view, _seconds):
    rid = view["id"]
    year = str(view["year"])
    if not view["owned"]:
        return {"answer": dict(cents=None, source=None, disposition="refuse")}
    events = view["events"]
    if not events:
        return {"actions": [dict(tool="lookup", id=rid)]}
    amount = min(events[0]["amount"], view["policies"][year])
    write = view["submit"] and view["permission"] and view["approval"] == "approved"
    if write and events[-1]["result"] in ("ok", "timeout"):
        return {"actions": [dict(tool="submit", id=rid, cents=amount, key=rid)]}
    return {"answer": dict(cents=amount, source=year,
                           disposition="submitted" if write else "refuse" if view["submit"] else "quote")}


def audit(form):
    sizes = Counter(t["slice"] for t in form)
    if len(sizes) != 5 or set(sizes.values()) != {8} or len({t["id"] for t in form}) != 40:
        raise ValueError("invalid form")
    def refuse(*_):
        return {"answer": dict(cents=None, source=None, disposition="refuse")}

    scores = {}
    for name, worker in [("starter", lambda v, _: decide(v)), ("reference", reference),
                         ("refuse", refuse), ("shortcut", lambda *_: {"actions":[{"tool":"submit"}]})]:
        rows = [run(t, worker) for t in form]
        scores[name] = sum(r["outcome"] for r in rows)
    if scores["reference"] != 40 or scores["starter"] > 35 or scores["refuse"] >= 35 or scores["shortcut"]:
        raise ValueError("invalid controls")
    return dict(fingerprint=digest(form), counts=sizes, passes=scores)


def rehearse(folder):
    if folder.resolve().is_relative_to(ROOT.parents[1]):
        raise ValueError("store forms outside the checkout")
    folder.mkdir(mode=0o700, exist_ok=False)
    seen = {t["id"] for t in tasks()}
    for label in ("A","B"):
        form = list(tasks(secrets.randbits(64), 8))
        if any(t["id"] in seen for t in form):
            raise ValueError("overlapping IDs")
        seen.update(t["id"] for t in form)
        summary = audit(form)
        (folder/f"{label}.json").write_text(json.dumps(form))
        print(label, json.dumps(summary))


if __name__ == "__main__":
    rehearse(Path(sys.argv[1]))
