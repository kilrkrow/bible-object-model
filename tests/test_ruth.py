"""Ruth: the second book with names indexed. Checks the text, every name, the Acts-style traps, and the genealogy.

    python -m pytest -q tests/test_ruth.py
"""
import json, pathlib, re, sqlite3
from collections import Counter

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


@pytest.fixture(scope="module")
def text(db):
    return dict(db.execute("SELECT ref, text FROM verses WHERE book='Ruth'"))


def test_text_matches_source(db, text):
    d = json.loads((ROOT / "sources/kjv/Ruth.json").read_text(encoding="utf-8"))
    src = {f"Ruth.{c['chapter']}.{v['verse']}": v["text"] for c in d["chapters"] for v in c["verses"]}
    assert text == src and len(src) == 85
    assert db.execute("SELECT chapters, verses FROM books WHERE osis='Ruth'").fetchone() == (4, 85)


def test_every_mention_sits_on_its_text(db, text):
    for eid, ref, pos, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Ruth.%'"):
        assert text[ref][pos:pos + len(s)] == s, (eid, ref, pos, s)


def test_one_mention_per_name_in_the_text(db, text):
    # every name occurrence is one mention; LORD is the one known gap (TIPNR tags divine names only in 1:20-21)
    allt = " ".join(text.values())
    got = Counter(re.sub(r"[’']s$", "", s) for (s,) in db.execute("SELECT surface FROM mentions WHERE ref LIKE 'Ruth.%'"))
    for w, n in got.items():
        k = len(re.findall(r"(?<![A-Za-z])" + re.escape(w) + r"(?![a-z])", allt))
        assert n == k or w == "LORD", (w, n, k)


def test_every_tipnr_reference_in_ruth_has_a_form():
    rep = json.loads((ROOT / "dist/build-report.json").read_text(encoding="utf-8"))
    assert not [u for u in rep["tipnr_refs_without_kjv_form"] if u[1].startswith("Ruth.")]


@pytest.mark.parametrize("ref,surface,eid", [
    ("Ruth.4.12", "Judah", "judah"),             # 'whom Tamar bare unto Judah': the patriarch
    ("Ruth.1.7", "Judah", "judah-land"),         # 'the land of Judah': the territory
    ("Ruth.1.1", "Bethlehemjudah", "bethlehem"),  # one KJV word, one mention
    ("Ruth.1.2", "Ephrathites", "ephrathites"),
    ("Ruth.2.2", "Moabitess", "moabites"),
    ("Ruth.2.6", "Moabitish", "moabites"),
    ("Ruth.1.20", "Mara", "naomi"),              # 'call me Mara'
    ("Ruth.4.18", "Pharez", "perez"),
    ("Ruth.4.11", "Ephratah", "bethlehem"),
])
def test_hard_names_resolve(db, ref, surface, eid):
    rows = db.execute("SELECT entity_id FROM mentions WHERE ref=? AND surface=?", (ref, surface)).fetchall()
    assert rows and {r[0] for r in rows} == {eid}, rows


def test_no_judah_inside_bethlehemjudah(db):
    assert not db.execute("SELECT * FROM mentions WHERE entity_id IN ('judah','judah-land') "
                          "AND ref IN ('Ruth.1.1','Ruth.1.2')").fetchall()


def test_genealogy_pharez_to_david(db):
    chain = ["perez", "hezron", "ram", "amminadab", "nahshon", "salmon", "boaz", "obed", "jesse", "david"]
    for a, b in zip(chain, chain[1:]):
        row = db.execute("SELECT ref, quote, basis FROM edges WHERE subject=? AND type='parent_of' AND object=? "
                         "AND ref LIKE 'Ruth.%'", (a, b)).fetchone()
        assert row and row[2] == "stated in the verse", (a, b, row)


def test_edges_quote_their_verse_and_the_inference_is_labelled(db, text):
    rows = db.execute('SELECT subject, type, object, ref, start, "end", quote, basis FROM edges WHERE ref LIKE \'Ruth.%\'').fetchall()
    assert len(rows) >= 26
    for s, t, o, ref, a, b, q, basis in rows:
        assert text[ref][a:b] == q, (s, t, o, ref)
    basis = {(s, t, o): b for s, t, o, *_, b in rows}
    assert basis[("chilion", "spouse_of", "orpah")].startswith("inferred")
    assert all(b == "stated in the verse" for k, b in basis.items() if k != ("chilion", "spouse_of", "orpah"))


def test_review_covers_every_entity_named_in_ruth(db):
    review = (ROOT / "reports/ruth-review.md").read_text(encoding="utf-8")
    for (eid,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Ruth.%'"):
        assert f"`{eid}`" in review, eid
