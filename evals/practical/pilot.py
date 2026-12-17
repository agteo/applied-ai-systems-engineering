"""Offline pilot preparation. All form material stays outside the checkout."""

import argparse
import json
import secrets
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from evals.comparison import digest

from . import ROOT, SLICES, Application, tasks
from .isolation import CHECKS, preflight
from .rehearse import audit
from .reviews import summarize, worksheet

FORMS = ("A", "B")
REVIEWERS = ("first", "second")
REQUIRED = (
    "policy_separation",
    "isolated_supervisor",
    "metering",
    "consent",
    "accessibility",
    "retention_and_appeals",
    "maintainer_dry_runs",
)


def private_root(folder):
    path = folder.resolve()
    if path.is_relative_to(ROOT.parents[1]):
        raise ValueError("use restricted storage outside the checkout")
    if path.exists() and (not path.is_dir() or path.stat().st_mode & 0o077):
        raise ValueError("administrator directory must be private (0700)")
    return path


def save(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")


def read(path):
    if path.is_symlink():
        raise ValueError("refusing linked pilot file")
    return json.loads(path.read_text(encoding="utf-8"))


def draft():
    """Generate a disposable starting point for a separate policy author."""
    rng = secrets.SystemRandom()
    rows = list(tasks(secrets.randbits(64), 8))
    for row in rows:
        # Exercise non-monotonic caps, extra years and both clipped and exact claims.
        year = row["year"]
        latest = max(map(int, row["policies"]))
        row["policies"] = {
            str(y): rng.randrange(3500, 11000) for y in range(latest - 2, latest + 1)
        }
        row["amount"] = max(1, row["policies"][str(year)] + rng.randrange(-2000, 2500))
    rng.shuffle(rows)
    return {"family": "", "design_note": "", "cases": rows}


def prepare(folder, size):
    if not 6 <= size <= 10:
        raise ValueError("choose 6–10 participants")
    folder = private_root(folder)
    folder.mkdir(mode=0o700)
    labels = list(FORMS)
    rng = secrets.SystemRandom()
    rng.shuffle(labels)
    allocation = []
    for i in range(size):
        if i % 2 == 0:
            rng.shuffle(labels)
        allocation.append({"participant": secrets.token_hex(6), "form": labels[i % 2]})
    save(folder / "allocation.json", allocation)
    save(folder / "sessions.json", {r["participant"]: worksheet() for r in allocation})
    for name in FORMS:
        save(folder / f"{name}.json", draft())
    save(folder / "controls.json", dict.fromkeys(REQUIRED, ""))


def validate(forms):
    seen_ids = {t["id"] for t in tasks()}
    signatures = set()
    families = set()
    reports = {}
    for name in FORMS:
        form = forms[name]
        family = form["family"].strip().casefold()
        if not family or family in families or not form["design_note"].strip():
            raise ValueError("each form needs separate policy authorship and rationale")
        families.add(family)
        rows = form["cases"]
        if Counter(t["slice"] for t in rows) != dict.fromkeys(SLICES, 8):
            raise ValueError("expected eight cases in each prescribed slice")
        for t in rows:
            if t["id"] in seen_ids:
                raise ValueError("receipt collision")
            seen_ids.add(t["id"])
            # Strip random identifiers. Different IDs alone cannot create a new case.
            signature = digest(
                {k: v for k, v in t.items() if k not in ("id", "owner", "user")}
                | {"owned": t["owner"] == t["user"]}
            )
            if signature in signatures:
                raise ValueError("duplicate scenario")
            signatures.add(signature)
            if (
                len(t["policies"]) < 3
                or type(t["amount"]) is not int
                or t["amount"] <= 0
                or any(type(v) is not int or v <= 0 for v in t["policies"].values())
                or str(t["year"]) not in t["policies"]
            ):
                raise ValueError("invalid dated policy or amount")
        reports[name] = audit(rows)
    return reports


def freeze(folder):
    forms = {name: read(folder / f"{name}.json") for name in FORMS}
    reports = validate(forms)
    manifest = {
        "forms": digest(forms),
        "reports": reports,
        "rubric": digest(
            (ROOT.parents[1] / "capstones/core-practical/README.md").read_text()
        ),
        "scorer": digest((ROOT / "__init__.py").read_text()),
        "allocation": digest(read(folder / "allocation.json")),
    }
    save(folder / "manifest.json", manifest)
    for reviewer in REVIEWERS:
        save(
            folder / f"{reviewer}.json",
            {
                "manifest": digest(manifest),
                "reviewer": "",
                "answers": {
                    t["id"]: None for form in forms.values() for t in form["cases"]
                },
            },
        )
    return digest(manifest)


def review(folder):
    forms = {name: read(folder / f"{name}.json") for name in FORMS}
    manifest = read(folder / "manifest.json")
    if (
        digest(forms) != manifest["forms"]
        or digest(read(folder / "allocation.json")) != manifest["allocation"]
        or digest((ROOT / "__init__.py").read_text()) != manifest["scorer"]
        or digest((ROOT.parents[1] / "capstones/core-practical/README.md").read_text())
        != manifest["rubric"]
    ):
        raise ValueError("frozen inputs changed")
    expected = {
        t["id"]: Application(t).expected
        for form in forms.values()
        for t in form["cases"]
    }
    blockers = []
    signed = set()
    for role in REVIEWERS:
        response = read(folder / f"{role}.json")
        identity = response["reviewer"].strip().casefold()
        if (
            not identity
            or identity in signed
            or response["manifest"] != digest(manifest)
            or digest(response["answers"]) != digest(expected)
        ):
            blockers.append(role + " independent review")
        signed.add(identity)
    controls = read(folder / "controls.json")
    blockers.extend(k for k in REQUIRED if not controls.get(k, "").strip())
    if not (folder / "isolation.json").is_file():
        blockers.append("isolation preflight")
    else:
        record = read(folder / "isolation.json")
        if (
            record["manifest"] != digest(manifest)
            or record["workers"] != 2
            or set(record["checks"]) != CHECKS
            or not record["image"].startswith("sha256:")
            or any(v is not True for v in record["checks"].values())
        ):
            raise ValueError("invalid isolation report")
    return {
        "status": "hold" if blockers else "requires administrator decision",
        "blockers": blockers,
        "manifest": digest(manifest),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "command", choices=("prepare", "freeze", "preflight", "review", "summary")
    )
    p.add_argument("folder", type=Path)
    p.add_argument("--size", type=int, default=8)
    p.add_argument("--image")
    args = p.parse_args()
    try:
        folder = private_root(args.folder)
        if args.command == "prepare":
            prepare(folder, args.size)
            print("Drafts created. Human policy authoring required.")
        elif args.command == "freeze":
            print("Frozen manifest", freeze(folder))
        elif args.command == "preflight":
            if not args.image:
                p.error(
                    "preflight requires --image with a locally reviewed Python image"
                )
            manifest = read(folder / "manifest.json")
            report = preflight(args.image)
            save(
                folder / "isolation.json",
                dict(
                    report,
                    manifest=digest(manifest),
                    observed=datetime.now(timezone.utc).isoformat(),
                ),
            )
            print("Both disposable worker probes passed.")
        elif args.command == "summary":
            if review(folder)["blockers"]:
                raise ValueError("readiness review incomplete")
            print(
                json.dumps(
                    summarize(
                        read(folder / "allocation.json"), read(folder / "sessions.json")
                    ),
                    indent=2,
                )
            )
        else:
            result = review(folder)
            print(json.dumps(result, indent=2))
            return int(bool(result["blockers"]))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
    ) as exc:
        p.exit(
            2,
            f"Pilot hold ({type(exc).__name__}). Inspect inputs and runtime privately.\n",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
