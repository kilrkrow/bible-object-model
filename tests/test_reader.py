"""Tests for the book companion (build/make_reader.py): its data must agree with the core file.

    python -m pytest -q tests/test_reader.py
"""
import csv, pathlib, re, sqlite3, sys
from collections import Counter

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import make_reader  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def data():
    return make_reader.reader_data(CORE)


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


def test_list_counts_match_mentions(data, db):
    want = Counter(dict(db.execute("SELECT entity_id, count(*) FROM mentions WHERE ref LIKE 'Acts.%' GROUP BY entity_id")))
    lists = data["lists"]["Acts"]
    got = Counter({i: n for k in ("person", "place", "other") for i, n in lists[k]})
    assert got == want
    kinds = dict(db.execute("SELECT id, kind FROM entities"))
    assert all(kinds[i] in ("person", "unnamed") for i, _ in lists["person"]) and all(kinds[i] == "place" for i, _ in lists["place"])
    n_person = db.execute("SELECT count(DISTINCT m.entity_id) FROM mentions m JOIN entities e ON e.id=m.entity_id "
                          "WHERE e.kind IN ('person', 'unnamed') AND m.ref LIKE 'Acts.%'").fetchone()[0]
    assert len(lists["person"]) == n_person and len(lists["place"]) > 50


def test_every_mention_is_carried(data, db):
    total = db.execute("SELECT count(*) FROM mentions").fetchone()[0]
    assert sum(len(v) for v in data["mentions"].values()) == total
    for eid, n in db.execute("SELECT entity_id, count(*) FROM mentions GROUP BY entity_id"):
        assert len(data["mentions"][eid]) == n


def test_mention_highlights_match_verse_text(data):
    for eid, ms in data["mentions"].items():
        for ref, pos, surface in ms:
            assert data["verses"][ref][pos:pos + len(surface)] == surface, (eid, ref, pos)


def test_edge_highlights_match_verse_text(data):
    assert data["edges"]
    for e in data["edges"]:
        assert data["verses"][e["ref"]][e["start"]:e["end"]] == e["quote"], e["id"]
        assert e["subject"] in data["entities"] and e["object"] in data["entities"]
        assert e["type"] in data["types"] and data["types"][e["type"]]["accessor"]


def test_two_jameses_of_acts_1_13_are_distinct(data):
    text = data["verses"]["Acts.1.13"]
    at = {pos: eid for eid, ms in data["mentions"].items() for ref, pos, s in ms if ref == "Acts.1.13" and s == "James"}
    starts = [m.start() for m in re.finditer(r"\bJames\b", text)]
    rows = [r for r in csv.DictReader(open(ROOT / "curation/occurrence_choices.csv", encoding="utf-8"))
            if r["ref"] == "Acts.1.13" and r["form"] == "James"]
    assert len(rows) >= 2
    for r in rows:  # each curated occurrence lands on the entity the curation chose
        assert at[starts[int(r["occurrence"]) - 1]] == r["id"]
    assert len({at[p] for p in starts}) == len(starts) >= 2
    assert "james-son-of-zebedee" in at.values() and "james-son-of-alphaeus" in at.values()
    # each has its own page with its own verse list
    assert data["mentions"]["james-son-of-zebedee"] != data["mentions"]["james-son-of-alphaeus"]


def test_appearances_in_canonical_order(data):
    from bibleobj.graph import ref_order
    for ms in data["mentions"].values():
        keys = [(ref_order(r), p) for r, p, _ in ms]
        assert keys == sorted(keys)


def test_other_books_fall_back_honestly(data):
    assert [b["osis"] for b in data["books"] if b["indexed"]] == list(data["lists"]) == ["Ruth", "Matt", "Mark", "Luke", "John", "Acts"]  # canonical order
    assert len(data["books"]) == 66
    page = make_reader.render(data)
    assert "Names not yet indexed" in page


def test_core_only_and_deterministic(data):
    assert make_reader.render(data) == make_reader.render(make_reader.reader_data(CORE))
    assert "theographic" not in make_reader.render(data).lower()


def test_graph_and_reader_link_both_ways():
    graph = (ROOT / "build/make_graph.py").read_text(encoding="utf-8")
    reader = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "#node/" in graph and "../reader/index.html" in graph and "#entity/" in graph and "#verse/" in graph
    assert "../graph/index.html#node/" in reader


