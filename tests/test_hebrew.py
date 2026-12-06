"""The Hebrew layer of the OT (STEPBible TAHOT and TBESH): counts checked against the source files themselves.

Run with the gates: python -m pytest -q tests/
"""
import pathlib, re, sqlite3, sys
from collections import Counter

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bibleobj import Bible  # noqa: E402
from bibleobj.books import BOOKS  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"
TAHOT = ROOT / "sources/stepbible-hebrew/Translators Amalgamated OT+NT"
OT = [o for _, o in BOOKS[:39]]
STEP = ("Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos "
        "Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal").split()


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


@pytest.fixture(scope="module")
def source():
    """Word lines of TAHOT, read here independently of the build: (book, dStrongs column) per word."""
    files = sorted(TAHOT.glob("TAHOT*.txt"))
    assert len(files) == 4, "run build/fetch_sources.py"
    rows = []
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([1-3A-Z][A-Za-z0-9]{2})\.\d+\.\d+(?:\(\d+\.\d+\))?#\d+=", line)
            if m:
                rows.append((m.group(1), line.split("\t")[4]))
    return rows


def test_every_word_of_the_source_is_loaded(db, source):
    tagged = [r for r in source if "{" in r[1]]
    assert len(source) == 305648                       # word lines in the four TAHOT files
    assert len(source) - len(tagged) == 14              # empty Qere/Ketiv placeholders ('[ ]'), with no Strong's
    assert db.execute("SELECT count(*) FROM hebrew_words").fetchone()[0] == len(tagged) == 305634


def test_word_counts_per_book_match_the_source(db, source):
    want = Counter(OT[STEP.index(b)] for b, d in source if "{" in d)
    got = Counter(dict(db.execute("SELECT substr(ref, 1, instr(ref, '.') - 1), count(*) FROM hebrew_words GROUP BY 1")))
    assert got == want and len(got) == 39


def test_root_counts_match_the_source(db, source):
    """Every root tag in the source ({H0430G}), counted over all words, is the same in the data file."""
    want = Counter(t for _, d in source for t in re.findall(r"\{(H\d{4}[A-Za-z]?)\}", d))
    got = Counter()
    for (parts,) in db.execute("SELECT parts FROM hebrew_words"):
        got.update(re.findall(r"\{(H\d{4}[A-Za-z]?)\}", parts))
    assert got == want
    assert got["H3068G"] == 6526 and got["H0430G"] == 2385 and got["H3050"] == 50 and got["H7706"] == 48


def test_every_kjv_ot_verse_has_its_hebrew(db):
    ot = {r[0] for r in db.execute("SELECT ref FROM verses WHERE book IN (%s)" % ",".join("?" * 39), OT)}
    heb = {r[0] for r in db.execute("SELECT DISTINCT ref FROM hebrew_words")}
    assert len(ot) == 23145 and ot <= heb
    # the rest are the Psalm titles, verse 0 in English numbering; the KJV text we use does not carry them
    extra = heb - ot
    assert len(extra) == 116 and all(re.fullmatch(r"Ps\.\d+\.0", r) for r in extra)


def test_every_word_has_strongs_and_morphology(db):
    bad = db.execute("""SELECT count(*) FROM hebrew_words WHERE strong NOT GLOB 'H[0-9][0-9][0-9][0-9]'
                        OR substr(dstrong, 1, 5) != strong OR morph NOT GLOB '[HA]?*' OR word = ''""").fetchone()[0]
    assert bad == 0
    # Aramaic (Daniel 2-7, Ezra 4-7, Jer 10:11, Gen 31:47) is marked A in ETCBC morphology
    assert db.execute("SELECT count(*) FROM hebrew_words WHERE morph GLOB 'A*' AND ref LIKE 'Dan.%'").fetchone()[0] > 3000
    assert db.execute("SELECT morph FROM hebrew_words WHERE ref='Jer.10.11' AND idx=0").fetchone()[0].startswith("A")


def test_every_tag_has_a_sense_and_every_root_a_lexicon_row(db):
    senses = {r[0] for r in db.execute("SELECT dstrong FROM hebrew_senses")}
    lex = {r[0] for r in db.execute("SELECT strong FROM lexicon WHERE language='Hebrew'")}
    for strong, dstrong, parts in db.execute("SELECT strong, dstrong, parts FROM hebrew_words"):
        assert dstrong in senses and strong in lex, (strong, dstrong)
        assert set(re.findall(r"H\d{4}[A-Za-z]?", parts)) <= senses, parts
    # TBESH has nearly all; the few it lacks come from TAHOT's own expanded tags and say so
    src = dict(db.execute("SELECT source, count(*) FROM hebrew_senses GROUP BY 1"))
    assert set(src) == {"TBESH", "TAHOT"} and src["TAHOT"] < 30


def test_gen_1_1_word_by_word(db):
    rows = db.execute("SELECT idx, strong, dstrong, morph, english FROM hebrew_words WHERE ref='Gen.1.1' ORDER BY idx").fetchall()
    assert [r[1] for r in rows] == ["H7225", "H1254", "H0430", "H0853", "H8064", "H0853", "H0776"]
    assert rows[2] == (2, "H0430", "H0430G", "HNcmpa", "God")
    assert db.execute("SELECT word FROM hebrew_words WHERE ref='Gen.1.1' AND idx=2").fetchone()[0] == "אֱלֹהִ֑ים"


def test_english_and_hebrew_verse_numbers(db):
    # Gen 31:55 in English Bibles is Gen 32:1 in the Hebrew; the word is filed under the KJV verse
    assert db.execute("SELECT heb_ref, heb_word FROM hebrew_words WHERE ref='Gen.31.55' AND idx=0").fetchone() == ("Gen.32.1", 1)
    # Psalm 3: the title is Hebrew verse 1, so KJV 3:1 starts with YHWH at Hebrew 3:2
    assert db.execute("SELECT heb_ref, dstrong FROM hebrew_words WHERE ref='Ps.3.1' AND idx=0").fetchone() == ("Ps.3.2", "H3068G")


def test_divine_name_senses(db):
    sense = {d: (g, rel) for d, g, rel in db.execute("SELECT dstrong, gloss, relation FROM hebrew_senses")}
    assert sense["H0430G"] == ("God", "a Name of H3068G")
    assert sense["H0430J"][0] == "gods"
    assert sense["H5945B"][0] == "Most High" and sense["H5945A"][0] == "high"
    assert sense["H6635B"][0] == "Hosts" and sense["H6635A"][0] == "army"
    lex = dict(db.execute("SELECT strong, gloss FROM lexicon WHERE language='Hebrew'"))
    assert lex["H3068"] == "LORD" and lex["H0136"] == "Lord" and lex["H7706"] == "Almighty"


def test_lemma_usage_reads_hebrew():
    b = Bible.open()
    yah = b.lemma_usage("H3050")["lemmas"][0]
    assert yah["lexicon"]["language"] == "Hebrew" and yah["occurrences"] == 50  # with the Hallelujahs (praise/ Yah)
    assert "Ps.106.1" in yah["verses"] and "Exod.15.2" in yah["verses"]
    # the Greek is unchanged
    assert b.lemma_usage("G0025")["lemmas"][0]["lexicon"]["language"] == "Greek"
