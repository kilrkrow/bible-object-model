"""Unnamed people, parallel accounts and drafted edges (docs/relations-plan.md, slice 1).

    python -m pytest -q tests/test_drafts.py
"""
import json, pathlib, re, shutil, sqlite3, subprocess, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import drafts  # noqa: E402
from bibleobj import Bible  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


@pytest.fixture(scope="module")
def ctx(db):
    """What the build hands the draft checks: indexed verse text, entity kinds, edge types, mentions, previous verse."""
    vtext = dict(db.execute("SELECT ref, text FROM verses WHERE book IN (SELECT DISTINCT substr(ref, 1, instr(ref, '.') - 1) "
                            "FROM mentions)"))
    ents = dict(db.execute("SELECT id, kind FROM entities"))
    types = {t for (t,) in db.execute("SELECT type FROM edge_types")}
    mset = set(db.execute("SELECT entity_id, ref FROM mentions"))
    order = sorted((r for (r,) in db.execute("SELECT ref FROM verses")), key=Bible._order)
    prev = dict(zip(order[1:], order))
    return {"vtext": vtext, "ents": ents, "types": types, "mset": mset, "prev": prev.get}


def check(ctx, rows, **kw):
    return drafts.check_draft_rows(rows, "Test.csv", ctx["vtext"], ctx["ents"], ctx["types"], ctx["mset"], ctx["prev"], **kw)


def row(**kw):
    base = {"subject": "peter", "type": "healed", "object": "lame-man-acts-3-2", "ref": "Acts.3.11",
            "quote": "the lame man which was healed held Peter and John", "basis": "drafted", "antecedent": "",
            "reason": "test row"}
    base.update(kw)
    return base


# ----------------------------------------------------------------- unnamed
def test_unnamed_people_are_entities_with_their_phrases(db):
    rows = db.execute("SELECT id, label FROM entities WHERE kind='unnamed' ORDER BY id").fetchall()
    assert ("lame-man-acts-3-2", "the man lame from his mother's womb") in rows
    text = dict(db.execute("SELECT ref, text FROM verses"))
    for eid, _ in rows:
        ms = db.execute("SELECT ref, pos, surface, basis FROM mentions WHERE entity_id=?", (eid,)).fetchall()
        assert ms, eid
        b, c, v = sorted(ms, key=lambda m: Bible.open()._order(m[0]))[0][0].split(".")
        assert eid.endswith(f"-{b.lower()}-{c}-{v}"), eid  # one id per account: the verse that introduces them
        for ref, pos, s, basis in ms:
            assert text[ref][pos:pos + len(s)] == s and basis == "description-in-verse"


def test_an_unnamed_phrase_never_shares_a_word_with_a_name(db):
    un = db.execute("SELECT m.ref, m.pos, m.surface FROM mentions m JOIN entities e ON e.id=m.entity_id "
                    "WHERE e.kind='unnamed'").fetchall()
    named = db.execute("SELECT m.ref, m.pos, m.surface FROM mentions m JOIN entities e ON e.id=m.entity_id "
                       "WHERE e.kind!='unnamed'").fetchall()
    for ref, p, s in un:
        assert not [n for n in named if n[0] == ref and n[1] < p + len(s) and p < n[1] + len(n[2])], (ref, s)


def test_unnamed_rows_are_checked():
    vtext = {"Acts.3.2": "And a certain man lame from his mother’s womb was carried"}
    order = {"Acts.3.2": 0}
    _, _, ok = drafts.unnamed_entities([{"id": "lame-man-acts-3-2", "label": "the lame man", "brief": "",
                                         "ref": "Acts.3.2", "phrase": "a certain man", "occurrence": ""}],
                                       vtext, order, ["Acts"])
    assert ok == []
    bad = [
        {"id": "lame-man-acts-3-1", "label": "the lame man", "ref": "Acts.3.2", "phrase": "a certain man"},  # wrong verse in id
        {"id": "beggar-acts-3-2", "label": "Bartholomew", "ref": "Acts.3.2", "phrase": "man lame"},  # an invented name
        {"id": "x-acts-3-2", "label": "x", "ref": "Acts.3.2", "phrase": "a leper"},  # phrase not in the verse
        {"id": "y-mark-1-40", "label": "y", "ref": "Mark.1.40", "phrase": "a leper"},  # book not indexed
    ]
    _, _, probs = drafts.unnamed_entities(bad, vtext, order, ["Acts"])
    text = "\n".join(probs)
    assert "-acts-3-2" in text and "invented name" in text and "is not in Acts.3.2" in text and "not in INDEXED_BOOKS" in text


