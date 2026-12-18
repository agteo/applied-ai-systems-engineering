"""Audit the public checkout and regenerate the cross-level lab reference guide."""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote

from scripts.check_lab_depth import CHECK_HEADINGS, audit_lab
from studio import ROOT, catalog

GUIDE = ROOT / "curriculum/lab-references.md"
LINK = re.compile(r"\]\(([^ )]+)\)")


def local_links(path, body, files):
    """Only ordinary relative Markdown links and heading fragments are in scope."""
    for url in LINK.findall(body):
        filename, _, anchor = url.partition("#")
        if ":" in filename or anchor.startswith("/"):
            continue
        target = (path.parent / unquote(filename)).resolve() if filename else path
        if target not in files:
            if (
                target.is_dir()
                and any(p.is_relative_to(target) for p in files)
                and target.is_relative_to(ROOT)
            ):
                continue
            yield f"{path.name} missing target {url}"
        elif anchor and target.suffix == ".md":
            titles = re.findall(r"^#+ (.+)", files[target], re.MULTILINE)
            ids = {
                re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                for title in titles
            }
            if unquote(anchor) not in ids:
                yield f"{path.name} missing section {url}"


def journeys(data):
    labs = {i["path"]: i for i in data["items"] if i["kind"] == "Lab"}
    for level in data["levels"]:
        n = level["n"]
        overview = data["docs"][level["path"]]
        for item in labs.values():
            if item["level"] == n:
                name = Path(item["path"]).name
                if (
                    not name.startswith(f"lab-{item['number']:02}-")
                    or f"(labs/{name})" not in overview
                ):
                    yield f"Check the lab number and overview link for {name}"
    for role in data["paths"]:
        steps = role["practice"]
        levels = [labs[path]["level"] for path in steps]
        if (
            len(set(steps)) != len(steps)
            or list(dict.fromkeys(levels)) != role["levels"]
            or levels != sorted(levels)
        ):
            yield f"{role['id']} practice sequence must cover its focus levels in order"
        if not role["projects"] or not role["assessment"]:
            yield f"{role['id']} missing assessment or project"


def guide(data):
    lines = [
        "# Lab references",
        "",
        "Attempt the lab first. Follow its checks, then inspect the linked implementation,",
        "report or design artifact. Some exercises have multiple valid solutions.",
        "The lab's reference section includes additional evidence and limitations.",
        "",
        "See the [worked review](../examples/strongbench-expense-agent/solutions/level-2/paired-review.md)",
        "for an example of a correct answer that still blocks release.",
        "",
        "To refresh this index, run `python3 -m scripts.check_launch --write`.",
        "",
    ]
    for level in data["levels"]:
        n = level["n"]
        lines.extend(
            [
                f"## Level {n}",
                "",
                level["title"],
                "",
                "| Lab | Self-check | Reference |",
                "| --- | --- | --- |",
            ]
        )
        for item in data["items"]:
            if item["kind"] != "Lab" or item["level"] != n:
                continue
            path = ROOT / item["path"]
            audit = audit_lab(path)
            if not audit.valid:
                raise ValueError(f"Incomplete lab {path}")
            heading = next(
                s.strip()
                for s in data["docs"][item["path"]].splitlines()
                if s.strip() in CHECK_HEADINGS
            )
            anchor = heading[3:].lower().replace(" ", "-")
            targets = [(path.parent / t).resolve() for t in audit.reference_targets]
            example = next(t for t in targets if t.is_file())
            title = (
                example.name
                if example.name not in ("README.md", "__init__.py")
                else example.parent.name
            )
            lab = "../" + item["path"]
            lines.append(
                f"| [{item['number']}. {item['title']}]({lab}) | [Check]({lab}#{anchor}) | [{title}](../{example.relative_to(ROOT).as_posix()}) |"
            )
        lines.append("")
    return "\n".join(lines)


def run_solutions(files, data):
    """Run the complete L1 reference set without writing over learner traces."""
    example = Path("examples/strongbench-expense-agent")
    with TemporaryDirectory() as temp:
        for source in files:
            relative = source.relative_to(ROOT)
            if (
                relative.is_relative_to(example)
                or relative.as_posix() == "evals/strongbench_benchmark/tasks.jsonl"
            ):
                target = Path(temp) / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
        folder = Path(temp) / example
        for lab in data["items"]:
            if lab["level"] == 1 and lab["kind"] == "Lab":
                audit = audit_lab(ROOT / lab["path"])
                source = (audit.path.parent / audit.reference_targets[0]).resolve()
                solution = source.relative_to(ROOT / example)
                subprocess.run(
                    [sys.executable, str(solution)],
                    cwd=folder,
                    stdout=subprocess.DEVNULL,
                    timeout=30,
                    check=True,
                )
                print(f"Passed {solution.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--solutions",
        action="store_true",
        help="Run offline Level 1 references in a temporary copy",
    )
    parser.add_argument(
        "--write", action="store_true", help="Refresh the lab reference index"
    )
    args = parser.parse_args()
    data = catalog()
    index = guide(data)
    if args.write:
        GUIDE.write_text(index, encoding="utf-8")
    problems = list(journeys(data))
    if not GUIDE.exists() or GUIDE.read_text() != index:
        problems.append("Refresh the lab index with --write")
    tracked = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .split("\0")
    )
    files = {}
    for name in filter(None, tracked):
        path = ROOT / name
        if path.is_file() and not path.is_symlink():
            files[path] = (
                path.read_text(encoding="utf-8") if path.suffix == ".md" else ""
            )
    if args.write:
        files[GUIDE] = index
    for path, body in files.items():
        if body:
            problems.extend(local_links(path, body, files))
    for source in data["docs"]:
        if ROOT / source not in files:
            problems.append(f"Studio document outside tracked release: {source}")
    print(
        f"{len(data['paths'])} paths, {len(data['docs'])} studio documents, {sum(p.suffix == '.md' for p in files)} Markdown files"
    )
    for problem in problems:
        print(problem)
    if not problems and args.solutions:
        run_solutions(files, data)
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
