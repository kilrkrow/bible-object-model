"""Write dist/reader/index.html: the book companion, one offline page.

    python build/make_reader.py

Open a book and see who and where it names: "People in this book" and "Places in this book", each with how
often the name occurs. Click a name for its page: the brief, every verse it is named in, previous and next
appearance, and its relationships from the typed graph. Open a verse to read it with that name marked at its
exact position (`mentions.pos`), and any relationship quote marked by its character span (`edges.start/end`).

Everything follows entity ids, never name strings: the three Jameses of Acts 1:13 are three pages.

Routes live in the URL hash, so links survive a reload and work from disk:
    #book/Acts                      the lists for a book
    #entity/paul                    a person or place
    #verse/Acts.18.19?e=paul&hl=4-22   a verse, with paul's mention marked and characters 4 to 22 highlighted

Data comes from the core file only (dist/acts-core.sqlite, CC BY 4.0). The share-alike Theographic layer is
not opened. Only Acts has full mention data so far; every other book says so instead of showing empty lists
silently. The page links to the graph (../graph/index.html#node/<id>) and the graph links back.
"""
import json, pathlib, re, sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bibleobj import Bible  # noqa: E402
from bibleobj.books import OSIS  # noqa: E402
from bibleobj.graph import ref_order  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"
LIST_KINDS = ("person", "place")  # the two lists; other kinds (groups, titles, deities...) go in a third, folded


def pretty_book(name):
    """'1Corinthians' -> '1 Corinthians', 'SongofSolomon' -> 'Song of Solomon'."""
    name = re.sub(r"^([1-3])(?=[A-Z])", r"\1 ", name)
    return re.sub(r"(?<=[a-z])of(?=[A-Z])", " of ", name)


def reader_data(db_path=CORE):
    """Everything the reader page needs, as plain JSON-able data, in a fixed order (the build is deterministic)."""
    b = Bible.open(db_path, use_layer=False)  # core only: no share-alike data in the reader
    q = b._q
    names = {r["osis"]: pretty_book(r["name"]) for r in q("SELECT osis, name FROM books WHERE translation='KJV'")}

    mentions = sorted(q("SELECT entity_id, ref, pos, surface FROM mentions"),
                      key=lambda m: (ref_order(m["ref"]), m["pos"], m["entity_id"]))
    edges = q('SELECT id, subject, type, object, ref, start, "end" AS "end", quote, note, basis FROM edges ORDER BY id')
    in_graph = {e["subject"] for e in edges} | {e["object"] for e in edges}
    ids = sorted({m["entity_id"] for m in mentions} | in_graph)
    rows = {r["id"]: r for r in q("SELECT id, kind, label, brief FROM entities")}

    entities = {i: {"label": rows[i]["label"], "kind": rows[i]["kind"], "brief": rows[i]["brief"] or "",
                    "graph": i in in_graph} for i in ids}
    by_entity = defaultdict(list)
    for m in mentions:
        by_entity[m["entity_id"]].append([m["ref"], m["pos"], m["surface"]])

    indexed = sorted({m["ref"].split(".")[0] for m in mentions}, key=OSIS.index)
    book_lists = {}
    for bk in indexed:
        counts = Counter(m["entity_id"] for m in mentions if m["ref"].split(".")[0] == bk)
        order = sorted(counts, key=lambda i: (entities[i]["label"].lower(), i))
        lists = {k: [[i, counts[i]] for i in order if entities[i]["kind"] == k] for k in LIST_KINDS}
        lists["other"] = [[i, counts[i]] for i in order if entities[i]["kind"] not in LIST_KINDS]
        book_lists[bk] = lists

    # Verse text: every verse of an indexed book, plus each verse a relationship rests on (some are in the letters).
    want = {e["ref"] for e in edges}
    verses = {r["ref"]: r["text"] for r in q("SELECT ref, book, text FROM verses WHERE translation='KJV'")
              if r["book"] in indexed or r["ref"] in want}
    verse_order = sorted(verses, key=ref_order)

    books = [{"osis": o, "name": names[o], "indexed": o in book_lists} for o in OSIS]
    types = {t["type"]: {"accessor": t["accessor"] or t["type"],
                         "inverse_accessor": t["inverse_accessor"] or t["inverse"] or t["type"],
                         "description": t["description"] or ""}
             for t in q("SELECT type, inverse, accessor, inverse_accessor, description FROM edge_types ORDER BY type")}
    return {"books": books, "lists": book_lists, "entities": entities, "mentions": dict(sorted(by_entity.items())),
            "verses": {r: verses[r] for r in verse_order}, "refs": verse_order, "edges": edges, "types": types,
            "hash": b.info().get("content_sha256", "")}