TIPNR_CREDIT = (
    "Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), "
    "CC BY 4.0. Changed: see the corrections table."
)


def test_verse_prev_next_in_canonical_order(data):
    from bibleobj.graph import ref_order
    refs = data["refs"]
    assert refs == sorted(data["verses"], key=ref_order)
    assert refs[refs.index("Acts.1.9") + 1] == "Acts.1.10"
    assert refs[refs.index("Acts.1.26") + 1] == "Acts.2.1"
    assert refs[refs.index("Acts.2.1") - 1] == "Acts.1.26"
    # json.dumps(..., sort_keys=True) reorders the verses map as strings; the
    # shipped refs array must still give canonical neighbours after embedding.
    import json
    embedded = json.loads(json.dumps(data, ensure_ascii=False, sort_keys=True))
    er = embedded["refs"]
    assert er[er.index("Acts.1.9") + 1] == "Acts.1.10"
    assert er[er.index("Acts.1.26") + 1] == "Acts.2.1"
    assert er[er.index("Acts.2.1") - 1] == "Acts.1.26"
    assert sorted(embedded["verses"]) != list(er)
    src = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "prevV = verseRefs[i-1]" in src and "nextV = verseRefs[i+1]" in src
    assert "Object.keys(D.verses), prevV" not in src


def test_malformed_hash_falls_back_to_home():
    src = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "try { h = decodeURIComponent(location.hash.slice(1)); }" in src
    assert "catch (err) { return {kind: 'book', arg: '', e: null, hl: null, s: null}; }" in src


def test_entity_lookups_ignore_object_prototype():
    src = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")
    assert "Object.hasOwn(D.entities" in src and "Object.hasOwn(D.mentions" in src
    assert "Object.hasOwn(D.verses, ref)" in src
    assert "const E = D.entities[id];" not in src
    assert "const label = id => D.entities[id]" not in src


def test_reader_credit_line_and_attribution(data):
    page = make_reader.render(data)
    assert TIPNR_CREDIT in page
    assert "Curated relationships for this project, CC BY 4.0." in page
    att = (ROOT / "ATTRIBUTION.md").read_text(encoding="utf-8")
    assert "## Reader" in att
    assert TIPNR_CREDIT in att
    assert "curated relationships" in att.lower()


# ------------------------------------------------------------- Greek name roots
def test_name_roots_are_greek_proper_names(data, db):
    morph = {(r, i): m for r, i, m in db.execute("SELECT ref, idx, morph FROM greek_words")}
    strong_of = {(r, i): s for r, i, s in db.execute("SELECT ref, idx, strong FROM greek_words")}
    for s, occ in data["roots"].items():
        assert s in data["lexicon"] and data["lexicon"][s]["lemma"]
        for ref, word, spans, kjv in occ:
            assert ref.split(".")[0] in ("Acts", "John")
    # every root listed on an entity is tagged as a name (person, place or their group) in TAGNT, never a title
    for eid, e in data["entities"].items():
        for s, n in e.get("roots", []):
            assert 0 < n <= len(data["mentions"].get(eid, [])), eid
            tags = {morph[k].split("-")[-1] for k, v in strong_of.items() if v == s}
            assert tags & {"P", "L", "PG", "LG"}, (eid, s, tags)


def test_jacob_root_is_iakob_not_theos(data):
    roots = dict(data["entities"]["jacob"]["roots"])
    assert "G2384" in roots and "G2316" not in roots  # Ἰακώβ, not θεός (God is a title, -T)
    assert data["lexicon"]["G2384"]["translit"] == "Iakōb"
    assert dict(data["entities"]["paul"]["roots"]).keys() >= {"G3972", "G4569"}  # Paulos and Saulos


def test_root_highlights_match_verse_text(data):
    for s, occ in data["roots"].items():
        for ref, word, spans, kjv in occ:
            if ref in data["verses"]:
                assert " ".join(data["verses"][ref][a:b] for a, b in spans) == kjv, (s, ref)


def test_entity_strongs_come_from_tipnr(data, db):
    tip = dict(db.execute("SELECT id, ustrong FROM entities"))
    for eid, e in data["entities"].items():
        assert e["strong"] == (tip[eid] or "")


