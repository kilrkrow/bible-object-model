"""Build the place volume: a 3D page where one place sits at the centre and every kind of reference threads out from it.

Usage: python build/make_volume.py [--db dist/acts-core.sqlite] [--sources sources] [--out dist/volume]

Writes index.html (the page, copied from build/volume.html), data.json (one record per located place,
plus the text of every verse they need) and land.json (Natural Earth coastlines around the Mediterranean).
Scripture comes from TIPNR's full reference lists, so it covers the whole Bible, not only Acts.
Images are not stored here: the page searches open collections live from the browser (Wikimedia Commons by each place's
Wikidata ID; The Met, the Library of Congress and the David Rumsey Map Collection by its name and Wikidata label).
"""
import argparse, json, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from build import TIPNR_FILE  # noqa: E402
import nav  # noqa: E402  (the one navigation every view renders from)

# STEPBible's book abbreviations, in canonical order, beside the OSIS names our verses table uses
STEP = ("Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk "
        "Dan Hos Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th "
        "1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev").split()
OSIS = ("Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa "
        "Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal Matt Mark Luke John Acts Rom 1Cor "
        "2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev").split()
STEP_TO_OSIS = dict(zip(STEP, OSIS))
REF = re.compile(r"\b([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)[a-z]?\b")

# The parts of each testament, used to group books when a place is named in many of them
SECTIONS = [("OT", "Law", OSIS[0:5]), ("OT", "History", OSIS[5:17]), ("OT", "Poetry and wisdom", OSIS[17:22]),
            ("OT", "Prophets", OSIS[22:39]), ("NT", "Gospels and Acts", OSIS[39:44]),
            ("NT", "Letters", OSIS[44:65]), ("NT", "Revelation", OSIS[65:66])]

LAND_BOX = (-12.0, 8.0, 62.0, 50.0)  # lon0, lat0, lon1, lat1: wide enough for every place in Acts


def tipnr_refs(src):
    """Every verse reference TIPNR gives for each name key, across the whole Bible."""
    t = (src / TIPNR_FILE).read_text(encoding="utf-8").replace("\r", "")
    out, unknown = {}, Counter()
    for block in re.split(r"\n\$=+[^\n]*\n", t):
        lines = block.split("\n")
        head = lines[0].split("\t")[0]
        if "@" not in head or "=" not in head:
            continue
        key = head.split("=", 1)[0].strip()
        refs = []
        for line in lines[1:]:
            cols = line.split("\t")
            if not line.startswith("–") or len(cols) < 5 or cols[0].replace("–", "").strip().startswith("Total"):
                continue
            for b, c, v in REF.findall(cols[4]):
                if b in STEP_TO_OSIS:
                    refs.append(f"{STEP_TO_OSIS[b]}.{int(c)}.{int(v)}")
                else:
                    unknown[b] += 1
        out[key] = refs
    if unknown:
        sys.exit(f"TIPNR book abbreviations not mapped: {dict(unknown)}")
    return out


def land(src):
    """Coastline rings inside LAND_BOX, clamped to it and thinned to about 5 km, as [lon, lat] pairs."""
    gj = json.loads((src / "naturalearth/geojson/ne_50m_land.geojson").read_text(encoding="utf-8"))
    x0, y0, x1, y1 = LAND_BOX
    rings = []
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = poly[0]
            xs, ys = [p[0] for p in ring], [p[1] for p in ring]
            if max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1:
                continue
            out = []
            for lon, lat in ring:
                p = [round(min(max(lon, x0), x1), 2), round(min(max(lat, y0), y1), 2)]
                if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) >= 0.05:
                    out.append(p)
            if len(out) >= 4:
                rings.append(out)
    return {"box": LAND_BOX, "rings": rings, "source": "Natural Earth 1:50m land (public domain)"}


def openbible_media(src):
    """OpenBible's own chosen photo for each ancient place: a Wikimedia Commons file with its credit."""
    out = {}
    for line in (src / "openbible/data/ancient.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        thumbs = [(d.get("media") or {}).get("thumbnail")] + [
            ((i.get("media") or {}).get("thumbnail")) for i in d.get("identifications", [])]
        for t in thumbs:
            if t and "commons.wikimedia.org/wiki/File:" in (t.get("credit_url") or ""):
                out[d["id"]] = {"file": t["credit_url"].split("/wiki/File:", 1)[1], "credit": t.get("credit", ""),
                                "page": t["credit_url"], "desc": re.sub(r"<[^>]+>", "", t.get("description", ""))}
                break
    return out


