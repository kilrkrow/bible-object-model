"""Write dist/reader/index.html: the book companion, one offline page.

    python build/make_reader.py

Layout: an icon rail on the left (search everything, the book's front page, then the people, places, groups and
Greek-root lists, each a panel that opens and folds), the open panel, and the main view.

Open a book on its front page: tiles for the cast, places, family tree, journeys, who speaks and names found in
other books, with dashed tiles held for layers not built yet. Read it a chapter at a time with every name a link.
Clicking a name drills down: the verse with the name marked at its exact position (`mentions.pos`), and the
name's page: brief, Greek name, every verse it is named in, previous and next appearance, and its relationships
from the typed graph, with relationship quotes marked by their character span (`edges.start/end`). A breadcrumb
and "Back to reading" return to the same verse.

Everything follows entity ids, never name strings: the three Jameses of Acts 1:13 are three pages.

Routes live in the URL hash, so links survive a reload and work from disk:
    #book/Acts                      the book's front page (#book/Acts?t=tree opens the family tree tile)
    #read/Acts.3  #read/Acts.3.13   chapter 3 to read, optionally with verse 13 marked and scrolled to
    #entity/paul                    a person or place
    #verse/Acts.18.19?e=paul&hl=4-22   a verse, with paul's mention marked and characters 4 to 22 highlighted
    #root/G2384                     a Greek name root (Strong's number): the names it is the root of, every place
                                    it occurs in Acts and John, and how the KJV renders it
    #verse/Acts.3.13?s=G2384        a verse with the KJV words aligned to that root marked
    #god/yhwh                       a name of God: what it means, how the KJV prints it, how often and where

Data comes from the core file only (dist/acts-core.sqlite, CC BY 4.0). The share-alike Theographic layer is
not opened. Acts and Ruth have full mention data so far; every other book says so instead of showing empty
lists silently. The page links to the graph (../graph/index.html#node/<id>) and the graph links back; a place named in Acts also links to the place drill (../drill/index.html#<id>).
"""
import json, pathlib, re, sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bibleobj import Bible  # noqa: E402
from bibleobj.books import OSIS  # noqa: E402
from bibleobj.graph import ref_order  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"
LIST_KINDS = ("person", "place")
LIST_OF = {"person": "person", "unnamed": "person", "place": "place"}  # unnamed people (curation/unnamed.csv) list with people  # the two lists; other kinds (groups, titles, deities...) go in a third, folded


def pretty_book(name):
    """'1Corinthians' -> '1 Corinthians', 'SongofSolomon' -> 'Song of Solomon'."""
    name = re.sub(r"^([1-3])(?=[A-Z])", r"\1 ", name)
    return re.sub(r"(?<=[a-z])of(?=[A-Z])", " of ", name)


NAME_TAGS = {"P", "L", "PG", "LG"}  # TAGNT morph suffixes for names of people, places and their groups


def is_name(morph):
    """A Greek proper name (N-GSM-P, N-DSF-L, N-NPM-PG...). Titles and divine names (-T: God, Lord, Christ) are not."""
    parts = (morph or "").split("-")
    return morph[:1] in ("N", "A") and len(parts) > 2 and parts[-1] in NAME_TAGS


