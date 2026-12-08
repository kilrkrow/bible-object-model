"""Build the place drill: Acts, by place. Click a place on the map and everything the graph knows about it opens beside
it; pick any person, place, Greek form, speaker, stated relation or chapter to narrow the verses, AND or "except".

Usage: python build/make_drill.py [--db dist/acts-core.sqlite] [--sources sources] [--out dist/drill]

Writes index.html (the page, copied from build/drill.html), verses.json (every verse of Acts with its mentions, their
Greek words, its speakers and the relations it states), graph.json (the entities those name, the Greek glosses and Paul's
route) and land.json (Natural Earth coastlines, shared with the place volume). The page is one more way to look at the
same data as the reader, the graph and the volume; it replaces none of them.
"""
import argparse, json, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from make_volume import land  # noqa: E402
import nav  # noqa: E402  (the one navigation every view renders from)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "dist/acts-core.sqlite"))
    ap.add_argument("--sources", default=str(ROOT / "sources"))
    ap.add_argument("--out", default=str(ROOT / "dist/drill"))
    a = ap.parse_args()
    out = Path(a.out)
    q = sqlite3.connect(a.db)

    verses = [{"ref": r, "ch": c, "v": v, "t": t, "m": [], "sp": [], "ed": []} for r, c, v, t in q.execute(
        "SELECT ref, chapter, verse, text FROM verses WHERE translation='KJV' AND book='Acts' ORDER BY chapter, verse")]
    by_ref = {v["ref"]: v for v in verses}

    # The Greek word under each KJV token: keep the gloss-confirmed alignment, and say so (the last field, 1 or 0)
    greek = {(ref, s): [st[:5], tr, 1 if m == "model1+gloss" else 0] for ref, s, st, tr, m in q.execute(
        """SELECT t.ref, t.start, g.strong, g.translit, a.method FROM tokens t
           JOIN alignments a ON a.ref = t.ref AND a.token_idx = t.idx
           JOIN greek_words g ON g.ref = a.ref AND g.idx = a.greek_idx WHERE t.ref LIKE 'Acts.%'""")}
    for eid, ref, pos, surface in q.execute(
            "SELECT entity_id, ref, pos, surface FROM mentions WHERE ref LIKE 'Acts.%' ORDER BY ref, pos, entity_id"):
        if ref in by_ref:
            by_ref[ref]["m"].append([eid, pos, pos + len(surface)] + greek.get((ref, pos), []))

    for ref, speaker in q.execute("""SELECT DISTINCT ref, speaker FROM utterances
                                     WHERE ref LIKE 'Acts.%' AND speaker IS NOT NULL ORDER BY ref, start"""):
        if ref in by_ref and speaker not in by_ref[ref]["sp"]:
            by_ref[ref]["sp"].append(speaker)

    for s, t, o, ref, quote, attrs in q.execute(
            "SELECT subject, type, object, ref, quote, attrs FROM edges WHERE ref LIKE 'Acts.%' ORDER BY ref, seq, id"):
        if ref in by_ref:
            by_ref[ref]["ed"].append([s, t, o, quote, (json.loads(attrs) if attrs else {}).get("leg")])

    used = {m[0] for v in verses for m in v["m"]} | {x for v in verses for x in v["sp"]} | \
           {x for v in verses for e in v["ed"] for x in (e[0], e[2])}
    route = [[p, r] for p, r in q.execute("SELECT place_id, ref FROM itinerary WHERE person_id='paul' ORDER BY seq")]
    used |= {p for p, _ in route}
    site = {}
    for eid, lat, lon in q.execute("SELECT entity_id, lat, lon FROM place_sites ORDER BY entity_id, rank DESC"):
        site[eid] = [round(lat, 3), round(lon, 3)]
    entities = []
    for eid, kind, name, brief in q.execute("SELECT id, kind, name, brief FROM entities ORDER BY id"):
        if eid in used:
            e = {"id": eid, "k": kind, "n": name, "b": brief or ""}
            if eid in site:
                e["ll"] = site[eid]
            entities.append(e)
    strongs = {m[3] for v in verses for m in v["m"] if len(m) > 3}
    lexicon = {s: g for s, g in q.execute("SELECT substr(strong, 1, 5), gloss FROM lexicon WHERE gloss IS NOT NULL")
               if s in strongs}
    graph = {"entities": entities, "lexicon": dict(sorted(lexicon.items())), "route": route,
             "sources": "Names, Greek and glosses: STEPBible TIPNR and TAGNT (CC BY 4.0). Places: OpenBible.info Bible "
                        "Geocoding Data (CC BY 4.0). Text: KJV. Coastlines: Natural Earth (public domain)."}

    if out.exists():
        for p in out.iterdir():
            p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    (out / "verses.json").write_text(dump(verses), encoding="utf-8")
    (out / "graph.json").write_text(dump(graph), encoding="utf-8")
    (out / "land.json").write_text(dump(land(Path(a.sources))), encoding="utf-8")
    page = nav.inject((ROOT / "build/drill.html").read_text(encoding="utf-8"), "drill", core=a.db)
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    placed = sum(1 for e in entities if e["k"] == "place" and "ll" in e)
    print(f"drill: {out / 'index.html'} ({len(verses)} verses, {len(entities)} entities, {placed} placed, "
          f"{len(route)} route stops)")


if __name__ == "__main__":
    main()
