"""The names of God, where the KJV itself shows them (issue #22, first part).

    python build/divine_names.py    # after a build: writes reports/divine-names.md

The catalogue is `curation/divine_names.csv`. Occurrences are tagged across the whole Bible only where the printed KJV
marks the name, so no judgement is needed:

- capitals: LORD and GOD stand for YHWH (the translators' convention), with the exceptions in
  `curation/divine_name_exceptions.csv`, each with its reason;
- transliterations: JEHOVAH, JAH, Jehovah-jireh, Jehovah-nissi, Jehovah-shalom, El-elohe-Israel, Abba, Eloi and Eli
  (the cry from the cross only);
- phrases: "LORD of hosts", "THE LORD OUR RIGHTEOUSNESS", and "I AM" at the bush (Exodus 3:14).

The capitals are read from the open-bibles OSIS edition, which keeps the printed capitals; the text this project
displays (aruljohn's JSON) gets some wrong ("LORD God" for "Lord GOD" in Genesis 15:2). Each occurrence is mapped onto
the same word of the displayed text, so `text[pos:pos+len] == surface` holds, and `printed` keeps the OSIS form.
Elohim, Adonai, Shaddai, Elyon and the Greek names are in the catalogue only: they sit under words the KJV also uses
for other things, and need the Hebrew and Greek layers to tag.
"""
import difflib, pathlib, re, sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
import drafts  # noqa: E402
from redletter import parse_osis  # noqa: E402
from bibleobj.books import BOOKS  # noqa: E402

SCHEMA = """
CREATE TABLE divine_names(id TEXT PRIMARY KEY, name TEXT NOT NULL, original TEXT, language TEXT, strong TEXT,
  meaning TEXT, kjv_forms TEXT, tagged INT NOT NULL, note TEXT);
CREATE TABLE divine_name_mentions(name_id TEXT NOT NULL, ref TEXT NOT NULL, pos INT NOT NULL, len INT NOT NULL,
  surface TEXT NOT NULL, printed TEXT NOT NULL, basis TEXT NOT NULL, note TEXT, PRIMARY KEY(name_id, ref, pos));
"""
WORD = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")  # the printed KJV hyphenates Jehovah-jireh; the displayed text does not
NT = {o for _, o in BOOKS[39:]}

# single printed words -> name id (case-sensitive: the capitals are the evidence)
LITERAL = {"JEHOVAH": "yhwh", "JAH": "yah", "Jehovah-jireh": "yhwh-jireh", "Jehovah-nissi": "yhwh-nissi",
           "Jehovah-shalom": "yhwh-shalom", "El-elohe-Israel": "el-elohe-israel", "Abba": "abba"}
ONLY_AT = {"Eloi": ("eloi", {"Mark.15.34"}), "Eli": ("eloi", {"Matt.27.46"})}  # Eli is also the priest's name
CAPITALS = {"LORD", "GOD"}
PHRASES = [  # (printed words, name id, refs it is limited to or None)
    (["LORD", "of", "hosts"], "yhwh-tsebaoth", None),
    (["THE", "LORD", "OUR", "RIGHTEOUSNESS"], "yhwh-tsidkenu", None),
    (["The", "LORD", "our", "righteousness"], "yhwh-tsidkenu", None),
    (["I", "AM", "THAT", "I", "AM"], "ehyeh", {"Exod.3.14"}),
    (["I", "AM"], "ehyeh", {"Exod.3.14"}),
]


def read(root):
    _, names = drafts.read_commented_csv(root / "curation/divine_names.csv")
    _, exc = drafts.read_commented_csv(root / "curation/divine_name_exceptions.csv")
    return names, {(r["ref"], r["word"], int(r["nth"])): (r["name"], r["reason"]) for r in exc}


def find(words, ref, exceptions):
    """Tag one verse's printed words. -> [(first word index, last word index, name id, basis, note)]."""
    out, seen = [], Counter()
    w = [t for _, _, t in words]
    taken = set()
    for pat, nid, only in PHRASES:
        if only is not None and ref not in only:
            continue
        for i in range(len(w) - len(pat) + 1):
            if w[i:i + len(pat)] == pat and not taken & set(range(i, i + len(pat))):
                out.append((i, i + len(pat) - 1, nid, "kjv phrase", ""))
                if nid == "ehyeh":
                    taken |= set(range(i, i + len(pat)))
    for i, t in enumerate(w):
        if i in taken:
            continue
        if t in CAPITALS:
            seen[t] += 1
            hit = exceptions.get((ref, t, seen[t]))
            if hit is not None:
                if hit[0]:
                    out.append((i, i, hit[0], "kjv capitals, by exception", hit[1]))
                continue
            nt = ref.split(".")[0] in NT
            out.append((i, i, "yhwh", "kjv capitals",
                        "a New Testament quotation of the Old; the Greek here is kyrios" if nt else ""))
        elif t in LITERAL:
            out.append((i, i, LITERAL[t], "kjv transliteration", ""))
        elif t in ONLY_AT and ref in ONLY_AT[t][1]:
            out.append((i, i, ONLY_AT[t][0], "kjv transliteration", ""))
    return out