def name_roots(q, embedded):
    """The Greek root of each name: the proper noun each mention's KJV word is aligned to, by Strong's number.

    Returns ({"by_entity": {id: [[strong, mentions]]}, "occurrences": {strong: [[ref, greek, [[start, end]...], kjv]]}},
    lexicon). Occurrences cover the Greek layer (Acts and John); English spans are the KJV words aligned to that
    Greek word (machine-drafted), for highlighting.
    """
    rows = q("""SELECT m.entity_id, m.ref, m.pos, g.strong, g.morph FROM mentions m
                JOIN tokens t ON t.ref = m.ref AND t.start < m.pos + length(m.surface) AND t."end" > m.pos
                JOIN alignments a ON a.ref = t.ref AND a.token_idx = t.idx
                JOIN greek_words g ON g.ref = a.ref AND g.idx = a.greek_idx""")
    per = defaultdict(lambda: defaultdict(set))
    for r in rows:
        if is_name(r["morph"]):
            per[r["entity_id"]][r["strong"]].add((r["ref"], r["pos"]))
    by_entity = {e: [[s_, len(ms)] for s_, ms in sorted(d.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
                 for e, d in sorted(per.items())}
    strongs = sorted({s_ for d in per.values() for s_ in d})
    occ = defaultdict(dict)
    for s_ in strongs:
        for r in q("""SELECT g.ref, g.idx, g.word, t.start, t."end" AS e, t.text FROM greek_words g
                      LEFT JOIN alignments a ON a.ref = g.ref AND a.greek_idx = g.idx
                      LEFT JOIN tokens t ON t.ref = a.ref AND t.idx = a.token_idx WHERE g.strong = ?""", s_):
            o = occ[s_].setdefault((r["ref"], r["idx"]), [r["ref"], r["word"], []])
            if r["start"] is not None:
                o[2].append([r["start"], r["e"], r["text"]])
    # each occurrence: [ref, greek word, [[start, end]...], the KJV words aligned to it]
    occurrences = {s_: [[o[0], o[1], [x[:2] for x in sorted(o[2])], " ".join(x[2] for x in sorted(o[2]))] for k, o in sorted(occ[s_].items(), key=lambda kv: (ref_order(kv[0][0]), kv[0][1]))]
                   for s_ in strongs}
    wanted = set(strongs)
    lex = {r["strong"]: {"lemma": r["lemma"] or "", "translit": r["translit"] or "", "gloss": (r["gloss"] or "").strip()}
           for r in q("SELECT strong, lemma, translit, gloss FROM lexicon") if r["strong"] in wanted}
    return {"by_entity": by_entity, "occurrences": occurrences}, dict(sorted(lex.items()))


LENSES = ROOT / "curation/lenses.csv"


def lens_data(q, readable):
    """Lenses from curation/lenses.csv: for each, the Greek words it follows and where each falls in the KJV text.

    {lens: {"words": {strong: {lemma, translit, gloss, group, note}}, "hits": {ref: [[start, end, strong]...]}}}.
    A hit is the KJV word the Greek word is aligned to (machine-drafted alignment), so only books with the Greek
    layer have hits.
    """
    import csv
    rows = list(csv.DictReader(LENSES.open(encoding="utf-8"))) if LENSES.exists() else []
    lexicon = {r["strong"]: r for r in q("SELECT strong, lemma, translit, gloss FROM lexicon")}
    out = {}
    for r in rows:
        lx = lexicon.get(r["strong"])
        if lx is None:
            continue  # not in the Greek layer's books yet
        out.setdefault(r["lens"], {"words": {}, "hits": {}})["words"][r["strong"]] = {
            "lemma": lx["lemma"], "translit": lx["translit"], "gloss": (lx["gloss"] or "").strip(),
            "group": r["group"], "note": r["note"]}
    for lens in out.values():
        by_ref = greek_hits(q, sorted(lens["words"]), readable)
        lens["hits"] = {r: sorted(v) for r, v in sorted(by_ref.items(), key=lambda kv: ref_order(kv[0]))}
    return dict(sorted(out.items()))


def greek_hits(q, want, books):
    """Where the Greek words `want` (Strong's numbers) fall in the KJV text of `books`. -> {ref: [[start, end, strong]]}.

    One Greek word can be aligned to several KJV words. Keep the ones the gloss confirms when there are any, then
    drop those scoring under half the best: "kindness", not "little", in "no little kindness" (Acts 28:2); "loved",
    not "having", in "having loved" (John 13:1).
    """
    hits = q(f"""SELECT t.ref, g.idx, t.start, t."end" AS e, substr(g.strong, 1, 5) AS s, a.method, a.score
                 FROM greek_words g JOIN alignments a ON a.ref = g.ref AND a.greek_idx = g.idx
                 JOIN tokens t ON t.ref = a.ref AND t.idx = a.token_idx
                 WHERE substr(g.strong, 1, 5) IN ({",".join("?" * len(want))})""", *want)
    per_word = defaultdict(list)
    for h in hits:
        if h["ref"].split(".")[0] in books:
            per_word[(h["ref"], h["idx"])].append(h)
    by_ref = defaultdict(list)
    for (ref, _), hs in per_word.items():
        hs = [h for h in hs if h["method"] == "model1+gloss"] or hs
        best = max(h["score"] for h in hs)
        by_ref[ref] += [[h["start"], h["e"], h["s"]] for h in hs if h["score"] >= best / 2]
    return by_ref


# ---- the names of God: the catalogue (curation/divine_names.csv), and every place one stands in the KJV
# the short label the lens writes after each word, by Strong's number or catalogue id
GOD_SHORT = {"H3068": "YHWH", "H3050": "Yah", "H0430": "Elohim", "H0410": "El", "H0433": "Eloah", "H0136": "Adonai",
             "H7706": "Shaddai", "H5945": "Elyon", "H5946": "Elyon", "H5943": "Illay", "H6635": "Tsebaoth",
             "H0426": "Elah", "H0113": "Adon", "H4756": "Mare", "G2316": "Theos", "G2962": "Kyrios",
             "G5310": "Hypsistos", "G3841": "Pantokrator", "yhwh": "YHWH", "yah": "Yah", "ehyeh": "Ehyeh",
             "yhwh-tsebaoth": "YHWH Tsebaoth", "yhwh-tsidkenu": "YHWH Tsidkenu", "yhwh-jireh": "YHWH Yireh",
             "yhwh-nissi": "YHWH Nissi", "yhwh-shalom": "YHWH Shalom", "el-elohe-israel": "El Elohe Yisrael",
             "abba": "Abba", "eloi": "Eloi"}
GOD_ALSO = {"H5946": "elyon"}  # the Aramaic form of a catalogued name
GOD_GREEK = ("G2316", "G2962", "G5310", "G3841")  # theos, kyrios, hypsistos, pantokrator (Acts and John)
GOD_SAMPLE = 60  # a name with this many verses or fewer ships them all; a bigger one ships its first in each book


def god_data(q, text):
    """The Names of God view: the catalogue, each name's occurrences across the whole Bible, and the lens's marks.

    One occurrence is one word (or printed phrase) counted once, under the best evidence there is for it:
    the Hebrew under the word where the Hebrew layer links it (machine-drafted, `hebrew_alignments`), else the
    Greek (Acts and John, `alignments`; the KJV's capitalised God and Lord only), else how the printed KJV shows
    it (`divine_name_mentions`: its capitals, transliterations and phrases). `text` is every KJV verse's text.
    -> (data, occurrences), occurrences being {ref: [[start, end, key, basis]]} with basis h, g or k.
    """
    cat = q("SELECT id, name, original, language, strong, meaning, kjv_forms, tagged, note FROM divine_names")
    by_strong = {r["strong"]: r["id"] for r in cat if r["strong"]}
    by_strong.update(GOD_ALSO)
    lexicon = {r["strong"]: r for r in q("SELECT strong, lemma, translit, gloss FROM lexicon")}
    occ = defaultdict(list)
    for r in q('SELECT ref, start, "end" AS e, name_strong AS s FROM hebrew_alignments'):
        occ[r["ref"]].append([r["start"], r["e"], r["s"], "h"])
    greek = greek_hits(q, list(GOD_GREEK), {"Acts", "John"})
    for ref, hs in greek.items():
        for s, e, st in hs:
            if text[ref][s:s + 1].isupper():  # the KJV's own signal: God and Lord, not gods, lord or Sir
                occ[ref].append([s, e, st, "g"])
    # A printed name the word links cannot see (THE LORD OUR RIGHTEOUSNESS, Jehovah-jireh: the Hebrew layer links
    # single names, not compounds) replaces the links inside it; any other printed name yields to them.
    linked = {r["s"] for r in q("SELECT DISTINCT name_strong AS s FROM hebrew_alignments")} | set(GOD_GREEK)
    compound = {c["id"] for c in cat if c["strong"] and c["strong"] not in linked}
    for r in q("SELECT name_id, ref, pos, len FROM divine_name_mentions"):
        a, b, here = r["pos"], r["pos"] + r["len"], occ[r["ref"]]
        inside = [h for h in here if h[0] < b and a < h[1]]
        if r["name_id"] in compound:
            here[:] = [h for h in here if h not in inside] + [[a, b, r["name_id"], "k"]]
        elif not inside:
            here.append([a, b, r["name_id"], "k"])
    occ = {ref: sorted(v) for ref, v in sorted(occ.items(), key=lambda kv: ref_order(kv[0])) if v}

    ids = {c["id"] for c in cat}
    name_of = lambda key: by_strong.get(key, key if key in ids else "")  # noqa: E731
    per = defaultdict(list)  # catalogue id -> [(ref, start, end)]
    for ref, hs in occ.items():
        for s, e, key, _ in hs:
            if name_of(key):
                per[name_of(key)].append((ref, s, e))
    names = []
    for c in sorted(cat, key=lambda c: (-len(per[c["id"]]), c["id"])):
        hs = per[c["id"]]
        books = Counter(ref.split(".")[0] for ref, _, _ in hs)
        refs = list(dict.fromkeys(ref for ref, _, _ in hs))
        if len(refs) > GOD_SAMPLE:
            first = {}
            for ref in refs:
                first.setdefault(ref.split(".")[0], ref)
            refs = list(first.values())
        names.append({"id": c["id"], "name": c["name"], "original": c["original"] or "", "language": c["language"] or "",
                      "strong": c["strong"] or "", "meaning": c["meaning"] or "", "forms": c["kjv_forms"] or "",
                      "note": c["note"] or "", "count": len(hs), "verses": len({ref for ref, _, _ in hs}),
                      "books": [[b, books[b]] for b in sorted(books, key=OSIS.index)],
                      "sample": [[ref, [[s, e] for r2, s, e in hs if r2 == ref]] for ref in refs]})
    keys = sorted({key for hs in occ.values() for _, _, key, _ in hs})
    words = {}
    for k in keys:
        lx, cid = lexicon.get(k), name_of(k)
        words[k] = {"short": GOD_SHORT.get(k, lx["translit"] if lx else k), "id": cid,
                    "original": lx["lemma"] if lx else next((c["original"] for c in cat if c["id"] == k), ""),
                    "gloss": (lx["gloss"] or "").strip() if lx else next((c["meaning"] for c in cat if c["id"] == k), "")}
    return {"names": names, "words": words}, occ


def reader_data(db_path=CORE):
    """Everything the reader page needs, as plain JSON-able data, in a fixed order (the build is deterministic)."""
    b = Bible.open(db_path, use_layer=False)  # core only: no share-alike data in the reader
    q = b._q
    names = {r["osis"]: pretty_book(r["name"]) for r in q("SELECT osis, name FROM books WHERE translation='KJV'")}

    mentions = sorted(q("SELECT entity_id, ref, pos, surface FROM mentions"),
                      key=lambda m: (ref_order(m["ref"]), m["pos"], m["entity_id"]))
    edges = q('SELECT id, subject, type, object, ref, start, "end" AS "end", quote, note, basis, tier, attrs FROM edges ORDER BY id')
    for e in edges:
        # `renamed` edges carry the two names (curation/renamed.csv); other attrs stay out of the page
        e["names"] = json.loads(e["attrs"]) if e["type"] == "renamed" and e["attrs"] else None
        del e["attrs"]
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
        lists = {k: [[i, counts[i]] for i in order if LIST_OF.get(entities[i]["kind"]) == k] for k in LIST_KINDS}
        lists["other"] = [[i, counts[i]] for i in order if entities[i]["kind"] not in LIST_OF]
        book_lists[bk] = lists

    # Readable books: the indexed ones, and the books with the Greek layer (John), whose text a lens can mark.
    readable = set(indexed) | {r["b"] for r in q("SELECT DISTINCT substr(ref, 1, instr(ref, '.') - 1) AS b FROM greek_words")}
    # Verse text: every verse of a readable book, plus each verse a relationship rests on (some are in the letters).
    # The Names of God view adds the verses its name pages show (every verse of a rare name, the first in each book
    # of a common one).
    want = {e["ref"] for e in edges}
    every = q("SELECT ref, book, text FROM verses WHERE translation='KJV'")
    god, god_occ = god_data(q, {r["ref"]: r["text"] for r in every})
    want |= {ref for n in god["names"] for ref, _ in n["sample"]}
    verses = {r["ref"]: r["text"] for r in every if r["book"] in readable or r["ref"] in want}
    verse_order = sorted(verses, key=ref_order)
    god["hits"] = {ref: hs for ref, hs in god_occ.items() if ref in verses}

    size = {r["osis"]: (r["chapters"], r["verses"]) for r in q("SELECT osis, chapters, verses FROM books WHERE translation='KJV'")}
    books = [{"osis": o, "name": names[o], "indexed": o in book_lists, "readable": o in readable,
              "chapters": size.get(o, (0, 0))[0], "verses": size.get(o, (0, 0))[1]} for o in OSIS]
    types = {t["type"]: {"accessor": t["accessor"] or t["type"],
                         "inverse_accessor": t["inverse_accessor"] or t["inverse"] or t["type"],
                         "description": t["description"] or ""}
             for t in q("SELECT type, inverse, accessor, inverse_accessor, description FROM edge_types ORDER BY type")}
    tip = {r["id"]: r for r in q("SELECT id, ustrong, tipnr_key FROM entities")}
    for i in ids:
        entities[i]["strong"] = tip[i]["ustrong"] or ""
        entities[i]["tipnr"] = tip[i]["tipnr_key"] or ""
    roots, root_info = name_roots(q, set(verses))
    for i, rs in roots["by_entity"].items():
        entities[i]["roots"] = rs
    return {"books": books, "lists": book_lists, "entities": entities, "mentions": dict(sorted(by_entity.items())),
            "verses": {r: verses[r] for r in verse_order}, "refs": verse_order, "edges": edges, "types": types,
            "roots": roots["occurrences"], "lexicon": root_info, "lenses": lens_data(q, readable), "god": god,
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
:root{--god:#6a4c9c;--bg:#fbfaf7;--panel:#ffffff;--rail:#f2efe8;--ink:#1f2328;--muted:#5b6370;--line:#e4e1da;--accent:#7a4b18;--mark:#fde9b8;--focus:#c9e0f7;--link:#2f5f93;--on:#ead9c2}
@media (prefers-color-scheme:dark){:root{--god:#b9a3e3;--bg:#16181c;--panel:#1e2127;--rail:#1a1d22;--ink:#e8e6e1;--muted:#9aa1ad;--line:#333842;--accent:#e0a96d;--mark:#5a4718;--focus:#21456b;--link:#8fb8e6;--on:#3d3122}}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
#app{display:grid;grid-template-columns:52px 290px minmax(0,1fr);height:100%}
#app.folded{grid-template-columns:52px 0 minmax(0,1fr)}#app.folded #panel{display:none}
#rail{background:var(--rail);border-right:1px solid var(--line);display:flex;flex-direction:column;align-items:center;gap:4px;padding:10px 0}
#rail .rb{position:relative;display:flex;align-items:center;justify-content:center;width:38px;height:38px;border:0;border-radius:8px;background:none;color:var(--muted);cursor:pointer;padding:0}
#rail .rb:hover{color:var(--ink);background:var(--line);text-decoration:none}
#rail .rb[aria-pressed=true],#rail .rb.here{background:var(--on);color:var(--accent)}
#rail .rb svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#rail .rb .c{position:absolute;right:-5px;top:-3px;font-size:10px;line-height:14px;padding:0 4px;border-radius:8px;background:var(--panel);border:1px solid var(--line);color:var(--muted);font-variant-numeric:tabular-nums}
#rail hr{width:26px;border:0;border-top:1px solid var(--line);margin:4px 0}#rail .grow{flex:1}
#panel{background:var(--panel);border-right:1px solid var(--line);overflow:auto;padding:14px 14px}
main{overflow:auto;padding:16px 28px 28px}main>*{max-width:860px}
h1{font-size:15px;margin:0 0 2px}h2{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:18px 0 6px}
#panel h2:first-child{margin-top:0}
h3{font-size:22px;margin:2px 0 6px;font-weight:650}
p.small,.small{color:var(--muted);font-size:13px}
select,input[type=search]{padding:6px 9px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);font:inherit}
input[type=search]{width:100%}
.btn{display:inline-block;font:inherit;font-size:13px;padding:4px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);cursor:pointer}
.btn:hover{text-decoration:none;border-color:var(--muted)}.btn[aria-disabled=true]{opacity:.45;pointer-events:none}
.seg{display:flex;gap:4px;margin:8px 0}.seg button{flex:1;padding:3px 4px;font-size:12px}.seg button[aria-pressed=true]{border-color:var(--accent);color:var(--accent)}
ul.names{list-style:none;margin:0;padding:0}ul.names li a{display:flex;gap:8px;padding:2px 6px;border-radius:5px;color:var(--ink)}
ul.names li a:hover{background:var(--bg);text-decoration:none}ul.names li a.on{background:var(--focus)}
ul.names .n{margin-left:auto;color:var(--muted);font-variant-numeric:tabular-nums}ul.names .b{color:var(--muted);font-size:12px}
.crumb{display:flex;align-items:center;flex-wrap:wrap;gap:6px 8px;font-size:13px;color:var(--muted);margin:0 0 12px;min-height:30px}
.crumb b{color:var(--ink);font-weight:600}.crumb .sp{flex:1}.crumb select{font-size:13px;padding:3px 6px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 20px;margin-bottom:18px}
.kind{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:5px;margin:6px 0}
.chip{font-size:13px;padding:2px 8px;border:1px solid var(--line);border-radius:999px;color:var(--ink);background:var(--bg);font-variant-numeric:tabular-nums}
.chip.on{border-color:var(--accent);color:var(--accent);font-weight:600}.chip sup{color:var(--muted)}
ol.vlist{list-style:none;margin:6px 0;padding:0}
ol.vlist li{display:flex;gap:14px;align-items:baseline;padding:7px 6px;border-bottom:1px solid var(--line)}
ol.vlist li.on{background:var(--on);border-radius:6px}
ol.vlist .vr{flex:0 0 64px;font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}ol.vlist .vr sup{margin-left:1px}
ol.vlist .vt{font:16px/1.6 Georgia,"Iowan Old Style","Times New Roman",serif}
ol.vlist a.nm{color:inherit;border-bottom:1px dotted var(--muted)}ol.vlist a.nm:hover{text-decoration:none;border-bottom-style:solid;color:var(--link)}
ol.vlist a.nm.focus{background:var(--focus);border-bottom:2px solid var(--link);border-radius:3px;padding:0 1px}
.verse{font:19px/1.65 Georgia,"Iowan Old Style","Times New Roman",serif;margin:8px 0 4px}
.verse a.nm,.text a.nm{color:inherit;border-bottom:1px dotted var(--muted)}.verse a.nm:hover,.text a.nm:hover{text-decoration:none;border-bottom-style:solid;color:var(--link)}
.verse a.nm.focus{background:var(--focus);border-bottom:2px solid var(--link);border-radius:3px;padding:0 1px}
.verse mark.hl,.text mark.hl{background:var(--mark);color:inherit;border-radius:3px}
.verse mark.rt{background:none;color:var(--accent);font-weight:650;border-bottom:2px solid var(--accent)}
.text{font:19px/1.8 Georgia,"Iowan Old Style","Times New Roman",serif;max-width:720px}
.text .v{border-radius:4px;transition:background .6s}.text .v.hit{background:var(--mark)}
.text sup{font:600 11px system-ui,sans-serif;color:var(--muted);margin:0 3px 0 5px;vertical-align:super}
body.no-vnum .text sup{display:none}
.lw .lt{display:none}
body.lens-love .lw{border-bottom:2px solid var(--accent);padding-bottom:1px}
body.lens-love .lw.g-philos{border-bottom-style:dashed;border-bottom-color:var(--link)}
body.lens-love .lw .lt{display:inline;font:italic 600 11px system-ui,sans-serif;color:var(--accent);margin-left:2px;vertical-align:sub}
body.lens-love .lw.g-philos .lt{color:var(--link)}
.gn .gt{display:none}
body.lens-god .gn{border-bottom:2px solid var(--god);padding-bottom:1px}
body.lens-god .gn.b-k{border-bottom-style:dotted}
body.lens-god .gn .gt{display:inline;font:italic 600 11px system-ui,sans-serif;color:var(--god);margin-left:2px;vertical-align:sub}
.vt mark.rt{background:none;color:var(--god);font-weight:650;border-bottom:2px solid var(--god)}
.heb{font-family:"SBL Hebrew","Ezra SIL","Times New Roman",serif;font-size:1.1em}
ul.names .og{color:var(--muted);margin-left:4px}
.lensct{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 0 24px}
ul.feats{list-style:none;margin:0;padding:0}ul.feats li{display:flex;gap:10px;align-items:flex-start;padding:8px 2px;border-bottom:1px solid var(--line)}
ul.feats li.soon{opacity:.75;border:1px dashed var(--line);border-radius:8px;padding:8px;margin-top:8px}
ul.feats label{display:flex;gap:10px;align-items:flex-start;cursor:pointer;width:100%}ul.feats input{margin-top:3px}
ul.feats b{display:block;font-weight:600}ul.feats .small{display:block}
.text sup a{color:inherit}
.sub{margin:-2px 0 10px;font-size:18px;color:var(--muted)}.names{margin:-4px 0 10px}.names q{color:var(--muted)}.sub a{color:inherit}.sub a:hover .gk{color:var(--link)}
.sub .gk{color:var(--ink)}.sub .s{font-size:12px;margin-left:3px;font-variant-numeric:tabular-nums}
.gk{font-family:"Gentium Plus","SBL Greek","Times New Roman",serif;font-size:1.08em}
.nav{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0}.nav .sp{flex:1}
.rel{border-top:1px solid var(--line);padding:7px 0}.rel q{display:block;color:var(--muted);font-size:14px}
.rel .t{color:var(--accent);font-weight:600}
.note{border-left:3px solid var(--accent);padding:6px 12px;background:var(--panel);margin:10px 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px;margin:14px 0}
.tile{display:block;border:1px solid var(--line);border-radius:9px;padding:10px 12px;background:var(--panel);color:var(--ink)}
.tile:hover{text-decoration:none;border-color:var(--muted)}.tile.on{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}
.tile .t{font-weight:600}.tile .d{font-size:13px;color:var(--muted)}
.tile.soon{border-style:dashed;background:none;cursor:default}.tile.soon .t{color:var(--muted)}
table.list{border-collapse:collapse;width:100%;font-size:14px}table.list td{padding:3px 8px 3px 0;border-top:1px solid var(--line);vertical-align:top}
table.list td.n{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;width:4em}
ul.tree{list-style:none;padding-left:18px;margin:2px 0}ul.tree.top{padding-left:0}ul.tree li{margin:2px 0}
ul.tree .sp{color:var(--muted);font-size:13px}
.hit-list a{display:block;padding:3px 6px;border-radius:5px;color:var(--ink);font-size:14px}.hit-list a:hover{background:var(--bg);text-decoration:none}
.hit-list .r{color:var(--muted);font-size:12px;margin-right:6px;font-variant-numeric:tabular-nums}
.hit-list mark{background:var(--mark);color:inherit}
footer{margin-top:24px}
@media (max-width:800px){#app,#app.folded{grid-template-columns:1fr;height:auto}#rail{flex-direction:row;justify-content:center;border-right:0;border-bottom:1px solid var(--line);padding:6px;position:sticky;top:0;z-index:2}
  #rail hr{width:0;height:24px;border-top:0;border-left:1px solid var(--line);margin:0 4px}#rail .grow{flex:0}
  #panel{border-right:0;border-bottom:1px solid var(--line);max-height:50vh}main{padding:14px}}
</style></head><body>
<div id="app">
<nav id="rail" aria-label="Panels">
  <button class="rb" data-t="search" aria-label="Search everything" title="Search everything (press /)"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></button>
  <a class="rb" id="home" href="#book/Acts" aria-label="Book front page" title="Book front page"><svg viewBox="0 0 24 24"><path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/></svg></a>
  <hr>
  <button class="rb" data-t="person" aria-label="People in this book" title="People"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/></svg><span class="c"></span></button>
  <button class="rb" data-t="place" aria-label="Places in this book" title="Places"><svg viewBox="0 0 24 24"><path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/></svg><span class="c"></span></button>
  <button class="rb" data-t="other" aria-label="Groups, titles and others" title="Groups, titles and others"><svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20c0-3.5 3-5.5 7-5.5s7 2 7 5.5"/><path d="M17 14.5c2.8 0 5 1.5 5 4.5"/></svg><span class="c"></span></button>
  <button class="rb" data-t="roots" aria-label="Greek name roots" title="Greek name roots"><svg viewBox="0 0 24 24"><text x="12" y="17" text-anchor="middle" font-size="15" fill="currentColor" stroke="none" font-family="Georgia,serif">αβ</text></svg><span class="c"></span></button>
  <button class="rb" data-t="god" aria-label="Names of God" title="Names of God"><svg viewBox="0 0 24 24"><text x="12" y="17" text-anchor="middle" font-size="14" fill="currentColor" stroke="none" font-family="Georgia,serif">יה</text></svg></button>
  <span class="grow"></span>
  <button class="rb" data-t="features" aria-label="Reader features" title="Reader features: switch things on and off while you read"><svg viewBox="0 0 24 24"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg></button>
  <a class="rb" href="../drill/index.html" aria-label="Acts, by place: the place drill" title="Acts, by place: drill into a place"><svg viewBox="0 0 24 24"><path d="M3 5h18l-7 8v6l-4 2v-8z"/></svg></a>
  <a class="rb" href="../graph/index.html" aria-label="Relationship graph" title="Relationship graph"><svg viewBox="0 0 24 24"><circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="8" r="2.5"/><circle cx="10" cy="18" r="2.5"/><path d="M8.4 6.4l7.2 1.2M6.8 8.4l2.4 7.2M11.8 16.2l4.6-6"/></svg></a>
  <button class="rb" id="fold" aria-label="Hide the list panel" title="Hide or show the list panel"><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/><path d="M15 10l-2 2 2 2"/></svg></button>
</nav>
<aside id="panel"></aside>
<main id="main"></main>
</div>
<script>
const D = /*DATA*/;
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const bookOf = r => r.split('.')[0];
const bookName = Object.fromEntries(D.books.map(b => [b.osis, b.name]));
const bookInfo = Object.fromEntries(D.books.map(b => [b.osis, b]));
const pretty = r => { const [b, c, v] = r.split('.'); return `${bookName[b] || b} ${c}:${v}`; };
const cv = r => r.split('.').slice(1).join(':');
const bookIdx = Object.fromEntries(D.books.map((b, i) => [b.osis, i]));
const refKey = r => { const [b, c, v] = r.split('.'); return [bookIdx[b] ?? 99, +c, +v]; };
const cmpRef = (a, b) => { const x = refKey(a), y = refKey(b); return x[0]-y[0] || x[1]-y[1] || x[2]-y[2]; };
// Canonical verse order: prefer the shipped refs array. Fall back to sorting keys
// with cmpRef, because json.dumps(..., sort_keys=True) reorders the verses map as strings.
const verseRefs = (Array.isArray(D.refs) && D.refs.length) ? D.refs : Object.keys(D.verses).sort(cmpRef);
const order = Object.fromEntries(verseRefs.map((r, i) => [r, i]));
const label = id => Object.hasOwn(D.entities, id) ? D.entities[id].label : id;
const isIndexed = b => Object.hasOwn(D.lists, b);
const isReadable = b => D.books.some(x => x.osis === b && x.readable);
const READABLE = D.books.filter(b => b.readable).map(b => b.osis);
const LENS = D.lenses || {};
const lensHits = (l, ref) => Object.hasOwn(LENS, l) && Object.hasOwn(LENS[l].hits, ref) ? LENS[l].hits[ref] : [];
const INDEXED = D.books.filter(b => b.indexed).map(b => b.osis);  // canonical order (D.lists keys are sorted A to Z)
// mentions by verse: ref -> [[entity, pos, surface]]
const VM = {};
for (const [id, ms] of Object.entries(D.mentions)) for (const [ref, pos, s] of ms) (VM[ref] ||= []).push([id, pos, s]);
for (const v of Object.values(VM)) v.sort((a, b) => a[1] - b[1]);
// chapters with text: book -> chapter -> [refs] (complete for indexed books, a few verses for the others)
const CH = {};
for (const r of verseRefs) { const [b, c] = r.split('.'); ((CH[b] ||= {})[c] ||= []).push(r); }
const chaptersOf = b => Object.hasOwn(CH, b) ? Object.keys(CH[b]).map(Number).sort((x, y) => x - y) : [];
// the distinct verses each entity is named in, in canonical order, with how many times in each
const appearances = id => { const out = []; for (const [ref] of (Object.hasOwn(D.mentions, id) ? D.mentions[id] : [])) { const last = out[out.length-1];
  if (last && last[0] === ref) last[1]++; else out.push([ref, 1]); } return out; };
const verseLink = (ref, e, hl, s) => { const qs = [e && 'e=' + encodeURIComponent(e), hl && 'hl=' + hl, s && 's=' + s].filter(Boolean);
  return '#verse/' + ref + (qs.length ? '?' + qs.join('&') : ''); };
const readLink = ref => '#read/' + ref;
const lex = s => Object.hasOwn(D.lexicon, s) ? D.lexicon[s] : null;
const rootOcc = s => Object.hasOwn(D.roots, s) ? D.roots[s] : [];
const plural = (n, w, ws) => `${n} ${n === 1 ? w : (ws || w + 's')}`;
const fold = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

function route() {
  let h;
  try { h = decodeURIComponent(location.hash.slice(1)); }
  catch (err) { return {kind: 'book', arg: '', e: null, hl: null, s: null}; }
  const [path, qs] = h.split('?');
  const [kind, ...rest] = path.split('/'); const arg = rest.join('/'); const p = new URLSearchParams(qs || '');
  const hl = (p.get('hl') || '').match(/^(\d+)-(\d+)$/);
  const s = (p.get('s') || '').match(/^[GH]\d{4}[A-Za-z]?$/);
  return {kind: kind || 'book', arg, e: p.get('e'), hl: hl ? [+hl[1], +hl[2]] : null, s: s ? s[0] : null, t: p.get('t')};
}

// ---- state: the current book, which rail panel is open, how lists sort, what the search box holds
let book = 'Acts', tab = 'person', folded = false, sortBy = 'alpha', query = '', active = null;

// ---- reader features: switches that change how the text reads, kept between visits. Each is data, so the
// lenses still to come (names of God, words for love) are entries here, not new code paths.
const FEATURES = [
  {id: 'verses', title: 'Verse numbers', on: true,
   note: 'Turn off to read a chapter as continuous text. Names still link; "Read in context" still finds the verse.',
   apply: on => document.body.classList.toggle('no-vnum', !on)},
  {id: 'god-names', title: 'Names of God', on: false, god: true,
   note: 'Mark LORD, God, Lord, Almighty, most High and the compound names, with the name behind each word: the Hebrew in Ruth (YHWH, Elohim, Shaddai), the Greek in Acts and John (Theos, Kyrios). A solid line is a link to the original word, machine-drafted; a dotted line is where only the printed KJV shows the name (its capitals: LORD in the Gospels and letters quoting the Old Testament, Abba, Eloi). Open the Names of God panel for every name.',
   apply: on => document.body.classList.toggle('lens-god', on)},
  {id: 'love-words', title: 'Words for love', on: false, lens: 'love-words',
   note: 'Mark each English word that stands for a Greek love word, with the Greek word after it. Solid line: the agapē family (agapaō, agapē, agapētos). Dashed: the philos family (phileō, philos). Read John 21:15-17. New Testament only, where the Greek layer is built (John and Acts). The word-to-word links are machine-drafted; Claude checked a sample of 40 (39 right).',
   apply: on => document.body.classList.toggle('lens-love', on)},
];
let feats = {};

try { const st = JSON.parse(localStorage.getItem('reader-ui') || '{}');
  if (['search', 'person', 'place', 'other', 'roots', 'features', 'god'].includes(st.tab)) tab = st.tab; folded = !!st.folded;
  if (['alpha', 'count', 'first'].includes(st.sortBy)) sortBy = st.sortBy;
  if (st.feats && typeof st.feats === 'object') feats = st.feats; } catch (err) {}
const featOn = f => Object.hasOwn(feats, f.id) ? !!feats[f.id] : !!f.on;
const applyFeatures = () => FEATURES.forEach(f => f.apply && f.apply(featOn(f)));
const save = () => { try { localStorage.setItem('reader-ui', JSON.stringify({tab, folded, sortBy, feats})); } catch (err) {} };
const firstRef = id => { const m = Object.hasOwn(D.mentions, id) ? D.mentions[id] : []; const x = m.find(r => bookOf(r[0]) === book); return x ? x[0] : null; };

// ---- the rail
function drawRail() {
  document.getElementById('app').classList.toggle('folded', folded);
  document.querySelectorAll('#rail [data-t]').forEach(b => b.setAttribute('aria-pressed', String(!folded && b.dataset.t === tab)));
  const L = D.lists[book], c = {person: L ? L.person.length : '', place: L ? L.place.length : '', other: L ? L.other.length : '', roots: L ? bookRoots().length || '' : ''};
  document.querySelectorAll('#rail [data-t] .c').forEach(s => { const n = c[s.parentNode.dataset.t]; s.textContent = n; s.hidden = n === '' || n === 0; });
  const home = document.getElementById('home'); home.href = '#book/' + book; home.classList.toggle('here', route().kind === 'book' || !location.hash);
  document.getElementById('fold').setAttribute('aria-label', folded ? 'Show the list panel' : 'Hide the list panel');
}
document.querySelectorAll('#rail [data-t]').forEach(b => b.onclick = () => {
  if (!folded && tab === b.dataset.t) folded = true; else { tab = b.dataset.t; folded = false; }
  save(); drawRail(); drawPanel(); if (tab === 'search' && !folded) document.getElementById('sq').focus();
});
document.getElementById('fold').onclick = () => { folded = !folded; save(); drawRail(); drawPanel(); };
addEventListener('keydown', ev => {
  if (ev.key === '/' && !/^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName)) {
    ev.preventDefault(); tab = 'search'; folded = false; save(); drawRail(); drawPanel(); document.getElementById('sq').focus(); }
});

// ---- the panel: one list at a time, or search
const KIND_TITLE = {person: 'People', place: 'Places', other: 'Groups, titles and others'};
function bookRoots() {
  // count the book's name mentions aligned to each root (not every occurrence of the word: θάλασσα is a name
  // only in "the sea of Adria"). The Greek layer covers Acts and John, so these are Acts mentions.
  const out = new Map(), L = D.lists[book];
  if (!L || bookIdx[book] < 39) return [];
  for (const [id] of [...L.person, ...L.place, ...L.other])
    for (const [s, n] of (D.entities[id].roots || [])) if (lex(s)) out.set(s, (out.get(s) || 0) + n);
  return [...out.entries()].sort((a, b) => (lex(a[0]).translit || a[0]).localeCompare(lex(b[0]).translit || b[0]));
}
function drawPanel() {
  const el = document.getElementById('panel');
  if (folded) { el.innerHTML = ''; return; }
  if (tab === 'search') return drawSearch(el);
  if (tab === 'roots') return drawRoots(el);
  if (tab === 'features') return drawFeatures(el);
  if (tab === 'god') return drawGod(el);
  const L = D.lists[book];
  if (!L) { el.innerHTML = `<h2>${KIND_TITLE[tab]}</h2><p class="note small">Names not yet indexed for ${esc(bookName[book])}. People and places with verse positions are complete for ${INDEXED.map(b => esc(bookName[b])).join(' and ')} so far.</p>`; return; }
  const xs = L[tab], first = Object.fromEntries(xs.map(([id]) => [id, firstRef(id)]));
  const sorted = sortBy === 'alpha' ? xs : sortBy === 'count' ? [...xs].sort((a, b) => b[1] - a[1] || label(a[0]).localeCompare(label(b[0])))
    : [...xs].sort((a, b) => cmpRef(first[a[0]], first[b[0]]) || label(a[0]).localeCompare(label(b[0])));
  el.innerHTML = `<h2>${KIND_TITLE[tab]} in ${esc(bookName[book])} (${xs.length})</h2>`
    + `<div class="seg"><button class="btn" data-s="alpha" aria-pressed="${sortBy==='alpha'}">A to Z</button><button class="btn" data-s="count" aria-pressed="${sortBy==='count'}">Most named</button><button class="btn" data-s="first" aria-pressed="${sortBy==='first'}">First seen</button></div>`
    + `<input type="search" id="filter" placeholder="Filter this list" aria-label="Filter this list">`
    + `<ul class="names">${sorted.map(([id, n]) => `<li><a href="#entity/${esc(id)}"${id === active ? ' class="on"' : ''} title="${esc(Object.hasOwn(D.entities, id) ? D.entities[id].brief : '')}">${esc(label(id))}${sortBy === 'first' ? ` <span class="b">${cv(first[id])}</span>` : ''}<span class="n">${n}</span></a></li>`).join('')}</ul>`;
  el.querySelectorAll('[data-s]').forEach(b => b.onclick = () => { sortBy = b.dataset.s; save(); drawPanel(); });
  const f = document.getElementById('filter');
  f.oninput = () => { const s = fold(f.value.trim());
    el.querySelectorAll('ul.names li').forEach(li => li.hidden = s && !fold(li.textContent).includes(s)); };
  const on = el.querySelector('a.on'); if (on) on.scrollIntoView({block: 'nearest'});
}
function lensCounts(l) {
  // how often each word of the lens stands in the current book's text
  if (!Object.hasOwn(LENS, l)) return '';
  const n = {};
  for (const [ref, hs] of Object.entries(LENS[l].hits)) if (bookOf(ref) === book) for (const h of hs) n[h[2]] = (n[h[2]] || 0) + 1;
  const ws = Object.entries(n).sort((a, b) => b[1] - a[1]);
  return ws.length ? `<span class="lensct">${ws.map(([st, c]) => `<span class="chip" title="${esc(LENS[l].words[st].gloss)}">${esc(LENS[l].words[st].translit)}<sup>×${c}</sup></span>`).join('')}</span>`
    : `<span class="small">None in ${esc(bookName[book])}.</span>`;
}
function drawFeatures(el) {
  const item = f => f.soon
    ? `<li class="soon"><span><b>${esc(f.title)}</b><span class="small">Coming. ${esc(f.note)}</span></span></li>`
    : `<li><label><input type="checkbox" data-f="${f.id}"${featOn(f) ? ' checked' : ''}><span><b>${esc(f.title)}</b><span class="small">${esc(f.note)}</span>${f.lens ? lensCounts(f.lens) : f.god ? godCounts() : ''}</span></label></li>`;
  const soon = FEATURES.filter(f => f.soon);
  el.innerHTML = `<h2>Reader features</h2><p class="small">Switch these on and off for whatever you are reading. Your choices are kept in this browser.</p>`
    + `<ul class="feats">${FEATURES.filter(f => !f.soon).map(item).join('')}</ul>`
    + (soon.length ? `<h2>Lenses to come</h2><ul class="feats">${soon.map(item).join('')}</ul>` : '');
  el.querySelectorAll('[data-f]').forEach(c => c.onchange = () => { feats[c.dataset.f] = c.checked; save(); applyFeatures(); });
}
// ---- the names of God: a panel listing them, a page for each, and a lens over the text
const GOD = D.god || {names: [], words: {}, hits: {}};
const godName = id => GOD.names.find(n => n.id === id) || null;
const godHits = ref => Object.hasOwn(GOD.hits, ref) ? GOD.hits[ref] : [];
const GOD_BASIS = {h: 'the Hebrew under this word (machine-drafted link)', g: 'the Greek under this word (machine-drafted link)', k: 'as the printed KJV shows it'};
const orig = n => n.original ? `<span class="${n.language === 'Greek' ? 'gk' : 'heb'}"${n.language === 'Greek' ? '' : ' dir="rtl"'}>${esc(n.original)}</span>` : '';
function godCounts() {
  // how often each name stands in the current book's text, by the lens's labels
  const n = {};
  for (const [ref, hs] of Object.entries(GOD.hits)) if (bookOf(ref) === book) for (const h of hs) n[h[2]] = (n[h[2]] || 0) + 1;
  const ws = Object.entries(n).sort((a, b) => b[1] - a[1]);
  return ws.length ? `<span class="lensct">${ws.map(([k, c]) => `<span class="chip" title="${esc(GOD.words[k].gloss)}">${esc(GOD.words[k].short)}<sup>×${c}</sup></span>`).join('')}</span>`
    : `<span class="small">None in ${esc(bookName[book])}${isReadable(book) ? '' : ' (its text is not in the reader yet)'}.</span>`;
}
function drawGod(el) {
  const f = FEATURES.find(x => x.id === 'god-names');
  el.innerHTML = `<h2>Names of God (${GOD.names.length})</h2>`
    + `<ul class="feats"><li><label><input type="checkbox" data-f="god-names"${featOn(f) ? ' checked' : ''}><span><b>Mark them in the text</b><span class="small">In ${esc(bookName[book])}:</span>${godCounts()}</span></label></li></ul>`
    + `<p class="small">Each name, with how often it stands in the whole Bible.</p>`
    + `<ul class="names">${GOD.names.map(n => `<li><a href="#god/${esc(n.id)}" title="${esc(n.meaning)}"${'god:' + n.id === active ? ' class="on"' : ''}>${esc(n.name)}<span class="og">${orig(n)}</span><span class="n">${n.count ? n.count.toLocaleString('en') : '–'}</span></a></li>`).join('')}</ul>`;
  el.querySelector('[data-f]').onchange = ev => { feats['god-names'] = ev.target.checked; save(); applyFeatures(); };
  const on = el.querySelector('a.on'); if (on) on.scrollIntoView({block: 'nearest'});
}
function godCard(id) {
  const n = godName(id);
  if (!n) return `<div class="card"><h3>Not found</h3><p class="small">No name of God with id “${esc(id)}” is in this reader.</p></div>`;
  const few = n.sample.length === n.verses;
  const empty = n.language === 'Greek' ? 'None found yet: the Greek word layer covers Acts and John so far.' : 'None found yet.';
  return `<div class="card"><div class="kind">Name of God · ${esc(n.language)}${n.strong ? ` · Strong's ${esc(n.strong)}` : ''}</div>`
    + `<h3>${esc(n.name)} <span class="sub">${orig(n)}</span></h3><p>${esc(n.meaning)}</p>`
    + (n.forms ? `<p class="small">The KJV prints it: ${n.forms.split(' | ').map(x => `<b>${esc(x)}</b>`).join(', ')}.</p>` : '')
    + (n.note ? `<p class="small">${esc(n.note)}</p>` : '')
    + `<p>${n.count ? `${n.count.toLocaleString('en')} time${n.count === 1 ? '' : 's'} in ${n.verses.toLocaleString('en')} verse${n.verses === 1 ? '' : 's'}.` : empty}</p>`
    + (n.books.length > 1 ? `<h2>By book</h2><div class="chips">${n.books.map(([b, c]) => { const r = n.sample.find(s => bookOf(s[0]) === b);
        return r ? `<a class="chip" href="${verseLink(r[0])}">${esc(bookName[b] || b)}<sup>×${c}</sup></a>` : `<span class="chip">${esc(bookName[b] || b)}<sup>×${c}</sup></span>`; }).join('')}</div>` : '')
    + (n.sample.length ? `<h2>${few ? `Verses (${n.verses})` : `First in each book (${n.sample.length} of ${n.verses.toLocaleString('en')} verses)`}</h2>`
      + `<ol class="vlist">${n.sample.map(([r, sp]) => `<li><a class="vr" href="${verseLink(r)}">${pretty(r)}</a><span class="vt">${verseHtml(r, null, null, sp)}</span></li>`).join('')}</ol>` : '')
    + `<p class="small">How these are counted: each word once, by the best evidence for it. Where the Hebrew layer links the word to the Hebrew under it (the whole Old Testament), that Hebrew decides, so a capital LORD over Adonai counts as Adonai. In Acts and John the Greek decides, for the KJV's capitalised God and Lord. Elsewhere the printed KJV decides: its capitals (LORD and GOD for YHWH), its transliterations and a few phrases. The links to the Hebrew and Greek are machine-drafted; Claude checked samples, not every link.</p></div>`;
}
function drawRoots(el) {
  const rs = bookRoots();
  el.innerHTML = `<h2>Greek name roots in ${esc(bookName[book])} (${rs.length})</h2>`
    + (rs.length ? `<p class="small">The Greek word each name translates, by Strong's number, with how many of this book's name mentions it is the root of.</p><ul class="names">${rs.map(([s, n]) => { const L = lex(s);
        return `<li><a href="#root/${s}" title="${esc(L.gloss)}"${'root:' + s === active ? ' class="on"' : ''}><span class="gk">${esc(L.lemma)}</span> <i>${esc(L.translit)}</i><span class="n">${n}</span></a></li>`; }).join('')}</ul>`
      : `<p class="note small">No Greek for ${esc(bookName[book])}: the Greek word layer covers Acts and John. ${bookInfo[book] && bookIdx[book] < 39 ? 'A Hebrew layer is not built yet; each name still shows TIPNR\'s Strong\'s number (H…) on its page.' : ''}</p>`);
}

// search: every person, place and group, every Greek root, and the verse text in this reader, across all books
function rankEntity(id, E, q) {
  const l = fold(E.label);
  if (fold(id) === q || l === q) return 0;
  if (l.startsWith(q)) return 1;
  if (new RegExp('\\b' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).test(l)) return 2;
  if (l.includes(q)) return 3;
  if (fold(E.brief).includes(q) || fold(id).includes(q)) return 4;
  return -1;
}
function searchAll(raw) {
  const q = fold(raw.trim());
  if (q.length < 2) return null;
  const ents = [];
  for (const [id, E] of Object.entries(D.entities)) { const r = rankEntity(id, E, q);
    if (r >= 0) ents.push([r, -(Object.hasOwn(D.mentions, id) ? D.mentions[id].length : 0), E.label, id]); }
  ents.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2].localeCompare(b[2]) || (a[3] < b[3] ? -1 : 1));
  const roots = Object.entries(D.lexicon).filter(([s, L]) => [s, L.lemma, L.translit, L.gloss].some(x => fold(x).includes(q)));
  const text = [];
  for (const r of verseRefs) { const t = fold(D.verses[r]); const i = t.indexOf(q); if (i >= 0) text.push([r, i]); }
  return {q, ents, roots, text};
}
function snippet(ref, i, n) {
  const t = D.verses[ref], a = Math.max(0, i - 40), b = Math.min(t.length, i + n + 50);
  return (a ? '…' : '') + esc(t.slice(a, i)) + '<mark>' + esc(t.slice(i, i + n)) + '</mark>' + esc(t.slice(i + n, b)) + (b < t.length ? '…' : '');
}
function drawSearch(el) {
  if (!document.getElementById('sq')) {
    el.innerHTML = `<h2>Search everything</h2><input type="search" id="sq" placeholder="A name, place, Greek word or phrase" aria-label="Search everything"><p class="small">Searches people, places, groups, Greek name roots, and the text of ${INDEXED.map(b => esc(bookName[b])).join(' and ')}.</p><div id="sres" aria-live="polite"></div>`;
    const sq = document.getElementById('sq'); sq.value = query;
    sq.oninput = () => { query = sq.value; drawResults(); };
  }
  drawResults();
}
function drawResults() {
  const out = document.getElementById('sres'); if (!out) return;
  const R = searchAll(query);
  if (!R) { out.innerHTML = ''; return; }
  const books = id => [...new Set((Object.hasOwn(D.mentions, id) ? D.mentions[id] : []).map(m => bookName[bookOf(m[0])]))].join(', ');
  const group = (title, kinds) => { const xs = R.ents.filter(x => kinds(D.entities[x[3]].kind));
    return `<h2>${title} (${xs.length})</h2>` + (xs.length ? `<div class="hit-list">${xs.slice(0, 12).map(x => `<a href="#entity/${esc(x[3])}">${esc(x[2])} <span class="r">${esc(books(x[3]) || 'graph only')}</span></a>`).join('')}${xs.length > 12 ? `<p class="small">and ${xs.length - 12} more</p>` : ''}</div>` : '<p class="small">No match.</p>'); };
  out.innerHTML = group('People', k => k === 'person') + group('Places', k => k === 'place') + group('Groups and others', k => k !== 'person' && k !== 'place')
    + `<h2>Greek roots (${R.roots.length})</h2>` + (R.roots.length ? `<div class="hit-list">${R.roots.slice(0, 12).map(([s, L]) => `<a href="#root/${s}"><span class="gk">${esc(L.lemma)}</span> ${esc(L.translit)} <span class="r">${s}</span></a>`).join('')}</div>` : '<p class="small">No match.</p>')
    + `<h2>In the text (${plural(R.text.length, 'verse')})</h2>` + (R.text.length ? `<div class="hit-list">${R.text.slice(0, 40).map(([r, i]) => `<a href="${readLink(r)}"><span class="r">${pretty(r)}</span>${snippet(r, i, R.q.length)}</a>`).join('')}${R.text.length > 40 ? `<p class="small">Showing the first 40.</p>` : ''}</div>` : '<p class="small">No match.</p>');
}

// ---- breadcrumb: Book › Chapter › Name, and an action on the right
function crumb(parts, right) {
  return `<div class="crumb">${parts.map((p, i) => i === parts.length - 1 ? `<b>${p[0]}</b>` : `<a href="${p[1]}">${p[0]}</a>`).join(' › ')}<span class="sp"></span>${right || ''}</div>`;
}
const bookCrumb = b => [esc(bookName[b] || b), '#book/' + b];

// Verse text split at every mention and highlight boundary; each name links to its own entity id.
function verseHtml(ref, focus, hl, rs) {
  const text = D.verses[ref], ms = VM[ref] || [];
  rs = rs || [];
  const cuts = new Set([0, text.length]);
  for (const [, p, s] of ms) { cuts.add(p); cuts.add(p + s.length); }
  for (const [a, b] of rs) { cuts.add(a); cuts.add(b); }
  const lw = lensHits('love-words', ref);
  for (const [a, b] of lw) { cuts.add(a); cuts.add(b); }
  const gh = godHits(ref);
  for (const [a, b] of gh) { cuts.add(a); cuts.add(b); }
  if (hl) { cuts.add(Math.max(0, hl[0])); cuts.add(Math.min(text.length, hl[1])); }
  const cs = [...cuts].sort((a, b) => a - b); let out = '';
  const hlq = hl ? hl.join('-') : null;
  for (let i = 0; i + 1 < cs.length; i++) {
    const a = cs[i], b = cs[i+1]; let s = esc(text.slice(a, b));
    const m = ms.find(([, p, t]) => p <= a && a < p + t.length);
    if (m) s = `<a class="nm${m[0] === focus ? ' focus' : ''}" href="${verseLink(ref, m[0], hlq)}" title="${esc(label(m[0]))}">${s}</a>`;
    if (rs.some(([x, y]) => x <= a && a < y)) s = `<mark class="rt">${s}</mark>`;
    const w = lw.find(([x, y]) => x <= a && a < y);
    if (w) { const g = LENS['love-words'].words[w[2]];
      s = `<span class="lw g-${esc(g.group)}" title="${esc(g.lemma)} ${esc(g.translit)} (${w[2]}): ${esc(g.gloss)}">${s}${b === w[1] ? `<span class="lt">${esc(g.translit)}</span>` : ''}</span>`; }
    const g = gh.find(([x, y]) => x <= a && a < y);
    if (g) { const W = GOD.words[g[2]] || {short: g[2], original: '', gloss: ''};
      s = `<span class="gn b-${g[3]}" title="${esc(W.short)} ${esc(W.original)}${W.gloss ? ': ' + esc(W.gloss) : ''}. By ${GOD_BASIS[g[3]]}.">${s}${b === g[1] ? `<span class="gt">${esc(W.short)}</span>` : ''}</span>`; }
    if (hl && a >= hl[0] && a < hl[1]) s = `<mark class="hl">${s}</mark>`;
    out += s;
  }
  return out;
}

// Drafted relationships (proposed by a model, not yet reviewed) are hidden until the reader asks for them.
let showDrafted = false;
function relRows(id, focus) {
  const groups = new Map();
  const drafted = D.edges.filter(e => e.tier === 'drafted' && (e.subject === id || e.object === id)).length;
  for (const e of D.edges) {
    if (e.subject !== id && e.object !== id) continue;
    if (e.tier === 'drafted' && !showDrafted) continue;
    if (e.names) continue;  // a person's other names show under the heading (otherNames)
    const out = e.subject === id, T = D.types[e.type] || {};
    const name = (out ? T.accessor : T.inverse_accessor) || e.type;
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push({e, other: out ? e.object : e.subject});
  }
  const toggle = drafted ? `<p class="small"><label><input type="checkbox" class="show-drafted"${showDrafted ? ' checked' : ''}> Show ${drafted} drafted relationship${drafted === 1 ? '' : 's'} (proposed by a model, not yet reviewed)</label></p>` : '';
  return toggle + [...groups.entries()].sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0])).map(([name, xs]) =>
    `<h2>${esc(name.replace(/_/g, ' '))} (${xs.length})</h2>` + xs.map(({e, other}) =>
      `<div class="rel"><span class="t">${esc(name.replace(/_/g, ' '))}</span> <a href="#entity/${esc(other)}">${esc(label(other))}</a> · `
      + `<a href="${verseLink(e.ref, focus, e.start + '-' + e.end)}">${pretty(e.ref)}</a>${e.seq ? ` · stop ${e.seq}` : ''}`
      + `<q>${esc(e.quote)}</q>${e.note ? `<span class="small">${esc(e.note)}</span>` : ''}${e.basis && e.basis !== 'stated in the verse' ? `<span class="small">${e.note ? ' · ' : ''}${esc(e.basis)}${e.tier === 'drafted' ? ' · not yet reviewed' : ''}</span>` : ''}</div>`).join('')).join('');
}

