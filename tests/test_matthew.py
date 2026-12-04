"""Matthew: the fourth book with names indexed (relations plan, slice 6, names only). Checks the text, every name,
the people who share a name, and that the reader shows Matthew as indexed.

    python -m pytest -q tests/test_matthew.py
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
    return dict(db.execute("SELECT ref, text FROM verses WHERE book='Matt'"))


def test_text_matches_source(db, text):
    d = json.loads((ROOT / "sources/kjv/Matthew.json").read_text(encoding="utf-8"))
    src = {f"Matt.{c['chapter']}.{v['verse']}": v["text"] for c in d["chapters"] for v in c["verses"]}
    assert text == src and len(src) == 1071
    assert db.execute("SELECT chapters, verses FROM books WHERE osis='Matt'").fetchone() == (28, 1071)


def test_every_mention_sits_on_its_text(db, text):
    rows = db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Matt.%'").fetchall()
    assert len(rows) > 650
    for eid, ref, pos, s in rows:
        assert text[ref][pos:pos + len(s)] == s, (eid, ref, pos, s)


# A name the count below may miss, and why: divine names are tagged only where TIPNR tags them (as in Acts, Ruth and
# Mark); 'Galilee' and 'John' also sit inside the longer names 'sea of Galilee' (twice) and 'John the Baptist' or
# 'John Baptist' (seven times); 'Christ' in 24:5 and 24:23 is the title as false claimants use it; 'a devil' is a
# demon (daimonion), not Satan, six times.
KNOWN_GAPS = {"God": "divine name", "Lord": "divine name", "LORD": "divine name", "Galilee": 2, "John": 7, "Christ": 2,
              "devil": 6}


def test_one_mention_per_name_in_the_text(db, text):
    allt = " ".join(text.values())
    # possessives count with the name: Simon’s, Herodias’
    got = Counter(re.sub(r"[’']s?$", "", s) for (s,) in db.execute("SELECT surface FROM mentions WHERE ref LIKE 'Matt.%'"))
    for w, n in got.items():
        k = len(re.findall(r"(?<![A-Za-z])" + re.escape(w) + r"(?![a-z])", allt))
        gap = KNOWN_GAPS.get(w)
        assert n == k or (isinstance(gap, str)) or k - n == gap, (w, n, k)


def test_every_capitalised_name_has_an_id():
    import name_scan
    found, covered, uncovered = name_scan.scan(CORE)
    assert not [u for u in uncovered if u[0].startswith("Matt.")]


def test_every_tipnr_reference_in_matthew_has_a_form():
    rep = json.loads((ROOT / "dist/build-report.json").read_text(encoding="utf-8"))
    assert not [u for u in rep["tipnr_refs_without_kjv_form"] if u[1].startswith("Matt.")]


def test_no_word_in_matthew_belongs_to_two_entities(db):
    by_ref = {}
    for eid, ref, pos, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Matt.%'"):
        by_ref.setdefault(ref, []).append((pos, pos + len(s), eid))
    for ref, spans in by_ref.items():
        spans.sort()
        for (a, b, e1), (c, d, e2) in zip(spans, spans[1:]):
            assert b <= c, (ref, e1, e2)


@pytest.mark.parametrize("ref,surface,nth,eid", [
    # the Marys, Jameses, Joseses, Simons, Johns, Josephs, Jacobs, Judases, Herods and Philips, one at a time
    ("Matt.1.16", "Mary", 1, "mary-mother-of-jesus"),
    ("Matt.13.55", "Mary", 1, "mary-mother-of-jesus"),
    ("Matt.27.56", "Mary", 1, "mary-magdalene"),
    ("Matt.27.56", "Mary", 2, "mary-mother-of-james"),
    ("Matt.27.61", "Mary", 2, "mary-mother-of-james"),   # 'the other Mary'
    ("Matt.28.1", "Mary", 1, "mary-magdalene"),
    ("Matt.28.1", "Mary", 2, "mary-mother-of-james"),
    ("Matt.4.21", "James", 1, "james-son-of-zebedee"),
    ("Matt.10.3", "James", 1, "james-son-of-alphaeus"),
    ("Matt.13.55", "James", 1, "james-brother-of-jesus"),
    ("Matt.27.56", "James", 1, "james-son-of-alphaeus"),
    ("Matt.13.55", "Joses", 1, "joses-brother-of-jesus"),
    ("Matt.27.56", "Joses", 1, "joses-son-of-mary"),
    ("Matt.4.18", "Simon", 1, "peter"),
    ("Matt.10.4", "Simon", 1, "simon-the-zealot"),
    ("Matt.13.55", "Simon", 1, "simon-brother-of-jesus"),
    ("Matt.17.25", "Simon", 1, "peter"),
    ("Matt.26.6", "Simon", 1, "simon-the-leper"),
    ("Matt.27.32", "Simon", 1, "simon-of-cyrene"),
    ("Matt.16.17", "Barjona", 1, "peter"),               # one word, Peter's; not his father John
    ("Matt.4.21", "John", 1, "john-the-apostle"),
    ("Matt.3.4", "John", 1, "john-the-baptist"),
    ("Matt.3.1", "John the Baptist", 1, "john-the-baptist"),
    ("Matt.14.8", "John Baptist’s", 1, "john-the-baptist"),
    ("Matt.1.16", "Joseph", 1, "joseph-husband-of-mary"),
    ("Matt.2.19", "Joseph", 1, "joseph-husband-of-mary"),
    ("Matt.27.57", "Joseph", 1, "joseph-of-arimathaea"),
    ("Matt.1.2", "Jacob", 1, "jacob"),
    ("Matt.1.16", "Jacob", 1, "jacob-father-of-joseph"),
    ("Matt.22.32", "Jacob", 1, "jacob"),
    ("Matt.1.2", "Judas", 1, "judah"),
    ("Matt.10.4", "Judas", 1, "judas-iscariot"),
    ("Matt.13.55", "Judas", 1, "juda-brother-of-jesus"),
    ("Matt.10.3", "Lebbaeus", 1, "judas-the-apostle"),
    ("Matt.10.3", "Thaddaeus", 1, "judas-the-apostle"),
    ("Matt.2.6", "Juda", 1, "judah-land"),               # 'the land of Juda', not the patriarch
    ("Matt.2.1", "Herod", 1, "herod-the-great"),
    ("Matt.2.22", "Herod", 1, "herod-the-great"),         # 'his father Herod'
    ("Matt.14.1", "Herod", 1, "herod-antipas"),
    ("Matt.10.3", "Philip", 1, "philip-the-apostle"),
    ("Matt.14.3", "Philip’s", 1, "philip-brother-of-herod"),
    ("Matt.4.13", "Zabulon", 1, "zebulun-land"),
    ("Matt.4.15", "Nephthalim", 1, "naphtali-land"),
    ("Matt.23.35", "Zacharias", 1, "zechariah"),          # son of Barachias, not the Baptist's father
    ("Matt.1.21", "JESUS", 1, "jesus"),
    ("Matt.27.37", "JESUS", 1, "jesus"),
    ("Matt.27.37", "JEWS", 1, "jews"),
    ("Matt.23.8", "Christ", 1, "jesus"),
    ("Matt.4.10", "Satan", 1, "satan"),
    ("Matt.4.1", "devil", 1, "satan"),
    ("Matt.4.18", "sea of Galilee", 1, "sea-of-galilee"),
    ("Matt.8.28", "Gergesenes", 1, "gerasa"),
    ("Matt.23.15", "hell", 1, "sheol"),                  # TIPNR lists 23:25; moved
])
def test_names_resolve_one_occurrence_at_a_time(db, ref, surface, nth, eid):
    rows = db.execute("SELECT pos, entity_id FROM mentions WHERE ref=? AND surface=? ORDER BY pos", (ref, surface)).fetchall()
    assert len(rows) >= nth, rows
    assert rows[nth - 1][1] == eid, rows


@pytest.mark.parametrize("ref", ["Matt.4.7", "Matt.4.10", "Matt.11.25", "Matt.21.42", "Matt.22.37"])
def test_the_lord_jesus_quotes_is_not_jesus(db, ref):
    # 'Jesus said ... Thou shalt not tempt the Lord thy God': only 'Jesus' is his
    assert db.execute("SELECT surface FROM mentions WHERE ref=? AND entity_id='jesus'", (ref,)).fetchall() == [("Jesus",)]


def test_false_christs_and_demons_are_not_linked(db):
    for ref in ("Matt.24.5", "Matt.24.23"):
        assert not db.execute("SELECT * FROM mentions WHERE ref=? AND surface='Christ'", (ref,)).fetchall()
    for ref in ("Matt.9.32", "Matt.12.22", "Matt.17.18"):
        assert not db.execute("SELECT * FROM mentions WHERE ref=? AND surface='devil'", (ref,)).fetchall()


def test_review_covers_every_entity_named_in_matthew(db):
    review = (ROOT / "reports/matthew-review.md").read_text(encoding="utf-8")
    for (eid,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Matt.%'"):
        assert f"`{eid}`" in review, eid


def test_reader_shows_matthew_as_indexed(db, text):
    import make_reader
    data = make_reader.reader_data(CORE)
    matt = next(b for b in data["books"] if b["osis"] == "Matt")
    assert matt["indexed"] and matt["readable"] and matt["chapters"] == 28
    L = data["lists"]["Matt"]
    ids = {i for k in ("person", "place", "other") for i, _ in L[k]}
    named = {e for (e,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Matt.%'")}
    assert ids == named and len(L["person"]) >= 90 and len(L["place"]) >= 35
    assert all(r in data["verses"] for r in text)                        # every verse, for chapter reading
    n = sum(1 for ms in data["mentions"].values() for m in ms if m[0].startswith("Matt."))
    assert n == db.execute("SELECT count(*) FROM mentions WHERE ref LIKE 'Matt.%'").fetchone()[0]
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    assert '"Matt.28.20"' in page