def ref_key(ref):
    b, c, v = ref.split(".")
    return OSIS.index(b), int(c), int(v)


def book_name(name):
    return {"SongofSolomon": "Song of Solomon"}.get(name, re.sub(r"^(\d)", r"\1 ", name))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "dist/acts-core.sqlite"))
    ap.add_argument("--sources", default=str(ROOT / "sources"))
    ap.add_argument("--out", default=str(ROOT / "dist/volume"))
    a = ap.parse_args()
    src, out = Path(a.sources), Path(a.out)
    q = sqlite3.connect(a.db)

    refs_of = tipnr_refs(src)
    photos = openbible_media(src)
    vtext = dict(q.execute("SELECT ref, text FROM verses WHERE translation='KJV'"))
    names = dict(q.execute("SELECT id, name FROM entities"))
    kinds = dict(q.execute("SELECT id, kind FROM entities"))

    places, need, missing = [], set(), Counter()
    for eid, name, brief, key in q.execute(
            "SELECT id, name, brief, tipnr_key FROM entities WHERE kind='place' AND id IN (SELECT entity_id FROM place_sites)"):
        verses = []
        for r in dict.fromkeys(refs_of.get(key, [])):
            if r in vtext:
                verses.append(r)
            else:
                missing[r.split(".")[0]] += 1
        verses.sort(key=ref_key)
        need.update(verses)
        sites = [[lat, lon, conf, label, ob] for lat, lon, conf, label, ob in q.execute(
            "SELECT lat, lon, confidence, label, openbible_id FROM place_sites WHERE entity_id=? ORDER BY rank", (eid,))]
        links = {s: {"id": v, "url": u} for s, v, u in q.execute(
            "SELECT scheme, value, url FROM place_links WHERE entity_id=?", (eid,))}
        stated = [[s, t, o, ref, quote, json.loads(at).get("leg") if at else None] for s, t, o, ref, quote, at in q.execute(
            "SELECT subject, type, object, ref, quote, attrs FROM edges WHERE subject=? OR object=? ORDER BY ref, seq", (eid, eid))]
        need.update(e[3] for e in stated)
        co = defaultdict(list)
        for other, ref in q.execute("""SELECT DISTINCT m2.entity_id, m1.ref FROM mentions m1 JOIN mentions m2
                                       ON m1.ref = m2.ref AND m2.entity_id != m1.entity_id WHERE m1.entity_id=?""", (eid,)):
            co[other].append(ref)
        alongside = sorted(([o, sorted(rs)] for o, rs in co.items() if o in kinds), key=lambda x: (-len(x[1]), names[x[0]]))[:24]
        need.update(r for _, rs in alongside for r in rs)
        places.append({"id": eid, "name": name, "brief": brief or "", "verses": verses, "sites": sites, "links": links,
                       "photo": photos.get(sites[0][4]) if sites else None, "stated": stated, "alongside": alongside})
    places.sort(key=lambda p: (-len(p["verses"]), p["name"]))

    books = [{"osis": o, "name": book_name(n), "t": t} for o, n, t in q.execute("SELECT osis, name, testament FROM books")]
    books.sort(key=lambda b: OSIS.index(b["osis"]))
    data = {
        "places": places,
        "verses": {r: vtext[r] for r in sorted(need)},
        "books": books,
        "sections": [[t, label, list(osis)] for t, label, osis in SECTIONS],
        "entities": {i: [names[i], kinds[i]] for p in places for i in
                     {x for e in p["stated"] for x in (e[0], e[2])} | {o for o, _ in p["alongside"]}},
        "sources": "Names and references: STEPBible TIPNR (CC BY 4.0). Places, Wikidata and Pleiades IDs, chosen photos: "
                   "OpenBible.info Bible Geocoding Data (CC BY 4.0). Text: KJV. Coastlines: Natural Earth (public domain).",
    }
    if out.exists():
        for p in out.iterdir():
            p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "land.json").write_text(json.dumps(land(src), separators=(",", ":")), encoding="utf-8")
    page = nav.inject((ROOT / "build/volume.html").read_text(encoding="utf-8"), "volume", core=a.db)
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    total = sum(len(p["verses"]) for p in places)
    note = f"; {sum(missing.values())} TIPNR refs not in the KJV verse list ({dict(missing)})" if missing else ""
    print(f"volume: {out / 'index.html'} ({len(places)} places, {total} place-verse links, {len(data['verses'])} verses{note})")


if __name__ == "__main__":
    main()