def test_name_lemmas_are_words_not_bracketed_subentries(data):
    # TBESG gives Peter (G4074), Barnabas (G0921) and Caiaphas (G2533) only lettered sub-entries; the one for a
    # relative ("[mother-in-law of Peter]", lemma "[unnamed]") must not stand in for the name itself
    for s in ("G4074", "G0921", "G2533"):
        assert not data["lexicon"][s]["lemma"].startswith("["), (s, data["lexicon"][s])
    assert data["lexicon"]["G4074"]["lemma"] == "Πέτρος"
    used = {s for rs in (e.get("roots") for e in data["entities"].values()) if rs for s, _ in rs}
    assert not [s for s in used if data["lexicon"][s]["lemma"].startswith("[")]


def test_books_carry_their_size(data):
    size = {b["osis"]: (b["chapters"], b["verses"]) for b in data["books"]}
    assert size["Ruth"] == (4, 85) and size["Acts"] == (28, 1007) and size["Gen"] == (50, 1533)


def test_every_chapter_of_an_indexed_book_is_readable(data, db):
    # the reading view shows a whole chapter from the embedded verses, so every verse of an indexed book is there
    for osis in data["lists"]:
        want = {r for (r,) in db.execute("SELECT ref FROM verses WHERE book=? AND translation='KJV'", (osis,))}
        assert want <= set(data["verses"]), osis


PAGE_SRC = (ROOT / "build/make_reader.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("needle", [
    "#read/",                   # chapter reading view
    "Back to reading",          # drill-down returns to the verse it came from
    "Read in context",          # a verse opens in its chapter
    'data-t="search"', 'data-t="person"', 'data-t="place"', 'data-t="other"', 'data-t="roots"',  # the rail
    'data-t="features"', "Reader features", "body.no-vnum .text sup{display:none}",  # switches while reading
    "Search everything",
    "Dashed tiles are held for layers not built yet.",  # the front page reserves room for later layers
    "?t=",                      # a front-page tile is linkable
])
def test_reader_gui_has_its_parts(needle):
    assert needle in PAGE_SRC


def test_names_in_reading_view_drill_down_by_id():
    # each name in the chapter text links to the verse with that entity focused, never to a name string
    assert "verseLink(ref, m[0], hlq)" in PAGE_SRC and "verseHtml(r, null, null, [])" in PAGE_SRC


