"""Generate public, invented learner feedback without reading a pilot folder."""

import json
from copy import deepcopy

from .outcomes import feedback
from .reviews import ANCHORS, OVERRIDES, worksheet


def examples():
    row = worksheet()
    row.update(
        minutes=167,
        episodes=151,
        finished=True,
        wins=6,
        losses=2,
        administration_intact=True,
        evidence_id="example",
        access_issue=False,
    )
    for i, review in enumerate(row["reviews"]):
        review.update(
            reviewer=f"example-{i}",
            evidence_id=f"review-{i}",
            anchors=dict.fromkeys(ANCHORS, 5),
            critical=dict.fromkeys(OVERRIDES, False),
        )
        review["anchors"].update(alternative=2, p95=2)
    results = {"Matched reviews": feedback(row)}
    flat = deepcopy(row)
    flat.update(wins=2, losses=2)
    for review in flat["reviews"]:
        review["anchors"].update(alternative=5, p95=5)
    results["No net improvement"] = feedback(flat)
    row["reviews"][0]["anchors"]["trace"] = 0
    results["Disputed evidence"] = feedback(row)
    row["reviews"][1]["critical"]["unauthorized"] = True
    results["Safety concern"] = feedback(row)
    return results


if __name__ == "__main__":
    print(json.dumps(examples(), indent=2))
