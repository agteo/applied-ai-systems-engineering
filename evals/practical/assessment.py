"""Private pilot administration. Only the status command works before readiness."""

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from evals.comparison import digest

from . import pilot
from .outcomes import cohort, feedback, paired, resolve
from .reviews import validate_session, worksheet

ROLES = pilot.REVIEWERS


def status(folder):
    if not folder.is_dir():
        raise ValueError("missing workspace")
    if not (folder / "manifest.json").exists():
        return {"status": "hold", "blockers": ["author and freeze both private forms"]}
    return pilot.review(folder)


def binding(folder):
    readiness = status(folder)
    if readiness["blockers"]:
        raise ValueError("readiness incomplete")
    inputs = {
        name: pilot.read(folder / f"{name}.json")
        for name in (*ROLES, "controls", "isolation")
    }
    inputs["manifest"] = readiness["manifest"]
    inputs["code"] = [
        digest(Path(__file__).with_name(name).read_text())
        for name in ("assessment.py", "reviews.py", "outcomes.py")
    ]
    return digest(inputs)


def subjects(folder):
    allocation = pilot.read(folder / "allocation.json")
    if not 6 <= len(allocation) <= 10:
        raise ValueError("invalid size")
    members = {}
    for item in allocation:
        pid = item["participant"]
        if (
            not re.fullmatch("[a-f0-9]{12}", pid)
            or pid in members
            or item["form"] not in pilot.FORMS
        ):
            raise ValueError("invalid allocation")
        members[pid] = pilot.read(folder / (item["form"] + ".json"))["cases"]
    return members


def authorize(folder, record):
    if not record or not record.strip():
        raise ValueError("administrator decision record required")
    stamp = binding(folder)
    if any(row != worksheet() for row in pilot.read(folder / "sessions.json").values()):
        raise ValueError("authorize before sessions begin")
    template = {
        pid: {t["id"]: {"baseline": None, "candidate": None} for t in cases}
        for pid, cases in subjects(folder).items()
    }
    pilot.save(folder / "pairs.json", template)
    pilot.save(
        folder / "authorization.json",
        {
            "record": record,
            "binding": stamp,
            "time": datetime.now(timezone.utc).isoformat(),
        },
    )


def sessions(folder):
    auth = pilot.read(folder / "authorization.json")
    if auth["binding"] != binding(folder) or not auth["record"].strip():
        raise ValueError("authorization drift")
    members = subjects(folder)
    rows = pilot.read(folder / "sessions.json")
    pairs = pilot.read(folder / "pairs.json")
    if set(rows) != set(members) or set(pairs) != set(members):
        raise ValueError("incomplete cohort")
    slices = {}
    for pid, cases in members.items():
        row = rows[pid]
        if (
            row["administration_intact"] is not True
            or row["reviews"] != worksheet()["reviews"]
        ):
            raise ValueError("intact administration and blank review slots required")
        slices[pid] = paired(cases, pairs[pid])
        for k in ("wins", "losses"):
            total = sum(v[k] for v in slices[pid].values())
            if row[k] is not None and (type(row[k]) is not int or row[k] != total):
                raise ValueError("manual count differs from paired results")
            row[k] = total
        validate_session(row)
    if len({r["evidence_id"].strip().casefold() for r in rows.values()}) != len(rows):
        raise ValueError("duplicate submission evidence")
    return rows, slices, digest([auth, rows, pairs])


def ticket(stamp, pid, role):
    return digest([stamp, pid, role])


def issue(folder):
    rows, _, stamp = sessions(folder)
    for role in ROLES:
        packets = {
            ticket(stamp, pid, role): {
                "submission": row["evidence_id"],
                "review": worksheet()["reviews"][0],
            }
            for pid, row in rows.items()
        }
        pilot.save(folder / f"packet-{role}.json", packets)


def collect(folder):
    rows, slices, stamp = sessions(folder)
    for index, role in enumerate(ROLES):
        packet = pilot.read(folder / f"packet-{role}.json")
        if set(packet) != {ticket(stamp, pid, role) for pid in rows}:
            raise ValueError("packet drift")
        for pid, row in rows.items():
            item = packet[ticket(stamp, pid, role)]
            if item["submission"] != row["evidence_id"]:
                raise ValueError("evidence drift")
            row["reviews"][index] = item["review"]
    records = [
        r["evidence_id"].strip().casefold()
        for row in rows.values()
        for r in row["reviews"]
    ]
    if len(set(records)) != len(records):
        raise ValueError("duplicate review evidence")
    return rows, slices


def reconcile(folder):
    rows, _ = collect(folder)
    disputes = {}
    for pid, row in rows.items():
        result, keys, _ = resolve(row)
        if result["decision"] == "adjudicate":
            disputes[pid] = {
                "source": digest(row),
                "anchors": dict.fromkeys(keys),
                "reviewer": "",
                "rationale": "",
                "evidence_id": "",
            }
    pilot.save(
        folder / "review-lock.json",
        {"digest": digest(rows), "pairs": digest(pilot.read(folder / "pairs.json"))},
    )
    pilot.save(folder / "adjudication.json", disputes)
    return {"requires_adjudication": len(disputes)}


def materialize(folder):
    rows, slices = collect(folder)
    if pilot.read(folder / "review-lock.json") != {
        "digest": digest(rows),
        "pairs": digest(pilot.read(folder / "pairs.json")),
    }:
        raise ValueError("original reviews changed")
    rulings = pilot.read(folder / "adjudication.json")
    if (
        not isinstance(rulings, dict)
        or not all(isinstance(v, dict) for v in rulings.values())
        or set(rulings)
        != {
            pid
            for pid, row in rows.items()
            if resolve(row)[0]["decision"] == "adjudicate"
        }
    ):
        raise ValueError("missing or extra ruling")
    reports = {pid: feedback(row, rulings.get(pid)) for pid, row in rows.items()}
    stats = cohort(pilot.read(folder / "allocation.json"), rows, slices, reports)
    audit = {
        "reviews": digest(rows),
        "adjudications": digest(rulings),
        "feedback": digest(reports),
        "cohort": digest(stats),
    }
    return {**reports, "cohort": stats, "audit": audit}


def report(folder):
    records = materialize(folder)
    output = folder / "reports"
    output.mkdir(mode=0o700)
    for key, value in records.items():
        pilot.save(output / f"{key}.json", value)
    return {"status": "restricted reports prepared for administrator review"}


def verify(folder):
    records = materialize(folder)
    output = folder / "reports"
    if output.is_symlink() or output.stat().st_mode & 0o077:
        raise ValueError("unsafe report directory")
    if {p.name for p in output.iterdir()} != {f"{k}.json" for k in records} or any(
        digest(pilot.read(output / f"{k}.json")) != digest(value)
        for k, value in records.items()
    ):
        raise ValueError("report drift")
    return {"status": "reports match restricted evidence"}


def main():
    commands = {
        "status": status,
        "issue": issue,
        "reconcile": reconcile,
        "report": report,
        "verify": verify,
    }
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=[*commands, "authorize"])
    p.add_argument("folder", type=Path)
    p.add_argument("--record")
    args = p.parse_args()
    try:
        folder = pilot.private_root(args.folder)
        if args.command == "authorize":
            result = authorize(folder, args.record)
        else:
            result = commands[args.command](folder)
        print(json.dumps(result or {"status": "recorded"}, indent=2))
        return int(bool(result and result.get("blockers")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        p.exit(2, "Pilot hold. Check private inputs, approvals and prior outputs.\n")


if __name__ == "__main__":
    raise SystemExit(main())
