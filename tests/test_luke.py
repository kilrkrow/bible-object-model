"""Luke: the fifth book with names indexed (relations plan, slice 7, names only). Checks the text, every name, the
people who share a name, the genealogy, and that the reader shows Luke as indexed.

    python -m pytest -q tests/test_luke.py
"""
import json, pathlib, re, sqlite3, sys
from collections import Counter

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "tests"))
CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


@pytest.fixture(scope="module")
def text(db):
    return dict(db.execute("SELECT ref, text FROM verses WHERE book='Luke'"))


def test_text_matches_source(db, text):
    d = json.loads((ROOT / "sources/kjv/Luke.json").read_text(encoding="utf-8"))
    src = {f"Luke.{c['chapter']}.{v['verse']}": v["text"] for c in d["chapters"] for v in c["verses"]}
    assert text == src and len(src) == 1151
    assert db.execute("SELECT chapters, verses FROM books WHERE osis='Luke'").fetchone() == (24, 1151)


def test_every_mention_sits_on_its_text(db, text):
    rows = db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Luke.%'").fetchall()
    assert len(rows) > 650
    for eid, ref, pos, s in rows:
        assert text[ref][pos:pos + len(s)] == s, (eid, ref, pos, s)


# A name the count below may miss, and why: divine names are tagged only where TIPNR tags them (as in the other
# books); 'John' also sits inside 'John the Baptist' or 'John Baptist' (four times); 'Christ' in 21:8 is the title as
# false claimants use it; 'a devil' is a demon (daimonion), not Satan, seven times.
KNOWN_GAPS = {"God": "divine name", "Lord": "divine name", "LORD": "divine name", "John": 4, "Christ": 1, "devil": 7}


def test_one_mention_per_name_in_the_text(db, text):
    allt = " ".join(text.values())
    # possessives count with the name: Simon’s, Herodias’
    got = Counter(re.sub(r"[’']s?$", "", s) for (s,) in db.execute("SELECT surface FROM mentions WHERE ref LIKE 'Luke.%'"))
    for w, n in got.items():
        k = len(re.findall(r"(?<![A-Za-z])" + re.escape(w) + r"(?![a-z])", allt))
        gap = KNOWN_GAPS.get(w)
        assert n == k or (isinstance(gap, str)) or k - n == gap, (w, n, k)


def test_every_capitalised_name_has_an_id():
    import name_scan
    found, covered, uncovered = name_scan.scan(CORE)
    assert not [u for u in uncovered if u[0].startswith("Luke.")]


def test_every_tipnr_reference_in_luke_has_a_form():
    rep = json.loads((ROOT / "dist/build-report.json").read_text(encoding="utf-8"))
    assert not [u for u in rep["tipnr_refs_without_kjv_form"] if u[1].startswith("Luke.")]


def test_no_word_in_luke_belongs_to_two_entities(db):
    by_ref = {}
    for eid, ref, pos, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Luke.%'"):
        by_ref.setdefault(ref, []).append((pos, pos + len(s), eid))
    for ref, spans in by_ref.items():
        spans.sort()
        for (a, b, e1), (c, d, e2) in zip(spans, spans[1:]):
            assert b <= c, (ref, e1, e2)


