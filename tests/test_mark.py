"""Mark: the third book with names indexed (relations plan, slice 2). Checks the text, every name, the people who
share a name, and that the reader shows Mark as indexed.

    python -m pytest -q tests/test_mark.py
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
    return dict(db.execute("SELECT ref, text FROM verses WHERE book='Mark'"))


def test_text_matches_source(db, text):
    d = json.loads((ROOT / "sources/kjv/Mark.json").read_text(encoding="utf-8"))
    src = {f"Mark.{c['chapter']}.{v['verse']}": v["text"] for c in d["chapters"] for v in c["verses"]}
    assert text == src and len(src) == 678
    assert db.execute("SELECT chapters, verses FROM books WHERE osis='Mark'").fetchone() == (16, 678)


def test_every_mention_sits_on_its_text(db, text):
    rows = db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Mark.%'").fetchall()
    assert len(rows) > 400
    for eid, ref, pos, s in rows:
        assert text[ref][pos:pos + len(s)] == s, (eid, ref, pos, s)


# A name the count below may miss, and why: divine names are tagged only where TIPNR tags them (as in Acts and Ruth);
# 'Galilee' and 'John' also sit inside the longer names 'sea of Galilee' and 'John the Baptist'; 'Christ' in 13:6 and
# 13:21 is the title as false claimants use it.
KNOWN_GAPS = {"God": "divine name", "Lord": "divine name", "LORD": "divine name", "Galilee": 2, "John": 4, "Christ": 2}


def test_one_mention_per_name_in_the_text(db, text):
    allt = " ".join(text.values())
    # possessives count with the name: Simon’s, Herodias’
    got = Counter(re.sub(r"[’']s?$", "", s) for (s,) in db.execute("SELECT surface FROM mentions WHERE ref LIKE 'Mark.%'"))
    for w, n in got.items():
        k = len(re.findall(r"(?<![A-Za-z])" + re.escape(w) + r"(?![a-z])", allt))
        gap = KNOWN_GAPS.get(w)
        assert n == k or (isinstance(gap, str)) or k - n == gap, (w, n, k)


def test_every_capitalised_name_has_an_id():
    import name_scan
    found, covered, uncovered = name_scan.scan(CORE)
    assert not [u for u in uncovered if u[0].startswith("Mark.")]


def test_every_tipnr_reference_in_mark_has_a_form():
    rep = json.loads((ROOT / "dist/build-report.json").read_text(encoding="utf-8"))
    assert not [u for u in rep["tipnr_refs_without_kjv_form"] if u[1].startswith("Mark.")]


def test_no_word_in_mark_belongs_to_two_entities(db):
    by_ref = {}
    for eid, ref, pos, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Mark.%'"):
        by_ref.setdefault(ref, []).append((pos, pos + len(s), eid))
    for ref, spans in by_ref.items():
        spans.sort()
        for (a, b, e1), (c, d, e2) in zip(spans, spans[1:]):
            assert b <= c, (ref, e1, e2)


@pytest.mark.parametrize("ref,surface,nth,eid", [
    # the four Marys, the Jameses, the Joseses, the Simons, the Johns, the Philips and the Judases, one at a time
    ("Mark.6.3", "Mary", 1, "mary-mother-of-jesus"),
    ("Mark.15.40", "Mary", 1, "mary-magdalene"),
    ("Mark.15.40", "Mary", 2, "mary-mother-of-james"),
    ("Mark.15.47", "Mary", 1, "mary-magdalene"),
    ("Mark.15.47", "Mary", 2, "mary-mother-of-james"),   # TIPNR has the mother of Jesus here; 15:40 settles it
    ("Mark.16.1", "Mary", 2, "mary-mother-of-james"),
    ("Mark.16.9", "Mary", 1, "mary-magdalene"),
    ("Mark.6.3", "James", 1, "james-brother-of-jesus"),
    ("Mark.3.18", "James", 1, "james-son-of-alphaeus"),
    ("Mark.15.40", "James", 1, "james-son-of-alphaeus"),
    ("Mark.3.17", "James", 1, "james-son-of-zebedee"),
    ("Mark.3.17", "James", 2, "james-son-of-zebedee"),   # 'John the brother of James'
    ("Mark.6.3", "Joses", 1, "joses-brother-of-jesus"),
    ("Mark.15.40", "Joses", 1, "joses-son-of-mary"),
    ("Mark.6.3", "Juda", 1, "juda-brother-of-jesus"),
    ("Mark.6.3", "Simon", 1, "simon-brother-of-jesus"),
    ("Mark.1.16", "Simon", 1, "peter"),
    ("Mark.3.18", "Simon", 1, "simon-the-zealot"),
    ("Mark.14.3", "Simon", 1, "simon-the-leper"),
    ("Mark.15.21", "Simon", 1, "simon-of-cyrene"),
    ("Mark.14.37", "Simon", 1, "peter"),
    ("Mark.1.19", "John", 1, "john-the-apostle"),
    ("Mark.2.18", "John", 1, "john-the-baptist"),
    ("Mark.6.14", "John the Baptist", 1, "john-the-baptist"),
    ("Mark.9.38", "John", 1, "john-the-apostle"),
    ("Mark.3.18", "Philip", 1, "philip-the-apostle"),
    ("Mark.6.17", "Philip’s", 1, "philip-brother-of-herod"),
    ("Mark.3.18", "Thaddaeus", 1, "judas-the-apostle"),
    ("Mark.14.10", "Judas", 1, "judas-iscariot"),
    ("Mark.15.43", "Joseph", 1, "joseph-of-arimathaea"),
    ("Mark.15.43", "Arimathaea", 1, "arimathaea"),        # not Mizpah, which TIPNR files it under
    ("Mark.3.17", "Boanerges", 1, "boanerges"),           # both brothers, not John alone
    ("Mark.15.15", "Jesus", 1, "jesus"),                 # not Barabbas ('Jesus Barabbas' is not the KJV)
    ("Mark.12.29", "Jesus", 1, "jesus"),
    ("Mark.15.26", "JEWS", 1, "jews"),
    ("Mark.5.1", "Gadarenes", 1, "gerasa"),
    ("Mark.1.16", "sea of Galilee", 1, "sea-of-galilee"),
    ("Mark.3.7", "Galilee", 1, "galilee"),
    ("Mark.12.14", "Caesar", 1, "caesar"),
    ("Mark.12.26", "Jacob", 1, "jacob"),
    ("Mark.12.29", "Israel", 1, "israel"),
    ("Mark.16.2", "week", 1, "sabbath"),
])
def test_names_resolve_one_occurrence_at_a_time(db, ref, surface, nth, eid):
    rows = db.execute("SELECT pos, entity_id FROM mentions WHERE ref=? AND surface=? ORDER BY pos", (ref, surface)).fetchall()
    assert len(rows) >= nth, rows
    assert rows[nth - 1][1] == eid, rows


def test_divine_lord_is_not_jesus_in_the_shema(db):
    assert not db.execute("SELECT * FROM mentions WHERE ref='Mark.12.29' AND surface='Lord'").fetchall()


def test_review_covers_every_entity_named_in_mark(db):
    review = (ROOT / "reports/mark-review.md").read_text(encoding="utf-8")
    for (eid,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Mark.%'"):
        assert f"`{eid}`" in review, eid


def test_reader_shows_mark_as_indexed(db, text):
    import make_reader
    data = make_reader.reader_data(CORE)
    mark = next(b for b in data["books"] if b["osis"] == "Mark")
    assert mark["indexed"] and mark["readable"] and mark["chapters"] == 16
    L = data["lists"]["Mark"]
    ids = {i for k in ("person", "place", "other") for i, _ in L[k]}
    named = {e for (e,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'Mark.%'")}
    assert ids == named and len(L["person"]) >= 45 and len(L["place"]) >= 25
    assert all(r in data["verses"] for r in text)                        # every verse, for chapter reading
    n = sum(1 for ms in data["mentions"].values() for m in ms if m[0].startswith("Mark."))
    assert n == db.execute("SELECT count(*) FROM mentions WHERE ref LIKE 'Mark.%'").fetchone()[0]
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    assert '"Mark.16.20"' in page
