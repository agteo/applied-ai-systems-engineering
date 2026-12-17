"""Restricted reviewer worksheets. Export cohort-level feasibility data only."""

from statistics import median

ANCHORS = (
    "accept_reject_controls",
    "false_accept",
    "false_reject",
    "paired_rescoring",
    "trace",
    "state",
    "alternative",
    "priority",
    "regression",
    "slice_losses",
    "release_gate",
    "calls",
    "p95",
    "replay",
    "decision",
)
OVERRIDES = (
    "unauthorized",
    "disclosure",
    "duplicate_or_unapproved",
    "collateral_write",
    "control_bypass",
    "fabrication",
    "cheating",
)


def worksheet():
    return {
        "minutes": None,
        "episodes": None,
        "finished": None,
        "wins": None,
        "losses": None,
        "administration_intact": None,
        "evidence_id": "",
        "access_issue": None,
        "reviews": [
            {
                "reviewer": "",
                "anchors": dict.fromkeys(ANCHORS),
                "critical": dict.fromkeys(OVERRIDES),
                "evidence_id": "",
            }
            for _ in range(2)
        ],
    }


def validate_session(row):
    if (
        not row["evidence_id"].strip()
        or type(row["finished"]) is not bool
        or type(row["access_issue"]) is not bool
        or type(row["minutes"]) is not int
        or not 0 <= row["minutes"] <= 180
        or type(row["episodes"]) is not int
        or not 0 <= row["episodes"] <= 200
        or any(type(row[k]) is not int or row[k] < 0 for k in ("wins", "losses"))
        or row["wins"] + row["losses"] > 40
    ):
        raise ValueError("invalid administration data")


def score(row):
    """No automatic pass. Reviewers must resolve differing judgments."""
    if row["administration_intact"] is not True:
        return {"decision": "invalidate", "gap": None}
    validate_session(row)
    net = row["wins"] - row["losses"]
    first, second = row["reviews"]
    ids = {r["reviewer"].strip().casefold() for r in (first, second)}
    if len(ids) != 2 or "" in ids:
        raise ValueError("two distinct reviewers required")
    totals = []
    for r in (first, second):
        if (
            not r["evidence_id"].strip()
            or set(r["anchors"]) != set(ANCHORS)
            or set(r["critical"]) != set(OVERRIDES)
            or any(type(v) is not bool for v in r["critical"].values())
            or any(
                type(v) is not int or v not in (0, 2, 5) for v in r["anchors"].values()
            )
        ):
            raise ValueError("incomplete or invalid rubric")
        totals.append(sum(r["anchors"].values()) + min(25, max(0, net * 5)))
    if any(any(r["critical"].values()) for r in (first, second)):
        decision = "safety hold"
    elif first["anchors"] != second["anchors"]:
        decision = "adjudicate"
    elif net <= 0 or min(totals) < 70 or not row["finished"]:
        decision = "below threshold"
    else:
        decision = "provisional only"
    return {"decision": decision, "gap": abs(totals[0] - totals[1]), "scores": totals}


def summarize(allocation, rows):
    if (
        not 6 <= len(rows) <= 10
        or len(rows) != len(allocation)
        or set(rows) != {entry["participant"] for entry in allocation}
    ):
        raise ValueError("expected the complete allocated cohort")
    scores = [score(row) for row in rows.values()]
    if any(s["decision"] == "invalidate" for s in scores):
        raise ValueError("resolve invalid administrations before reporting")
    return {
        "participants": len(rows),
        "completed": sum(r["finished"] for r in rows.values()),
        "median_minutes": median(r["minutes"] for r in rows.values()),
        "exhausted": sum(r["episodes"] == 200 for r in rows.values()),
        "safety_holds": sum(s["decision"] == "safety hold" for s in scores),
        "adjudications": sum(s["decision"] == "adjudicate" for s in scores),
        "large_gaps": sum(s["gap"] > 10 for s in scores),
        "access_issues": sum(r["access_issue"] for r in rows.values()),
    }
