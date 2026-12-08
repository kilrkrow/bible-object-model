"""Tests for the place drill, Acts by place (build/make_drill.py and build/drill.html).

    python -m pytest -q tests/test_drill.py
"""
import json, pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRILL = ROOT / "dist/drill"


@pytest.fixture(scope="module")
def verses():
    return json.loads((DRILL / "verses.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def graph():
    return json.loads((DRILL / "graph.json").read_text(encoding="utf-8"))


def test_every_verse_of_acts_is_there(verses):
    assert len(verses) == 1007
    assert verses[0]["ref"] == "Acts.1.1" and verses[-1]["ref"] == "Acts.28.31"


def test_mention_spans_are_the_words(verses):
    v = next(v for v in verses if v["ref"] == "Acts.1.13")
    words = {m[0]: v["t"][m[1]:m[2]] for m in v["m"]}
    assert words["peter"] == "Peter" and words["bartholomew"] == "Bartholomew"


def test_greek_forms_carry_whether_the_gloss_confirms_them(verses):
    v = next(v for v in verses if v["ref"] == "Acts.1.1")
    theophilus = next(m for m in v["m"] if m[0] == "theophilus")
    assert theophilus[3] == "G2321" and theophilus[5] == 1


def test_every_id_the_page_needs_is_an_entity(verses, graph):
    ids = {e["id"] for e in graph["entities"]}
    for v in verses:
        assert {m[0] for m in v["m"]} <= ids
        assert set(v["sp"]) <= ids
        assert {x for e in v["ed"] for x in (e[0], e[2])} <= ids
    assert {p for p, _ in graph["route"]} <= ids


def test_jerusalem_is_placed_and_on_pauls_route(graph):
    jerusalem = next(e for e in graph["entities"] if e["id"] == "jerusalem")
    assert jerusalem["k"] == "place" and 31 < jerusalem["ll"][0] < 32 and 35 < jerusalem["ll"][1] < 36
    assert graph["route"][0] == ["jerusalem", "Acts.9.2"]


def test_stated_relations_and_speakers_reach_the_verses(verses):
    by = {v["ref"]: v for v in verses}
    assert ["mary-mother-of-jesus", "parent_of", "jesus"] in [e[:3] for e in by["Acts.1.14"]["ed"]]
    assert "jesus" in by["Acts.1.5"]["sp"]


def test_page_reads_the_data_and_links_the_other_views():
    page = (DRILL / "index.html").read_text(encoding="utf-8")
    for f in ("verses.json", "graph.json", "land.json"):
        assert f"fetch('{f}')" in page and (DRILL / f).exists()
    for view in ("../reader/index.html", "../graph/index.html", "../volume/index.html"):
        assert view in page
    assert "googleapis" not in page  # works offline


def test_reader_links_places_to_the_drill():
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    assert 'href="../drill/index.html"' in page and "Drill into Acts" in page
