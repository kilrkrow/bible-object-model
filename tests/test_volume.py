"""Tests for the place volume (build/make_volume.py) and the place_links table it reads.

    python -m pytest -q tests/test_volume.py
"""
import json, pathlib, re, shutil, sqlite3, subprocess, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import make_volume  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"
VOL = ROOT / "dist/volume"


@pytest.fixture(scope="module")
def data():
    return json.loads((VOL / "data.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def places(data):
    return {p["id"]: p for p in data["places"]}


def test_the_two_antiochs_have_their_own_wikidata_ids():
    db = sqlite3.connect(CORE)
    got = dict(db.execute("SELECT entity_id, value FROM place_links WHERE scheme='wikidata' AND entity_id LIKE 'antioch%'"))
    assert got == {"antioch-of-syria": "Q200441", "antioch-of-pisidia": "Q579468"}
    assert db.execute("SELECT value FROM place_links WHERE scheme='pleiades' AND entity_id='antioch-of-syria'").fetchone() == ("658381",)


def test_most_located_places_have_a_wikidata_id():
    db = sqlite3.connect(CORE)
    located = db.execute("SELECT count(DISTINCT entity_id) FROM place_sites").fetchone()[0]
    linked = db.execute("SELECT count(*) FROM place_links WHERE scheme='wikidata'").fetchone()[0]
    assert linked >= 0.9 * located  # a few places have no Wikidata id in OpenBible (Sodom, Gomorrah, Tiberias...)


def test_scripture_reaches_beyond_acts(places):
    syria = places["antioch-of-syria"]["verses"]
    assert "Gal.2.11" in syria and "Acts.6.5" in syria and len(syria) == 14
    assert "2Tim.3.11" in places["antioch-of-pisidia"]["verses"]
    jer = places["jerusalem"]["verses"]
    assert jer[0] == "Gen.14.18" and any(r.startswith("Rev.") for r in jer)  # TIPNR counts Salem as Jerusalem


def test_verses_are_in_canonical_order_and_have_text(data, places):
    for p in places.values():
        assert p["verses"] == sorted(p["verses"], key=make_volume.ref_key), p["id"]
        assert all(r in data["verses"] for r in p["verses"]), p["id"]


def test_stated_and_alongside_verses_name_the_place(data, places):
    p = places["antioch-of-syria"]
    assert any(e[0] == "paul" and e[1] == "visited" for e in p["stated"])
    for other, refs in p["alongside"]:
        assert other in data["entities"]
        assert all(r in data["verses"] for r in refs)


def test_land_is_clamped_to_its_box():
    land = json.loads((VOL / "land.json").read_text(encoding="utf-8"))
    x0, y0, x1, y1 = land["box"]
    assert land["rings"] and all(x0 <= lo <= x1 and y0 <= la <= y1 for r in land["rings"] for lo, la in r)


def test_page_stores_no_images_and_searches_by_wikidata_id():
    page = (VOL / "index.html").read_text(encoding="utf-8")
    assert "haswbstatement:P180=" in page and "found by search, not checked" in page
    assert not list(VOL.glob("*.jpg")) and not list(VOL.glob("*.png"))


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to parse the page script")
def test_volume_script_parses():
    page = (VOL / "index.html").read_text(encoding="utf-8")
    script = re.findall(r"<script>([\s\S]*?)</script>", page)[-1]
    r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0, 'utf8'))"], input=script,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