def render(data):
    return PAGE.replace("/*DATA*/", json.dumps(data, ensure_ascii=False, sort_keys=True).replace("</", "<\\/"))


def main(out=ROOT / "dist/reader"):
    data = reader_data()
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(render(data), encoding="utf-8", newline="\n")
    n = sum(len(v) for v in data["mentions"].values())
    print(f"reader: {out / 'index.html'} ({len(data['entities'])} entities, {n} mentions, "
          f"{len(data['verses'])} verses, books indexed: {', '.join(data['lists']) or 'none'})")


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bible book companion</title>
<style>
:root{--bg:#fbfaf7;--panel:#ffffff;--ink:#1f2328;--muted:#5b6370;--line:#e4e1da;--accent:#7a4b18;--mark:#fde9b8;--focus:#c9e0f7;--link:#2f5f93}
@media (prefers-color-scheme:dark){:root{--bg:#16181c;--panel:#1e2127;--ink:#e8e6e1;--muted:#9aa1ad;--line:#333842;--accent:#e0a96d;--mark:#5a4718;--focus:#21456b;--link:#8fb8e6}}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
#app{display:grid;grid-template-columns:300px 1fr;height:100%}
aside{background:var(--panel);border-right:1px solid var(--line);overflow:auto;padding:14px 16px}
main{overflow:auto;padding:20px 28px;max-width:860px}
h1{font-size:17px;margin:0 0 4px}h2{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:18px 0 6px}
h3{font-size:22px;margin:2px 0 6px;font-weight:650}
p.small,.small{color:var(--muted);font-size:13px}
select,input[type=search]{width:100%;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);font:inherit}
.btn{display:inline-block;font:inherit;font-size:13px;padding:4px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);cursor:pointer}
.btn:hover{text-decoration:none;border-color:var(--muted)}.btn[aria-disabled=true]{opacity:.45;pointer-events:none}
.seg{display:flex;gap:4px;margin:8px 0}.seg button{flex:1}.seg button[aria-pressed=true]{border-color:var(--accent);color:var(--accent)}
ul.names{list-style:none;margin:0;padding:0}ul.names li a{display:flex;gap:8px;padding:2px 6px;border-radius:5px;color:var(--ink)}
ul.names li a:hover{background:var(--bg);text-decoration:none}ul.names li a.on{background:var(--focus)}
ul.names .n{margin-left:auto;color:var(--muted);font-variant-numeric:tabular-nums}
details.more summary{cursor:pointer;color:var(--muted);font-size:13px;margin-top:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 20px;margin-bottom:18px}
.kind{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:5px;margin:6px 0}
.chip{font-size:13px;padding:2px 8px;border:1px solid var(--line);border-radius:999px;color:var(--ink);background:var(--bg);font-variant-numeric:tabular-nums}
.chip.on{border-color:var(--accent);color:var(--accent);font-weight:600}.chip sup{color:var(--muted)}
.verse{font:19px/1.65 Georgia,"Iowan Old Style","Times New Roman",serif;margin:8px 0 4px}
.verse a.nm{color:inherit;border-bottom:1px dotted var(--muted)}.verse a.nm:hover{text-decoration:none;border-bottom-style:solid}
.verse a.nm.focus{background:var(--focus);border-bottom:2px solid var(--link);border-radius:3px;padding:0 1px}
.verse mark.hl{background:var(--mark);color:inherit;border-radius:3px}
.nav{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0}.nav .sp{flex:1}
.rel{border-top:1px solid var(--line);padding:7px 0}.rel q{display:block;color:var(--muted);font-size:14px}
.rel .t{color:var(--accent);font-weight:600}
.note{border-left:3px solid var(--accent);padding:6px 12px;background:var(--panel);margin:10px 0}
footer{margin-top:24px}
@media (max-width:800px){#app{grid-template-columns:1fr;height:auto}aside{border-right:0;border-bottom:1px solid var(--line);max-height:50vh}main{padding:16px}}
</style></head><body>
<div id="app">
<aside>
  <h1>Book companion</h1>
  <p class="small">KJV. Who and where each book names, verse by verse. <a href="../graph/index.html">Relationship graph</a></p>
  <select id="book" aria-label="Book"></select>
  <div id="lists"></div>
  <footer class="small" id="credit"></footer>
</aside>
<main id="main"></main>
</div>
<script>
const D = /*DATA*/;
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const bookOf = r => r.split('.')[0];
const bookName = Object.fromEntries(D.books.map(b => [b.osis, b.name]));
const pretty = r => { const [b, c, v] = r.split('.'); return `${bookName[b] || b} ${c}:${v}`; };
const bookIdx = Object.fromEntries(D.books.map((b, i) => [b.osis, i]));
const refKey = r => { const [b, c, v] = r.split('.'); return [bookIdx[b] ?? 99, +c, +v]; };
const cmpRef = (a, b) => { const x = refKey(a), y = refKey(b); return x[0]-y[0] || x[1]-y[1] || x[2]-y[2]; };
// Canonical verse order: prefer the shipped refs array. Fall back to sorting keys
// with cmpRef, because json.dumps(..., sort_keys=True) reorders the verses map as strings.
const verseRefs = (Array.isArray(D.refs) && D.refs.length) ? D.refs : Object.keys(D.verses).sort(cmpRef);
const order = Object.fromEntries(verseRefs.map((r, i) => [r, i]));
const label = id => Object.hasOwn(D.entities, id) ? D.entities[id].label : id;
// mentions by verse: ref -> [[entity, pos, surface]]
const VM = {};
for (const [id, ms] of Object.entries(D.mentions)) for (const [ref, pos, s] of ms) (VM[ref] ||= []).push([id, pos, s]);
for (const v of Object.values(VM)) v.sort((a, b) => a[1] - b[1]);
// the distinct verses each entity is named in, in canonical order, with how many times in each
const appearances = id => { const out = []; for (const [ref] of (Object.hasOwn(D.mentions, id) ? D.mentions[id] : [])) { const last = out[out.length-1];
  if (last && last[0] === ref) last[1]++; else out.push([ref, 1]); } return out; };
const verseLink = (ref, e, hl) => '#verse/' + ref + (e || hl ? '?' + [e && 'e=' + encodeURIComponent(e), hl && 'hl=' + hl].filter(Boolean).join('&') : '');

function route() {
  let h;
  try { h = decodeURIComponent(location.hash.slice(1)); }
  catch (err) { return {kind: 'book', arg: '', e: null, hl: null}; }
  const [path, qs] = h.split('?');
  const [kind, ...rest] = path.split('/'); const arg = rest.join('/'); const p = new URLSearchParams(qs || '');
  const hl = (p.get('hl') || '').match(/^(\d+)-(\d+)$/);
  return {kind: kind || 'book', arg, e: p.get('e'), hl: hl ? [+hl[1], +hl[2]] : null};
}
let book = 'Acts', sortBy = 'alpha';
const sel = document.getElementById('book');
sel.innerHTML = D.books.map(b => `<option value="${b.osis}">${esc(b.name)}${b.indexed ? '' : ' (names not yet indexed)'}</option>`).join('');
sel.onchange = () => { location.hash = '#book/' + sel.value; };

function renderLists(active) {
  sel.value = book;
  const L = D.lists[book], el = document.getElementById('lists');
  if (!L) { el.innerHTML = `<p class="note small">Names not yet indexed for ${esc(bookName[book])}. People and places with verse positions are complete for Acts only so far.</p>`; return; }
  const sorted = xs => sortBy === 'alpha' ? xs : [...xs].sort((a, b) => b[1] - a[1] || label(a[0]).localeCompare(label(b[0])));
  const ul = xs => `<ul class="names">${sorted(xs).map(([id, n]) => `<li><a href="#entity/${esc(id)}"${id === active ? ' class="on"' : ''} title="${esc(Object.hasOwn(D.entities, id) ? D.entities[id].brief : '')}">${esc(label(id))}<span class="n">${n}</span></a></li>`).join('')}</ul>`;
  el.innerHTML = `<div class="seg"><button class="btn" data-s="alpha" aria-pressed="${sortBy==='alpha'}">A to Z</button><button class="btn" data-s="count" aria-pressed="${sortBy==='count'}">Most named</button></div>`
    + `<input type="search" id="filter" placeholder="Filter names">`
    + `<h2>People in this book (${L.person.length})</h2>${ul(L.person)}<h2>Places in this book (${L.place.length})</h2>${ul(L.place)}`
    + (L.other.length ? `<details class="more"><summary>Groups, titles and others (${L.other.length})</summary>${ul(L.other)}</details>` : '');
  el.querySelectorAll('[data-s]').forEach(b => b.onclick = () => { sortBy = b.dataset.s; renderLists(active); });
  const f = document.getElementById('filter');
  f.oninput = () => { const s = f.value.trim().toLowerCase();
    el.querySelectorAll('ul.names li').forEach(li => li.hidden = s && !li.textContent.toLowerCase().includes(s)); };
  const on = el.querySelector('a.on'); if (on) on.scrollIntoView({block: 'nearest'});
}

// Verse text split at every mention and highlight boundary; each name links to its own entity id.
function verseHtml(ref, focus, hl) {
  const text = D.verses[ref], ms = VM[ref] || [];
  const cuts = new Set([0, text.length]);
  for (const [, p, s] of ms) { cuts.add(p); cuts.add(p + s.length); }
  if (hl) { cuts.add(Math.max(0, hl[0])); cuts.add(Math.min(text.length, hl[1])); }
  const cs = [...cuts].sort((a, b) => a - b); let out = '';
  const hlq = hl ? hl.join('-') : null;
  for (let i = 0; i + 1 < cs.length; i++) {
    const a = cs[i], b = cs[i+1]; let s = esc(text.slice(a, b));
    const m = ms.find(([, p, t]) => p <= a && a < p + t.length);
    if (m) s = `<a class="nm${m[0] === focus ? ' focus' : ''}" href="${verseLink(ref, m[0], hlq)}" title="${esc(label(m[0]))}">${s}</a>`;
    if (hl && a >= hl[0] && a < hl[1]) s = `<mark class="hl">${s}</mark>`;
    out += s;
  }
  return out;
}

function relRows(id, focus) {
  const groups = new Map();
  for (const e of D.edges) {
    if (e.subject !== id && e.object !== id) continue;
    const out = e.subject === id, T = D.types[e.type] || {};
    const name = (out ? T.accessor : T.inverse_accessor) || e.type;
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push({e, other: out ? e.object : e.subject});
  }
  return [...groups.entries()].sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0])).map(([name, xs]) =>
    `<h2>${esc(name.replace(/_/g, ' '))} (${xs.length})</h2>` + xs.map(({e, other}) =>
      `<div class="rel"><span class="t">${esc(name.replace(/_/g, ' '))}</span> <a href="#entity/${esc(other)}">${esc(label(other))}</a> · `
      + `<a href="${verseLink(e.ref, focus, e.start + '-' + e.end)}">${pretty(e.ref)}</a>${e.seq ? ` · stop ${e.seq}` : ''}`
      + `<q>${esc(e.quote)}</q>${e.note ? `<span class="small">${esc(e.note)}</span>` : ''}</div>`).join('')).join('');
}

