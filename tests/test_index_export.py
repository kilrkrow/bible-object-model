"""Tests for the pgDoc annotation export (build/make_index.py -> dist/index-acts.json).

    python -m pytest -q tests/test_index_export.py
"""
import json, pathlib, re, sqlite3, sys
from collections import Counter

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import make_index  # noqa: E402
from bibleobj.graph import ref_order  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def data():
    return make_index.index_data("Acts", CORE)


@pytest.fixture(scope="module")
def text():
    db = sqlite3.connect(CORE)
    return dict(db.execute("SELECT ref, text FROM verses WHERE translation='KJV'"))


def test_shape(data):
    assert data["schema"] == "bibleobj-index/1" and data["book"] == "Acts"
    assert set(data) == {"schema", "source", "book", "entries", "edges", "edgeTypes"}
    assert data["source"]["translation"] == "KJV" and data["source"]["licence"] == "CC BY 4.0"
    assert re.fullmatch(r"[0-9a-f]{64}", data["source"]["dataHash"])
    for e in data["entries"]:
        assert set(e) == {"id", "kind", "label", "brief", "mentions"}
        assert all(set(m) == {"ref", "pos", "len", "surface"} for m in e["mentions"])
    assert all(set(x) == {"id", "subject", "type", "object", "ref", "start", "end", "quote", "basis"} for x in data["edges"])
    assert all(set(t) == {"type", "inverse", "accessor", "inverse_accessor", "category", "description"} for t in data["edgeTypes"])


def test_attribution_lines_come_from_attribution_md(data):
    att = (ROOT / "ATTRIBUTION.md").read_text(encoding="utf-8")
    assert "Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table." in att
    assert "public domain (Crown rights apply in the UK)" in att
    assert data["source"]["attribution"] == make_index.ATTRIBUTION


def test_positions_match_verse_text(data, text):
    for e in data["entries"]:
        for m in e["mentions"]:
            assert m["ref"].startswith("Acts.")
            assert text[m["ref"]][m["pos"]:m["pos"] + m["len"]] == m["surface"], (e["id"], m)
    for x in data["edges"]:
        assert text[x["ref"]][x["start"]:x["end"]] == x["quote"], x["id"]


def test_counts_equal_mentions(data):
    db = sqlite3.connect(CORE)
    want = Counter(dict(db.execute("SELECT entity_id, count(*) FROM mentions WHERE ref LIKE 'Acts.%' "
                                    "AND entity_id NOT IN (SELECT id FROM entities WHERE kind='unnamed') GROUP BY entity_id")))
    assert Counter({e["id"]: len(e["mentions"]) for e in data["entries"]}) == want
    # every edge touching an entity named in Acts (Ruth's family edges, say, are in only when one end is named in Acts)
    touching = db.execute("SELECT count(*) FROM edges WHERE subject IN (SELECT entity_id FROM mentions WHERE ref LIKE 'Acts.%') "
                          "OR object IN (SELECT entity_id FROM mentions WHERE ref LIKE 'Acts.%')").fetchone()[0]
    assert len(data["edges"]) == touching
    assert len(data["edgeTypes"]) == db.execute("SELECT count(*) FROM edge_types").fetchone()[0]


def test_order(data):
    keys = [(e["label"].lower(), e["id"]) for e in data["entries"]]
    assert keys == sorted(keys) and len({e["id"] for e in data["entries"]}) == len(keys)
    for e in data["entries"]:
        ms = [(ref_order(m["ref"]), m["pos"]) for m in e["mentions"]]
        assert ms == sorted(ms)
    es = [(ref_order(x["ref"]), x["start"], x["id"]) for x in data["edges"]]
    assert es == sorted(es)


def test_acts_1_13_jameses_are_distinct_entries(data, text):
    at = {m["pos"]: e["id"] for e in data["entries"] for m in e["mentions"]
          if m["ref"] == "Acts.1.13" and m["surface"] == "James"}
    starts = [m.start() for m in re.finditer(r"\bJames\b", text["Acts.1.13"])]
    assert sorted(at) == starts and len(set(at.values())) == len(starts) >= 2
    assert {"james-son-of-zebedee", "james-son-of-alphaeus"} <= set(at.values())


def test_byte_identical_and_core_only(data):
    a = make_index.render(data)
    assert a == make_index.render(make_index.index_data("Acts", CORE))
    assert "theographic" not in a.lower()
    # no Theographic fields: nothing beyond the agreed keys (checked in test_shape) and no share-alike licence
    assert "BY-SA" not in a
    json.loads(a)
