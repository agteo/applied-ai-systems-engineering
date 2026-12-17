import json
from collections import Counter

from studio import catalog
from studio.__main__ import pages


def test_complete_map_and_filters():
    c = catalog()
    assert [l["n"] for l in c["levels"]] == list(range(1, 8))
    for level in c["levels"]:
        assert all(0 < n < level["n"] for n in level["requires"])
        assert level["path"] in c["docs"]
    assert Counter(i["kind"] for i in c["items"]) == {
        "Lesson": 52,
        "Lab": 42,
        "Project": 8,
    }
    assert len({i["path"] for i in c["items"]}) == len(c["items"])
    for item in c["items"]:
        assert item["path"] in c["docs"]
        if item["kind"] == "Lab":
            assert item["minutes"] > 0 and item["topic"] and item["description"]
    assert len({r["id"] for r in c["paths"]}) == 8
    for path in c["paths"]:
        assert (
            path["projects"] and path["transitions"] and path["skills"] and path["gaps"]
        )
        assert set(path["levels"] + path["optional"]) <= set(range(1, 8))
    assert len(c["resources"]) >= 30
    for r in c["resources"]:
        assert r["url"].startswith("https://") and r["levels"] and r["details"]


def test_catalog_is_public_material_only():
    routes = pages()
    assert set(routes) == {"/", "/app.js", "/style.css", "/catalog.json"}
    data = json.loads(routes["/catalog.json"][1])
    assert all(path.endswith(".md") for path in data["docs"])
    assert "model_improvement/invoice/README.md" in data["docs"]
    assert "tracks/competency-matrix.md" in data["docs"]
    assert data["industry"]["education"] and data["industry"]["jobs"]
