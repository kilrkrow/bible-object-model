"""The KJV-to-Hebrew alignment of the names of God (machine-drafted; sample in reports/hebrew-names-sample.md).

Run with the gates: python -m pytest -q tests/
"""
import csv, json, pathlib, re, sqlite3

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


def links(db, ref):
    return [(k, s) for k, s in db.execute("SELECT kjv, strong FROM hebrew_alignments WHERE ref=? ORDER BY token_idx", (ref,))]


# Hand-made gold set: each verse's divine-name words in KJV order, and the Hebrew number under each
GOLD = {
    "Gen.2.4": [("LORD", "H3068"), ("God", "H0430")],
    "Gen.14.18": [("most high", "H5945"), ("God", "H0410")],    # El Elyon, the other way round in English
    "Gen.17.1": [("LORD", "H3068"), ("Almighty", "H7706"), ("God", "H0410")],   # "the Almighty God": El Shaddai
    "Exod.6.3": [("God", "H0410"), ("Almighty", "H7706"), ("JEHOVAH", "H3068")],
    "Ps.68.4": [("God", "H0430"), ("JAH", "H3050")],
    "Ps.83.18": [("JEHOVAH", "H3068"), ("most high", "H5945")],
    "Ps.106.1": [("LORD", "H3050"), ("LORD", "H3068")],        # Hallelujah: "Praise ye the LORD" is Yah
    "Isa.12.2": [("God", "H0410"), ("LORD", "H3050"), ("JEHOVAH", "H3068")],  # "the LORD JEHOVAH" is Yah YHWH
    "Isa.26.4": [("LORD", "H3068"), ("LORD", "H3050"), ("JEHOVAH", "H3068")],
    "Isa.6.3": [("LORD", "H3068"), ("hosts", "H6635")],
    "Ezek.25.3": [("Lord", "H0136"), ("GOD", "H3069"), ("Lord", "H0136"), ("GOD", "H3069")],
    "Dan.2.47": [("God", "H0426"), ("God", "H0426"), ("Lord", "H4756")],  # Aramaic: elah, mare
    "Gen.44.7": [],                                                    # "God forbid": no Hebrew name under it
    "1Sam.10.24": [("LORD", "H3068")],                                 # "God save the king": yechi ha-melekh
}


@pytest.mark.parametrize("ref", sorted(GOLD))
def test_gold(db, ref):
    assert links(db, ref) == GOLD[ref]


def test_every_link_sits_on_its_words(db):
    text = dict(db.execute("SELECT ref, text FROM verses"))
    rows = db.execute("""SELECT a.ref, a.start, a."end", a.kjv, a.dstrong, h.parts, a.basis, a.score
                         FROM hebrew_alignments a JOIN hebrew_words h ON h.ref=a.ref AND h.idx=a.hebrew_idx""").fetchall()
    assert len(rows) == db.execute("SELECT count(*) FROM hebrew_alignments").fetchone()[0] > 10000
    for ref, a, b, kjv, d, parts, basis, score in rows:
        assert text[ref][a:b] == kjv and "{" + d + "}" in parts and basis == "drafted" and 0.3 <= score <= 1.0


def test_one_hebrew_word_per_link_in_a_verse(db):
    assert db.execute("SELECT count(*) FROM (SELECT ref, hebrew_idx FROM hebrew_alignments GROUP BY 1, 2 HAVING count(*) > 1)").fetchone()[0] == 0


def test_most_divine_name_words_are_linked(db):
    s = json.loads(db.execute("SELECT value FROM meta WHERE key='layer_stats'").fetchone()[0])
    units, done = s["hebrew_name_units"], s["hebrew_name_aligned"]
    assert units["LORD"] > 6600 and units["GOD"] == 300 and units["JEHOVAH"] == 4 and units["JAH"] == 1
    for form in ("LORD", "GOD", "God", "Lord", "Almighty", "hosts", "JEHOVAH", "JAH"):
        assert done[form] / units[form] > 0.95, form
    assert done["God (idiom)"] == 0


def test_name_strong_joins_lord_god_to_yhwh(db):
    rows = dict(db.execute("SELECT strong, name_strong FROM hebrew_alignments WHERE kjv='GOD' GROUP BY 1"))
    assert rows["H3069"] == "H3068"  # "a Spelling of H3068G" in TBESH


def test_joins_to_the_names_catalogue_by_strongs(db):
    """curation/divine_names.csv (another branch's catalogue) keys names by Strong's number; check it when present."""
    path = ROOT / "curation/divine_names.csv"
    if not path.exists():
        pytest.skip("curation/divine_names.csv is not on this branch yet")
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if not l.startswith("#")]
    cat = {r["strong"] for r in csv.DictReader(lines) if r["language"] == "Hebrew"}
    used = {r[0] for r in db.execute("SELECT DISTINCT name_strong FROM hebrew_alignments")}
    for s in ("H3068", "H3050", "H0430", "H0410", "H0433", "H0136", "H7706", "H5945", "H6635"):
        assert s in cat and s in used, s
