"""Write dist/graph/index.html: the typed-relationship graph as one offline page.

    python build/make_graph.py

The page is self-contained (vis-network is inlined from build/vendor, MIT or Apache-2.0), so it opens from disk
with no internet. Each relationship type has its own colour and a checkbox to show or hide it; clicking a node
or an edge lists the verses behind it.

Links to and from the book companion (dist/reader/index.html) use hash routes: this page opens centred on a node
for `#node/<id>`, and offers "Open in reader" for a node (`#entity/<id>`) and a line (`#verse/<ref>?hl=<start>-<end>`).
"""
import colorsys, html, json, pathlib, re, sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bibleobj import Bible  # noqa: E402

KIND_SHAPE = {"person": "dot", "unnamed": "dot", "place": "square", "group": "triangle", "speech": "diamond"}


def colour(i, n):
    r, g, b = colorsys.hls_to_rgb((i / max(n, 1) + 0.03) % 1.0, 0.45, 0.65)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def rank_nodes(nodes, query):
    """Python twin of the page's rankNodes (tests check the two agree). Returns [(tier, node)], best first.

    Tiers: 0 exact id or full label, 1 label starts with the text, 2 label has it as a whole word,
    3 label contains it, 4 full label, brief or id contains it. Ties: more relationships, then label A to Z.
    """
    s = query.strip().lower()
    if not s:
        return []
    word = re.compile("(^|[^a-z0-9])" + re.escape(s) + "([^a-z0-9]|$)")
    out = []
    for n in nodes:
        label, title = n["label"].lower(), n["title"].lower()
        if n["id"] == s or title == s:
            tier = 0
        elif label.startswith(s):
            tier = 1
        elif word.search(label):
            tier = 2
        elif s in label:
            tier = 3
        elif s in title or s in n["brief"].lower() or s in n["id"]:
            tier = 4
        else:
            continue
        out.append((tier, n))
    out.sort(key=lambda r: (r[0], -r[1]["degree"], r[1]["label"].lower(), r[1]["id"]))
    return out


def search_decision(ranked, limit=8):
    """Twin of searchDecision: go straight to a single exact (or only) match, else offer a pick list."""
    if not ranked:
        return {"none": True}
    if sum(1 for t, _ in ranked if t == 0) == 1 or len(ranked) == 1:
        return {"go": ranked[0][1]["id"]}
    return {"pick": [n["id"] for _, n in ranked[:limit]]}


def type_groups(types):
    """The filter panel's groups, from each type's `category` in curation/edge_types.csv. Categories and the
    types inside them keep the file's row order."""
    groups = {}
    for t in sorted(types, key=lambda t: t["pos"]):
        groups.setdefault(t["category"], []).append(t["type"])
    return list(groups.items())


def graph_data():
    b = Bible.open(use_layer=False)
    types = b.edge_types()
    names = [t["type"] for t in types]
    tcol = {t: colour(i, len(names)) for i, t in enumerate(names)}
    edges = b.edges()
    degree = Counter([e["subject"] for e in edges] + [e["object"] for e in edges])
    used = sorted({e["subject"] for e in edges} | {e["object"] for e in edges})
    nodes = []
    for eid in used:
        e = b._entity_row(eid)
        nodes.append({"id": eid, "label": e["label"].split(" (")[0], "title": e["label"], "kind": e["kind"],
                      "shape": KIND_SHAPE.get(e["kind"], "ellipse"), "brief": e["brief"] or "", "degree": degree[eid]})
    links = []
    for e in edges:
        links.append({"id": e["id"], "from": e["subject"], "to": e["object"], "type": e["type"], "ref": e["ref"],
                      "quote": e["quote"], "note": e["note"], "basis": e["basis"], "tier": e["tier"], "seq": e["seq"],
                      "start": e["start"], "end": e["end"],
                      "color": tcol[e["type"]]})
    groups = type_groups(types)
    data = {"nodes": nodes, "edges": links, "types": {t["type"]: {"color": tcol[t["type"]], "count": t["count"],
                                                                  "inverse": t["inverse"] or t["type"],
                                                                  "description": t["description"]} for t in types},
            "groups": groups, "drafted": sum(1 for e in edges if e["tier"] == "drafted"),
            "hash": b.info().get("content_sha256", "")}
    return data