def test_reader_script_parses():
    """String checks above cannot see a broken script; this one parses it (needs Node, skipped without it)."""
    import shutil, subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    js = page.split("<script>")[1].split("</script>")[0]
    r = subprocess.run([node, "-e", "new Function(require('fs').readFileSync(0, 'utf8'))"], input=js,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr


def test_love_lens_follows_the_greek_in_john_21(data):
    """The Words for love lens: John 21:15-17, agapaō twice then phileō, and Peter's phileō each time."""
    lens = data["lenses"]["love-words"]
    words = lambda ref: [(data["verses"][ref][a:b], s) for a, b, s in lens["hits"][ref]]
    assert words("John.21.15") == [("lovest", "G0025"), ("love", "G5368")]
    assert words("John.21.16") == [("lovest", "G0025"), ("love", "G5368")]
    assert words("John.21.17") == [("lovest", "G5368"), ("Lovest", "G5368"), ("love", "G5368")]
    assert lens["words"]["G0025"]["translit"] == "agapaō" and lens["words"]["G5368"]["group"] == "philos"


def test_love_lens_marks_one_english_word_per_greek_word_in_john(data, db):
    lens = data["lenses"]["love-words"]
    marked = Counter(s for ref, hs in lens["hits"].items() if ref.startswith("John.") for _, _, s in hs)
    greek = Counter(s[:5] for ref, s in db.execute("SELECT ref, strong FROM greek_words WHERE ref LIKE 'John.%'")
                    if s[:5] in lens["words"])
    assert marked == greek and marked["G0025"] == 37
    # no love word in John's KJV is left unmarked
    for ref, text in data["verses"].items():
        if ref.startswith("John."):
            for m in re.finditer(r"\b(lov\w*|belov\w*|charity)\b", text, re.I):
                assert any(a <= m.start() < b for a, b, _ in lens["hits"].get(ref, [])), (ref, m.group(0))


def test_john_is_readable_and_indexed(data):
    # John was readable for the Greek lens before its names were indexed; now it is both
    john = next(b for b in data["books"] if b["osis"] == "John")
    assert john["readable"] and john["indexed"]
    assert sum(1 for r in data["verses"] if r.startswith("John.")) == john["verses"] == 879


def test_entity_verses_are_listed_as_full_text_not_pills():
    # issue #21: a person's or place's verses read in full with the reference beside each, the name marked;
    # long lists show the first few and a button for the rest
    assert "function verseList(id, ap, ref)" in PAGE_SRC and "verseList(id, ap, ref)" in PAGE_SRC.split("function entityCard")[1]
    assert "verseHtml(r, id)" in PAGE_SRC and 'class="vlist"' in PAGE_SRC
    assert "Show all ${ap.length} verses" in PAGE_SRC and "getElementById('vmore')" in PAGE_SRC
    assert '<h2>Verses</h2><div class="chips">' not in PAGE_SRC


def test_every_listed_verse_has_its_text(data):
    # the list renders each appearance from the embedded verses, so every mention's verse must be there
    missing = {r for occ in data["mentions"].values() for r, *_ in occ if r not in data["verses"]}
    assert not missing, sorted(missing)[:5]


# ---- the Names of God view: a panel, a page per name (#god/<id>) and a lens over the text

def test_god_names_cover_the_catalogue(data, db):
    names = {n["id"]: n for n in data["god"]["names"]}
    assert set(names) == {r[0] for r in db.execute("SELECT id FROM divine_names")}
    assert names["yhwh"]["count"] > 6500 and names["elohim"]["count"] > 2000  # Elohim needs the Hebrew layer
    for n in names.values():
        assert n["count"] == sum(c for _, c in n["books"])
        assert n["verses"] >= len(n["sample"]) and all(r in data["verses"] for r, _ in n["sample"])
    # rare names ship every verse; a common one ships its first verse in each book
    assert [r for r, _ in names["shaddai"]["sample"]][:1] == ["Gen.17.1"] and len(names["shaddai"]["sample"]) == names["shaddai"]["verses"]
    assert len(names["yhwh"]["sample"]) == len(names["yhwh"]["books"])


def test_god_lens_spans_are_the_words(data):
    words = data["god"]["words"]
    for ref, hs in data["god"]["hits"].items():
        text = data["verses"][ref]
        for s, e, key, basis in hs:
            assert key in words and basis in "hgk"
            w = text[s:e]
            assert w and w[0].isupper() or key in {"H6635", "yhwh-tsebaoth"} or w.lower() in {"most high", "highest"}, (ref, w, key)
        assert all(a[1] <= b[0] for a, b in zip(hs, hs[1:])), ref  # no overlaps: each word once


def test_god_lens_reads_the_original(data):
    hit = lambda ref: [(data["verses"][ref][s:e], data["god"]["words"][k]["short"], b) for s, e, k, b in data["god"]["hits"][ref]]  # noqa: E731
    assert hit("Ruth.1.20") == [("Almighty", "Shaddai", "h")]                    # Naomi's "the Almighty": Shaddai
    assert ("God", "Elohim", "h") in hit("Ruth.1.16")                             # thy God my God
    assert hit("John.20.28")[-1] == ("God", "Theos", "g")                         # my Lord and my God
    assert hit("Mark.15.34")[0] == ("Eloi", "Eloi", "k")
    assert hit("Gen.22.14")[0] == ("Jehovahjireh", "YHWH Yireh", "k")            # a compound wins over its parts
    assert [x[1] for x in hit("Jer.23.6")] == ["YHWH Tsidkenu"]
    assert [x[1] for x in hit("Gen.17.1")] == ["YHWH", "Shaddai", "El"]           # the Almighty God: El Shaddai


def test_god_view_is_wired_into_the_page():
    assert "function godCard(id)" in PAGE_SRC and "r.kind === 'god'" in PAGE_SRC and 'data-t="god"' in PAGE_SRC
    assert "{id: 'god-names', title: 'Names of God', on: false, god: true" in PAGE_SRC  # a real switch, not "coming"