function entityCard(id, ref) {
  const E = Object.hasOwn(D.entities, id) ? D.entities[id] : null;
  if (!E) return `<div class="card"><h3>Not found</h3><p class="small">No person or place with id “${esc(id)}” is in this reader.</p></div>`;
  const ap = appearances(id), total = (Object.hasOwn(D.mentions, id) ? D.mentions[id] : []).length;
  const perBook = {}; for (const [r, n] of ap) perBook[bookOf(r)] = (perBook[bookOf(r)] || 0) + n;
  const counts = Object.entries(perBook).map(([b, n]) => { const v = ap.filter(a => bookOf(a[0]) === b).length;
    return `named ${n} time${n === 1 ? '' : 's'} in ${esc(bookName[b])} (${v} verse${v === 1 ? '' : 's'})`; }).join('; ');
  const graph = E.graph ? `<a class="btn" href="../graph/index.html#node/${encodeURIComponent(id)}">Show in graph</a>`
                        : `<span class="small">Not in the graph yet: no relationships recorded.</span>`;
  const first = ap.length && !ref ? `<a class="btn" href="${verseLink(ap[0][0], id)}">First appearance: ${pretty(ap[0][0])} →</a>` : '';
  const rel = relRows(id, id);
  return `<div class="card"><div class="kind">${esc(E.kind)}</div><h3>${esc(E.label)}</h3><p>${esc(E.brief)}</p>`
    + `<p class="small">${total ? counts[0].toUpperCase() + counts.slice(1) + '.' : 'Not named in any indexed book (it is a node of the relationship graph).'}</p>`
    + `<div class="nav">${first}${graph}</div>`
    + (ap.length ? `<h2>Verses</h2><div class="chips">${ap.map(([r, n]) => `<a class="chip${r === ref ? ' on' : ''}" href="${verseLink(r, id)}">${bookOf(r) === book ? r.split('.').slice(1).join(':') : pretty(r)}${n > 1 ? `<sup>×${n}</sup>` : ''}</a>`).join('')}</div>` : '')
    + (rel ? `<h2 style="margin-top:22px">Relationships</h2>${rel}` : '<p class="small">No relationships recorded yet.</p>')
    + '</div>';
}