# ---------------------------------------------------------------- drafts
def test_a_good_draft_row_passes(ctx):
    edges, probs = check(ctx, [row()])
    assert probs == [] and edges[0]["basis"] == "drafted" and edges[0]["source"] == "drafts/Test.csv"


def test_a_wrong_quote_fails(ctx):
    _, probs = check(ctx, [row(quote="the lame man leaped up")])
    assert len(probs) == 1 and "quote not in Acts.3.11" in probs[0]


def test_a_missing_mention_fails(ctx):
    _, probs = check(ctx, [row(subject="paul")])  # Paul is not named in Acts 3:11
    assert len(probs) == 1 and "paul has no mention at Acts.3.11" in probs[0]


def test_pronoun_rows_need_an_antecedent_in_this_verse_or_the_one_before(ctx):
    # Acts 3:12 'as though by our own power or holiness we had made this man to walk': the man was named in 3:11
    good = row(ref="Acts.3.12", quote="we had made this man to walk", basis="drafted+pronoun",
               antecedent="lame-man-acts-3-2@Acts.3.11")
    edges, probs = check(ctx, [good])
    assert probs == [] and edges[0]["attrs"] == {"antecedent": "lame-man-acts-3-2@Acts.3.11"}
    for bad, msg in [
        (dict(good, basis="drafted"), "lame-man-acts-3-2 has no mention at Acts.3.12"),
        (dict(good, antecedent="lame-man-acts-3-2@Acts.3.2"), "not this verse or the one before"),
        (dict(good, antecedent="paul@Acts.3.11"), "neither end"),
        (dict(good, antecedent="lame-man"), "must be <id>@<ref>"),
        (dict(good, quote="had made this man to walk"), "has no pronoun"),
    ]:
        _, probs = check(ctx, [bad])
        assert probs and msg in probs[0], (bad, probs)


def test_other_draft_rules(ctx):
    for bad, msg in [
        (row(basis="curated"), "basis must be one of"),
        (row(type="cured"), "not in curation/edge_types.csv"),
        (row(object="nobody"), "unknown id"),
        (row(ref="Rom.16.3", quote="Greet Priscilla and Aquila"), "not a verse of an indexed book"),
    ]:
        _, probs = check(ctx, [bad])
        assert probs and msg in probs[0], (bad, probs)
    key = ("peter", "healed", "lame-man-acts-3-2", "Acts.3.11")
    assert "rejected.csv" in check(ctx, [row()], rejected=[key])[1][0]
    assert "already in curation/edges.csv" in check(ctx, [row()], curated=[key])[1][0]


def test_draft_files_keep_their_header_comments(tmp_path):
    f = tmp_path / "Mark.csv"
    f.write_text("# model: example\n# prompt: v1\nsubject,type,object,ref,quote,basis,antecedent,reason\n"
                 "a,b,c,Mark.1.1,q,drafted,,r\n", encoding="utf-8")
    header, rows = drafts.read_commented_csv(f)
    assert header == ["model: example", "prompt: v1"] and rows[0]["subject"] == "a"


