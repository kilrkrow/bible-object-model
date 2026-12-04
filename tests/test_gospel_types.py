"""The edge types the Gospels need (docs/relations-plan.md, slice 3), and the kinds each end of an edge may be.

    python -m pytest -q tests/test_gospel_types.py
"""
import json, pathlib, re, sqlite3, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import drafts  # noqa: E402
from bibleobj import Bible  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"

# type -> (inverse, category), as the plan's table gives them
GOSPEL_TYPES = {
    "called": ("called_by", "Calling and following"),
    "followed": ("followed_by", "Calling and following"),
    "sent": ("sent_by", "Calling and following"),
    "questioned": ("questioned_by", "Opposition and trial"),
    "accused": ("accused_by", "Opposition and trial"),
    "betrayed": ("betrayed_by", "Opposition and trial"),
    "denied": ("denied_by", "Opposition and trial"),
    "tried": ("tried_by", "Opposition and trial"),
    "crucified": ("crucified_by", "Opposition and trial"),
    "anointed": ("anointed_by", "Acts done to people"),
    "ate_with": ("ate_with", "Acts done to people"),
    "forgave": ("forgiven_by", "Acts done to people"),
    "born_in": ("birthplace_of", "Where people lived"),
    "lived_in": ("home_of", "Where people lived"),
}


@pytest.fixture(scope="module")
def db():
    db = sqlite3.connect(CORE)
    db.row_factory = sqlite3.Row
    return db


@pytest.fixture(scope="module")
def types(db):
    return {r["type"]: dict(r) for r in db.execute("SELECT * FROM edge_types")}


@pytest.mark.parametrize("t", sorted(GOSPEL_TYPES))
def test_each_gospel_type_is_complete(types, t):
    inverse, category = GOSPEL_TYPES[t]
    r = types[t]
    assert r["inverse"] == inverse and r["category"] == category
    assert r["accessor"] and r["inverse_accessor"] and r["subject_kinds"] and r["object_kinds"]
    assert len(r["description"]) > 20 and not r["description"].endswith(".")


def test_ate_with_is_symmetric(types, b):
    r = types["ate_with"]
    assert r["inverse"] == "ate_with" and r["subject_kinds"] == r["object_kinds"]
    assert b._accessors()["ate_with"] == (("ate_with",), "both")


def test_kinds_name_only_kinds_the_data_has(db, types):
    known = {k for (k,) in db.execute("SELECT DISTINCT kind FROM entities")}
    for t, r in types.items():
        for col in ("subject_kinds", "object_kinds"):
            assert set(r[col].split("|")) <= known, (t, col, r[col])


def test_unnamed_people_can_be_ends_where_mark_needs_them(types):
    # the leper healed, Jairus's daughter raised, the paralytic forgiven, the two thieves crucified
    for t, col in [("healed", "object_kinds"), ("raised", "object_kinds"), ("forgave", "object_kinds"),
                   ("crucified", "object_kinds"), ("parent_of", "object_kinds"), ("called", "object_kinds"),
                   ("anointed", "subject_kinds"), ("questioned", "subject_kinds")]:
        assert "unnamed" in types[t][col].split("|"), (t, col)


def test_every_edge_end_is_a_kind_its_type_allows(db, types):
    kind = dict(db.execute("SELECT id, kind FROM entities").fetchall())
    for s, t, o, ref in db.execute("SELECT subject, type, object, ref FROM edges"):
        assert kind[s] in types[t]["subject_kinds"].split("|"), (s, t, o, ref)
        assert kind[o] in types[t]["object_kinds"].split("|"), (s, t, o, ref)


@pytest.fixture(scope="module")
def b():
    return Bible.open(use_layer=False)


def test_every_new_type_reads_by_name(b):
    acc = b._accessors()
    for t in GOSPEL_TYPES:
        row = next(x for x in b.edge_types() if x["type"] == t)
        for name in (t, row["inverse"], row["accessor"], row["inverse_accessor"]):
            assert t in acc[name][0], name


def test_graph_groups_show_the_new_categories():
    page = (ROOT / "dist/graph/index.html").read_text(encoding="utf-8")
    groups = dict((g, ts) for g, ts in json.loads(re.search(r"const D = (.*);\n", page).group(1))["groups"])
    for t, (_, cat) in GOSPEL_TYPES.items():
        assert t in groups[cat], (t, cat)


def test_a_mark_draft_with_a_new_type_passes_the_draft_checks(types):
    db = sqlite3.connect(CORE)
    vtext = dict(db.execute("SELECT ref, text FROM verses WHERE book='Mark'").fetchall())
    ents = dict(db.execute("SELECT id, kind FROM entities").fetchall())
    mset = set(db.execute("SELECT entity_id, ref FROM mentions").fetchall())
    rows = [{"subject": "peter", "type": "denied", "object": "jesus", "ref": "Mark.14.72",
             "quote": "thou shalt deny me thrice", "basis": "drafted", "antecedent": "", "reason": "test"},
            {"subject": "john-the-baptist", "type": "baptized", "object": "jesus", "ref": "Mark.1.9",
             "quote": "was baptized of John in Jordan", "basis": "drafted", "antecedent": "", "reason": "test"},
            {"subject": "jesus", "type": "lived_in", "object": "nazareth", "ref": "Mark.1.9",
             "quote": "Jesus came from Nazareth of Galilee", "basis": "drafted", "antecedent": "", "reason": "test"}]
    edges, problems = drafts.check_draft_rows(rows, "Mark.csv", vtext, ents, types, mset, lambda r: None)
    assert problems == [] and len(edges) == 3
