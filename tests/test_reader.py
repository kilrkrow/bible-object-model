"""Tests for the book companion (build/make_reader.py): its data must agree with the core file.

    python -m pytest -q tests/test_reader.py
"""
import csv, pathlib, re, sqlite3, sys
from collections import Counter

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import make_reader  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def data():
    return make_reader.reader_data(CORE)


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


def test_list_counts_match_mentions(data, db):
    want = Counter(dict(db.execute("SELECT entity_id, count(*) FROM mentions WHERE ref LIKE 'Acts.%' GROUP BY entity_id")))
    lists = data["lists"]["Acts"]
    got = Counter({i: n for k in ("person", "place", "other") for i, n in lists[k]})
    assert got == want
    kinds = dict(db.execute("SELECT id, kind FROM entities"))
    assert all(kinds[i] == "person" for i, _ in lists["person"]) and all(kinds[i] == "place" for i, _ in lists["place"])
    n_person = db.execute("SELECT count(DISTINCT m.entity_id) FROM mentions m JOIN entities e ON e.id=m.entity_id "
                          "WHERE e.kind='person' AND m.ref LIKE 'Acts.%'").fetchone()[0]
    assert len(lists["person"]) == n_person and len(lists["place"]) > 50


def test_every_mention_is_carried(data, db):
    total = db.execute("SELECT count(*) FROM mentions").fetchone()[0]
    assert sum(len(v) for v in data["mentions"].values()) == total
    for eid, n in db.execute("SELECT entity_id, count(*) FROM mentions GROUP BY entity_id"):
        assert len(data["mentions"][eid]) == n


def test_mention_highlights_match_verse_text(data):
    for eid, ms in data["mentions"].items():
        for ref, pos, surface in ms:
            assert data["verses"][ref][pos:pos + len(surface)] == surface, (eid, ref, pos)


def test_edge_highlights_match_verse_text(data):
    assert data["edges"]
    for e in data["edges"]:
        assert data["verses"][e["ref"]][e["start"]:e["end"]] == e["quote"], e["id"]
        assert e["subject"] in data["entities"] and e["object"] in data["entities"]
        assert e["type"] in data["types"] and data["types"][e["type"]]["accessor"]


def test_two_jameses_of_acts_1_13_are_distinct(data):
    text = data["verses"]["Acts.1.13"]
    at = {pos: eid for eid, ms in data["mentions"].items() for ref, pos, s in ms if ref == "Acts.1.13" and s == "James"}
    starts = [m.start() for m in re.finditer(r"\bJames\b", text)]
    rows = [r for r in csv.DictReader(open(ROOT / "curation/occurrence_choices.csv", encoding="utf-8"))
            if r["ref"] == "Acts.1.13" and r["form"] == "James"]
    assert len(rows) >= 2
    for r in rows:  # each curated occurrence lands on the entity the curation chose
        assert at[starts[int(r["occurrence"]) - 1]] == r["id"]
    assert len({at[p] for p in starts}) == len(starts) >= 2
    assert "james-son-of-zebedee" in at.values() and "james-son-of-alphaeus" in at.values()
    # each has its own page with its own verse list
    assert data["mentions"]["james-son-of-zebedee"] != data["mentions"]["james-son-of-alphaeus"]


def test_appearances_in_canonical_order(data):
    from bibleobj.graph import ref_order
    for ms in data["mentions"].values():
        keys = [(ref_order(r), p) for r, p, _ in ms]
        assert keys == sorted(keys)


def test_other_books_fall_back_honestly(data):
    assert [b["osis"] for b in data["books"] if b["indexed"]] == list(data["lists"]) == ["Ruth", "Acts"]  # canonical order
    assert len(data["books"]) == 66
    page = make_reader.render(data)
    assert "Names not yet indexed" in page


def test_core_only_and_deterministic(data):
    assert make_reader.render(data) == make_reader.render(make_reader.reader_data(CORE))
    assert "theographic" not in make_reader.render(data).lower()


def test_graph_and_reader_link_both_ways():
    graph = (ROOT / "build/make_graph.py").read_text(encoding="utf-8")
    reader = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "#node/" in graph and "../reader/index.html" in graph and "#entity/" in graph and "#verse/" in graph
    assert "../graph/index.html#node/" in reader


TIPNR_CREDIT = (
    "Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), "
    "CC BY 4.0. Changed: see the corrections table."
)


def test_verse_prev_next_in_canonical_order(data):
    from bibleobj.graph import ref_order
    refs = data["refs"]
    assert refs == sorted(data["verses"], key=ref_order)
    assert refs[refs.index("Acts.1.9") + 1] == "Acts.1.10"
    assert refs[refs.index("Acts.1.26") + 1] == "Acts.2.1"
    assert refs[refs.index("Acts.2.1") - 1] == "Acts.1.26"
    # json.dumps(..., sort_keys=True) reorders the verses map as strings; the
    # shipped refs array must still give canonical neighbours after embedding.
    import json
    embedded = json.loads(json.dumps(data, ensure_ascii=False, sort_keys=True))
    er = embedded["refs"]
    assert er[er.index("Acts.1.9") + 1] == "Acts.1.10"
    assert er[er.index("Acts.1.26") + 1] == "Acts.2.1"
    assert er[er.index("Acts.2.1") - 1] == "Acts.1.26"
    assert sorted(embedded["verses"]) != list(er)
    src = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "prevV = verseRefs[i-1]" in src and "nextV = verseRefs[i+1]" in src
    assert "Object.keys(D.verses), prevV" not in src


def test_malformed_hash_falls_back_to_home():
    src = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "try { h = decodeURIComponent(location.hash.slice(1)); }" in src
    assert "catch (err) { return {kind: 'book', arg: '', e: null, hl: null}; }" in src


def test_entity_lookups_ignore_object_prototype():
    src = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "Object.hasOwn(D.entities" in src and "Object.hasOwn(D.mentions" in src
    assert "Object.hasOwn(D.verses, ref)" in src
    assert "const E = D.entities[id];" not in src
    assert "const label = id => D.entities[id]" not in src


def test_reader_credit_line_and_attribution(data):
    page = make_reader.render(data)
    assert TIPNR_CREDIT in page
    assert "Hand-curated relationships for this project, CC BY 4.0." in page
    att = (ROOT / "ATTRIBUTION.md").read_text(encoding="utf-8")
    assert "## Reader" in att
    assert TIPNR_CREDIT in att
    assert "hand-curated relationships" in att.lower()