def word_map(a, b):
    """Index map from word list a to word list b (case-insensitive), over the blocks the two share."""
    key = lambda x: x.lower().replace("-", "")  # noqa: E731
    sm = difflib.SequenceMatcher(None, [key(x) for x in a], [key(x) for x in b], autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = blk.b + k
    return m


def build(db, src, root=ROOT):
    """Fill divine_names and divine_name_mentions. -> (problems, stats)."""
    db.executescript(SCHEMA)
    names, exceptions = read(root)
    ids = {r["id"] for r in names}
    problems = [f"divine name exception {k}: unknown name {v[0]!r}" for k, v in exceptions.items()
                if v[0] and v[0] not in ids]
    for r in names:
        db.execute("INSERT INTO divine_names VALUES(?,?,?,?,?,?,?,?,?)",
                   (r["id"], r["name"], r["original"], r["language"], r["strong"], r["meaning"], r["kjv_forms"],
                    1 if r["tags"].strip() == "yes" else 0, r["note"]))
    tagged = {r["id"] for r in names if r["tags"].strip() == "yes"}
    for nid in set(LITERAL.values()) | {"yhwh", "yah", "yhwh-tsebaoth", "yhwh-tsidkenu", "ehyeh", "eloi"}:
        if nid not in tagged:
            problems.append(f"divine name {nid} is tagged by the build but not marked tags=yes in the catalogue")
    text = dict(db.execute("SELECT ref, text FROM verses WHERE translation='KJV'"))
    osis = parse_osis(src / "kjv-redletter" / "eng-kjv.osis.xml", {o for _, o in BOOKS})
    stats, used_exc, unmapped, differ = Counter(), set(), [], []
    for ref, (otext, _) in osis.items():
        if ref not in text:
            continue
        ow = [(m.start(), m.end(), m.group()) for m in WORD.finditer(otext)]
        hits = find(ow, ref, exceptions)
        used_exc |= {k for k in exceptions if k[0] == ref and k[1] in {t for _, _, t in ow}}
        if not hits:
            continue
        vw = [(m.start(), m.end(), m.group()) for m in WORD.finditer(text[ref])]
        wm = word_map([t for _, _, t in ow], [t for _, _, t in vw])
        for a, b, nid, basis, note in hits:
            if a not in wm or b not in wm:
                unmapped.append((ref, ow[a][2]))
                continue
            pos, end = vw[wm[a]][0], vw[wm[b]][1]
            surface, printed = text[ref][pos:end], otext[ow[a][0]:ow[b][1]]
            if surface != printed:
                differ.append((ref, printed, surface))
                note = "; ".join(x for x in (note, f"the displayed text prints {surface!r}") if x)
            db.execute("INSERT OR IGNORE INTO divine_name_mentions VALUES(?,?,?,?,?,?,?,?)",
                       (nid, ref, pos, end - pos, surface, printed, basis, note))
            stats[nid] += 1
    for k in sorted(set(exceptions) - used_exc):
        problems.append(f"divine name exception {k} matched no verse")
    if unmapped:
        problems.append(f"{len(unmapped)} divine-name words could not be placed in the displayed text, e.g. {unmapped[:3]}")
    return problems, {"divine_names": dict(sorted(stats.items())), "divine_names_printed_differs": len(differ)}


def report(db_path=ROOT / "dist/acts-core.sqlite", out=ROOT / "reports/divine-names.md"):
    import sqlite3
    db = sqlite3.connect(db_path)
    rows = db.execute("""SELECT n.id, n.name, n.strong, n.kjv_forms, n.tagged, count(m.ref)
                         FROM divine_names n LEFT JOIN divine_name_mentions m ON m.name_id = n.id
                         GROUP BY n.id ORDER BY count(m.ref) DESC, n.id""").fetchall()
    order = {o: i for i, (_, o) in enumerate(BOOKS)}

    def canon(r):
        b, c, v = r.split(".")
        return order[b], int(c), int(v)
    differ = sorted(db.execute("SELECT ref, printed, surface FROM divine_name_mentions WHERE printed != surface"),
                    key=lambda x: canon(x[0]))
    tagged_at = set(db.execute("SELECT ref, pos FROM divine_name_mentions"))
    extra = sorted(((ref, m.group()) for ref, t in db.execute("SELECT ref, text FROM verses WHERE translation='KJV'")
                    for m in re.finditer(r"\b(?:LORD|GOD)\b", t) if (ref, m.start()) not in tagged_at),
                   key=lambda x: canon(x[0]))  # capitals in the displayed text that the printed KJV does not have
    lines = ["# The names of God in the KJV", "",
             "Written by `python build/divine_names.py` after a build. Occurrences are tagged only where the printed "
             "KJV shows the name (its capitals, its transliterations and a few phrases); see the module's docstring.",
             "", "| Name | Strong's | KJV forms | Tagged | Occurrences |", "|---|---|---|---|---|"]
    for nid, name, strong, forms, tagged, n in rows:
        forms = forms.replace(" | ", ", ")
        lines.append(f"| {name} (`{nid}`) | {strong} | {forms} | {'yes' if tagged else 'catalogue only'} | {n} |")
    by = Counter((p, s) for _, p, s in differ)
    lines += ["", f"## Where the displayed text and the printed KJV differ ({len(differ)})", "",
              "The capitals come from the OSIS edition; the displayed text (aruljohn's JSON) prints these differently. "
              "The tag follows the printed KJV.", "", "| Printed | Displayed | Times | First |", "|---|---|---|---|"]
    first = {}
    for ref, p, s in differ:
        first.setdefault((p, s), ref)
    for (p, s), n in by.most_common():
        lines.append(f"| {p} | {s} | {n} | {first[(p, s)]} |")
    lines += ["", f"## Capitals in the displayed text that the printed KJV does not have ({len(extra)})", "",
              "Not tagged: the printed KJV has \"Lord\" or \"God\" at these places, or the word is an excepted "
              "inscription. First few: " + ", ".join(f"{r} ({w})" for r, w in extra[:12]) + "."]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")  # the same bytes on every platform
    print(f"wrote {out}")


if __name__ == "__main__":
    report()
