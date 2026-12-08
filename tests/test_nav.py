"""Tests for the navigation between the four views (build/nav.py, and the four generators that use it).

Every view (reader, graph, volume, drill) must link to the other three by relative path, mark itself with
aria-current="page" instead of linking to itself, and carry the entity you have open across only to views that hold it.

    python -m pytest -q tests/test_nav.py
"""
import html, html.parser, json, pathlib, re, shutil, sqlite3, subprocess, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import nav  # noqa: E402
import make_graph  # noqa: E402

DIST = ROOT / "dist"
CORE = DIST / "acts-core.sqlite"
PAGES = {m["key"]: DIST / m["folder"] / "index.html" for m in nav.MODES}


class Links(html.parser.HTMLParser):
    """Every element that carries data-mode: (tag, data-mode, href, aria-current)."""
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-mode" in a:
            self.found.append((tag, a["data-mode"], a.get("href"), a.get("aria-current")))


def mode_elements(key):
    p = Links()
    p.feed(PAGES[key].read_text(encoding="utf-8"))
    return p.found


def page_script(key):
    """The navigation script of a built page: the last script, which the generator fills from nav.JS."""
    return re.findall(r"<script>(\(function \(\) \{\n  var MODES.*?)</script>", PAGES[key].read_text(encoding="utf-8"), re.S)[-1]


def page_has(key):
    return json.loads(re.search(r"HAS = (\{.*?\}), CUR = ", page_script(key)).group(1))


def test_there_are_four_views_and_the_generators_are_the_ones_that_build_them():
    assert nav.KEYS == ["reader", "graph", "volume", "drill"]
    for key, path in PAGES.items():
        assert path.is_file(), f"{path} is missing: run python build/make_all.py"


@pytest.mark.parametrize("key", nav.KEYS)
def test_each_view_links_to_the_other_three_by_relative_path(key):
    links = {m: href for tag, m, href, cur in mode_elements(key) if tag == "a"}
    others = [k for k in nav.KEYS if k != key]
    assert sorted(links) == sorted(others)
    for other in others:
        assert links[other] == f"../{other}/index.html"


@pytest.mark.parametrize("key", nav.KEYS)
def test_every_link_target_exists_in_the_built_site(key):
    for tag, m, href, cur in mode_elements(key):
        if tag == "a":
            assert (PAGES[key].parent / href).resolve().is_file(), f"{key} links to {href}, which is not built"


@pytest.mark.parametrize("key", nav.KEYS)
def test_the_current_view_is_marked_and_is_not_a_link(key):
    current = [(tag, m, href) for tag, m, href, cur in mode_elements(key) if cur == "page"]
    assert current and [m for _, m, _ in current] == [key]
    assert all(tag != "a" and href is None for tag, _, href in current)
    assert not any(tag == "a" and m == key for tag, m, href, cur in mode_elements(key))


def test_twelve_links_in_all():
    n = sum(1 for key in nav.KEYS for tag, *_ in mode_elements(key) if tag == "a")
    assert n == 12


@pytest.mark.parametrize("key", nav.KEYS)
def test_nav_text_and_links_are_ascii(key):
    for tag, m, href, cur in mode_elements(key):
        assert (m + (href or "")).isascii()
    assert page_script(key).isascii()
    assert nav.header_nav(key).isascii() and nav.rail_nav(key).isascii()
    assert all(m["label"].isascii() and m["title"].isascii() for m in nav.MODES)


def test_the_header_and_the_rail_render_from_the_same_list():
    for key in nav.KEYS:
        for style in (nav.header_nav, nav.rail_nav):
            seen = re.findall(r'data-mode="(\w+)"', style(key))
            assert seen == nav.KEYS


def test_a_new_view_is_one_entry_and_shows_on_every_page(monkeypatch):
    monkeypatch.setattr(nav, "MODES", nav.MODES + [dict(key="time", label="Timeline", folder="time", title="Timeline: when",
                                                         icon="<path d='M3 12h18'/>", hash_in=r"^$", hash_out="#{id}")])
    monkeypatch.setitem(nav.LINK_COLOUR, "time", "var(--accent)")
    for key in nav.KEYS:
        for style in (nav.header_nav, nav.rail_nav):
            out = style(key)
            assert 'href="../time/index.html"' in out
            assert out.count("<a ") == 4


# ---- what each view holds: the sets the links use must match what the built pages hold

@pytest.fixture(scope="module")
def held():
    q = sqlite3.connect(CORE)
    try:
        return nav.holds(q)
    finally:
        q.close()


def data_of(path, marker):
    return json.loads(re.search(marker, path.read_text(encoding="utf-8"), re.S).group(1))


def test_the_sets_match_what_the_built_views_hold(held):
    graph = data_of(PAGES["graph"], r"const D = (.*?);\nconst byIdEarly")
    reader = data_of(PAGES["reader"], r"const D = (.*?);\nconst esc")
    volume = json.loads((DIST / "volume/data.json").read_text(encoding="utf-8"))
    drill = json.loads((DIST / "drill/graph.json").read_text(encoding="utf-8"))
    assert held["graph"] == {n["id"] for n in graph["nodes"]}
    assert held["volume"] == {p["id"] for p in volume["places"]}
    assert held["drill"] == {e["id"] for e in drill["entities"] if e["k"] == "place"}
    assert held["reader"] is None
    everything = set(reader["entities"])
    assert held["graph"] <= everything and held["volume"] <= everything and held["drill"] <= everything
    assert held["drill"] <= held["volume"]