function verseCard(ref, e, hl) {
  if (!Object.hasOwn(D.verses, ref)) {
    const b = bookOf(ref);
    return `<div class="card"><h3>${esc(pretty(ref))}</h3><p class="note small">${bookName[b] ? `Verse text for ${esc(bookName[b])} is not in the reader yet; names are indexed for Acts only so far.` : 'Not a verse reference this reader knows.'}</p></div>`;
  }
  const i = order[ref], prevV = verseRefs[i-1], nextV = verseRefs[i+1];
  const near = r => r && bookOf(r) === bookOf(ref);
  let nav = '';
  if (e && Object.hasOwn(D.entities, e)) {
    const ap = appearances(e).map(a => a[0]);
    const prev = [...ap].reverse().find(r => cmpRef(r, ref) < 0), next = ap.find(r => cmpRef(r, ref) > 0);
    const pos = ap.indexOf(ref);
    nav = `<div class="nav"><a class="btn" ${prev ? `href="${verseLink(prev, e)}"` : 'aria-disabled="true"'}>← Previous appearance${prev ? ': ' + pretty(prev) : ''}</a>`
      + `<span class="small">${esc(label(e))}${pos >= 0 ? `, ${pos + 1} of ${ap.length}` : ''}</span>`
      + `<a class="btn" ${next ? `href="${verseLink(next, e)}"` : 'aria-disabled="true"'}>Next appearance${next ? ': ' + pretty(next) : ''} →</a></div>`;
  }
  const names = (VM[ref] || []).filter((m, k, a) => a.findIndex(x => x[0] === m[0]) === k);
  const rels = D.edges.filter(x => x.ref === ref);
  return `<div class="card"><div class="kind">Verse</div><h3>${pretty(ref)}</h3>${nav}<p class="verse">${verseHtml(ref, e, hl)}</p>`
    + `<div class="nav small">${near(prevV) ? `<a href="${verseLink(prevV, e)}">← ${pretty(prevV)}</a>` : ''}<span class="sp"></span>${near(nextV) ? `<a href="${verseLink(nextV, e)}">${pretty(nextV)} →</a>` : ''}</div>`
    + (names.length ? `<h2>Named in this verse</h2><div class="chips">${names.map(([id]) => `<a class="chip${id === e ? ' on' : ''}" href="#entity/${esc(id)}">${esc(label(id))}</a>`).join('')}</div>` : (D.lists[bookOf(ref)] ? '<p class="small">No indexed names in this verse.</p>' : ''))
    + (rels.length ? `<h2>Relationships resting on this verse</h2>` + rels.map(x => {
        const on = hl && hl[0] === x.start && hl[1] === x.end;
        return `<div class="rel"><a href="#entity/${esc(x.subject)}">${esc(label(x.subject))}</a> <span class="t">${esc(x.type.replace(/_/g, ' '))}</span> <a href="#entity/${esc(x.object)}">${esc(label(x.object))}</a>`
          + ` · <a href="${verseLink(ref, e, on ? null : x.start + '-' + x.end)}">${on ? 'clear highlight' : 'highlight quote'}</a><q>${esc(x.quote)}</q></div>`; }).join('') : '')
    + '</div>';
}

