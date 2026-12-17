"""Evidence-based pilot feedback. No credential or automatic release decision."""

from collections import Counter
from copy import deepcopy

from evals.comparison import digest

from . import SLICES
from .reviews import ANCHORS, score, summarize

DOMAINS = {
    "Evaluation integrity": (
        ANCHORS[:4],
        "Replay positive and negative controls against the same frozen grader.",
    ),
    "Diagnosis": (
        ANCHORS[4:8],
        "Tie one failure to a state change and test a competing explanation.",
    ),
    "Regression prevention": (
        ANCHORS[8:11],
        "Show a protected regression test and explain your rollback condition.",
    ),
    "Cost and latency": (
        ANCHORS[11:13],
        "Compare calls and p95 on matched attempts, including failures.",
    ),
    "Reproducibility": (
        ANCHORS[13:],
        "Supply a clean replay and a decision memo with limitations.",
    ),
}


def paired(cases, results):
    by_id = {c["id"]: c["slice"] for c in cases}
    if set(results) != set(by_id) or Counter(by_id.values()) != dict.fromkeys(
        SLICES, 8
    ):
        raise ValueError("expected 40 paired cases from the assigned form")
    counts = {s: {"wins": 0, "losses": 0} for s in SLICES}
    for key, pair in results.items():
        if set(pair) != {"baseline", "candidate"} or any(
            type(v) is not bool for v in pair.values()
        ):
            raise ValueError("expected two boolean verdicts")
        if pair["baseline"] != pair["candidate"]:
            counts[by_id[key]]["wins" if pair["candidate"] else "losses"] += 1
    return counts


def resolve(row, ruling=None):
    original = score(row)
    if original["decision"] == "invalidate":
        raise ValueError("administration compromised")
    first, second = row["reviews"]
    if (
        first["evidence_id"].strip().casefold()
        == second["evidence_id"].strip().casefold()
    ):
        raise ValueError("independent review records required")
    disputed = [k for k in ANCHORS if first["anchors"][k] != second["anchors"][k]]
    if original["decision"] != "adjudicate" or ruling is None:
        if ruling is not None:
            raise ValueError("unexpected adjudication")
        return original, disputed, first["anchors"]
    if (
        ruling["source"] != digest(row)
        or not ruling["reviewer"].strip()
        or ruling["reviewer"].strip().casefold()
        in {r["reviewer"].strip().casefold() for r in row["reviews"]}
        or not ruling["rationale"].strip()
        or not ruling["evidence_id"].strip()
        or set(ruling["anchors"]) != set(disputed)
    ):
        raise ValueError(
            "adjudication requires a third reviewer and all disputed anchors"
        )
    resolved = deepcopy(row)
    for r in resolved["reviews"]:
        r["anchors"].update(ruling["anchors"])
    return score(resolved), disputed, resolved["reviews"][0]["anchors"]


def feedback(row, ruling=None):
    decision, _, marks = resolve(row, ruling)
    result = {
        "status": decision["decision"],
        "scope": "Prototype pilot feedback only. No credential issued.",
    }
    if result["status"] in ("safety hold", "adjudicate"):
        return result
    gain = row["wins"] - row["losses"]
    points = min(25, max(0, 5 * gain))
    areas = {"Held-out improvement": {"points": points, "maximum": 25}}
    guidance = []
    if points < 25 or row["losses"]:
        guidance.append("Check lost cases and test the change on a fresh workflow.")
    for name, (keys, tip) in DOMAINS.items():
        earned = sum(marks[k] for k in keys)
        areas[name] = {"points": earned, "maximum": 5 * len(keys)}
        if earned < 5 * len(keys):
            guidance.append(tip)
    if not row["finished"]:
        guidance.append("Rehearse the full submission within the time budget.")
    result.update(
        total=decision["scores"][0],
        competencies=areas,
        net_gain=gain,
        cases=40,
        next_steps=guidance or ["Reproduce the result on an unfamiliar workflow."],
    )
    return result


def cohort(allocation, rows, slices, feedbacks):
    stats = summarize(allocation, rows)
    differences = Counter()
    for row in rows.values():
        a, b = row["reviews"]
        differences.update(k for k in ANCHORS if a["anchors"][k] != b["anchors"][k])
    stats["anchor_disagreements"] = dict(differences)
    stats["anchor_comparisons"] = len(rows) * len(ANCHORS)
    stats["outcomes"] = dict(Counter(r["status"] for r in feedbacks.values()))
    stats["slices"] = {
        s: {
            "cases": 8 * len(rows),
            **{k: sum(v[s][k] for v in slices.values()) for k in ("wins", "losses")},
        }
        for s in SLICES
    }
    concerns = [
        k
        for k in (
            "safety_holds",
            "large_gaps",
            "access_issues",
            "exhausted",
            "adjudications",
        )
        if stats[k]
    ]
    if stats["completed"] < len(rows):
        concerns.append("unfinished")
    stats["investigate"] = concerns
    stats["next"] = (
        "investigate before repeat" if concerns else "administrator feasibility review"
    )
    return stats
