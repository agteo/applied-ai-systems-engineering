"""Validate and summarize a fixed panel. Reads local JSON only."""

import argparse
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(__file__).with_name("tracker.json")
MARKETS = {"Singapore", "Other APAC", "US"}
CATEGORIES = {
    "Applied agent engineering",
    "Specialist evaluation",
    "Environment engineering",
    "Contract and domain work",
    "Post-training and RL research",
    "Training and rollout infrastructure",
    "Independent assurance",
}
FIELDS = {
    "jobs": "id employer title market location type posted first_seen verified url skills levels "
    "compensation status confidence category evidence",
    "education": "id provider title audience coverage levels duration price assessment dependency "
    "outcomes verified url",
    "samples": "date market protocol panel query ids failures",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def iso(value):
    require(
        isinstance(value, str) and date.fromisoformat(value).isoformat() == value,
        f"expected YYYY-MM-DD, got {value!r}",
    )
    return value


def url(value):
    parts = urlsplit(value)
    require(
        parts.scheme == "https" and parts.hostname and not parts.fragment,
        f"expected canonical HTTPS URL, got {value!r}",
    )


def strings(values, name):
    require(
        isinstance(values, list)
        and values
        and all(isinstance(v, str) and v.strip() for v in values)
        and len(values) == len(set(values)),
        f"expected distinct {name}",
    )


def validate(data):
    """Return a date/market/id index. One sample must account for every observation."""
    require(set(data) == set(FIELDS), "expected jobs, education and samples")
    for collection, fields in FIELDS.items():
        for row in data[collection]:
            missing = set(fields.split()) - row.keys()
            require(not missing, f"{collection} missing {sorted(missing)}")
    observations = {}
    seen = {}
    identity = {}
    first = {}
    for collection, owner in (("jobs", "employer"), ("education", "provider")):
        for row in data[collection]:
            key = (collection, row["id"], row.get("market"))
            day = iso(row["verified"])
            require(
                day > seen.get(key, ""), f"{key} duplicate or out-of-order observation"
            )
            seen[key] = day
            url(row["url"])
            require(
                row["id"] and row[owner] and row["title"], f"{key} missing identity"
            )
            require(
                identity.setdefault((collection, row["id"]), row[owner]) == row[owner],
                f"{key} provider changed",
            )
            if collection == "jobs":
                require(
                    identity.setdefault(("url", row["url"]), row["id"]) == row["id"],
                    f"{key} duplicate requisition URL",
                )
            levels = row["levels"]
            require(
                levels
                and all(type(n) is int and 1 <= n <= 7 for n in levels)
                and sorted(set(levels)) == levels,
                f"{key} invalid levels",
            )
            if collection == "education":
                strings(row["coverage"], "coverage")
                continue
            strings(row["skills"], "skills")
            require(
                row["market"] in MARKETS and row["category"] in CATEGORIES,
                f"{key} invalid market or category",
            )
            require(
                row["status"] in {"open", "closed", "unknown"}
                and row["confidence"] in {"high", "medium", "low"}
                and row["evidence"],
                f"{key} unsupported observation",
            )
            require(
                iso(row["first_seen"]) == first.setdefault(key, day),
                f"{key} first_seen drift",
            )
            if row["posted"] is not None:
                require(
                    iso(row["posted"]) <= row["first_seen"],
                    f"{key} implausible posting date",
                )
            observations[day, row["market"], row["id"]] = row

    covered = set()
    panels = {}
    for sample in data["samples"]:
        day, market = iso(sample["date"]), sample["market"]
        key = (sample["protocol"], market)
        require(
            market in MARKETS and sample["query"] and sample["protocol"],
            "invalid sample",
        )
        strings(sample["ids"], "panel IDs")
        strings(sample["panel"], "employers")
        panel = (sorted(sample["ids"]), sorted(sample["panel"]), sample["query"])
        require(
            panels.setdefault(key, panel) == panel,
            f"{key} changed panel needs new protocol",
        )
        for failure in sample["failures"]:
            url(failure["url"])
            require(failure["reason"], "missing failure reason")
        employers = set()
        for job_id in sample["ids"]:
            obs = (day, market, job_id)
            require(
                obs in observations and obs not in covered,
                f"missing or duplicated {obs}",
            )
            row = observations[obs]
            employers.add(row["employer"])
            if row["status"] == "unknown":
                require(
                    any(f["url"] == row["url"] for f in sample["failures"]),
                    f"{job_id} missing failure log",
                )
            covered.add(obs)
        require(employers == set(sample["panel"]), f"{key} inconsistent panel")
    require(covered == set(observations), "job observations missing from sampling log")
    return observations


def report(data):
    index = validate(data)
    result = []
    by_day = defaultdict(set)
    for sample in data["samples"]:
        day, market = sample["date"], sample["market"]
        rows = [index[day, market, key] for key in sample["ids"]]
        active = [row for row in rows if row["status"] == "open"]
        by_day[day].update(row["id"] for row in active)
        start = (date.fromisoformat(day) - timedelta(days=6)).isoformat()
        result.append(
            {
                "date": day,
                "market": market,
                "protocol": sample["protocol"],
                "panel_size": len(rows),
                "open": len(active),
                "unknown": sum(r["status"] == "unknown" for r in rows),
                "open_employers": len({r["employer"] for r in active}),
                "first_seen_today": sum(r["first_seen"] == day for r in rows),
                "posted_last_seven_days": sum(
                    bool(r["posted"] and r["posted"] >= start) for r in active
                ),
                "unknown_post_date": sum(r["posted"] is None for r in active),
                "skill_counts": Counter(s for r in active for s in r["skills"]),
            }
        )
    return {
        "samples": result,
        "unique_open_in_sampled_markets_by_date": {
            day: len(ids) for day, ids in by_day.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, default=DATA)
    parser.add_argument(
        "--previous", type=Path, help="Reject revisions to already published rows"
    )
    args = parser.parse_args()
    data = json.loads(args.file.read_text(encoding="utf-8"))
    if args.previous:
        previous = json.loads(args.previous.read_text(encoding="utf-8"))
        for name in FIELDS:
            require(
                data[name][: len(previous[name])] == previous[name],
                f"{name} history rewritten",
            )
    print(json.dumps(report(data), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
