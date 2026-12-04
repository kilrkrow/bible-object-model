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


def test_images_search_depicts_first_and_category_only_when_thin():
    page = (VOL / "index.html").read_text(encoding="utf-8")
    depicts, category = page.index("haswbstatement:P180=${q}"), page.index("incategory:")
    assert depicts < category
    assert "if (tagged.length < ENOUGH && info.cat)" in page  # the category is a fallback, ranked after depicts


def test_crowded_labels_are_hidden_by_rank():
    page = (VOL / "index.html").read_text(encoding="utf-8")
    assert "function declutter()" in page and ".lbl.culled{visibility:hidden}" in page
    assert "b.dataset.rank = rank" in page


def _run_snippet(start, end, body):
    page = (VOL / "index.html").read_text(encoding="utf-8")
    snippet = page[page.index(start):page.index(end)]
    r = subprocess.run(["node", "-e", snippet + body], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the page's filters")
def test_image_noise_filter_drops_flags_and_folds_photo_batches():
    f = lambda t: {"title": t, "file": f"File:{t}.jpg"}  # noqa: E731
    files = [f("Flag of Antioque"), f("Drapeau Palestinien de Jérusalem"), f("Pauly-Wissowa XII,2, 2515"),
             f("Medina gate, Antioch")] + [f(f"Jerusalem, 21 December 2025 {i}") for i in range(10)]
    got = _run_snippet("// Files that turn up", "const ENOUGH",
                       f"console.log(JSON.stringify(tidier()({json.dumps(files)}).map(x => x.title)))")
    assert got == ["Medina gate, Antioch", "Jerusalem, 21 December 2025 0", "Jerusalem, 21 December 2025 1",
                   "Jerusalem, 21 December 2025 2"]


def test_open_collections_are_searched_live_and_credited():
    page = (VOL / "index.html").read_text(encoding="utf-8")
    for host in ("collectionapi.metmuseum.org/public/collection/v1.1/search", "www.loc.gov/search/",
                 "www.davidrumsey.com/luna/servlet/as/search"):
        assert host in page
    assert "apikey" not in page.lower() and "api_key" not in page.lower()  # keyless only
    for fn in ("metSearch", "locSearch", "rumseySearch"):
        body = page[page.index(f"async function {fn}("):]
        body = body[:body.index("\n}\n")]
        assert "licence:" in body and "credit:" in body and "source:" in body and "how:" in body, fn
    attribution = (make_volume.ROOT / "ATTRIBUTION.md").read_text(encoding="utf-8")
    assert all(s in attribution for s in ("Metropolitan Museum", "Library of Congress", "David Rumsey"))


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the page's filters")
def test_people_named_after_a_place_are_left_out():
    titles = ["Saint Margaret of Antioch", "Ostrakon with an Epistle of Severos, Bishop of Antioch",
              "The Battle of Antioch", "The Antioch \"Chalice\"", "Aleppo, Viewed from the Antioch Gate", "Siege of Antioch"]
    got = _run_snippet("// \"Saint Margaret of Antioch\"", "// The Metropolitan Museum",
                       f"console.log(JSON.stringify({json.dumps(titles)}.map(t => namesPerson(t, 'Antioch'))))")
    assert got == [True, True, False, False, False, False]


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to parse the page script")
def test_volume_script_parses():
    page = (VOL / "index.html").read_text(encoding="utf-8")
    script = re.findall(r"<script>([\s\S]*?)</script>", page)[-1]
    r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0, 'utf8'))"], input=script,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
