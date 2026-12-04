"""A person's other names: the `renamed` relationship (issue #23) and curation/renamed.csv.

    python -m pytest -q tests/test_renamed.py
"""
import json, pathlib, re, sqlite3, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import drafts  # noqa: E402
from bibleobj import Bible  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"
EXPECTED = {  # id: (old, new, ref)
    "naomi": ("Naomi", "Mara", "Ruth.1.20"),
    "peter": ("Simon", "Peter", "Mark.3.16"),
    "paul": ("Saul", "Paul", "Acts.13.9"),
}


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


def test_each_renaming_is_an_edge_with_its_quote_checked(db):
    text = dict(db.execute("SELECT ref, text FROM verses"))
    rows = db.execute('SELECT subject, object, ref, start, "end", quote, attrs, basis, tier FROM edges '
                      "WHERE type='renamed'").fetchall()
    got = {}
    for s, o, ref, a, b, q, attrs, basis, tier in rows:
        assert s == o and text[ref][a:b] == q and basis == "stated in the verse" and tier == "curated"
        names = json.loads(attrs)
        assert names["to"] in q
        got[s] = (names["from"], names["to"], ref)
    assert got == EXPECTED


def test_both_names_are_mentions_of_the_person_in_that_verse(db):
    for eid, (old, new, ref) in EXPECTED.items():
        surfaces = {s for (s,) in db.execute("SELECT surface FROM mentions WHERE entity_id=? AND ref=?", (eid, ref))}
        assert {old, new} <= surfaces, (eid, surfaces)


def test_the_type_reads_by_name():
    b = Bible.open(use_layer=False)
    b.naomi.other_names  # the accessor exists; it lists other people, so a loop on Naomi adds no one to it
    e = b.edges(subject="naomi", type="renamed")[0]
    assert e["attrs"] == {"from": "Naomi", "to": "Mara"}


@pytest.fixture(scope="module")
def ctx(db):
    vtext = dict(db.execute("SELECT ref, text FROM verses WHERE book IN ('Ruth','Mark','Acts')"))
    mentions = db.execute("SELECT entity_id, ref, pos, surface FROM mentions").fetchall()
    return vtext, mentions


def test_bad_rows_are_refused(ctx):
    vtext, mentions = ctx
    good = {"id": "naomi", "old": "Naomi", "new": "Mara", "ref": "Ruth.1.20", "quote": "call me Mara", "note": ""}
    edges, probs = drafts.check_renamed([good], vtext, mentions)
    assert probs == [] and edges[0]["attrs"] == {"from": "Naomi", "to": "Mara"} and edges[0]["subject"] == "naomi"
    for bad, msg in [
        (dict(good, quote="call me Marah"), "quote not in Ruth.1.20"),
        (dict(good, id="ruth"), "'Mara' is not a mention of ruth at Ruth.1.20"),
        (dict(good, quote="Call me not Naomi"), "the quote must hold the new name 'Mara'"),
        (dict(good, old="Mara"), "the old and new names are the same"),
        # Genesis is not name-indexed yet: Abram to Abraham waits (listed in the file's header)
        (dict(good, id="abraham", old="Abram", new="Abraham", ref="Gen.17.5",
              quote="thy name shall be Abraham"), "Gen.17.5 is not a verse of an indexed book"),
    ]:
        _, probs = drafts.check_renamed([bad], vtext, mentions)
        assert any(msg in p for p in probs), (bad, probs)


def test_names_waiting_for_indexing_are_listed_not_added():
    header, rows = drafts.read_commented_csv(ROOT / "curation/renamed.csv")
    waiting = " ".join(header)
    for x in ("Abram to Abraham (Gen.17.5)", "Sarai to Sarah (Gen.17.15)", "Jacob to Israel (Gen.32.28"):
        assert x in waiting
    assert {r["ref"].split(".")[0] for r in rows} <= {"Ruth", "Mark", "Acts"}


def _page_data(path):
    page = (ROOT / path).read_text(encoding="utf-8")
    return page, json.loads(re.search(r"const D = (.*);\n", page).group(1))


def test_reader_shows_the_other_name_on_the_persons_page():
    page, data = _page_data("dist/reader/index.html")
    ren = [e for e in data["edges"] if e["type"] == "renamed"]
    assert {e["subject"]: tuple(e["names"].values()) for e in ren} == {k: v[:2] for k, v in EXPECTED.items()}
    assert all(e["names"] is None for e in data["edges"] if e["type"] != "renamed")
    assert "function otherNames(id)" in page and "${otherNames(id)}" in page
    assert "if (e.names) continue;" in page  # not listed again with the relationships


def test_graph_reads_a_renaming_as_old_to_new():
    page, data = _page_data("dist/graph/index.html")
    ren = {e["from"]: e["names"] for e in data["edges"] if e["type"] == "renamed"}
    assert ren == {k: list(v[:2]) for k, v in EXPECTED.items()}
    assert "(other name of ${esc(a)})" in page
