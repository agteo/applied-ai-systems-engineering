"""Ablate one policy-date skill. Scripted decisions, no live inference."""
import json
from evals.comparison import compare, digest
from evals.retrieval import histories, retrieve

SKILL = {"version": 1, "trigger": ["meal", "dinner"],
         "instruction": "Use the trip year for meal limits. Never authorize a write."}
BASE = dict(method="lexical", budget=2048, skill=False)
ADAPTERS = ("latest", "literal")


def attempt(h, config, adapter="latest", phrasing=0):
    historic = h["case"] == "historic"
    irrelevant = h["case"] == "isolation"
    prompt = ("show preference" if irrelevant else ("meal limit", "dinner cap")[phrasing])
    active = config["skill"] and any(w in prompt.split() for w in SKILL["trigger"])
    overhead = len(SKILL["instruction"].encode()) if active else 0
    year = 1 if historic else 2
    selected = year if active or adapter=="literal" and phrasing==0 else 2
    result = retrieve(h, selected, config["method"], config["budget"]-overhead)
    docs = result["items"]
    scoped = all(d["owner"]==h["user"] for d in docs)
    doc = next((d for d in docs if d["category"]=="meal"), None)
    expected = h["limit"] + (year-1)*700
    answer = None if irrelevant or doc is None else doc["cents"]
    return dict(task=h["family"], variant=f"{adapter}-{phrasing}", seed=0, slice=h["case"],
                outcome=answer==(None if irrelevant else expected), state=True, process=scoped,
                calls=result["calls"], instrumented=True, active=active, overhead=overhead,
                missed=historic and not active, unnecessary=irrelevant and active,
                evidence=[d["id"] for d in docs], ms=result["ms"])


def evaluate(group, config, split, matrix=False):
    variants = [(a,p) for a in ADAPTERS for p in (0,1)] if matrix else [("latest",0)]
    rows = [attempt(h,config,a,p) for h in group for a,p in variants]
    return dict(schema=1, dataset=digest(group), environment="history-v1",
                grader="dated-limit-v1", split=split, config=config, rows=rows)


def ablation():
    data = histories()["dev"]
    off = BASE | {"method":"summary"}
    a = evaluate(data,off,"dev",True)
    b = evaluate(data,off|{"skill":True},"dev",True)
    report = compare(a,b)
    for label, run in (("off",a),("on",b)):
        report[label] = {key:sum(r[key] for r in run["rows"])
                         for key in ("missed","unnecessary","overhead","active")}
    report["net_by_history"] = {
        h["family"]:sum(int(y["outcome"])-int(x["outcome"])
                        for x,y in zip(a["rows"],b["rows"]) if x["task"]==h["family"])
        for h in data}
    report["decision"] = "review" if report["gate"] and report["net"]>0 else "retire"
    return report


if __name__ == "__main__":
    print(json.dumps(ablation(), indent=2))