def main(out=ROOT / "dist/graph"):
    data = graph_data()
    nodes, links = data["nodes"], data["edges"]
    js = (ROOT / "build/vendor/vis-network.min.js").read_text(encoding="utf-8")
    page = PAGE.replace("/*VIS*/", js.replace("</script", "<\\/script")) \
               .replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"graph: {out / 'index.html'} ({len(nodes)} nodes, {len(links)} edges, {len(data['types'])} types)")


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bible relationship graph</title>
<style>
:root{--bg:#fbfaf7;--panel:#ffffff;--ink:#1f2328;--muted:#5b6370;--line:#e4e1da;--accent:#7a4b18}
@media (prefers-color-scheme:dark){:root{--bg:#16181c;--panel:#1e2127;--ink:#e8e6e1;--muted:#9aa1ad;--line:#333842;--accent:#e0a96d}}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
#app{display:grid;grid-template-columns:280px 1fr 320px;height:100%}
aside{background:var(--panel);border-right:1px solid var(--line);overflow:auto;padding:14px 16px}
#detail{border-right:0;border-left:1px solid var(--line)}
h1{font-size:16px;margin:0 0 4px}h2{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:16px 0 6px}
p.small{color:var(--muted);font-size:12px;margin:0 0 8px}
label.t{display:flex;align-items:center;gap:8px;padding:3px 0;cursor:pointer}
label.t .sw{width:22px;height:4px;border-radius:2px;flex:none}label.t .sw.dash{height:0;border-top:3px dashed var(--muted);border-radius:0}label.t .n{margin-left:auto;color:var(--muted);font-variant-numeric:tabular-nums}
input[type=search]{width:100%;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
button{font:inherit;padding:4px 9px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);cursor:pointer}
#net{height:100%;min-height:300px}
#qres{border:1px solid var(--line);border-radius:6px;margin-top:4px;background:var(--bg)}
#qres .opt{display:flex;gap:6px;padding:5px 8px;cursor:pointer}#qres .opt.on,#qres .opt:hover{background:var(--line)}
#qres .opt .n{margin-left:auto;color:var(--muted);font-size:12px;white-space:nowrap}
.ev{border-top:1px solid var(--line);padding:8px 0}.ev b{color:var(--accent)}.ev q{display:block;color:var(--muted);margin-top:2px}
details{border-top:1px solid var(--line);padding:6px 0}summary{cursor:pointer;display:flex;align-items:center;gap:8px;font-weight:600}summary .sw{width:22px;height:4px;border-radius:2px;flex:none}summary .n{margin-left:auto;color:var(--muted);font-weight:400}
a.btn{display:inline-block;font-size:13px;padding:3px 9px;border:1px solid var(--line);border-radius:6px;color:var(--ink);text-decoration:none;margin:4px 0}a.btn:hover{border-color:var(--muted)}
.legend span{display:inline-block;margin-right:10px;color:var(--muted);font-size:12px}
@media (max-width:900px){#app{grid-template-columns:1fr;grid-template-rows:auto 60vh auto}aside{border:0;border-bottom:1px solid var(--line)}}
</style></head><body>
<div id="app">
<aside>
  <h1>Relationship graph</h1>
  <p class="small">Acts, Ruth and Paul's letters, KJV. Click a person or place to centre on it and list its relationships by type. Every line rests on a verse; click a line to see the quote.</p>
  <input type="search" id="q" placeholder="Find a person, place or speech" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="qres">
  <div id="qres" role="listbox" hidden></div>
  <p id="qmsg" class="small" role="status" hidden></p>
  <p id="centred" class="small" hidden><span id="centred-label"></span> <button id="whole">Show whole graph</button></p>
  <h2>Relationship types</h2>
  <div><button id="all">All</button> <button id="none">None</button></div>
  <div id="filters"></div>
  <label class="t" id="drafted-row" title="Proposed by a model; every build check passed, but no person has reviewed them yet"><input type="checkbox" id="drafted"><span class="sw dash"></span>Show drafted (not yet reviewed)<span class="n" id="drafted-n"></span></label>
  <h2>Shapes</h2>
  <div class="legend"><span>● person</span><span style="color:#7d8fa6">● unnamed person</span><span>■ place</span><span>▲ group</span><span>◆ speech</span></div>
  <p class="small"><a href="../reader/index.html">Book companion (reader)</a></p>
  <p class="small" id="hash"></p>
</aside>
<div id="net"></div>
<aside id="detail"><h2>Details</h2><p class="small">Click a person, place or line.</p></aside>
</div>
<script>/*VIS*/</script>
<script>
const D = /*DATA*/;
const on = new Set(Object.keys(D.types));
const dark = matchMedia('(prefers-color-scheme: dark)').matches;
const ink = dark ? '#e8e6e1' : '#1f2328';
const kindColor = {person:'#3b6ea8', unnamed:'#7d8fa6', place:'#4c8a4c', group:'#8a6a2c', speech:'#8b4a8b'};
const nodes = new vis.DataSet(D.nodes.map(n => ({id:n.id, label:n.label, title:n.title, shape:n.shape,
  size: n.shape==='dot'?9:10, color:{background:kindColor[n.kind]||'#777', border:kindColor[n.kind]||'#777'},
  font:{color:ink, size:13}})));
const edges = new vis.DataSet(D.edges.map(e => ({id:e.id, from:e.from, to:e.to, type:e.type, color:{color:e.color, highlight:e.color},
  arrows:'to', width:1.6, dashes: e.tier === 'drafted', title:e.type + ' · ' + e.ref + (e.tier === 'drafted' ? ' · drafted' : '')})));
let center = null;   // id of the node the view is centred on; null shows the whole graph
let near = null;     // ids on screen while centred
// Drafted edges (basis drafted or drafted+pronoun) are drawn dashed and hidden until "Show drafted" is ticked.
let showDrafted = false;
const draftOnly = new Set(D.nodes.map(n => n.id));
for (const e of D.edges) if (e.tier !== 'drafted') { draftOnly.delete(e.from); draftOnly.delete(e.to); }
const edgeShown = e => on.has(e.type) && (showDrafted || e.tier !== 'drafted') && (center === null || e.from === center || e.to === center);
function computeNear() {
  if (center === null) { near = null; return; }
  near = new Set([center]);
  for (const e of D.edges) if (edgeShown(e)) { near.add(e.from); near.add(e.to); }
}
const visEdges = new vis.DataView(edges, {filter: e => edgeShown(e)});
const visNodes = new vis.DataView(nodes, {filter: n => near === null ? (showDrafted || !draftOnly.has(n.id)) : near.has(n.id)});
const net = new vis.Network(document.getElementById('net'), {nodes: visNodes, edges: visEdges},
  {physics:{solver:'forceAtlas2Based', stabilization:{iterations:250}}, interaction:{hover:true}, edges:{smooth:{type:'dynamic'}}});
function relayout() {
  net.once('stabilized', () => net.fit({animation:{duration:400}}));
  net.stabilize(200);
}
function refresh() { computeNear(); visNodes.refresh(); visEdges.refresh(); }
const f = document.getElementById('filters');
for (const [g, ts] of D.groups) {
  const h = document.createElement('h2'); h.textContent = g; f.appendChild(h);
  for (const t of ts) {
    const m = D.types[t], l = document.createElement('label'); l.className = 't'; l.title = m.description;
    l.innerHTML = `<input type="checkbox" checked data-t="${t}"><span class="sw" style="background:${m.color}"></span>${t.replace(/_/g,' ')}<span class="n">${m.count}</span>`;
    f.appendChild(l);
  }
}
function typesChanged() { refresh(); if (center !== null) showNode(center); relayout(); }
f.addEventListener('change', e => { const t = e.target.dataset.t; if (!t) return; e.target.checked ? on.add(t) : on.delete(t); typesChanged(); });
document.getElementById('all').onclick = () => { f.querySelectorAll('input').forEach(i => { i.checked = true; on.add(i.dataset.t); }); typesChanged(); };
document.getElementById('none').onclick = () => { f.querySelectorAll('input').forEach(i => { i.checked = false; on.delete(i.dataset.t); }); typesChanged(); };
const dbox = document.getElementById('drafted');
document.getElementById('drafted-n').textContent = D.drafted;
document.getElementById('drafted-row').hidden = !D.drafted;
dbox.addEventListener('change', () => { showDrafted = dbox.checked; typesChanged(); });
document.getElementById('hash').textContent = 'Data ' + D.hash.slice(0, 12);
const byId = Object.fromEntries(D.edges.map(e => [e.id, e])), nodeById = Object.fromEntries(D.nodes.map(n => [n.id, n]));
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pretty = r => { const [b, c, v] = r.split('.'); return `${b} ${c}:${v}`; };
const READER = '../reader/index.html';
const readerVerse = e => `${READER}#verse/${e.ref}?e=${encodeURIComponent(e.from)}&hl=${e.start}-${e.end}`;
function evHtml(e) {
  const a = nodeById[e.from].label, b = nodeById[e.to].label;
  return `<div class="ev"><b>${esc(a)}</b> ${esc(e.type.replace(/_/g,' '))} <b>${esc(b)}</b><br>${pretty(e.ref)}${e.seq?` · stop ${e.seq}`:''}<q>${esc(e.quote)}</q>${e.note?`<p class="small">${esc(e.note)}</p>`:''}${e.tier==='drafted'?`<p class="small">Drafted (${esc(e.basis)}): passed the build's checks, not yet reviewed by a person.</p>`:''}<a class="btn" href="${readerVerse(e)}">Open in reader</a></div>`;
}
const det = document.getElementById('detail');
// A node's relationships grouped by type, read from its side: "wrote to" when it is the subject,
// "written to by" when it is the object.
function relationGroups(id) {
  const groups = new Map();
  for (const e of D.edges) {
    if (!on.has(e.type) || (e.tier === 'drafted' && !showDrafted) || (e.from !== id && e.to !== id)) continue;
    const name = e.from === id ? e.type : D.types[e.type].inverse;
    if (!groups.has(name)) groups.set(name, {name, type: e.type, edges: []});
    groups.get(name).edges.push(e);
  }
  return [...groups.values()].sort((x, y) => y.edges.length - x.edges.length || x.name.localeCompare(y.name));
}
function showNode(id) {
  const n = nodeById[id], gs = relationGroups(id);
  const total = gs.reduce((k, g) => k + g.edges.length, 0);
  det.innerHTML = `<h2>${esc(n.kind)}</h2><h1>${esc(n.title)}</h1><p class="small">${esc(n.brief)}</p>`
    + `<a class="btn" href="${READER}#entity/${encodeURIComponent(id)}">Open in reader</a>`
    + `<p class="small">${total} relationship${total === 1 ? '' : 's'} shown${gs.length ? ', by type:' : '.'}</p>`
    + gs.map(g => `<details open><summary><span class="sw" style="background:${D.types[g.type].color}"></span> `
        + `${esc(g.name.replace(/_/g,' '))} <span class="n">${g.edges.length}</span></summary>${g.edges.map(evHtml).join('')}</details>`).join('');
}
const centred = document.getElementById('centred'), centredLabel = document.getElementById('centred-label');
function centreOn(id) {
  if (center !== null && center !== id) nodes.update({id: center, fixed: false});
  center = id;
  nodes.update({id, x: 0, y: 0, fixed: true});
  refresh();
  centredLabel.textContent = 'Centred on ' + nodeById[id].label + '.';
  centred.hidden = false;
  showNode(id);
  net.selectNodes([id]);
  history.replaceState(null, '', '#node/' + encodeURIComponent(id));
  relayout();
}
function showWhole() {
  if (center !== null) nodes.update({id: center, fixed: false});
  center = null;
  refresh();
  centred.hidden = true;
  det.innerHTML = '<h2>Details</h2><p class="small">Click a person, place or line.</p>';
  history.replaceState(null, '', location.pathname + location.search);
  relayout();
}
document.getElementById('whole').onclick = showWhole;
net.on('click', p => {
  if (p.nodes.length) { centreOn(p.nodes[0]); return; }
  if (p.edges.length) det.innerHTML = '<h2>Relationship</h2>' + evHtml(byId[p.edges[0]]);
});
/*RANK-START*/
// Search ranking, a pure function; build/make_graph.py has a Python twin and tests check they agree.
// Tiers: 0 exact id or full label, 1 label starts with the text, 2 whole word in label, 3 in label,
// 4 in full label, brief or id. Ties: more relationships, then label A to Z.
function rankNodes(nodes, query) {
  const s = String(query).trim().toLowerCase(); if (!s) return [];
  const word = new RegExp('(^|[^a-z0-9])' + s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '([^a-z0-9]|$)');
  const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0, out = [];
  for (const n of nodes) {
    const label = n.label.toLowerCase(), title = n.title.toLowerCase();
    const tier = n.id === s || title === s ? 0 : label.startsWith(s) ? 1 : word.test(label) ? 2 : label.includes(s) ? 3
      : (title.includes(s) || n.brief.toLowerCase().includes(s) || n.id.includes(s)) ? 4 : -1;
    if (tier >= 0) out.push({tier, n});
  }
  return out.sort((a, b) => a.tier - b.tier || b.n.degree - a.n.degree
    || cmp(a.n.label.toLowerCase(), b.n.label.toLowerCase()) || cmp(a.n.id, b.n.id));
}
function searchDecision(ranked, limit = 8) {
  if (!ranked.length) return {none: true};
  if (ranked.filter(r => r.tier === 0).length === 1 || ranked.length === 1) return {go: ranked[0].n.id};
  return {pick: ranked.slice(0, limit).map(r => r.n.id)};
}
/*RANK-END*/
const q = document.getElementById('q'), qres = document.getElementById('qres'), qmsg = document.getElementById('qmsg');
let picks = [], active = -1, lastRun = null;
function say(t) { qmsg.textContent = t; qmsg.hidden = !t; }
function closePicks() { picks = []; active = -1; qres.innerHTML = ''; qres.hidden = true;
  q.setAttribute('aria-expanded', 'false'); q.removeAttribute('aria-activedescendant'); }
function drawPicks() {
  qres.innerHTML = picks.map((id, i) => { const n = nodeById[id];
    return `<div class="opt${i === active ? ' on' : ''}" role="option" id="qopt${i}" data-id="${esc(id)}" aria-selected="${i === active}">`
      + `${esc(n.title)}<span class="n">${esc(n.kind)} · ${n.degree} rel.</span></div>`; }).join('');
  qres.hidden = false; q.setAttribute('aria-expanded', 'true');
  if (active >= 0) q.setAttribute('aria-activedescendant', 'qopt' + active);
}
function choose(id) { closePicks(); say(''); centreOn(id); }
function runSearch() {
  const v = q.value; lastRun = v; closePicks(); say('');
  if (!v.trim()) return;
  const ranked = rankNodes(D.nodes, v), d = searchDecision(ranked);
  if (d.none) { say(`No person, place or speech matches “${v.trim()}”.`); return; }
  if (d.go) { choose(d.go); return; }
  picks = d.pick; active = 0; drawPicks();
  say(ranked.length > picks.length ? `${ranked.length} matches; showing the best ${picks.length}. Arrows and Enter to choose.`
                                   : `${ranked.length} matches. Arrows and Enter to choose.`);
}
q.addEventListener('keydown', e => {
  if (picks.length) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      active = (active + (e.key === 'ArrowDown' ? 1 : -1) + picks.length) % picks.length; drawPicks(); e.preventDefault(); return;
    }
    if (e.key === 'Escape') { closePicks(); say(''); e.preventDefault(); return; }
    if (e.key === 'Enter' && q.value === lastRun && active >= 0) { e.preventDefault(); choose(picks[active]); return; }
  }
  if (e.key === 'Enter') { e.preventDefault(); runSearch(); }
});
// change fires on blur (and on Enter in some browsers): run only if Enter has not already searched this text
q.addEventListener('change', () => { if (q.value !== lastRun) runSearch(); });
q.addEventListener('input', () => { lastRun = null; if (picks.length || !qmsg.hidden) { closePicks(); say(''); } });
qres.addEventListener('mousedown', e => e.preventDefault());  // keep focus in the box while clicking a pick
qres.addEventListener('click', e => { const o = e.target.closest('.opt'); if (o) choose(o.dataset.id); });
// #node/<id> opens the graph centred on that node (links from the reader, reloads, bookmarks)
function fromHash() {
  const m = location.hash.match(/^#node\/(.+)$/), id = m && decodeURIComponent(m[1]);
  if (id && nodeById[id]) { if (id !== center) centreOn(id); }
  else if (id) det.innerHTML = `<h2>Details</h2><p class="small">No node with id “${esc(id)}” in the graph.</p>`;
}
addEventListener('hashchange', fromHash);
fromHash();
</script></body></html>
"""

if __name__ == "__main__":
    main()
