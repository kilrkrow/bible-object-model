"""Genealogies by pattern (docs/relations-plan.md, slice 5): build/genealogy.py and curation/patterns/.

    python -m pytest -q tests/test_genealogy.py
"""
import csv, json, pathlib, re, shutil, sqlite3, subprocess, sys, time

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import drafts  # noqa: E402
import genealogy  # noqa: E402
from bibleobj import Bible  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"


@pytest.fixture(scope="module")
def db():
    return sqlite3.connect(CORE)


@pytest.fixture(scope="module")
def mention_at(db):
    return {(r, p, s): e for e, r, p, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions")}


@pytest.fixture(scope="module")
def curated():
    with open(ROOT / "curation/edges.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verses(db, book, ch, lo=1, hi=200):
    return db.execute("SELECT ref, text FROM verses WHERE book=? AND chapter=? AND verse BETWEEN ? AND ? ORDER BY verse",
                      (book, ch, lo, hi)).fetchall()


# ----------------------------------------------------------------- Ruth 4: the test of the script
def test_ruth_4_hand_edges_are_reproduced_exactly(db, mention_at, curated):
    links, skipped = genealogy.extract(verses(db, "Ruth", 4))
    rows, waiting = genealogy.resolve(links, mention_at, {"Ruth"})
    assert waiting == [] and skipped == []
    got = {(r["subject"], "parent_of", r["object"], r["ref"], r["quote"]) for r in rows}
    hand = {(r["subject"], r["type"], r["object"], r["ref"], r["quote"]) for r in curated
            if r["ref"].startswith("Ruth.4.") and r["type"] == "parent_of" and "begat" in r["quote"]}
    assert len(hand) == 9 and got == hand
    # the two other parent_of rows of Ruth 4 are not in the begat shape, so the script leaves them to the hand rows
    others = {(r["subject"], r["object"], r["ref"]) for r in curated
              if r["ref"].startswith("Ruth.4.") and r["type"] == "parent_of" and "begat" not in r["quote"]}
    assert others == {("tamar", "perez", "Ruth.4.12"), ("judah", "perez", "Ruth.4.12"), ("ruth", "obed", "Ruth.4.13")}


def test_ruth_4_script_rows_pass_the_builds_pattern_checks(db, mention_at):
    rows, _ = genealogy.resolve(genealogy.extract(verses(db, "Ruth", 4))[0], mention_at, {"Ruth"})
    vtext = dict(verses(db, "Ruth", 4))
    ents = dict(db.execute("SELECT id, kind FROM entities"))
    types = {t for (t,) in db.execute("SELECT type FROM edge_types")}
    mset = set(db.execute("SELECT entity_id, ref FROM mentions"))
    edges, problems = drafts.check_draft_rows([dict(r, type="parent_of", basis="pattern") for r in rows], "Ruth.csv",
                                              vtext, ents, types, mset, lambda r: None, bases=("pattern",),
                                              folder="patterns")
    assert problems == [] and len(edges) == 9 and {e["source"] for e in edges} == {"patterns/Ruth.csv"}


def test_hand_rows_win_over_script_rows(db, curated):
    by_book, _, _ = genealogy.run(db, {(r["subject"], r["type"], r["object"], r["ref"]) for r in curated})
    assert "Ruth" not in by_book  # all nine are curated already; the build would refuse a duplicate


def test_committed_pattern_files_are_what_the_script_writes(db, curated):
    by_book, waiting, _ = genealogy.run(db, {(r["subject"], r["type"], r["object"], r["ref"]) for r in curated})
    want = genealogy.files(by_book, waiting)
    have = {f.name: f.read_text(encoding="utf-8") for f in (ROOT / "curation/patterns").glob("*.csv")}
    assert have == want, "run python build/genealogy.py after a build"


# ----------------------------------------------------------------- the shapes
def test_genesis_shapes():
    t = "And Jared lived an hundred sixty and two years, and he begat Enoch:"
    assert [(l["parent"][0], l["child"][0], l["quote"]) for l in genealogy.begat_links("Gen.5.18", t)] == [
        ("Jared", "Enoch", "Jared lived an hundred sixty and two years, and he begat Enoch")]
    t = "These are the generations of Shem: Shem was an hundred years old, and begat Arphaxad two years after the flood:"
    assert [(l["parent"][0], l["child"][0]) for l in genealogy.begat_links("Gen.11.10", t)] == [("Shem", "Arphaxad")]
    t = "Now these are the generations of Terah: Terah begat Abram, Nahor, and Haran; and Haran begat Lot."
    assert [(l["parent"][0], l["child"][0]) for l in genealogy.begat_links("Gen.11.27", t)] == [
        ("Terah", "Abram"), ("Terah", "Nahor"), ("Terah", "Haran"), ("Haran", "Lot")]
    for t in ("And Adam lived an hundred and thirty years, and begat a son in his own likeness",
              "and he begat sons and daughters:"):
        assert genealogy.begat_links("Gen.5.3", t) == []


def test_genesis_restatements_count_once(db):
    links, _ = genealogy.extract(verses(db, "Gen", 5))
    pairs = [(l["parent"][0], l["child"][0], l["ref"]) for l in links]
    assert ("Seth", "Enos", "Gen.5.6") in pairs and not [p for p in pairs if p[:2] == ("Seth", "Enos") and p[2] != "Gen.5.6"]
    assert ("Lamech", "Noah", "Gen.5.30") in pairs  # 5:28 says only "a son"; 5:30 is the first verse naming the pair
    assert ("Adam", "Seth", "Gen.5.4") in pairs
    assert ("Enoch", "Methuselah", "Gen.5.21") in pairs and ("Enoch", "God") not in [p[:2] for p in pairs]


def test_matthew_mothers_and_brethren(db):
    links, _ = genealogy.extract(verses(db, "Matt", 1))
    pairs = {(l["parent"][0], l["child"][0]) for l in links}
    assert {("Thamar", "Phares"), ("Thamar", "Zara"), ("Rachab", "Booz"), ("Ruth", "Obed"), ("David", "Solomon")} <= pairs
    assert not [p for p in pairs if "his" in p or "her" in p or "brethren" in p]
    assert ("Jacob", "Joseph") in pairs and ("Mary", "Jesus") not in pairs  # 1:16 "of whom was born": another shape


def test_luke_3_chain(db):
    links, skipped = genealogy.extract(verses(db, "Luke", 3, 23, 38))
    assert [(l["ref"], l["parent"][0], why[:20]) for l, why in skipped] == [
        ("Luke.3.23", "Joseph", "the text hedges it: "), ("Luke.3.38", "God", "the son of God: God ")]
    first = links[0]
    assert (first["parent"][0], first["child"][0], first["quote"]) == ("Heli", "Joseph", "Joseph, which was the son of Heli")
    cross = links[1]  # the son is named at the end of the verse before
    assert (cross["ref"], cross["parent"][0], cross["child"][0], cross["child_ref"], cross["quote"]) == (
        "Luke.3.24", "Matthat", "Heli", "Luke.3.23", "Which was the son of Matthat")
    assert links[-1]["parent"][0] == "Adam" and links[-1]["child"][0] == "Seth"
    assert len(links) == 74  # 76 "son of" links in 3:23-38, less the two skipped


# ----------------------------------------------------------------- names that are not indexed yet
def test_unindexed_names_wait_with_a_reason(db, mention_at):
    links, _ = genealogy.extract(verses(db, "Gen", 5))
    rows, waiting = genealogy.resolve(links, mention_at, {"Acts", "Ruth", "Mark"})
    assert rows == [] and waiting and all(w["why"] == "Gen is not name-indexed yet" for w in waiting)


def test_a_name_without_a_mention_in_an_indexed_book_waits(db):
    links, _ = genealogy.extract(verses(db, "Gen", 5, 6, 6))
    l = links[0]
    only_parent = {("Gen.5.6", l["parent"][1], "Seth"): "seth"}
    rows, waiting = genealogy.resolve(links, only_parent, {"Gen"})
    assert rows == [] and waiting[0]["why"] == "no mention for Enos at Gen.5.6"
    both = {**only_parent, ("Gen.5.6", l["child"][1], "Enos"): "enos"}
    rows, waiting = genealogy.resolve(links, both, {"Gen"})  # once indexed, the same link becomes a row
    assert waiting == [] and (rows[0]["subject"], rows[0]["object"]) == ("seth", "enos")


def test_cross_verse_rows_carry_their_antecedent(db):
    links, _ = genealogy.extract(verses(db, "Luke", 3, 23, 24))
    l = links[1]
    m = {("Luke.3.24", l["parent"][1], "Matthat"): "matthat", ("Luke.3.23", l["child"][1], "Heli"): "heli"}
    rows, _ = genealogy.resolve([l], m, {"Luke"})
    assert rows[0]["antecedent"] == "heli@Luke.3.23"


def test_waiting_file_lists_every_unindexed_link_and_the_build_ignores_it(db):
    text = (ROOT / "curation/patterns/waiting.csv").read_text(encoding="utf-8")
    assert text.startswith("# ")
    _, rows = drafts.read_commented_csv(ROOT / "curation/patterns/waiting.csv")
    books = {r["ref"].split(".")[0] for r in rows}
    indexed = {r.split(".")[0] for (r,) in db.execute("SELECT DISTINCT ref FROM mentions")}
    assert books and not books & indexed  # only books whose names are not indexed (Ruth's links are all hand rows)
    assert not db.execute("SELECT count(*) FROM edges WHERE source LIKE 'patterns/waiting%'").fetchone()[0]
    assert not re.search(r"\b(?:19|20)\d\d-\d\d-\d\d\b", text)  # no bare dates in the output


# ----------------------------------------------------------------- the loader
def test_pattern_rows_follow_the_draft_rules(db):
    vtext = dict(db.execute("SELECT ref, text FROM verses WHERE book IN ('Ruth','Mark')"))
    ents = dict(db.execute("SELECT id, kind FROM entities"))
    types = {t for (t,) in db.execute("SELECT type FROM edge_types")}
    mset = set(db.execute("SELECT entity_id, ref FROM mentions"))
    order = sorted(vtext, key=Bible._order)
    prev = dict(zip(order[1:], order)).get
    good = {"subject": "salmon", "type": "parent_of", "object": "boaz", "ref": "Ruth.4.21", "quote": "Salmon begat Boaz",
            "basis": "pattern", "antecedent": "", "reason": "test"}
    check = lambda rows, **kw: drafts.check_draft_rows(rows, "T.csv", vtext, ents, types, mset, prev,
                                                       **dict(dict(bases=("pattern",), folder="patterns"), **kw))
    assert check([good])[1] == []
    # an antecedent in the verse before, no pronoun needed (Luke 3's "Which was the son of")
    ant = dict(good, subject="boaz", object="obed", ref="Ruth.4.22", quote="Obed begat Jesse", antecedent="boaz@Ruth.4.21")
    edges, probs = check([ant])
    assert probs == [] and edges[0]["attrs"] == {"antecedent": "boaz@Ruth.4.21"}
    for bad, msg in [(dict(good, basis="drafted"), "basis must be one of pattern"),
                     (dict(good, object="david"), "david has no mention at Ruth.4.21"),
                     (dict(good, quote="Salmon begat David"), "quote not in Ruth.4.21")]:
        assert msg in check([bad])[1][0], bad
    # and a drafts/ file cannot claim basis pattern
    assert "basis must be one of drafted" in drafts.check_draft_rows([good], "T.csv", vtext, ents, types, mset, prev)[1][0]


# ----------------------------------------------------------------- scale
def test_the_build_stays_responsive_with_hundreds_of_parent_rows(db, tmp_path, curated):
    """The real build and graph on a copy with 600 synthetic pattern rows (two people named in one verse of an indexed
    book, so every row passes the mention rule). The rows are nonsense as genealogy; they exist to load the build."""
    kind = dict(db.execute("SELECT id, kind FROM entities"))
    text = dict(db.execute("SELECT ref, text FROM verses"))
    by_ref = {}
    for e, r in db.execute("SELECT DISTINCT entity_id, ref FROM mentions ORDER BY ref, pos"):
        if kind[e] == "person":
            by_ref.setdefault(r, []).append(e)
    taken = {(r["subject"], r["type"], r["object"], r["ref"]) for r in curated}
    rows = []
    for ref, ids in sorted(by_ref.items()):
        for a in ids:
            for b in ids:
                if a != b and (a, "parent_of", b, ref) not in taken and len(rows) < 600:
                    rows.append(f'{a},parent_of,{b},{ref},"{text[ref].split(",")[0]}",pattern,,scale test')
    assert len(rows) == 600
    for d in ("build", "bibleobj", "curation"):
        shutil.copytree(ROOT / d, tmp_path / d, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "sources.lock.json", tmp_path)
    (tmp_path / "curation/patterns/Scale.csv").write_text(
        "# scale test\n" + genealogy.HEADER + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, str(tmp_path / "build/build.py"), "--sources", str(ROOT / "sources"),
                        "--out", str(tmp_path / "dist"), "--no-theographic"], capture_output=True, text=True,
                       encoding="utf-8")
    built = time.perf_counter() - t0
    assert p.returncode == 0, p.stdout + p.stderr
    out = sqlite3.connect(tmp_path / "dist/acts-core.sqlite")
    assert out.execute("SELECT count(*) FROM edges WHERE source='patterns/Scale.csv' AND tier='pattern'").fetchone()[0] == 600
    t0 = time.perf_counter()
    g = subprocess.run([sys.executable, str(tmp_path / "build/make_graph.py")], capture_output=True, text=True,
                       encoding="utf-8", cwd=tmp_path)
    graphed = time.perf_counter() - t0
    assert g.returncode == 0, g.stdout + g.stderr
    page = (tmp_path / "dist/graph/index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const D = (.*);\n", page).group(1))
    assert sum(1 for e in data["edges"] if e["type"] == "parent_of") >= 600
    print(f"build {built:.1f}s, graph {graphed:.1f}s with 600 extra parent_of rows")
    assert built < 120 and graphed < 60, (built, graphed)
