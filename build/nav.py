"""The views of the Bible object model, and the one navigation every page renders from them.

The site has four views of the same data: the reader (the book companion), the graph, the place volume and the
place drill. Each is built by its own generator (make_reader.py, make_graph.py, make_volume.py, make_drill.py), and
each calls `nav.inject(page, "<its own key>")` once. That puts the same links on every page:

  * a link to each of the other views, by the relative path the drill always used (../reader/index.html);
  * the current view marked `aria-current="page"` and not a link to itself;
  * where the target view understands the thing you are looking at, the link carries it over: the entity you
    have open (a person or place) becomes `#entity/<id>` in the reader, `#node/<id>` in the graph and `#<id>` in the
    volume and the drill. A verse reference goes nowhere: only the reader reads one. Where a target does not hold
    the entity, the link stays plain, so you never land on a "not found" message.

To add a view, add one entry to MODES (and, for a view that opens entities, its set of ids to `holds`, below). Nothing
else on any page changes: every page renders its links from MODES.

The pages hold these placeholders, which `inject` fills in:

    /*NAV_CSS*/   in the page's <style>      <!--NAV-->   where the links go      /*NAV_JS*/   in a <script> at the end
"""
import json, pathlib, sqlite3

CORE = pathlib.Path(__file__).resolve().parent.parent / "dist/acts-core.sqlite"

# key, label (short, as shown), folder under dist/, title (the hover text), icon (the reader's rail draws icons)
# `hash_in` finds the entity in this view's own URL hash (a JS regular expression with the id in group 1 or 2);
# `hash_out` is the hash another view needs to open it. {id} is the entity id.
MODES = [
    dict(key="reader", label="Reader", folder="reader", title="Reader: the book companion, every name a link",
         icon='<rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M8.5 8h7M8.5 12h7M8.5 16h4"/>',
         hash_in=r"^entity/([^?]+)|^verse/[^?]*\?(?:[^#]*&)?e=([^&#]+)", hash_out="#entity/{id}"),
    dict(key="graph", label="Graph", folder="graph", title="Graph: the typed relationships",
         icon='<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="8" r="2.5"/><circle cx="10" cy="18" r="2.5"/>'
              '<path d="M8.4 6.4l7.2 1.2M6.8 8.4l2.4 7.2M11.8 16.2l4.6-6"/>',
         hash_in=r"^node/(.+)$", hash_out="#node/{id}"),
    dict(key="volume", label="Volume", folder="volume", title="Volume: one place at the centre, every reference threaded out",
         icon='<circle cx="12" cy="12" r="8.5"/><ellipse cx="12" cy="12" rx="3.6" ry="8.5"/><path d="M3.5 12h17"/>',
         hash_in=r"^([^/?]+)$", hash_out="#{id}"),
    dict(key="drill", label="Drill", folder="drill", title="Drill: Acts, by place",
         icon='<path d="M3 5h18l-7 8v6l-4 2v-8z"/>',
         hash_in=r"^([^/?]+)$", hash_out="#{id}"),
]
KEYS = [m["key"] for m in MODES]

# The colour of the page's own links, and the page's ink, as each page names them (the pages keep their own looks)
LINK_COLOUR = {"reader": "var(--link)", "graph": "var(--accent)", "volume": "var(--graph)", "drill": "var(--accent)"}


def holds(conn):
    """Which entity ids each view can open. None means every entity (the reader lists them all). The sets are read from
    the same core file the generators read, and tests/test_nav.py checks them against the pages that are built."""
    q = lambda sql: {r[0] for r in conn.execute(sql)}
    located = q("SELECT id FROM entities WHERE kind='place' AND id IN (SELECT entity_id FROM place_sites)")
    in_acts = q("SELECT entity_id FROM mentions WHERE ref LIKE 'Acts.%'") \
        | q("SELECT place_id FROM itinerary WHERE person_id='paul'") \
        | q("SELECT subject FROM edges WHERE ref LIKE 'Acts.%'") | q("SELECT object FROM edges WHERE ref LIKE 'Acts.%'")
    return {"reader": None,
            "graph": q("SELECT subject FROM edges") | q("SELECT object FROM edges"),
            "volume": located,
            "drill": located & in_acts}