// Every verse a person or place is named in, as full text with the name marked; the reference sits beside it.
// Long lists show the first VLIST_FIRST and a button for the rest, so a page like Paul's stays quick.
const VLIST_FIRST = 20;
function verseRows(id, ap, ref) {
  return ap.map(([r, n]) => `<li${r === ref ? ' class="on"' : ''}><a class="vr" href="${verseLink(r, id)}">${bookOf(r) === book ? cv(r) : pretty(r)}${n > 1 ? `<sup>×${n}</sup>` : ''}</a>`
    + `<span class="vt">${Object.hasOwn(D.verses, r) ? verseHtml(r, id) : '<span class="small">Verse text not in the reader yet.</span>'}</span></li>`).join('');
}
function verseList(id, ap, ref) {
  const more = ap.length > VLIST_FIRST;
  return `<h2>Verses (${ap.length})</h2><ol class="vlist" id="vlist">${verseRows(id, more ? ap.slice(0, VLIST_FIRST) : ap, ref)}</ol>`
    + (more ? `<button class="btn" id="vmore" data-id="${esc(id)}" data-ref="${esc(ref || '')}">Show all ${ap.length} verses</button>` : '');
}

// Other names the text gives this person (`renamed` edges): "Also called Mara (Ruth 1:20: “Call me not Naomi, call me Mara”)".
function otherNames(id) {
  const xs = D.edges.filter(e => e.names && e.subject === id && (e.tier !== 'drafted' || showDrafted));
  if (!xs.length) return '';
  return `<p class="names">` + xs.map(e => `${esc(e.names.from)} → <b>${esc(e.names.to)}</b> · `
    + `<a href="${verseLink(e.ref, id, e.start + '-' + e.end)}">${pretty(e.ref)}</a> <q>${esc(e.quote)}</q>`
    + (e.note ? ` <span class="small">${esc(e.note)}</span>` : '')).join('<br>') + `</p>`;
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
  // a place named in Acts opens in the place drill too: the same data, narrowed by people, Greek forms and speakers
  const drill = E.kind === 'place' && perBook.Acts ? `<a class="btn" href="../drill/index.html#${encodeURIComponent(id)}">Drill into Acts</a>` : '';
  const first = ap.length && !ref ? `<a class="btn" href="${verseLink(ap[0][0], id)}">First appearance: ${pretty(ap[0][0])} →</a>` : '';
  const rel = relRows(id, id);
  // the Greek name, as a subheading under the English one: each root links to its page
  const sub = (E.roots || []).map(([s, n]) => { const L = lex(s);
    return `<a href="#root/${s}" title="${esc(L ? L.gloss : '')}: ${n} of ${total} mention${total === 1 ? '' : 's'}"><span class="gk">${esc(L ? L.lemma : s)}</span> <i>${esc(L ? L.translit : '')}</i><span class="s">${s}</span></a>`; }).join(' · ');
  const rootsHtml = (sub || E.strong) ? `<h2>Name in the original</h2>`
    + (sub ? `<p class="small">Under the name: the Greek word the KJV name translates, by Strong's number. It comes from the machine-drafted KJV-to-Greek word alignment, names only; titles such as God, Lord or Christ are left out. ${(E.roots || []).map(([s, n]) => `${s} ×${n}`).join(', ')} of ${total} mention${total === 1 ? '' : 's'}.</p>` : '')
    + (E.strong ? `<p class="small">TIPNR identifies this ${esc(E.kind)} by Strong's <b>${esc(E.strong)}</b>${E.tipnr ? ` (<code>${esc(E.tipnr)}</code>)` : ''}: its number for the name across the whole Bible.</p>` : '') : '';
  return `<div class="card"><div class="kind">${esc(E.kind)}</div><h3>${esc(E.label)}</h3>${sub ? `<p class="sub">${sub}</p>` : ''}${otherNames(id)}<p>${esc(E.brief)}</p>`
    + `<p class="small">${total ? counts[0].toUpperCase() + counts.slice(1) + '.' : 'Not named in any indexed book (it is a node of the relationship graph).'}</p>`
    + `<div class="nav">${first}${graph}${drill}</div>`
    + (ap.length ? verseList(id, ap, ref) : '')
    + rootsHtml
    + (rel ? `<h2 style="margin-top:22px">Relationships</h2>${rel}` : '<p class="small">No relationships recorded yet.</p>')
    + '</div>';
}

