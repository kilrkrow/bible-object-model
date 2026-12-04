"""Tests for the graph viewer at scale (build/make_graph.py, plan slice 9 in docs/relations-plan.md).

The neighbourhood walk is a pure JS function embedded in the page between /*HOOD-START*/ and /*HOOD-END*/, with a
Python twin (neighbourhood). These tests check the rules on the twin, run the page's own JS in Node (when Node is
installed) to check it agrees, and check the data the page needs: each edge's book and drafted flag, and the
books in Bible order. The DOM wiring (book select, step buttons, drafted switch, the "too many" message) and the
speed with 6,000 synthetic edges were checked by hand in a browser.
"""
import json, random, re, shutil, subprocess, sys
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import make_graph  # noqa: E402
from make_volume import OSIS  # noqa: E402


@pytest.fixture(scope="module")
def data():
    return make_graph.graph_data()


def synthetic(n_nodes=900, n_edges=4000, seed=3):
    rnd = random.Random(seed)
    ids = [f"n{i}" for i in range(n_nodes)]
    edges = []
    for i in range(n_edges):
        a = "hub" if i % 15 == 0 else rnd.choice(ids)
        b = rnd.choice(ids[:200]) if rnd.random() < 0.5 else rnd.choice(ids)
        if a != b:
            edges.append({"id": i, "from": a, "to": b})
    return edges


def test_every_edge_knows_its_book_and_whether_it_is_drafted(data):
    for e in data["edges"]:
        assert e["book"] == e["ref"].split(".")[0]
        assert e["drafted"] == (e["basis"] or "").startswith("drafted")
    assert data["drafted"] == sum(e["drafted"] for e in data["edges"])


def test_books_are_in_bible_order_with_counts(data):
    osis = [b[0] for b in data["books"]]
    assert osis == sorted(osis, key=OSIS.index)
    assert {b[0]: b[2] for b in data["books"]}["Acts"] == sum(e["book"] == "Acts" for e in data["edges"])
    assert sum(b[2] for b in data["books"]) == len(data["edges"])
    assert dict((b[0], b[1]) for b in data["books"])["1Cor"] == "1 Corinthians"


def test_drafted_basis_values_from_the_plan():
    assert make_graph.is_drafted("drafted") and make_graph.is_drafted("drafted+pronoun")
    assert not make_graph.is_drafted("stated in the verse") and not make_graph.is_drafted(None)


def test_one_step_is_the_centre_and_its_neighbours(data):
    near, ids, hops = make_graph.neighbourhood(data["edges"], "paul", 1)
    assert hops == 1 and "paul" in near
    touching = {e["id"] for e in data["edges"] if "paul" in (e["from"], e["to"])}
    assert touching <= ids
    assert all(e["from"] in near and e["to"] in near for e in data["edges"] if e["id"] in ids)


def test_two_steps_reach_further_unless_over_the_cap():
    edges = synthetic()
    one, _, _ = make_graph.neighbourhood(edges, "n5", 1)
    two, _, h = make_graph.neighbourhood(edges, "n5", 2, cap=10_000)
    assert h == 2 and one < two
    capped, _, h = make_graph.neighbourhood(edges, "hub", 2, cap=50)
    assert h == 1 and capped == make_graph.neighbourhood(edges, "hub", 1)[0]


def test_limits_are_in_the_page_data(data):
    assert data["limits"] == {"whole": make_graph.WHOLE_MAX, "hood": make_graph.HOOD_MAX}
    assert len(data["edges"]) <= make_graph.WHOLE_MAX  # today's graph still opens whole


def test_page_has_its_scale_controls():
    page = make_graph.PAGE
    for needle in ('id="book"', 'id="drafted"', 'data-h="2"', 'id="empty"', "dashes: e.drafted",
                   "too many to draw at once", "Drafted by a model, not yet checked."):
        assert needle in page, needle


@pytest.mark.parametrize("centre,hops,cap", [("hub", 1, 400), ("hub", 2, 400), ("n7", 2, 10_000), ("n7", 2, 30),
                                             ("absent", 2, 400)])
def test_page_js_matches_python_twin(tmp_path, centre, hops, cap):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed; the Python twin was tested, the page's JS was not")
    js = re.search(r"/\*HOOD-START\*/(.*?)/\*HOOD-END\*/", make_graph.PAGE, re.S).group(1)
    script = tmp_path / "hood.js"
    script.write_text(js + "\nconst [edges, c, h, cap] = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n"
                      "const r = neighbourhood(edges, c, h, cap);\n"
                      "console.log(JSON.stringify([[...r.nodes].sort(), [...r.ids].sort((a, b) => a - b), r.hops]));\n",
                      encoding="utf-8")
    edges = synthetic()
    out = subprocess.run([node, str(script)], input=json.dumps([edges, centre, hops, cap]), capture_output=True,
                         text=True, encoding="utf-8", check=True).stdout
    near, ids, h = make_graph.neighbourhood(edges, centre, hops, cap)
    assert json.loads(out) == [sorted(near), sorted(ids), h]


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to parse the page script")
def test_graph_script_parses():
    page = (ROOT / "dist/graph/index.html").read_text(encoding="utf-8")
    script = re.findall(r"<script>([\s\S]*?)</script>", page)[-1]
    r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0, 'utf8'))"], input=script,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