function bookCard() {
  const L = D.lists[book], cites = D.edges.filter(x => bookOf(x.ref) === book);
  let s = `<div class="card"><div class="kind">Book</div><h3>${esc(bookName[book])}</h3>`;
  if (L) s += `<p>${L.person.length} people and ${L.place.length} places are named in ${esc(bookName[book])}, each at its exact place in the verse. Choose a name on the left.</p>`
    + `<p class="small">Each name is tied to one person or place, not to the spelling: the three Jameses of <a href="${verseLink('Acts.1.13')}">Acts 1:13</a> are three different pages.</p>`;
  else s += `<p class="note">Names not yet indexed for this book. People, places and their verse positions are complete for Acts only so far.</p>`;
  if (!L && cites.length) s += `<h2>Relationships citing ${esc(bookName[book])} (${cites.length})</h2>` + cites.map(x =>
    `<div class="rel"><a href="#entity/${esc(x.subject)}">${esc(label(x.subject))}</a> <span class="t">${esc(x.type.replace(/_/g, ' '))}</span> <a href="#entity/${esc(x.object)}">${esc(label(x.object))}</a> · <a href="${verseLink(x.ref, x.subject, x.start + '-' + x.end)}">${pretty(x.ref)}</a><q>${esc(x.quote)}</q></div>`).join('');
  return s + '</div>';
}

function render() {
  const r = route(), main = document.getElementById('main');
  let html, active = null;
  if (r.kind === 'entity') {
    active = r.arg; const ap = appearances(r.arg); if (ap.length && D.lists[bookOf(ap[0][0])]) book = bookOf(ap[0][0]);
    html = entityCard(r.arg, null);
  } else if (r.kind === 'verse') {
    active = r.e; if (bookName[bookOf(r.arg)]) book = bookOf(r.arg);
    html = verseCard(r.arg, r.e, r.hl) + (r.e ? entityCard(r.e, r.arg) : '');
  } else {
    if (bookName[r.arg]) book = r.arg;
    html = bookCard();
  }
  main.innerHTML = html; main.scrollTop = 0;
  renderLists(active);
  const t = r.kind === 'entity' ? label(r.arg) : r.kind === 'verse' ? pretty(r.arg) : bookName[book];
  document.title = t + ' · Bible book companion';
}
document.getElementById('credit').innerHTML = 'KJV text: public domain. Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table. Hand-curated relationships for this project, CC BY 4.0. Core data file only (CC BY 4.0). Data ' + esc(D.hash.slice(0, 12));
addEventListener('hashchange', render);
render();
</script></body></html>
"""

if __name__ == "__main__":
    main()
