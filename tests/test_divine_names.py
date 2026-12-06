"""Tests for the names of God (build/divine_names.py, curation/divine_names.csv, issue #22 first part).

    python -m pytest -q tests/test_divine_names.py
"""
import pathlib, sqlite3, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import divine_names  # noqa: E402
from bibleobj import Bible  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


@pytest.fixture(scope="module")
def b():
    return Bible.open(use_layer=False)


def at(db, ref):
    return [(n, s, p) for n, s, p in db.execute(
        "SELECT name_id, surface, printed FROM divine_name_mentions WHERE ref=? ORDER BY pos, name_id", (ref,))]


def test_every_span_is_the_displayed_text(db):
    text = dict(db.execute("SELECT ref, text FROM verses WHERE translation='KJV'"))
    for ref, pos, ln, surface in db.execute("SELECT ref, pos, len, surface FROM divine_name_mentions"):
        assert text[ref][pos:pos + ln] == surface, (ref, pos, surface)


def test_tagged_names_are_the_ones_the_catalogue_says(db):
    tagged = {r[0] for r in db.execute("SELECT id FROM divine_names WHERE tagged=1")}
    used = {r[0] for r in db.execute("SELECT DISTINCT name_id FROM divine_name_mentions")}
    assert used == tagged  # every name marked for tagging is found, and nothing else is tagged
    assert not used & {"elohim", "adonai", "shaddai", "elyon", "theos", "kyrios"}  # need the lemma layers


def test_jehovah_and_jah_where_the_kjv_writes_them(db):
    jeh = [r for (r,) in db.execute("SELECT ref FROM divine_name_mentions WHERE printed='JEHOVAH' ORDER BY ref")]
    assert sorted(jeh) == sorted(["Exod.6.3", "Ps.83.18", "Isa.12.2", "Isa.26.4"])
    assert ("yah", "JAH", "JAH") in at(db, "Ps.68.4")


def test_compound_names_follow_the_printed_hyphens(db):
    for ref, nid, printed in [("Gen.22.14", "yhwh-jireh", "Jehovah-jireh"), ("Exod.17.15", "yhwh-nissi", "Jehovah-nissi"),
                              ("Judg.6.24", "yhwh-shalom", "Jehovah-shalom"), ("Gen.33.20", "el-elohe-israel", "El-elohe-Israel")]:
        hit = [x for x in at(db, ref) if x[0] == nid]
        assert hit and hit[0][2] == printed and hit[0][1] == printed.replace("-", ""), (ref, hit)


def test_capitals_follow_the_printed_kjv_not_the_displayed_text(db):
    # the printed KJV has "Lord GOD" at Genesis 15:2; the displayed text has "LORD God". GOD is YHWH, Lord is not tagged.
    assert at(db, "Gen.15.2") == [("yhwh", "God", "GOD")]
    # Acts 2:39 prints "the Lord our God": the displayed text's capitals are not tagged
    assert at(db, "Acts.2.39") == []


def test_exceptions_hold(db):
    assert [x[0] for x in at(db, "Isa.12.2")] == ["yah", "yhwh"]        # the LORD JEHOVAH: Yah YHWH
    assert [x[0] for x in at(db, "Deut.28.58")] == ["yhwh"]             # THE LORD THY GOD: GOD is Elohim
    assert at(db, "Acts.17.23") == [] and at(db, "Rev.19.16") == []     # inscriptions, not the divine name
    _, rows = divine_names.drafts.read_commented_csv(ROOT / "curation/divine_name_exceptions.csv")
    assert all(r["reason"].strip() for r in rows)


def test_phrases(db):
    n = db.execute("SELECT count(*) FROM divine_name_mentions WHERE name_id='yhwh-tsebaoth'").fetchone()[0]
    assert n == 244  # "LORD of hosts", as the printed KJV has it
    assert [x[0] for x in at(db, "Exod.3.14")] == ["ehyeh", "ehyeh"]  # I AM THAT I AM ... I AM hath sent me
    assert at(db, "Lam.3.1") == []                                      # "I am the man": not the name
    assert {x[0] for x in at(db, "Jer.23.6")} == {"yhwh-tsidkenu", "yhwh"}


def test_eloi_only_at_the_cross_and_abba(db):
    refs = sorted({r for (r,) in db.execute("SELECT ref FROM divine_name_mentions WHERE name_id='eloi'")})
    assert refs == ["Mark.15.34", "Matt.27.46"]  # not Eli the priest (1 Samuel)
    assert sorted(r for (r,) in db.execute("SELECT ref FROM divine_name_mentions WHERE name_id='abba'")) == \
        ["Gal.4.6", "Mark.14.36", "Rom.8.15"]


def test_new_testament_capitals_are_marked_as_quotations(db):
    rows = db.execute("""SELECT ref, note FROM divine_name_mentions WHERE name_id='yhwh' AND basis='kjv capitals'
                         AND (ref LIKE 'Matt.%' OR ref LIKE 'Mark.%' OR ref LIKE 'Rom.%')""").fetchall()
    assert rows and all("kyrios" in n for _, n in rows)
    assert ("yhwh", "LORD", "LORD") in at(db, "Matt.22.44")  # The LORD said unto my Lord


def test_scale(db):
    n = db.execute("SELECT count(*) FROM divine_name_mentions WHERE name_id='yhwh'").fetchone()[0]
    assert 6500 < n < 7200


def test_library_reads_them(b):
    names = b.divine_names()
    assert names[0]["id"] == "yhwh" and names[0]["occurrences"] > 6500
    j = b.divine_name("Jehovah-jireh")
    assert j["count"] == 1 and j["occurrences"][0]["ref"] == "Gen.22.14"
    y = b.divine_name("H3068", book="Exod")
    assert y["occurrences"][0]["ref"].startswith("Exod.") and "JEHOVAH" in y["printed_forms"]
    assert b.divine_name("nobody")["name"] is None