def _mode(key):
    return next(m for m in MODES if m["key"] == key)


def _href(m):
    return f"../{m['folder']}/index.html"


def header_nav(current):
    """The links as a row of text, for the pages that have a header."""
    parts = []
    for m in MODES:
        if m["key"] == current:
            parts.append(f'<span data-mode="{m["key"]}" aria-current="page">{m["label"]}</span>')
        else:
            parts.append(f'<a data-mode="{m["key"]}" href="{_href(m)}" title="{m["title"]}">{m["label"]}</a>')
    return f'<nav class="modes" aria-label="Views">{"".join(parts)}</nav>'


def rail_nav(current):
    """The links as icon buttons, for the reader's rail (its buttons are `.rb`)."""
    parts = ["<hr>"]
    for m in MODES:
        svg = f'<svg viewBox="0 0 24 24">{m["icon"]}</svg>'
        if m["key"] == current:
            parts.append(f'<span class="rb here" data-mode="{m["key"]}" aria-current="page" role="img" '
                         f'aria-label="{m["label"]} (this view)" title="{m["label"]} (this view)">{svg}</span>')
        else:
            parts.append(f'<a class="rb" data-mode="{m["key"]}" href="{_href(m)}" aria-label="{m["label"]}" '
                         f'title="{m["title"]}">{svg}</a>')
    return "\n  ".join(parts)


CSS = """.modes{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:.88rem;line-height:1.3}
.modes a{color:%(link)s}
.modes [aria-current=page]{color:var(--ink);font-weight:600}"""

JS = r"""(function () {
  var MODES = %(modes)s, HAS = %(has)s, CUR = %(cur)s;
  // The entity this view has open, read from its own URL hash (each view keeps the hash current as you move about).
  function entity() {
    var h; try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) { return null; }
    var m = h.match(new RegExp(MODES[CUR].hash_in));
    return m ? (m[1] || m[2] || null) : null;
  }
  function fresh() {
    var id = entity();
    [].forEach.call(document.querySelectorAll('a[data-mode]'), function (a) {
      var to = MODES[a.getAttribute('data-mode')];
      var ok = id && (HAS[a.getAttribute('data-mode')] === null || HAS[a.getAttribute('data-mode')].indexOf(id) >= 0);
      a.href = '../' + to.folder + '/index.html' + (ok ? to.hash_out.replace('{id}', encodeURIComponent(id)) : '');
    });
  }
  ['mouseover', 'focusin', 'touchstart', 'pointerdown', 'click', 'auxclick', 'contextmenu', 'keydown'].forEach(function (t) {
    document.addEventListener(t, function (e) { if (e.target.closest && e.target.closest('a[data-mode]')) fresh(); }, true);
  });
  addEventListener('hashchange', fresh);
  fresh();
})();"""


def inject(page, current, style="header", core=CORE):
    """Fill the nav placeholders in a page. `style` is "header" (text links) or "rail" (icon buttons). `core` is the
    data file the pages were built from (read only; the sets of ids each view holds come from it)."""
    conn = sqlite3.connect(pathlib.Path(core).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        has = holds(conn)
    finally:
        conn.close()
    # a page only needs to know what the OTHER views hold, and a place-only view needs only places
    has = {m["key"]: (None if has.get(m["key"], ()) is None else sorted(has.get(m["key"], ()))) for m in MODES
           if m["key"] != current}
    modes = {m["key"]: {"folder": m["folder"], "hash_in": m["hash_in"], "hash_out": m["hash_out"]} for m in MODES}
    js = JS % {"modes": json.dumps(modes), "has": json.dumps(has, separators=(",", ":")), "cur": json.dumps(current)}
    css = CSS % {"link": LINK_COLOUR[current]}
    html = rail_nav(current) if style == "rail" else header_nav(current)
    for ph in ("/*NAV_CSS*/", "<!--NAV-->", "/*NAV_JS*/"):
        assert ph in page, f"{current} page has no {ph} placeholder"
    return page.replace("/*NAV_CSS*/", css).replace("<!--NAV-->", html).replace("/*NAV_JS*/", js.replace("</", "<\\/"))
