"""Read-only catalog assembled from the checkout. No network calls."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVELS = [
    (
        "Agent & harness engineering",
        "Build a tool-using agent with explicit permissions, checkpoints and trace capture.",
        [],
        [45, 45, 60, 45, 90, 120],
    ),
    (
        "Measurement & evaluation",
        "Design trustworthy graders and test outcomes, actions and state independently.",
        [1],
        [60, 75, 90, 60, 90, 150],
    ),
    (
        "Failure analysis & reliability",
        "Investigate a trace, isolate the cause and turn an incident into a regression test.",
        [2],
        [120, 90, 90, 60, 90],
    ),
    (
        "Agent improvement systems",
        "Choose an intervention, run a paired experiment and defend the release decision.",
        [3],
        [60, 60, 75, 45, 180],
    ),
    (
        "Model improvement & post-training",
        "Compare training with simpler fixes and design a bounded adaptation experiment.",
        [4],
        [60, 60, 120, 90, 90, 120, 120, 90],
    ),
    (
        "Environments & verifiers",
        "Model a workflow and test whether its rewards distinguish legitimate success.",
        [4],
        [60, 75, 90, 90, 75, 90, 180],
    ),
    (
        "RL & agent learning",
        "Train a small policy and compare its claims with verified ledger actions.",
        [5, 6],
        [45, 60, 60, 90, 90, 75, 120],
    ),
]
TOPICS = [
    "Orchestration|Tool contracts|Retrieval|Observability|Routing|Portability",
    "Task design|Scoring|Scoring|Reporting|Calibration|Evaluator integrity",
    "Observability|Diagnosis|Experiment design|Reporting|Release safety",
    "Provenance|Data quality|Task design|Provenance|Experiment design",
    "Model selection|Data quality|Adaptation|Model selection|Release safety|Adaptation|Evaluation|Operations",
    "State|Tool contracts|Task design|Reward design|Isolation|Scoring|Reconciliation",
    "State|Observability|Reward design|Reporting|Reward design|Experiment design|Policy learning",
]


def readings():
    text = (ROOT / "curriculum/references.md").read_text(encoding="utf-8")
    section = "Course"
    companion = {
        "Evaluation Frameworks": [2],
        "Agent And Environment Benchmarks": [2, 6],
        "Post-Training Tooling": [5, 7],
        "Decision And Verifier Systems": [2, 6, 7],
        "ML Prerequisites": [5],
    }
    for line in text.splitlines():
        if line.startswith("#"):
            section = line.lstrip("# ")
        match = re.match(r"(?:\| |- )\[([^]]+)\]\((https://[^)]+)\)(.*)", line)
        if not match:
            continue
        title, url, rest = match.groups()
        if section in companion:
            kind = (
                "Tooling"
                if section in ("Evaluation Frameworks", "Post-Training Tooling")
                else "Reference"
            )
            levels, details = companion[section], rest.lstrip(": ")
        elif section == "Benchmark literacy":
            kind, levels, details = (
                "Benchmark",
                [2],
                rest.strip(" |·").replace(" | ", " · "),
            )
        elif line.startswith("| "):
            kind = "Paper" if section.startswith("Research") else "Course"
            span = re.search(r"L([1-7](?:[–/][1-7])*)", rest).group(1)
            levels = [int(c) for c in span if c.isdigit()]
            if "–" in span:
                levels = list(range(levels[0], levels[-1] + 1))
            details = rest.strip(" |").replace(" | ", " · ")
        else:
            continue
        yield {
            "title": title,
            "url": url,
            "kind": kind,
            "levels": levels,
            "details": details,
        }


def catalog():
    levels, items, docs = [], [], {}
    for directory in (
        "levels",
        "curriculum",
        "tracks",
        "templates",
        "capstones",
        "resources",
        "examples/portfolio",
        "examples/reference-artifacts",
        "examples/strongbench-expense-agent/solutions",
        "rl_reliability",
        "model_improvement/invoice",
        "model_improvement/gateway",
    ):
        for path in sorted((ROOT / directory).rglob("*.md")):
            if (
                path.resolve().is_relative_to(ROOT / directory)
                and not path.is_symlink()
            ):
                docs[path.relative_to(ROOT).as_posix()] = path.read_text(
                    encoding="utf-8"
                )
    for n, (name, goal, requires, times) in enumerate(LEVELS, 1):
        base = next((ROOT / "levels").glob(f"{n:02}-*")).relative_to(ROOT).as_posix()
        levels.append(
            {
                "n": n,
                "title": name,
                "goal": goal,
                "requires": requires,
                "path": base + "/README.md",
            }
        )
        for kind, child in [
            ("Lesson", "lessons"),
            ("Lab", "labs"),
            ("Project", "project"),
        ]:
            folder = base + "/" + child + "/"
            paths = [
                p for p in docs if p.startswith(folder) and not p.endswith("/README.md")
            ]
            for i, p in enumerate(paths):
                heading = re.search(r"^# (.+)", docs[p], re.MULTILINE).group(1)
                item = {
                    "path": p,
                    "title": re.sub(r"^(Lesson|Lab) \d+: ", "", heading),
                    "kind": kind,
                    "level": n,
                    "number": i + 1,
                }
                if kind == "Lab":
                    line = next(
                        x
                        for x in docs[folder + "README.md"].splitlines()
                        if f"({Path(p).name})" in x
                    )
                    item.update(
                        minutes=times[i],
                        topic=TOPICS[n - 1].split("|")[i],
                        description=line.split("|")[2].strip().replace("**", ""),
                        difficulty=(
                            "Introductory"
                            if n < 3 and i < 4
                            else "Advanced"
                            if n > 4
                            else "Intermediate"
                        ),
                        compute={(5, 2): "Optional GPU", (6, 6): "Optional Docker"}.get(
                            (n, i), "CPU"
                        ),
                    )
                items.append(item)

    def data(path):
        return json.loads((ROOT / path).read_text(encoding="utf-8"))

    paths = data("tracks/pathways.json")
    labs = {f"{i['level']}.{i['number']}": i["path"] for i in items if i["kind"] == "Lab"}
    for role in paths:
        role["practice"] = [labs[key] for key in role["practice"]]

    return {
        "levels": levels,
        "items": items,
        "docs": docs,
        "resources": list(readings()),
        "paths": paths,
        "assessment": data("capstones/core-practical/examples.json"),
        "gateway": data("model_improvement/gateway/reference.json"),
        "invoice": data("rl_reliability/invoice-results.json"),
        "industry": data("industry/tracker.json"),
    }
