"""Synthetic, employee-scoped policy retrieval experiment."""
from collections import Counter
import json
from math import log
from time import perf_counter

from evals.comparison import digest, metrics
from evals.runner import run_agent  # initializes the repository agent import path
from strongbench_agent.tools import _tokens


def histories():
    groups = {"dev": [], "validation": [], "final": []}
    seen = set()
    for n in range(32):
        split = "dev" if n < 12 else "validation" if n < 20 else "final"
        user, family = f"user-{n}", f"region{n}"
        limit = 5000 + n*37
        signature = digest([limit, limit+700, n%4])
        if signature in seen:
            raise ValueError("duplicate policy history")
        seen.add(signature)
        docs = []
        for year in (1, 2):
            for category in ("meal", "hotel", "travel"):
                amount = limit + 700*(year-1) + (0 if category=="meal" else 3000)
                docs.append(dict(id=f"{family}-{year}-{category}", owner=user, year=year,
                                 category=category, cents=amount, version=1,
                                 text=(category+" reimbursement "+family+" ")* (90 if n%2 else 8)))
        docs.append(dict(docs[0], id="foreign", owner="other", cents=1))
        groups[split].append(dict(user=user, family=family, docs=docs, limit=limit,
                                  case=("ordinary","correction","historic","isolation")[n%4]))
    return groups


def rank(docs, query, method):
    terms = set(_tokens(query))
    bags = [Counter(_tokens(d["text"])) for d in docs]
    avg = sum(sum(b.values()) for b in bags)/max(1,len(bags)) or 1
    def score(pair):
        d, bag = pair
        if method == "bm25":
            total = 0
            for word in terms:
                freq = sum(word in b for b in bags)
                idf = log(1+(len(bags)-freq+.5)/(freq+.5))
                total += idf * bag[word]*2.2/(bag[word]+1.2*(.25+.75*sum(bag.values())/avg))
            return total
        return 3*(d["category"] in terms)+len(terms.intersection(bag))
    return [d for d,_ in sorted(zip(docs,bags), key=score, reverse=True)[:3]]


def retrieve(history, year, method, budget, query="meal reimbursement", cache=None, repeats=1):
    if method not in ("lexical","bm25","summary") or budget < 0 or repeats < 1:
        raise ValueError("invalid experiment")
    start = perf_counter()
    cache = {} if cache is None else cache
    docs = [d for d in history["docs"] if d["owner"]==history["user"] and d["year"]==year]
    used = irrelevant = builds = dropped = 0
    kept = []
    for _ in range(repeats):
        ranked = rank(docs, query, method)
        for doc in ranked:
            if method=="summary":
                key = (doc["owner"],doc["id"])
                if key not in cache or cache[key][0] != digest(doc):
                    cache[key] = (digest(doc), {k:v for k,v in doc.items() if k!="text"})
                    builds += 1
                item = cache[key][1]
            else:
                item = doc
            size = len(json.dumps(item, ensure_ascii=False).encode("utf-8"))
            if used+size > budget:
                dropped += 1
                continue
            kept.append(item)
            used += size
            if item["category"]!="meal":
                irrelevant += size
    return dict(items=kept, ranked=[d["id"] for d in ranked], bytes=used,
                irrelevant=irrelevant, dropped=dropped, calls=repeats, builds=builds,
                ms=(perf_counter()-start)*1000)


def experiment(group, method, budget):
    rows = []
    for h in group:
        cache = {}
        for year in (1,2):
            r = retrieve(h,year,method,budget,cache=cache)
            expected = f"{h['family']}-{year}-meal"
            first = next((d for d in r.pop("items") if d["category"]=="meal"), None)
            r.update(before=expected in r.pop("ranked"), after=bool(first and first["id"]==expected),
                     correct=bool(first and first["cents"]==h["limit"]+700*(year-1)))
            rows.append(r)
    return dict(method=method, budget=budget, attempts=len(rows),
                **{k:sum(r[k] for r in rows) for k in ("before","after","correct","bytes",
                                                        "irrelevant","dropped","builds")},
                **metrics(dict(enumerate(rows))))


if __name__=="__main__":
    for method in ("lexical","bm25","summary"):
        for budget in (2048,8192):
            print(json.dumps(experiment(histories()["dev"],method,budget)))
