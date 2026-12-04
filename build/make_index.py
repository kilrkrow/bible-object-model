"""Write dist/index-acts.json: the people/places index of Acts as an annotation source for pgDoc.

    python build/make_index.py

pgDoc (programmatic-document-creation) joins this file to the KJV verse text by verse ref and character
position, to build a back-of-book index and anchor each entry at the exact word. The format is
`bibleobj-index/1`:

    schema       "bibleobj-index/1"
    source       dataHash (the hash the graph and reader show), translation, licence, attribution lines
    book         "Acts"
    entries      every entity named in the book, A to Z by label: id, kind, label, brief, and its mentions in
                 canonical Bible order, each {ref, pos, len, surface}
    edges        every typed relationship touching an entry, in canonical order (ref, start, id)
    edgeTypes    the open list of relationship types, A to Z by type

Positions are 0-based character offsets into `verses.text` (KJV): verses.text[pos:pos+len] == surface, and
verses.text[start:end] == quote. Built from the core file only (CC BY 4.0); the Theographic layer is not read.
Same data, same bytes.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bibleobj import Bible  # noqa: E402
from bibleobj.graph import ref_order  # noqa: E402

CORE = ROOT / "dist/acts-core.sqlite"
SCHEMA = "bibleobj-index/1"
ATTRIBUTION = [  # as in ATTRIBUTION.md (the test checks they still appear there)
    "King James Version text: public domain (Crown rights apply in the UK).",
    "Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table.",
]


def index_data(book="Acts", db_path=CORE):
    b = Bible.open(db_path, use_layer=False)  # core only
    q = b._q
    rows = q("SELECT m.entity_id, m.ref, m.pos, m.surface, e.kind, e.label, e.brief "
             "FROM mentions m JOIN entities e ON e.id = m.entity_id WHERE m.ref LIKE ? AND e.kind != 'unnamed'", book + ".%")
    # an index of names: unnamed people (a descriptive phrase, not a name) and drafted edges (not yet reviewed) stay out
    entries = {}
    for r in rows:
        e = entries.setdefault(r["entity_id"], {"id": r["entity_id"], "kind": r["kind"], "label": r["label"],
                                                "brief": r["brief"] or "", "mentions": []})
        e["mentions"].append({"ref": r["ref"], "pos": r["pos"], "len": len(r["surface"]), "surface": r["surface"]})
    for e in entries.values():
        e["mentions"].sort(key=lambda m: (ref_order(m["ref"]), m["pos"]))
    ordered = sorted(entries.values(), key=lambda e: (e["label"].lower(), e["id"]))

    edges = [e for e in q('SELECT id, subject, type, object, ref, start, "end" AS "end", quote, basis FROM edges WHERE tier != ?', 'drafted')
             if e["subject"] in entries or e["object"] in entries]
    edges.sort(key=lambda e: (ref_order(e["ref"]), e["start"], e["id"]))
    types = q("SELECT type, inverse, accessor, inverse_accessor, category, description FROM edge_types ORDER BY type")
    return {
        "schema": SCHEMA,
        "source": {"dataHash": b.info().get("content_sha256", ""), "translation": "KJV", "licence": "CC BY 4.0",
                   "attribution": ATTRIBUTION},
        "book": book,
        "entries": ordered,
        "edges": edges,
        "edgeTypes": [{k: t[k] or "" for k in ("type", "inverse", "accessor", "inverse_accessor", "category", "description")}
                      for t in types],
    }


def render(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def main(book="Acts", out=ROOT / "dist"):
    data = index_data(book)
    path = out / f"index-{book.lower()}.json"
    path.write_text(render(data), encoding="utf-8", newline="\n")
    n = sum(len(e["mentions"]) for e in data["entries"])
    print(f"index: {path} ({len(data['entries'])} entries, {n} mentions, {len(data['edges'])} edges)")


if __name__ == "__main__":
    main()
