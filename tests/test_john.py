"""John: the sixth book with names indexed (relations plan, slice 8, names only). Checks the text, every name, the
people who share a name, that the speaker layer keeps its ids, and that the reader shows John as indexed.

    python -m pytest -q tests/test_john.py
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
    return dict(db.execute("SELECT ref, text FROM verses WHERE book='John'"))


def test_text_matches_source(db, text):
    d = json.loads((ROOT / "sources/kjv/John.json").read_text(encoding="utf-8"))
    src = {f"John.{c['chapter']}.{v['verse']}": v["text"] for c in d["chapters"] for v in c["verses"]}
    assert text == src and len(src) == 879
    assert db.execute("SELECT chapters, verses FROM books WHERE osis='John'").fetchone() == (21, 879)


def test_every_mention_sits_on_its_text(db, text):
    rows = db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'John.%'").fetchall()
    assert len(rows) > 750
    for eid, ref, pos, s in rows:
        assert text[ref][pos:pos + len(s)] == s, (eid, ref, pos, s)


# A name the count below may miss, and why: divine names are tagged only where TIPNR tags them (as in the other
# books); 'Galilee' also sits inside 'the sea of Galilee' (6:1); 'a devil' is a demon, or Judas (6:70), not Satan,
# eight times.
KNOWN_GAPS = {"God": "divine name", "Lord": "divine name", "LORD": "divine name", "Galilee": 1, "devil": 8}


def test_one_mention_per_name_in_the_text(db, text):
    allt = " ".join(text.values())
    # possessives count with the name: Simon’s, Herodias’
    got = Counter(re.sub(r"[’']s?$", "", s) for (s,) in db.execute("SELECT surface FROM mentions WHERE ref LIKE 'John.%'"))
    for w, n in got.items():
        k = len(re.findall(r"(?<![A-Za-z])" + re.escape(w) + r"(?![a-z])", allt))
        gap = KNOWN_GAPS.get(w)
        assert n == k or (isinstance(gap, str)) or k - n == gap, (w, n, k)


def test_every_capitalised_name_has_an_id():
    import name_scan
    found, covered, uncovered = name_scan.scan(CORE)
    assert not [u for u in uncovered if u[0].startswith("John.")]


def test_every_tipnr_reference_in_john_has_a_form():
    rep = json.loads((ROOT / "dist/build-report.json").read_text(encoding="utf-8"))
    assert not [u for u in rep["tipnr_refs_without_kjv_form"] if u[1].startswith("John.")]


def test_no_word_in_john_belongs_to_two_entities(db):
    by_ref = {}
    for eid, ref, pos, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'John.%'"):
        by_ref.setdefault(ref, []).append((pos, pos + len(s), eid))
    for ref, spans in by_ref.items():
        spans.sort()
        for (a, b, e1), (c, d, e2) in zip(spans, spans[1:]):
            assert b <= c, (ref, e1, e2)


@pytest.mark.parametrize("ref,surface,nth,eid", [
    # the Marys, Judases, Josephs, Simons, Lazaruses and the places TIPNR files under Old Testament names
    ("John.11.1", "Mary", 1, "mary-of-bethany"),
    ("John.19.25", "Mary", 1, "mary-mother-of-james"),    # 'Mary the wife of Cleophas', as TIPNR has it
    ("John.19.25", "Mary", 2, "mary-magdalene"),
    ("John.20.16", "Mary", 1, "mary-magdalene"),
    ("John.14.22", "Judas", 1, "judas-the-apostle"),      # 'not Iscariot'
    ("John.14.22", "Iscariot", 1, "judas-iscariot"),
    ("John.6.71", "Judas", 1, "judas-iscariot"),
    ("John.6.71", "Simon", 1, "simon-father-of-judas"),
    ("John.12.4", "Simon’s", 1, "simon-father-of-judas"),
    ("John.1.41", "Simon", 1, "peter"),
    ("John.21.15", "Simon", 2, "peter"),
    ("John.1.42", "Cephas", 1, "peter"),
    ("John.1.42", "Jona", 1, "jona-father-of-peter"),
    ("John.21.17", "Jonas", 1, "jona-father-of-peter"),
    ("John.1.45", "Joseph", 1, "joseph-husband-of-mary"),
    ("John.4.5", "Joseph", 1, "joseph-son-of-jacob"),
    ("John.19.38", "Joseph", 1, "joseph-of-arimathaea"),
    ("John.11.1", "Lazarus", 1, "lazarus-of-bethany"),
    ("John.1.6", "John", 1, "john-the-baptist"),          # the apostle is not named in John
    ("John.11.16", "Didymus", 1, "thomas"),
    ("John.1.47", "Israelite", 1, "israel"),              # not the patriarch, as TIPNR has it
    ("John.4.12", "Jacob", 1, "jacob"),
    ("John.2.1", "Cana", 1, "cana"),
    ("John.6.23", "Tiberias", 1, "tiberias"),
    ("John.6.1", "Tiberias", 1, "sea-of-galilee"),        # 'the sea of Tiberias'
    ("John.1.28", "Bethabara", 1, "beth-barah"),
    ("John.11.1", "Bethany", 1, "bethany"),
    ("John.3.22", "Judaea", 1, "judea"),
    ("John.19.19", "JESUS", 1, "jesus"),
    ("John.19.19", "NAZARETH", 1, "nazareth"),
    ("John.19.19", "JEWS", 1, "jews"),
    ("John.19.13", "Gabbatha", 1, "gabbatha"),
    ("John.7.2", "tabernacles", 1, "booths-festival"),
    ("John.20.1", "week", 1, "sabbath"),
    ("John.13.27", "Satan", 1, "satan"),
    ("John.13.2", "devil", 1, "satan"),
    ("John.1.41", "Messias", 1, "messiah"),
    ("John.19.5", "Pilate", 1, "pilate"),
])
def test_names_resolve_one_occurrence_at_a_time(db, ref, surface, nth, eid):
    rows = db.execute("SELECT pos, entity_id FROM mentions WHERE ref=? AND surface=? ORDER BY pos", (ref, surface)).fetchall()
    assert len(rows) >= nth, rows
    assert rows[nth - 1][1] == eid, rows


def test_demons_and_judas_are_not_satan(db):
    for ref in ("John.6.70", "John.7.20", "John.10.21"):
        assert not db.execute("SELECT * FROM mentions WHERE ref=? AND surface='devil'", (ref,)).fetchall()


def test_speakers_keep_their_ids(db):
    # the speaker layer named these before John's names were indexed; TIPNR now supplies the same ids
    spoken = {s for (s,) in db.execute("SELECT DISTINCT speaker FROM utterances WHERE ref LIKE 'John.%'")}
    assert {"nicodemus", "nathanael", "martha", "thomas", "philip-the-apostle"} <= spoken
    for eid in ("nicodemus", "nathanael", "martha", "mary-of-bethany", "mary-magdalene"):
        assert db.execute("SELECT count(*) FROM mentions WHERE entity_id=? AND ref LIKE 'John.%'", (eid,)).fetchone()[0]


def test_review_covers_every_entity_named_in_john(db):
    review = (ROOT / "reports/john-review.md").read_text(encoding="utf-8")
    for (eid,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'John.%'"):
        assert f"`{eid}`" in review, eid


def test_reader_shows_john_as_indexed(db, text):
    import make_reader
    data = make_reader.reader_data(CORE)
    john = next(b for b in data["books"] if b["osis"] == "John")
    assert john["indexed"] and john["readable"] and john["chapters"] == 21
    L = data["lists"]["John"]
    ids = {i for k in ("person", "place", "other") for i, _ in L[k]}
    named = {e for (e,) in db.execute("SELECT DISTINCT entity_id FROM mentions WHERE ref LIKE 'John.%'")}
    assert ids == named and len(L["person"]) >= 30 and len(L["place"]) >= 25
    assert all(r in data["verses"] for r in text)                        # every verse, for chapter reading
    n = sum(1 for ms in data["mentions"].values() for m in ms if m[0].startswith("John."))
    assert n == db.execute("SELECT count(*) FROM mentions WHERE ref LIKE 'John.%'").fetchone()[0]
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    assert '"John.21.25"' in page