function verseCard(ref, e, hl, s) {
  if (!Object.hasOwn(D.verses, ref)) {
    const b = bookOf(ref);
    return `<div class="card"><h3>${esc(pretty(ref))}</h3><p class="note small">${bookName[b] ? `Verse text for ${esc(bookName[b])} is not in the reader yet; names are indexed for ${INDEXED.map(x => esc(bookName[x])).join(' and ')} so far.` : 'Not a verse reference this reader knows.'}</p></div>`;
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
  let rs = [];
  if (s && lex(s)) {
    const L = lex(s), occ = rootOcc(s), here = occ.filter(o => o[0] === ref);
    rs = here.flatMap(o => o[2]);
    const refs = [...new Set(occ.map(o => o[0]).filter(r => Object.hasOwn(D.verses, r)))];
    const prev = [...refs].reverse().find(r => cmpRef(r, ref) < 0), next = refs.find(r => cmpRef(r, ref) > 0);
    nav += `<div class="nav"><a class="btn" ${prev ? `href="${verseLink(prev, null, null, s)}"` : 'aria-disabled="true"'}>← Previous${prev ? ': ' + pretty(prev) : ''}</a>`
      + `<span class="small"><a href="#root/${s}"><span class="gk">${esc(L.lemma)}</span> ${esc(L.translit)} ${s}</a>${here.length ? ': ' + here.map(o => `<span class="gk">${esc(o[1])}</span>`).join(', ') : ''}</span>`
      + `<a class="btn" ${next ? `href="${verseLink(next, null, null, s)}"` : 'aria-disabled="true"'}>Next${next ? ': ' + pretty(next) : ''} →</a></div>`;
  }
  const names = (VM[ref] || []).filter((m, k, a) => a.findIndex(x => x[0] === m[0]) === k);
  const rels = D.edges.filter(x => x.ref === ref);
  const ctx = isReadable(bookOf(ref)) ? ` <a class="small" href="${readLink(ref)}" style="margin-left:8px">Read in context</a>` : '';
  return `<div class="card"><div class="kind">Verse</div><h3>${pretty(ref)}${ctx}</h3>${nav}<p class="verse">${verseHtml(ref, e, hl, rs)}</p>`
    + `<div class="nav small">${near(prevV) ? `<a href="${verseLink(prevV, e)}">← ${pretty(prevV)}</a>` : ''}<span class="sp"></span>${near(nextV) ? `<a href="${verseLink(nextV, e)}">${pretty(nextV)} →</a>` : ''}</div>`
    + (names.length ? `<h2>Named in this verse</h2><div class="chips">${names.map(([id]) => `<a class="chip${id === e ? ' on' : ''}" href="#entity/${esc(id)}">${esc(label(id))}</a>`).join('')}</div>` : (D.lists[bookOf(ref)] ? '<p class="small">No indexed names in this verse.</p>' : ''))
    + (rels.length ? `<h2>Relationships resting on this verse</h2>` + rels.map(x => {
        const on = hl && hl[0] === x.start && hl[1] === x.end;
        return `<div class="rel"><a href="#entity/${esc(x.subject)}">${esc(label(x.subject))}</a> <span class="t">${esc(x.type.replace(/_/g, ' '))}</span> <a href="#entity/${esc(x.object)}">${esc(label(x.object))}</a>`
          + ` · <a href="${verseLink(ref, e, on ? null : x.start + '-' + x.end)}">${on ? 'clear highlight' : 'highlight quote'}</a><q>${esc(x.quote)}</q></div>`; }).join('') : '')
    + '</div>';
}

function rootCard(s) {
  const L = lex(s);
  if (!L) return `<div class="card"><h3>Not found</h3><p class="small">No name root “${esc(s)}” is in this reader.</p></div>`;
  const occ = rootOcc(s), named = Object.entries(D.entities).filter(([, E]) => (E.roots || []).some(r => r[0] === s))
    .map(([id, E]) => [id, E.roots.find(r => r[0] === s)[1]]).sort((a, b) => b[1] - a[1] || label(a[0]).localeCompare(label(b[0])));
  const kjv = {}; for (const o of occ) { const w = o[3] || '(no KJV word aligned)'; kjv[w] = (kjv[w] || 0) + 1; }
  const byBook = {}; for (const o of occ) (byBook[bookOf(o[0])] ||= []).push(o);
  return `<div class="card"><div class="kind">Greek name · Strong's ${esc(s)}</div><h3><span class="gk">${esc(L.lemma)}</span> <span class="small">${esc(L.translit)}</span></h3>`
    + `<p>${esc(L.gloss)}</p><p class="small">${occ.length} occurrence${occ.length === 1 ? '' : 's'} in the Greek of Acts and John (Textus Receptus, STEPBible TAGNT).</p>`
    + (named.length ? `<h2>Names it is the root of</h2><div class="chips">${named.map(([id, n]) => `<a class="chip" href="#entity/${esc(id)}">${esc(label(id))}<sup>×${n}</sup></a>`).join('')}</div>` : '')
    + `<h2>How the KJV renders it</h2><div class="chips">${Object.entries(kjv).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).map(([w, n]) => `<span class="chip">${esc(w)}<sup>×${n}</sup></span>`).join('')}</div>`
    + Object.entries(byBook).map(([b, os]) => { const refs = [...new Set(os.map(o => o[0]))];
        const embedded = refs.some(r => Object.hasOwn(D.verses, r));
        return `<h2>${esc(bookName[b] || b)} (${os.length})</h2><div class="chips">${refs.map(r => Object.hasOwn(D.verses, r)
          ? `<a class="chip" href="${verseLink(r, null, null, s)}">${cv(r)}</a>`
          : `<span class="chip" style="opacity:.6">${cv(r)}</span>`).join('')}</div>`
          + (embedded ? '' : `<p class="small">Verse text for ${esc(bookName[b] || b)} is not in the reader yet.</p>`); }).join('')
    + `<p class="small">The link from each KJV word to its Greek word is machine-drafted (IBM Model 1 with STEPBible glosses). Claude checked a sample of 40 (39 right), not every link.</p></div>`;
}

// ---- reading: a whole chapter, every name a link that drills down
function readView(arg) {
  const [b, c0, v0] = arg.split('.');
  if (!bookName[b]) return crumb([['Not found', '']]) + `<div class="card"><p class="small">Not a book this reader knows.</p></div>`;
  if (!isReadable(b)) return crumb([bookCrumb(b), ['Read', '']]) + `<div class="card"><h3>${esc(bookName[b])}</h3><p class="note">Names not yet indexed for ${esc(bookName[b])}, and its text is not in the reader yet. You can read ${READABLE.map(x => `<a href="${readLink(x + '.1')}">${esc(bookName[x])}</a>`).join(', ')}.</p></div>`;
  const chs = chaptersOf(b), c = chs.includes(+c0) ? +c0 : chs[0], refs = CH[b][c];
  const at = v0 ? `${b}.${c}.${+v0}` : null, k = chs.indexOf(c);
  const prevC = chs[k - 1], nextC = chs[k + 1];
  const picker = `<select id="rbook" aria-label="Book">${READABLE.map(x => `<option value="${x}"${x === b ? ' selected' : ''}>${esc(bookName[x])}</option>`).join('')}</select>`
    + `<select id="rchap" aria-label="Chapter">${chs.map(x => `<option value="${x}"${x === c ? ' selected' : ''}>Chapter ${x}</option>`).join('')}</select>`;
  const pn = `${prevC ? `<a href="${readLink(b + '.' + prevC)}">← Chapter ${prevC}</a>` : ''}${nextC ? `<a href="${readLink(b + '.' + nextC)}">Chapter ${nextC} →</a>` : ''}`;
  return crumb([bookCrumb(b), ['Chapter ' + c, '']], picker + pn)
    + `<div class="text">${refs.map(r => { const v = r.split('.')[2];
        return `<span class="v${r === at ? ' hit' : ''}" id="v${v}"><sup><a href="${verseLink(r)}" title="${pretty(r)}: this verse on its own">${v}</a></sup>${verseHtml(r, null, null, [])}</span>`; }).join(' ')}</div>`
    + `<div class="nav small" style="max-width:720px;margin-top:18px"><span>${isIndexed(b) ? 'Click a name to see who or where it is.' : `Names in ${esc(bookName[b])} are not indexed yet; the text is here for the Words for love lens.`}</span><span class="sp"></span>${pn.replace('</a><a', '</a> · <a')}</div>`;
}

// ---- the book's front page: what is in the book, laid out as tiles
const FAMILY = new Set(['parent_of', 'spouse_of', 'sibling_of', 'kin_of', 'descendant_of']);
const SPEAK = new Set(['spoke', 'preached', 'prayed', 'defended']);
function tilesFor(b) {
  const L = D.lists[b], inBook = D.edges.filter(x => bookOf(x.ref) === b);
  const fam = inBook.filter(x => FAMILY.has(x.type)), vis = inBook.filter(x => x.type === 'visited'), spk = inBook.filter(x => SPEAK.has(x.type));
  const named = new Set([...L.person, ...L.place, ...L.other].map(x => x[0]));
  const elsewhere = [...named].filter(id => (Object.hasOwn(D.mentions, id) ? D.mentions[id] : []).some(m => bookOf(m[0]) !== b));
  const top = xs => xs.slice().sort((x, y) => y[1] - x[1]).slice(0, 3).map(x => label(x[0])).join(', ');
  return [
    {t: 'cast', title: 'Cast', d: `${plural(L.person.length, 'person', 'people')}, in order of first appearance`},
    {t: 'places', title: 'Places', d: top(L.place) || 'none named'},
    fam.length ? {t: 'tree', title: 'Family tree', d: plural(fam.length, 'family tie') + ' stated here'} : {soon: true, title: 'Family tree', d: 'No family ties recorded for this book yet'},
    vis.length ? {t: 'journeys', title: 'Journeys', d: plural(vis.length, 'visit') + ' in narrative order'} : {soon: true, title: 'Journeys', d: 'No travel recorded yet'},
    spk.length ? {t: 'speakers', title: 'Who speaks', d: plural(spk.length, 'speech', 'speeches') + ' and sermons'} : {soon: true, title: 'Who speaks', d: 'Reserved for the speaker layer'},
    {soon: true, title: 'Sequence', d: 'Events by chapter: reserved for a later layer'},
    {soon: true, title: 'Key words', d: bookIdx[b] < 39 ? 'Needs the Hebrew word layer' : 'Reserved for a later layer'},
    elsewhere.length ? {t: 'elsewhere', title: 'Elsewhere', d: plural(elsewhere.length, 'name') + ' also in ' + INDEXED.filter(x => x !== b).map(x => bookName[x]).join(', ')} : {soon: true, title: 'Elsewhere', d: 'No names shared with other indexed books'},
    {t: 'about', title: 'About this data', d: 'Sources, and what is machine-drafted'},
  ];
}
function tileBody(b, t) {
  const L = D.lists[b], inBook = D.edges.filter(x => bookOf(x.ref) === b);
  const ent = id => `<a href="#entity/${esc(id)}">${esc(label(id))}</a>`;
  const byFirst = xs => xs.map(([id, n]) => [id, n, D.mentions[id].find(m => bookOf(m[0]) === b)[0]]).sort((x, y) => cmpRef(x[2], y[2]) || label(x[0]).localeCompare(label(y[0])));
  const table = xs => `<table class="list">${xs.map(([id, n, r]) => `<tr><td>${ent(id)}</td><td class="small">${esc(D.entities[id].brief)}</td><td><a href="${readLink(r)}">${cv(r)}</a></td><td class="n">${n}</td></tr>`).join('')}</table>`;
  if (t === 'cast') return `<h2>Cast: first appearance and times named</h2>` + table(byFirst(L.person));
  if (t === 'places') return `<h2>Places: first appearance and times named</h2>` + table(byFirst(L.place));
  if (t === 'tree') {
    const fam = inBook.filter(x => FAMILY.has(x.type)), kids = new Map(), hasParent = new Set(), people = new Set();
    for (const x of fam) { people.add(x.subject); people.add(x.object);
      if (x.type === 'parent_of') { (kids.get(x.subject) || kids.set(x.subject, []).get(x.subject)).push(x); hasParent.add(x.object); } }
    const other = id => fam.filter(x => x.type !== 'parent_of' && (x.subject === id || x.object === id))
      .map(x => `${esc((D.types[x.type] || {}).accessor || x.type).replace(/_/g, ' ').replace(/s$/, '')} ${ent(x.subject === id ? x.object : x.subject)} <a class="sp" href="${verseLink(x.ref, id, x.start + '-' + x.end)}">${cv(x.ref)}</a>`);
    const seen = new Set();
    const node = (id, via) => { seen.add(id);
      const o = other(id), ks = (kids.get(id) || []).slice().sort((x, y) => cmpRef(x.ref, y.ref));
      const fresh = ks.filter(x => !seen.has(x.object)), shown = ks.filter(x => seen.has(x.object));
      return `<li>${ent(id)}${via ? ` <a class="sp" href="${verseLink(via.ref, id, via.start + '-' + via.end)}">${cv(via.ref)}</a>` : ''}${o.length ? ` <span class="sp">· ${o.join(' · ')}</span>` : ''}`
        + (shown.length ? ` <span class="sp">· parent of ${shown.map(x => `${ent(x.object)} <a href="${verseLink(x.ref, id, x.start + '-' + x.end)}">${cv(x.ref)}</a>`).join(', ')} (above)</span>` : '')
        + (fresh.length ? `<ul class="tree">${fresh.map(x => { seen.add(x.object); return x; }).map(x => node(x.object, x)).join('')}</ul>` : '') + '</li>'; };
    const size = (id, acc = new Set()) => { for (const x of kids.get(id) || []) if (!acc.has(x.object)) { acc.add(x.object); size(x.object, acc); } return acc.size; };
    const roots = [...people].filter(id => kids.has(id) && !hasParent.has(id)).sort((x, y) => size(y) - size(x) || cmpRef(firstOf(x, b), firstOf(y, b)));
    const loose = [...people].filter(id => !kids.has(id) && !hasParent.has(id)).sort((x, y) => cmpRef(firstOf(x, b), firstOf(y, b)));
    return `<h2>Family tree: parent to child, as the verses of ${esc(bookName[b])} state it</h2><ul class="tree top">${roots.map(id => node(id)).join('')}${loose.map(id => node(id)).join('')}</ul>`
      + `<p class="small">Each link is the verse that states the tie; inferred ties say so on the person's page.</p>`;
  }
  if (t === 'journeys') {
    const vis = inBook.filter(x => x.type === 'visited').sort((x, y) => cmpRef(x.ref, y.ref) || (x.seq || 0) - (y.seq || 0) || x.start - y.start);
    return `<h2>Journeys: who went where, in the order the text tells it</h2><table class="list">${vis.map(x => `<tr><td>${ent(x.subject)}</td><td>${ent(x.object)}</td><td><a href="${verseLink(x.ref, x.object, x.start + '-' + x.end)}">${cv(x.ref)}</a></td><td class="small">${esc(x.quote)}</td></tr>`).join('')}</table>`
      + (b === 'Acts' ? `<p class="small">On a map: <a href="../maps/paul-journeys.svg">Paul's journeys (offline)</a> · <a href="../maps/paul-journeys.html">zoomable map (needs internet)</a>. Dates are not given by the text; the order is the narrative order.</p>` : '<p class="small">The order is the narrative order; the text gives no dates.</p>');
  }
  if (t === 'speakers') {
    const sp = inBook.filter(x => SPEAK.has(x.type)).sort((x, y) => cmpRef(x.ref, y.ref) || x.start - y.start);
    return `<h2>Who speaks: speeches, sermons, prayers and defences</h2><table class="list">${sp.map(x => `<tr><td>${ent(x.subject)}</td><td>${ent(x.object)}</td><td><a href="${verseLink(x.ref, x.subject, x.start + '-' + x.end)}">${cv(x.ref)}</a></td></tr>`).join('')}</table>`;
  }
  if (t === 'elsewhere') {
    const named = [...L.person, ...L.place, ...L.other].map(x => x[0]);
    const rows = named.map(id => [id, appearances(id).filter(a => bookOf(a[0]) !== b)]).filter(x => x[1].length).sort((x, y) => label(x[0]).localeCompare(label(y[0])));
    return `<h2>Named in ${esc(bookName[b])} and in other indexed books</h2><table class="list">${rows.map(([id, ap]) => `<tr><td>${ent(id)}</td><td><div class="chips">${ap.slice(0, 12).map(([r]) => `<a class="chip" href="${verseLink(r, id)}">${pretty(r)}</a>`).join('')}${ap.length > 12 ? `<span class="small">+${ap.length - 12}</span>` : ''}</div></td></tr>`).join('')}</table>`
      + `<p class="small">Only books whose names are indexed (${INDEXED.map(x => esc(bookName[x])).join(', ')}) can be compared so far.</p>`;
  }
  if (t === 'about') return `<h2>About this data</h2><ul class="small">`
    + `<li>Text: King James Version, public domain.</li>`
    + `<li>Names: STEPBible TIPNR (Tyndale House, Cambridge), CC BY 4.0, tied to the KJV words by rules and listed corrections, checked by Claude. Every name in a verse is one mention at its exact position; corrections are recorded with a reason.</li>`
    + `<li>Relationships: curated for this project by Claude, each resting on a quoted verse; any not stated outright say “inferred”.</li>`
    + `<li>Greek name roots (Acts and John): STEPBible TAGNT and TBESG. The link from each KJV word to its Greek word is machine-drafted; Claude checked a sample of 40 (39 right).</li>`
    + `<li>Who checked: the samples and reviews in <code>reports/</code> were checked by Claude (Claude Code), not by a person. The maintainer reviews each change before it is merged.</li>`
    + `<li>Not yet built: a Hebrew word layer, divine names as their own layer, events, dates.</li>`
    + `<li>Data ${esc(D.hash.slice(0, 12))}. Core data only (CC BY 4.0).</li></ul>`;
  return '';
}
const firstOf = (id, b) => { const m = (Object.hasOwn(D.mentions, id) ? D.mentions[id] : []).find(x => bookOf(x[0]) === b); return m ? m[0] : b + '.999.999'; };
function frontPage(b, t) {
  const B = bookInfo[b], L = D.lists[b];
  const pick = `<select id="fbook" aria-label="Book">${D.books.map(x => `<option value="${x.osis}"${x.osis === b ? ' selected' : ''}>${esc(x.name)}${x.indexed ? '' : ' (names not yet indexed)'}</option>`).join('')}</select>`
    + (L ? ` <a class="btn" href="${readLink(b + '.1')}">Start reading</a>` : '');
  let s = crumb([[esc(B.name), '']], pick) + `<div class="card"><div class="kind">Book</div><h3>${esc(B.name)}</h3>`
    + `<p class="small">${plural(B.chapters, 'chapter')} · ${plural(B.verses, 'verse')}${L ? ` · ${plural(L.person.length, 'person', 'people')} · ${plural(L.place.length, 'place')} · names indexed` : ' · names not yet indexed'}</p>`;
  if (!L) {
    const cites = D.edges.filter(x => bookOf(x.ref) === b);
    s += `<p class="note">Names not yet indexed for this book. People, places and their verse positions are complete for ${INDEXED.map(x => esc(bookName[x])).join(' and ')} so far.</p>`;
    if (cites.length) s += `<h2>Relationships citing ${esc(B.name)} (${cites.length})</h2>` + cites.map(x =>
      `<div class="rel"><a href="#entity/${esc(x.subject)}">${esc(label(x.subject))}</a> <span class="t">${esc(x.type.replace(/_/g, ' '))}</span> <a href="#entity/${esc(x.object)}">${esc(label(x.object))}</a> · <a href="${verseLink(x.ref, x.subject, x.start + '-' + x.end)}">${pretty(x.ref)}</a><q>${esc(x.quote)}</q></div>`).join('');
    return s + '</div>';
  }
  const tiles = tilesFor(b), live = tiles.filter(x => !x.soon).map(x => x.t), sel = live.includes(t) ? t : 'cast';
  s += `<p class="small">Each name is tied to one person or place, not to its spelling${b === 'Acts' ? `: the three Jameses of <a href="${verseLink('Acts.1.13')}">Acts 1:13</a> are three different pages` : ''}.</p>`
    + `<div class="tiles">${tiles.map(x => x.soon ? `<div class="tile soon" title="Reserved for a later layer"><div class="t">${x.title}</div><div class="d">${esc(x.d)}</div></div>`
        : `<a class="tile${x.t === sel ? ' on' : ''}" href="#book/${b}?t=${x.t}"><div class="t">${x.title}</div><div class="d">${esc(x.d)}</div></a>`).join('')}</div>`
    + `<p class="small">Dashed tiles are held for layers not built yet.</p></div><div class="card">${tileBody(b, sel)}</div>`;
  return s;
}

// ---- one render per route
function render() {
  const r = route(), main = document.getElementById('main');
  let html, scrollTo = null; active = null;
  if (r.kind === 'entity') {
    active = r.arg; const ap = appearances(r.arg);
    if (ap.length && !ap.some(a => bookOf(a[0]) === book) && D.lists[bookOf(ap[0][0])]) book = bookOf(ap[0][0]);
    const f = ap.find(a => bookOf(a[0]) === book);
    html = crumb([bookCrumb(book), [esc(label(r.arg)), '']], f ? `<a class="btn" href="${readLink(f[0])}">Read from ${cv(f[0])}</a>` : '') + entityCard(r.arg, null);
  } else if (r.kind === 'verse') {
    active = r.e; if (bookName[bookOf(r.arg)]) book = bookOf(r.arg);
    const [, c, v] = r.arg.split('.'), here = r.e ? esc(label(r.e)) : `Verse ${v}`;
    const back = isIndexed(book) && Object.hasOwn(D.verses, r.arg) ? `<a class="btn" href="${readLink(r.arg)}">Back to reading ${c}:${v}</a>` : '';
    html = crumb([bookCrumb(book), ['Chapter ' + c, isIndexed(book) ? readLink(`${book}.${c}.${v}`) : '#book/' + book], [here, '']], back)
      + verseCard(r.arg, r.e, r.hl, r.s) + (r.e ? entityCard(r.e, r.arg) : '');
  } else if (r.kind === 'root') {
    active = 'root:' + r.arg; const L = lex(r.arg);
    html = crumb([bookCrumb(book), ['Greek name roots', ''], [L ? `<span class="gk">${esc(L.lemma)}</span>` : esc(r.arg), '']]) + rootCard(r.arg);
  } else if (r.kind === 'god') {
    active = 'god:' + r.arg; const n = godName(r.arg);
    html = crumb([bookCrumb(book), ['Names of God', ''], [n ? esc(n.name) : esc(r.arg), '']]) + godCard(r.arg);
  } else if (r.kind === 'read') {
    const b = bookOf(r.arg); if (bookName[b]) book = b;
    html = readView(r.arg); const v = r.arg.split('.')[2]; scrollTo = v ? 'v' + (+v) : null;
  } else {
    if (bookName[r.arg]) book = r.arg;
    html = frontPage(book, r.t);
  }
  main.innerHTML = html;
  const target = scrollTo && document.getElementById(scrollTo);
  if (target) target.scrollIntoView({block: 'center'}); else main.scrollTop = 0;
  const vm = document.getElementById('vmore');
  if (vm) vm.onclick = () => { document.getElementById('vlist').innerHTML = verseRows(vm.dataset.id, appearances(vm.dataset.id), vm.dataset.ref || null); vm.remove(); };
  for (const [id, f] of [['fbook', x => '#book/' + x], ['rbook', x => readLink(x + '.1')]]) { const el = document.getElementById(id); if (el) el.onchange = () => { location.hash = f(el.value); }; }
  const rc = document.getElementById('rchap'); if (rc) rc.onchange = () => { location.hash = readLink(book + '.' + rc.value); };
  drawRail(); drawPanel();
  const t = r.kind === 'entity' ? label(r.arg) : r.kind === 'verse' ? pretty(r.arg) : r.kind === 'root' ? (lex(r.arg) ? lex(r.arg).translit + ' ' + r.arg : r.arg)
    : r.kind === 'god' ? (godName(r.arg) ? godName(r.arg).name : r.arg)
    : r.kind === 'read' ? `${bookName[book]} ${(main.querySelector('#rchap') || {}).value || ''}`.trim() : bookName[book];
  document.title = t + ' · Bible book companion';
}
const credit = document.createElement('footer');
credit.className = 'small';
credit.innerHTML = 'KJV text: public domain. Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table. Greek text and lexicon from STEPBible.org, Tyndale House, Cambridge (TAGNT, TBESG), CC BY 4.0; the English-to-Greek word links are machine-drafted. Hebrew text and lexicon from STEPBible.org (TAHOT, TBESH), CC BY 4.0; the links from the KJV words for God to the Hebrew are machine-drafted. Curated relationships for this project, CC BY 4.0. Core data file only (CC BY 4.0). Data ' + esc(D.hash.slice(0, 12));
addEventListener('hashchange', () => { render(); document.getElementById('main').appendChild(credit); });
document.getElementById('main').addEventListener('change', ev => {
  if (!ev.target.classList.contains('show-drafted')) return;
  showDrafted = ev.target.checked; const y = document.getElementById('main').scrollTop;
  render(); document.getElementById('main').appendChild(credit); document.getElementById('main').scrollTop = y;
});
applyFeatures(); render(); document.getElementById('main').appendChild(credit);
</script></body></html>
"""

if __name__ == "__main__":
    main()
