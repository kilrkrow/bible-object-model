"""Tests for the graph viewer's search box ranking (build/make_graph.py).

The ranking is a pure JS function embedded in the page between /*RANK-START*/ and /*RANK-END*/, with a Python
twin (rank_nodes, search_decision). These tests check the rules on the twin, and run the page's own JS in Node
(when Node is installed) to check it gives exactly the same answers. The DOM wiring (Enter, arrows, Escape, the
pick list) is not covered here; it was checked by hand in a browser.
"""
import json, pathlib, re, shutil, subprocess, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import make_graph  # noqa: E402

QUERIES = ["jesus", "Jesus", "  JESUS ", "james", "paul", "Paul", "peter", "antioch", "agrippa", "festus", "a",
           "son of", "xyzzy", "j.*", "(", "rome", "speech", ""]


@pytest.fixture(scope="module")
def nodes():
    return make_graph.graph_data()["nodes"]


def decide(nodes, q):
    return make_graph.search_decision(make_graph.rank_nodes(nodes, q))


def test_jesus_goes_to_jesus_not_james(nodes):
    assert decide(nodes, "jesus") == {"go": "jesus"}
    assert decide(nodes, "Jesus") == {"go": "jesus"}


def test_paul_goes_to_paul(nodes):
    assert decide(nodes, "paul") == {"go": "paul"}


def test_james_offers_a_list(nodes):
    d = decide(nodes, "james")
    assert "pick" in d and 2 <= len(d["pick"]) <= 8
    jameses = {n["id"] for n in nodes if n["id"].startswith("james-") and n["kind"] == "person"}
    assert jameses <= set(d["pick"])
    # everything actually called James comes before entries that only mention James in a brief
    called = jameses | {"james-council"}
    assert set(d["pick"][:len(called)]) == called


def test_unknown_name_is_no_match(nodes):
    assert decide(nodes, "xyzzy") == {"none": True}
    assert make_graph.rank_nodes(nodes, "   ") == []


def test_tiers_and_ties(nodes):
    r = make_graph.rank_nodes(nodes, "antioch")
    tiers = [t for t, _ in r]
    assert tiers == sorted(tiers)
    for (t1, a), (t2, b) in zip(r, r[1:]):
        if t1 == t2:
            assert (-a["degree"], a["label"].lower(), a["id"]) <= (-b["degree"], b["label"].lower(), b["id"])
    assert all(n["degree"] > 0 for n in nodes)


def test_regex_characters_are_literal(nodes):
    assert decide(nodes, "j.*") == {"none": True}
    make_graph.rank_nodes(nodes, "(")  # must not raise


def test_page_js_matches_python_twin(nodes, tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed; the Python twin was tested, the page's JS was not")
    src = make_graph.PAGE
    js = re.search(r"/\*RANK-START\*/(.*?)/\*RANK-END\*/", src, re.S).group(1)
    script = tmp_path / "rank.js"
    script.write_text(js + "\nconst [nodes, qs] = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n"
                      "console.log(JSON.stringify(qs.map(q => { const r = rankNodes(nodes, q);"
                      " return [r.map(x => [x.tier, x.n.id]), searchDecision(r)]; })));\n", encoding="utf-8")
    out = subprocess.run([node, str(script)], input=json.dumps([nodes, QUERIES]), capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    got = json.loads(out)
    for q, (ranked, decision) in zip(QUERIES, got):
        want = make_graph.rank_nodes(nodes, q)
        assert ranked == [[t, n["id"]] for t, n in want], q
        assert decision == make_graph.search_decision(want), q
