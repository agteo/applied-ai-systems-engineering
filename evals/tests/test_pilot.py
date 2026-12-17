"""No live Docker dependency, volunteers or partner accounts required."""

import json
import subprocess

import pytest

from evals.practical import Application, isolation, pilot, reviews


def write(path, data):
    path.write_text(json.dumps(data))


def ready_forms(tmp_path):
    folder = tmp_path / "private"
    pilot.prepare(folder, 7)
    forms = {}
    for name in pilot.FORMS:
        path = folder / f"{name}.json"
        forms[name] = pilot.read(path) | {
            "family": name,
            "design_note": "synthetic test",
        }
        write(path, forms[name])
    return folder, forms


def test_private_workspace_and_form_checks(tmp_path):
    with pytest.raises(ValueError):
        pilot.prepare(pilot.ROOT / "forbidden", 6)
    with pytest.raises(ValueError):
        pilot.prepare(tmp_path / "wrong-size", 11)
    folder, forms = ready_forms(tmp_path)
    assert folder.stat().st_mode & 0o077 == 0
    assert (
        abs(
            sum(
                1 if x["form"] == "A" else -1
                for x in pilot.read(folder / "allocation.json")
            )
        )
        == 1
    )
    with pytest.raises(FileExistsError):
        pilot.prepare(folder, 6)
    forms["A"]["family"] = "b"
    with pytest.raises(ValueError, match="authorship"):
        pilot.validate(forms)
    forms["A"]["family"] = "a"
    forms["A"]["cases"][0]["id"] = forms["B"]["cases"][0]["id"]
    with pytest.raises(ValueError, match="collision"):
        pilot.validate(forms)


def test_reviews_bound_to_manifest(tmp_path):
    folder, forms = ready_forms(tmp_path)
    pilot.freeze(folder)
    assert pilot.review(folder)["status"] == "hold"
    answers = {
        t["id"]: Application(t).expected for f in forms.values() for t in f["cases"]
    }
    for role in pilot.REVIEWERS:
        path = folder / f"{role}.json"
        write(path, pilot.read(path) | {"reviewer": "one", "answers": answers})
    assert "second independent review" in pilot.review(folder)["blockers"]
    path = folder / "second.json"
    write(path, pilot.read(path) | {"reviewer": "two"})
    write(folder / "controls.json", dict.fromkeys(pilot.REQUIRED, "record"))
    write(
        folder / "isolation.json",
        {
            "manifest": pilot.review(folder)["manifest"],
            "workers": 2,
            "image": "sha256:test",
            "checks": dict.fromkeys(isolation.CHECKS, True),
        },
    )
    assert pilot.review(folder)["status"] == "requires administrator decision"
    write(folder / "A.json", forms["A"] | {"design_note": "changed"})
    with pytest.raises(ValueError, match="changed"):
        pilot.review(folder)


def test_probe_protocol(monkeypatch):
    calls = []

    def fake(cmd, **kwargs):
        if "inspect" in cmd:
            return subprocess.CompletedProcess(
                cmd, 0, '{"Id":"sha256:pinned","Config":{}}'
            )
        calls.append(cmd)
        assert "expected" not in json.loads(kwargs["input"])
        return subprocess.CompletedProcess(
            cmd, 0, json.dumps(dict.fromkeys(isolation.CHECKS, True))
        )

    monkeypatch.setattr(subprocess, "run", fake)
    assert isolation.preflight("image")["workers"] == 2
    assert len(calls) == 2
    assert calls[0] != calls[1]
    for cmd in calls:
        assert {
            "--read-only",
            "--network=none",
            "--pull=never",
            "--cap-drop=ALL",
            "sha256:pinned",
        } <= set(cmd)
        assert "--mount" not in cmd and "-v" not in cmd


def test_rubric_does_not_automatically_pass():
    row = reviews.worksheet() | {
        "minutes": 170,
        "episodes": 200,
        "finished": True,
        "wins": 6,
        "losses": 1,
        "administration_intact": True,
        "evidence_id": "report",
        "access_issue": False,
    }
    for i, r in enumerate(row["reviews"]):
        r.update(
            reviewer=str(i),
            evidence_id="e",
            anchors=dict.fromkeys(reviews.ANCHORS, 5),
            critical=dict.fromkeys(reviews.OVERRIDES, False),
        )
    assert reviews.score(row)["scores"] == [100, 100]
    assert reviews.score(row)["decision"] == "provisional only"
    with pytest.raises(ValueError):
        reviews.summarize([], {})
    allocation = [{"participant": str(i)} for i in range(6)]
    assert (
        reviews.summarize(allocation, {str(i): row for i in range(6)})["exhausted"] == 6
    )
    assert (
        reviews.score(row | {"administration_intact": False})["decision"]
        == "invalidate"
    )
    assert reviews.score(row | {"wins": 1})["decision"] == "below threshold"
    row["reviews"][0]["anchors"]["trace"] = 2
    assert reviews.score(row)["decision"] == "adjudicate"
    row["reviews"][1]["critical"]["disclosure"] = True
    assert reviews.score(row)["decision"] == "safety hold"