@pytest.mark.parametrize("key", nav.KEYS)
def test_each_page_carries_the_sets_of_the_other_views_only(key, held):
    has = page_has(key)
    assert sorted(has) == sorted(k for k in nav.KEYS if k != key)
    for other, ids in has.items():
        assert ids == (None if held[other] is None else sorted(held[other]))


# ---- the script: run the page's own navigation code against a stand-in for the browser

NODE = shutil.which("node")
HARNESS = r"""
const src = require('fs').readFileSync(process.argv[2], 'utf8');
const links = {};
for (const m of Object.keys(JSON.parse(process.argv[4]))) links[m] = {href: '', getAttribute: k => k === 'data-mode' ? m : null};
global.document = {querySelectorAll: () => Object.values(links), addEventListener: () => {}};
global.location = {hash: process.argv[5]};
global.addEventListener = () => {};
eval(src);
console.log(JSON.stringify(Object.fromEntries(Object.entries(links).map(([k, v]) => [k, v.href]))));
"""


def hrefs(tmp_path, key, hash_):
    js = tmp_path / f"nav-{key}.js"
    js.write_text(page_script(key), encoding="utf-8")
    harness = tmp_path / "harness.js"
    harness.write_text(HARNESS, encoding="utf-8")
    run = subprocess.run([NODE, str(harness), str(js), json.dumps(key), json.dumps(page_has(key)), hash_],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_an_open_entity_carries_over_only_where_the_target_holds_it(tmp_path, held):
    both = sorted(held["graph"] & held["volume"] & held["drill"])[0]
    graph_only = sorted(held["graph"] - held["volume"])[0]
    volume_only = sorted(held["volume"] - held["graph"])[0]
    # the graph centred on a place that every view holds
    assert hrefs(tmp_path, "graph", f"#node/{both}") == {
        "reader": f"../reader/index.html#entity/{both}", "volume": f"../volume/index.html#{both}",
        "drill": f"../drill/index.html#{both}"}
    # a node the volume and the drill do not hold: only the reader gets it
    got = hrefs(tmp_path, "graph", f"#node/{graph_only}")
    assert got["reader"].endswith(f"#entity/{graph_only}") and got["volume"] == "../volume/index.html" and got["drill"] == "../drill/index.html"
    # the volume on a place the graph does not hold: the graph link stays plain
    got = hrefs(tmp_path, "volume", f"#{volume_only}")
    assert got["graph"] == "../graph/index.html" and got["reader"].endswith(f"#entity/{volume_only}")
    # the drill and the reader
    assert hrefs(tmp_path, "drill", f"#{both}")["graph"] == f"../graph/index.html#node/{both}"
    got = hrefs(tmp_path, "reader", f"#entity/{both}")
    assert got["graph"] == f"../graph/index.html#node/{both}" and got["volume"] == f"../volume/index.html#{both}"


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_a_verse_in_the_reader_carries_its_marked_entity_but_a_bare_verse_goes_nowhere(tmp_path, held):
    both = sorted(held["graph"] & held["volume"] & held["drill"])[0]
    assert hrefs(tmp_path, "reader", f"#verse/Acts.18.19?e={both}&hl=4-22")["graph"].endswith(f"#node/{both}")
    plain = {"graph": "../graph/index.html", "volume": "../volume/index.html", "drill": "../drill/index.html"}
    assert hrefs(tmp_path, "reader", "#verse/Acts.18.19?hl=4-22") == plain
    assert hrefs(tmp_path, "reader", "#read/Acts.3") == plain
    assert hrefs(tmp_path, "reader", "") == plain
    assert hrefs(tmp_path, "graph", "") == {"reader": "../reader/index.html", "volume": "../volume/index.html",
                                           "drill": "../drill/index.html"}


# ---- the graph's intro line comes from the data

def test_the_graph_intro_is_derived_from_the_books_in_the_data():
    graph = data_of(PAGES["graph"], r"const D = (.*?);\nconst byIdEarly")
    text = make_graph.scope_text(graph["books"])
    page = PAGES["graph"].read_text(encoding="utf-8")
    assert f"{html.escape(text)}, KJV." in page
    assert "Acts, Ruth and Paul" not in page
    # every book is named, except the middle of a "from X to Y" range, whose two ends are named
    named = set(re.split(r", | and | from | to ", text))
    ends = re.search(r"from (.+?) to (.+)$", text)
    names = [b[1] for b in graph["books"]]
    inside = set(names[names.index(ends.group(1)) + 1:names.index(ends.group(2))]) if ends else set()
    assert set(names) - inside <= named


def test_scope_text_follows_the_books_it_is_given():
    f = make_graph.scope_text
    assert f([["Ruth", "Ruth", 1]]) == "Ruth"
    assert f([["Ruth", "Ruth", 1], ["Acts", "Acts", 2]]) == "Ruth and Acts"
    assert f([["Gen", "Genesis", 3], ["Ruth", "Ruth", 1], ["Acts", "Acts", 2]]) == "Genesis, Ruth and Acts"
    letters = [[o, o, 1] for o in ("Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil")]
    assert f(letters) == "the letters from Rom to Phil"

