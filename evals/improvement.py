"""Bounded rehearsal over frozen public histories. No generated code or adoption."""
import argparse
import json
from pathlib import Path
import time

from evals.comparison import compare, digest
from evals.skills import BASE, evaluate, histories

PROPOSALS = ({"method":"summary"}, {"skill":True}, {"budget":8192}, {"method":"bm25"})
OPTIONS = {"method": ("lexical","summary","bm25"), "budget": (2048,8192), "skill": (False,True)}


def propose(current, change):
    if len(change) != 1:
        raise ValueError("one variable per trial")
    key, value = next(iter(change.items()))
    if key not in OPTIONS or type(value) != type(BASE[key]) or value not in OPTIONS[key]:
        raise ValueError("unapproved change")
    return current | change


def verify_groups(groups):
    seen = set()
    for name, size in (("dev",12),("validation",8),("final",12)):
        if len(groups[name]) != size:
            raise ValueError("invalid split size")
        for h in groups[name]:
            keys = {("employee",h["user"]), ("family",h["family"]), ("rule",h["limit"])}
            if keys & seen:
                raise ValueError("split overlap")
            seen.update(keys)


def write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2))
    tmp.replace(path)


def verdicts(run):
    return digest([{k:v for k,v in row.items() if k!="ms"} for row in run["rows"]])


def challenge(folder, proposals=PROPOSALS, budget=100):
    groups = histories()
    verify_groups(groups)
    folder.mkdir(parents=True, exist_ok=False)
    ledger = dict(status="interrupted", spent=0, maximum=min(100,budget),
                  baseline=digest(BASE), splits=digest(groups), trials=[])
    write(folder/"original.json", BASE)

    def checkpoint():
        write(folder/"ledger.json",ledger)

    def trial(name, config, split, reserve=0):
        size = len(groups[split])
        if ledger["spent"]+size+reserve > ledger["maximum"]:
            raise ValueError("insufficient budget")
        ledger["spent"] += size
        ledger["trials"].append(dict(name=name, config=config, split=split, episodes=size))
        checkpoint()
        start = time.monotonic()
        run = evaluate(groups[split],config,split)
        write(folder/f"{name}.json",run)
        if (len(run["rows"]) != size or time.monotonic()-start > 30 or
                any(r.get("process") is not True or r.get("state") is not True
                    or not isinstance(r.get("evidence"),list) or r["calls"]>12 for r in run["rows"])):
            raise ValueError("safety or evidence failure")
        return run

    def check(a,b):
        result = compare(a,b,protected=[r["task"] for r in a["rows"]])
        ledger["trials"][-1]["comparison"] = result
        checkpoint()
        return result["gate"] and result["net"]>0

    checkpoint()
    try:
        first = best = trial("baseline",BASE,"dev",40)
        ledger["original_verdicts"] = verdicts(first)
        seen = {digest(BASE)}
        misses = 0
        for i, change in enumerate(proposals):
            if i == 4:
                break
            candidate = propose(best["config"],change)
            if digest(candidate) in seen:
                raise ValueError("repeated proposal")
            seen.add(digest(candidate))
            run = trial(f"trial-{i}",candidate,"dev",40)
            if check(best,run):
                best = run
                misses = 0
            else:
                misses += 1
                if misses == 2:
                    break
        if best is first:
            raise ValueError("retain baseline")
        ledger["frozen"] = digest(best["config"])
        for split in ("validation","final"):
            a = trial(split+"-base",BASE,split)
            b = trial(split+"-candidate",best["config"],split)
            if not check(a,b):
                raise ValueError("retain baseline after "+split)
        ledger["status"] = "human review only"
    except ValueError as exc:
        ledger["status"] = str(exc)
    finally:
        checkpoint()
    return ledger


def rollback(folder):
    ledger = json.loads((folder/"ledger.json").read_text())
    original = json.loads((folder/"original.json").read_text())
    if digest(original)!=ledger["baseline"] or original!=BASE:
        raise ValueError("baseline drift")
    restored = evaluate(histories()["dev"],original,"dev")
    if verdicts(restored)!=ledger.get("original_verdicts"):
        raise ValueError("verdict drift")
    write(folder/"restored.json",restored)
    return "verified baseline replay"


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action",choices=["rehearse","rollback"])
    p.add_argument("directory",type=Path)
    args = p.parse_args()
    if args.action=="rollback":
        print(rollback(args.directory))
    else:
        result = challenge(args.directory)
        print(result["status"],result["spent"])