def _build_copy(tmp_path, bad_rows):
    """Run the real build on a copy of the code and curation with one draft file added; return (code, output)."""
    for d in ("build", "bibleobj", "curation"):
        shutil.copytree(ROOT / d, tmp_path / d, ignore=shutil.ignore_patterns("__pycache__", "vendor"))
    shutil.copy(ROOT / "sources.lock.json", tmp_path)
    (tmp_path / "curation/drafts/Acts.csv").write_text(
        "# model: test\nsubject,type,object,ref,quote,basis,antecedent,reason\n" + bad_rows, encoding="utf-8")
    p = subprocess.run([sys.executable, str(tmp_path / "build/build.py"), "--sources", str(ROOT / "sources"),
                        "--out", str(tmp_path / "dist"), "--no-theographic"], capture_output=True, text=True,
                       encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


def test_a_bad_draft_file_stops_the_build(tmp_path):
    code, out = _build_copy(tmp_path,
                            "peter,healed,lame-man-acts-3-2,Acts.3.11,the lame man leaped,drafted,,wrong quote\n"
                            "paul,healed,lame-man-acts-3-2,Acts.3.11,the lame man which was healed,drafted,,no mention\n"
                            "peter,lived_in,john-the-apostle,Acts.3.11,held Peter and John,drafted,,wrong kind\n")
    assert code != 0
    assert "quote not in Acts.3.11" in out and "paul has no mention at Acts.3.11" in out
    # an end of the wrong kind (edge_types.csv subject_kinds / object_kinds) stops the build too
    assert "the object is a person, but lived_in takes place" in out


# ------------------------------------------------------------- parallels
def test_parallels_are_checked():
    vtext = {"Mark.1.40": "And there came a leper to him", "Matt.8.2": "And, behold, there came a leper and worshipped him"}
    kinds = {"leper-mark-1-40": "unnamed", "leper-matt-8-2": "unnamed", "peter": "person"}
    mset = {("leper-mark-1-40", "Mark.1.40"), ("leper-matt-8-2", "Matt.8.2")}
    good = {"a": "leper-mark-1-40", "b": "leper-matt-8-2", "ref_a": "Mark.1.40", "quote_a": "there came a leper",
            "ref_b": "Matt.8.2", "quote_b": "there came a leper", "reason": "the same healing told by each"}
    edges, probs = drafts.check_parallels([good], vtext, vtext, kinds, mset)
    assert probs == [] and edges[0]["type"] == "same_as" and edges[0]["attrs"]["other_ref"] == "Matt.8.2"
    for bad, msg in [
        (dict(good, b="peter"), "not an unnamed entity"),
        (dict(good, quote_b="a leper came"), "quote not in Matt.8.2"),
        (dict(good, reason=""), "needs a reason"),
    ]:
        _, probs = drafts.check_parallels([bad], vtext, vtext, kinds, mset)
        assert probs and msg in probs[0], (bad, probs)


# ------------------------------------------------- query and filter by tier
def test_every_edge_has_a_tier(db):
    rows = db.execute("SELECT basis, tier FROM edges").fetchall()
    assert rows and all(t == drafts.tier(b) for b, t in rows)
    assert {t for _, t in rows} <= {"curated", "pattern", "drafted"}


@pytest.fixture()
def with_draft(tmp_path):
    """A copy of the data file with one drafted edge added, as a draft file would add it."""
    p = tmp_path / "core.sqlite"
    shutil.copy(CORE, p)
    w = sqlite3.connect(p)
    w.execute('INSERT INTO edges(subject,type,object,ref,start,"end",quote,seq,attrs,basis,tier,source,note) '
              "VALUES('peter','healed','lame-man-acts-3-2','Acts.3.11',7,36,'the lame man which was healed',NULL,NULL,"
              "'drafted','drafted','drafts/Acts.csv','test')")
    w.commit()
    w.close()
    return Bible.open(p, use_layer=False)


def test_drafted_edges_can_be_queried_and_filtered(with_draft):
    b = with_draft
    d = b.edges(tier="drafted")
    assert [(e["subject"], e["object"], e["tier"]) for e in d] == [("peter", "lame-man-acts-3-2", "drafted")]
    assert all(e["tier"] == "curated" for e in b.edges(tier="curated"))
    assert len(b.edges(tier=["curated", "pattern", "drafted"])) == len(b.edges())  # the three tiers cover every edge
    assert "lame-man-acts-3-2" in b.peter.healed            # accessors see every tier, with the tier on the evidence
    assert "lame-man-acts-3-2" not in b.peter.healed.curated()
    assert b.peter.healed.to_list()[0]["evidence"][0]["tier"] in ("curated", "drafted")
    assert b.get("lame-man-acts-3-2").edges(tier="drafted")
    with pytest.raises(ValueError):
        b.edges(tier="checked")


def test_graph_and_reader_hide_drafted_edges_by_default():
    page = (ROOT / "dist/graph/index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const D = (.*);\n", page).group(1))
    # the graph's drafted flag is the build's tier (build/drafts.py), one mechanism for both
    assert all(e["drafted"] == (e["tier"] == "drafted") for e in data["edges"])
    assert data["drafted"] == sum(e["drafted"] for e in data["edges"])
    assert "let showDrafted = false;" in page and "dashes: e.drafted" in page
    reader = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    assert "let showDrafted = false;" in reader and "e.tier === 'drafted' && !showDrafted" in reader
    idx = json.loads((ROOT / "dist/index-acts.json").read_text(encoding="utf-8"))
    assert not [e for e in idx["entries"] if e["kind"] == "unnamed"]


def test_reader_lists_unnamed_people_with_people():
    page = (ROOT / "dist/reader/index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const D = (.*);\n", page).group(1))
    assert "lame-man-acts-3-2" in [i for i, _ in data["lists"]["Acts"]["person"]]