@pytest.mark.parametrize("ref,surface,nth,eid", [
    # the Marys, Jameses, Simons, Judases, Josephs, Zachariases, Philips, Herods and the genealogy's repeated names
    ("Luke.1.27", "Mary", 1, "mary-mother-of-jesus"),
    ("Luke.8.2", "Mary", 1, "mary-magdalene"),
    ("Luke.10.39", "Mary", 1, "mary-of-bethany"),
    ("Luke.24.10", "Mary", 1, "mary-magdalene"),
    ("Luke.24.10", "Mary", 2, "mary-mother-of-james"),
    ("Luke.6.14", "James", 1, "james-son-of-zebedee"),
    ("Luke.6.15", "James", 1, "james-son-of-alphaeus"),
    ("Luke.6.16", "James", 1, "james-father-of-judas"),
    ("Luke.24.10", "James", 1, "james-son-of-alphaeus"),
    ("Luke.6.16", "Judas", 1, "judas-the-apostle"),
    ("Luke.6.16", "Judas", 2, "judas-iscariot"),
    ("Luke.22.3", "Judas", 1, "judas-iscariot"),
    ("Luke.5.8", "Simon", 1, "peter"),
    ("Luke.6.15", "Simon", 1, "simon-the-zealot"),
    ("Luke.7.40", "Simon", 1, "simon-the-pharisee"),    # not Simon the leper, as TIPNR has it
    ("Luke.7.44", "Simon", 1, "simon-the-pharisee"),
    ("Luke.22.31", "Simon", 2, "peter"),
    ("Luke.23.26", "Simon", 1, "simon-of-cyrene"),
    ("Luke.2.25", "Simeon", 1, "simeon-of-jerusalem"),
    ("Luke.3.30", "Simeon", 1, "simeon-son-of-juda"),
    ("Luke.1.27", "Joseph", 1, "joseph-husband-of-mary"),
    ("Luke.3.23", "Joseph", 1, "joseph-husband-of-mary"),
    ("Luke.3.24", "Joseph", 1, "joseph-son-of-mattathias"),
    ("Luke.3.26", "Joseph", 1, "josech"),
    ("Luke.3.30", "Joseph", 1, "joseph-son-of-jonan"),
    ("Luke.23.50", "Joseph", 1, "joseph-of-arimathaea"),
    ("Luke.1.39", "Juda", 1, "judah-land"),             # 'a city of Juda'
    ("Luke.3.26", "Juda", 1, "joda"),
    ("Luke.3.30", "Juda", 1, "juda-son-of-joseph"),
    ("Luke.3.33", "Juda", 1, "judah"),
    ("Luke.3.24", "Levi", 1, "levi-son-of-melchi"),
    ("Luke.3.29", "Levi", 1, "levi-son-of-simeon"),
    ("Luke.5.27", "Levi", 1, "matthew"),
    ("Luke.3.24", "Matthat", 1, "matthat-father-of-heli"),
    ("Luke.3.29", "Matthat", 1, "matthat-father-of-jorim"),
    ("Luke.3.36", "Cainan", 1, "cainan"),
    ("Luke.3.37", "Cainan", 1, "kenan"),
    ("Luke.3.27", "Joanna", 1, "joanan"),
    ("Luke.8.3", "Joanna", 1, "joanna"),
    ("Luke.1.5", "Zacharias", 1, "zacharias-father-of-john"),
    ("Luke.11.51", "Zacharias", 1, "zechariah"),
    ("Luke.1.5", "Abia", 1, "abijah-priest"),
    ("Luke.1.5", "Herod", 1, "herod-the-great"),
    ("Luke.3.1", "Herod", 1, "herod-antipas"),
    ("Luke.3.1", "Philip", 1, "philip-the-tetrarch"),
    ("Luke.3.19", "Philip’s", 1, "philip-brother-of-herod"),
    ("Luke.6.14", "Philip", 1, "philip-the-apostle"),
    ("Luke.16.20", "Lazarus", 1, "lazarus-the-beggar"),
    ("Luke.24.18", "Cleopas", 1, "cleopas"),            # not Alphaeus, as TIPNR has it
    ("Luke.13.4", "Siloam", 1, "siloam"),
    ("Luke.3.35", "Heber", 1, "eber"),
    ("Luke.13.1", "Galilaeans", 1, "galileans"),
    ("Luke.23.38", "JEWS", 1, "jews"),
    ("Luke.2.21", "JESUS", 1, "jesus"),
    ("Luke.18.12", "week", 1, "sabbath"),
    ("Luke.7.20", "John Baptist", 1, "john-the-baptist"),
])
def test_names_resolve_one_occurrence_at_a_time(db, ref, surface, nth, eid):
    rows = db.execute("SELECT pos, entity_id FROM mentions WHERE ref=? AND surface=? ORDER BY pos", (ref, surface)).fetchall()
    assert len(rows) >= nth, rows
    assert rows[nth - 1][1] == eid, rows


def test_the_genealogy_names_every_man_once(db, text):
    # 3:23-38: every 'son of X' has one mention, and only Jesus and God are left out (God is a divine name)
    for v in range(23, 39):
        ref = f"Luke.3.{v}"
        names = re.findall(r"son of ([A-Z][a-z]+)", text[ref])
        got = [s for (s,) in db.execute("SELECT surface FROM mentions WHERE ref=? ORDER BY pos", (ref,))]
        assert [n for n in names if n != "God"] == [s for s in got if s != "Jesus"], ref


@pytest.mark.parametrize("ref", ["Luke.4.8", "Luke.4.12", "Luke.10.21"])
def test_the_lord_jesus_quotes_is_not_jesus(db, ref):
    assert db.execute("SELECT surface FROM mentions WHERE ref=? AND entity_id='jesus'", (ref,)).fetchall() == [("Jesus",)]


def test_false_christs_and_demons_are_not_linked(db):
    assert not db.execute("SELECT * FROM mentions WHERE ref='Luke.21.8' AND surface='Christ'").fetchall()
    for ref in ("Luke.4.33", "Luke.8.29", "Luke.11.14"):
        assert not db.execute("SELECT * FROM mentions WHERE ref=? AND surface='devil'", (ref,)).fetchall()


def test_review_covers_every_entity_named_in_luke(db):
    review = (ROOT / "reports/luke-review.md").read_text(encoding="utf-8")
    for (eid,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Luke.%'"):
        assert f"`{eid}`" in review, eid


def test_reader_shows_luke_as_indexed(db, text):
    import make_reader
    data = make_reader.reader_data(CORE)
    luke = next(b for b in data["books"] if b["osis"] == "Luke")
    assert luke["indexed"] and luke["readable"] and luke["chapters"] == 24
    L = data["lists"]["Luke"]
    ids = {i for k in ("person", "place", "other") for i, _ in L[k]}
    named = {e for (e,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Luke.%'")}
    assert ids == named and len(L["person"]) >= 135 and len(L["place"]) >= 30
    assert all(r in data["verses"] for r in text)                        # every verse, for chapter reading
    n = sum(1 for ms in data["mentions"].values() for m in ms if m[0].startswith("Luke."))
    assert n == db.execute("SELECT count(*) FROM mentions WHERE ref LIKE 'Luke.%'").fetchone()[0]
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    assert '"Luke.24.53"' in page
