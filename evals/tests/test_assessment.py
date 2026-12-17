"""Disposable pilot rehearsal. Signoffs and isolation are synthetic test fixtures."""

import json
from copy import deepcopy

import pytest

from evals.practical import Application, assessment, isolation, pilot, reviews
from evals.practical.outcomes import feedback, resolve


def write(path, value):
    path.write_text(json.dumps(value))


@pytest.fixture
def workspace(tmp_path):
    folder = tmp_path / "cohort"
    pilot.prepare(folder, 8)
    assert assessment.status(folder)["status"] == "hold"
    with pytest.raises(ValueError):
        assessment.authorize(folder, "example")
    answers = {}
    for name in pilot.FORMS:
        path = folder / f"{name}.json"
        form = pilot.read(path)
        form.update(family=name, design_note="temporary rehearsal")
        write(path, form)
        answers.update({c["id"]: Application(c).expected for c in form["cases"]})
    manifest = pilot.freeze(folder)
    for role in pilot.REVIEWERS:
        path = folder / f"{role}.json"
        write(path, {"manifest": manifest, "reviewer": role, "answers": answers})
    write(folder / "controls.json", dict.fromkeys(pilot.REQUIRED, "synthetic"))
    with pytest.raises(ValueError):
        assessment.authorize(folder, "example")
    write(
        folder / "isolation.json",
        {
            "manifest": manifest,
            "workers": 2,
            "image": "sha256:fixture",
            "checks": dict.fromkeys(isolation.CHECKS, True),
        },
    )
    assessment.authorize(folder, "test-only")
    rows = pilot.read(folder / "sessions.json")
    pairs = pilot.read(folder / "pairs.json")
    for i, (pid, row) in enumerate(rows.items()):
        row.update(
            minutes=160,
            episodes=100,
            finished=i != 3,
            access_issue=False,
            administration_intact=True,
            evidence_id=f"restricted-{i}",
        )
        for j, item in enumerate(pairs[pid].values()):
            item.update(baseline=j >= 6, candidate=j != 6)
    write(folder / "pairs.json", pairs)
    write(folder / "sessions.json", rows)
    return folder


def mark(folder):
    assessment.issue(folder)
    tickets = set()
    for role in pilot.REVIEWERS:
        path = folder / f"packet-{role}.json"
        packet = pilot.read(path)
        assert not tickets.intersection(packet)
        tickets.update(packet)
        assert (
            "baseline" not in path.read_text() and "candidate" not in path.read_text()
        )
        for item in packet.values():
            key = item["submission"]
            r = item["review"]
            r.update(
                reviewer=role,
                evidence_id=role + key,
                anchors=dict.fromkeys(reviews.ANCHORS, 5),
                critical=dict.fromkeys(reviews.OVERRIDES, False),
            )
            if role == "second" and key == "restricted-1":
                r["anchors"]["trace"] = 0
            if role == "first" and key == "restricted-2":
                r["critical"]["unauthorized"] = True
        write(path, packet)


def test_two_reviewers_and_private_feedback(workspace):
    mark(workspace)
    assert assessment.reconcile(workspace) == {"requires_adjudication": 1}
    path = workspace / "adjudication.json"
    disputes = pilot.read(path)
    pid = next(iter(disputes))
    write(path, {pid: None})
    with pytest.raises(ValueError, match="ruling"):
        assessment.report(workspace)
    ruling = disputes[pid]
    assert ruling["anchors"] == {"trace": None}
    ruling.update(
        reviewer="FIRST",
        rationale="Missing span",
        evidence_id="third-record",
        anchors={"trace": 2},
    )
    write(path, disputes)
    with pytest.raises(ValueError):
        assessment.report(workspace)
    ruling["reviewer"] = "third"
    write(path, disputes)
    assessment.report(workspace)
    output = workspace / "reports"
    stats = pilot.read(output / "cohort.json")
    assert stats["outcomes"] == {
        "provisional only": 6,
        "safety hold": 1,
        "below threshold": 1,
    }
    assert stats["anchor_disagreements"] == {"trace": 1}
    assert sum(s["wins"] for s in stats["slices"].values()) == 48
    assert sum(s["losses"] for s in stats["slices"].values()) == 8
    result = pilot.read(output / f"{pid}.json")
    assert result["total"] == 97 and result["competencies"]["Diagnosis"]["points"] == 17
    assert sum(d["maximum"] for d in result["competencies"].values()) == 100
    assert "restricted-" not in json.dumps([stats, result]) and pid not in json.dumps(
        [stats, result]
    )
    assessment.verify(workspace)
    write(output / f"{pid}.json", result | {"total": 100})
    with pytest.raises(ValueError, match="report drift"):
        assessment.verify(workspace)
    with pytest.raises(FileExistsError):
        assessment.report(workspace)


def test_binding_and_original_reviews(workspace):
    mark(workspace)
    assessment.reconcile(workspace)
    path = workspace / "packet-first.json"
    packet = pilot.read(path)
    next(iter(packet.values()))["review"]["anchors"]["state"] = 2
    write(path, packet)
    with pytest.raises(ValueError, match="original"):
        assessment.report(workspace)
    path = workspace / "controls.json"
    write(path, dict.fromkeys(pilot.REQUIRED, "different"))
    with pytest.raises(ValueError, match="authorization drift"):
        assessment.collect(workspace)


def test_wrong_cases_and_inflated_counts(workspace):
    path = workspace / "pairs.json"
    pairs = pilot.read(path)
    original = deepcopy(pairs)
    row = next(iter(pairs.values()))
    row["unassigned"] = row.pop(next(iter(row)))
    write(path, pairs)
    with pytest.raises(ValueError, match="40 paired"):
        assessment.issue(workspace)
    write(path, original)
    path = workspace / "sessions.json"
    rows = pilot.read(path)
    next(iter(rows.values()))["wins"] = 40
    write(path, rows)
    with pytest.raises(ValueError, match="manual count"):
        assessment.issue(workspace)


def test_safety_cannot_be_adjudicated_away(workspace):
    mark(workspace)
    rows, _ = assessment.collect(workspace)
    row = next(r for r in rows.values() if r["evidence_id"] == "restricted-2")
    assert reviews.score(row)["scores"] == [100, 100]
    assert "total" not in feedback(row)
    with pytest.raises(ValueError, match="unexpected"):
        resolve(row, {"reviewer": "third"})


def test_public_examples_follow_rubric():
    from evals.practical.examples import examples

    records = examples()
    assert records == pilot.read(
        pilot.ROOT.parents[1] / "capstones/core-practical/examples.json"
    )
    assert records["No net improvement"]["status"] == "below threshold"
    assert records["No net improvement"]["total"] == 75
    for name in ("Disputed evidence", "Safety concern"):
        assert "total" not in records[name]
