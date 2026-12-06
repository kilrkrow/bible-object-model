"""The Hebrew layer of the Old Testament, from STEPBible TAHOT and TBESH (CC BY 4.0, Tyndale House Cambridge).

Called from layers.build on the open core database.

Tables written here
  hebrew_words    every word of the Hebrew OT as translators read it (Leningrad, following the Qere where it differs),
                  filed under the English (KJV) verse reference, with Strong's numbers and ETCBC morphology
  hebrew_senses   STEPBible's disambiguated Strong's numbers (dStrong) used by those words, from TBESH:
                  H0430G "God" (a name of H3068G) is a different row from H0430J "gods"
  lexicon         one row per plain Strong's number (H0430), language 'Hebrew', next to the Greek rows

Why a parallel table and not more rows in greek_words: a Hebrew word carries prefixes and suffixes ("and/ the/ earth"),
a Hebrew verse number that can differ from the English one (Gen 31:55 is Gen 32:1 in Hebrew), and a text type (Qere,
Ketiv, restored, LXX), and the Greek queries (lemma_usage, the reader's love lens) keep reading greek_words unchanged.
The lexicon is shared, because it is keyed by Strong's number and already says which language each row is.
"""
import re
from collections import Counter, defaultdict

# STEPBible's book abbreviations, in the order of bibleobj.books.BOOKS
TAHOT_BOOKS = ("Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam "
               "Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal").split()
WORD_LINE = re.compile(r"^([1-3A-Z][A-Za-z0-9]{2})\.(\d+)\.(\d+)(?:\((\d+)\.(\d+)\))?#(\d+)=(\S+)\t")
ROOT_TAG = re.compile(r"\{(H\d{4}[A-Za-z]?)\}")
EXPANDED = re.compile(r"\{(H\d{4}[A-Za-z]?)=([^=}]*)=([^}]*)\}")

SCHEMA = """
CREATE TABLE hebrew_words(ref TEXT, idx INT, heb_ref TEXT, heb_word INT, text_type TEXT, word TEXT, translit TEXT,
  strong TEXT, dstrong TEXT, parts TEXT, morph TEXT, english TEXT, PRIMARY KEY(ref, idx)) WITHOUT ROWID;
CREATE INDEX hebrew_strong ON hebrew_words(strong, dstrong);
CREATE TABLE hebrew_senses(dstrong TEXT PRIMARY KEY, strong TEXT, lemma TEXT, translit TEXT, gloss TEXT, relation TEXT,
  source TEXT);
"""


def tahot_files(src):
    return sorted((src / "stepbible-hebrew" / "Translators Amalgamated OT+NT").glob("TAHOT*.txt"))


def clean_word(heb):
    """'מִ/פְּנֵ֤י\\׀' -> 'מִפְּנֵ֤י': drop the morpheme slashes and the punctuation after a backslash (maqqef, sof pasuq,
    paseq). The pointing and accents are kept as STEPBible gives them (no Unicode normalisation: NFC reorders Hebrew
    marks)."""
    out, keep = [], True
    for piece in re.split(r"([/\\])", heb):
        if piece == "\\":
            keep = False
        elif piece == "/":
            keep = True
        elif keep:
            out.append(piece)
    return "".join(out)


def load_tahot(src, osis_books):
    """-> (words, skipped, expanded). words: {english ref: [word dict]} in source order; skipped: word lines with no
    Strong's number (a handful of empty Qere/Ketiv placeholders such as Ruth 3:12 #05, shown as '[ ]'); expanded:
    {dStrong: (lemma, gloss)} from TAHOT's own expanded tags, for the few numbers TBESH has no entry for."""
    book = dict(zip(TAHOT_BOOKS, osis_books))
    words, skipped, expanded = defaultdict(list), [], {}
    for f in tahot_files(src):
        for line in f.read_text(encoding="utf-8").splitlines():
            m = WORD_LINE.match(line)
            if not m:
                continue
            col = line.split("\t")
            b, c, v, hc, hv, n, ttype = m.groups()
            ref = f"{book[b]}.{int(c)}.{int(v)}"
            heb_ref = f"{book[b]}.{int(hc)}.{int(hv)}" if hc else ref
            root = ROOT_TAG.search(col[4])
            if not root:
                skipped.append(f"{heb_ref}#{n}")
                continue
            d = root.group(1)  # the first root; 37 words have two (Ps 106:1 "praise/ Yah"), and `parts` keeps both
            for x in EXPANDED.finditer(col[11] if len(col) > 11 else ""):
                expanded.setdefault(x.group(1), (x.group(2), re.sub(r"^:\s*", "", x.group(3).split("»")[0]).strip()))
            words[ref].append({"heb_ref": heb_ref, "heb_word": int(n), "type": ttype, "word": clean_word(col[1]),
                               "translit": col[2], "strong": d[:5], "dstrong": d, "parts": col[4], "morph": col[5],
                               "english": col[3]})
    return words, skipped, expanded


def load_tbesh(src):
    """-> {dStrong: entry}. TBESH column 1 is 'H0430G = a Name of', column 2 the related (unified) number."""
    out = {}
    f = next((src / "stepbible-hebrew" / "Lexicons").glob("TBESH*.txt"))
    for line in f.read_text(encoding="utf-8").splitlines():
        col = line.split("\t")
        if len(col) < 7 or not re.match(r"^H\d{4}[A-Za-z]?$", col[0]):
            continue
        d, _, rel = col[1].partition("=")
        d, rel = d.strip(), rel.strip()
        if not re.fullmatch(r"H\d{4}[A-Za-z]?", d) or d in out:
            continue
        out[d] = {"lemma": col[3], "translit": col[4], "gloss": col[6],
                  "relation": f"{rel} {col[2]}".strip() if rel else ""}
    return out


def all_tags(parts):
    return re.findall(r"H\d{4}[A-Za-z]?", parts)


def build(db, src, osis_books):
    """Load the Hebrew words, the senses they use and a lexicon row per plain Strong's number. Returns (problems, stats)."""
    db.executescript(SCHEMA)
    words, skipped, expanded = load_tahot(src, osis_books)
    senses = load_tbesh(src)
    # TAHOT uses a few numbers TBESH does not list (H0430J "gods", plain H0173 where TBESH has only H0173G-I):
    # take the lemma and gloss from TAHOT's own expanded tag, and say so in `source`
    for d, (lemma, gloss) in expanded.items():
        if d not in senses:
            senses[d] = {"lemma": lemma, "translit": "", "gloss": gloss, "relation": "", "source": "TAHOT"}
    order = {o: i for i, o in enumerate(osis_books)}

    def key(ref):
        b, c, v = ref.split(".")
        return order[b], int(c), int(v)

    used, root_use = set(), Counter()
    for ref in sorted(words, key=key):
        for i, w in enumerate(words[ref]):
            db.execute("INSERT INTO hebrew_words VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (ref, i, w["heb_ref"], w["heb_word"], w["type"], w["word"], w["translit"], w["strong"],
                        w["dstrong"], w["parts"], w["morph"], w["english"]))
            used.update(all_tags(w["parts"]))
            root_use[w["dstrong"]] += 1
    problems = [f"TAHOT tag {d} is in neither TBESH nor TAHOT's expanded tags" for d in sorted(used) if d not in senses]
    for d in sorted(used):
        s = senses.get(d)
        if s:
            db.execute("INSERT INTO hebrew_senses VALUES(?,?,?,?,?,?,?)",
                       (d, d[:5], s["lemma"], s["translit"], s["gloss"], s["relation"], s.get("source", "TBESH")))
    # one lexicon row per plain number: the sense the text uses most as a root (H0430 -> H0430G "God"), so a search
    # by Strong's number finds the Hebrew next to the Greek; the senses table keeps the rest
    by_base = defaultdict(list)
    for d in sorted(used):
        by_base[d[:5]].append(d)
    for base, ds in sorted(by_base.items()):
        best = max(ds, key=lambda d: (root_use[d], d == base, -ds.index(d)))
        s = senses.get(best)
        if s:
            db.execute("INSERT INTO lexicon VALUES(?,?,?,?,?,?)",
                       (base, "Hebrew", s["lemma"], s["translit"], s["gloss"], s.get("source", "TBESH")))
    stats = {"hebrew_words": sum(len(v) for v in words.values()), "hebrew_verses": len(words),
             "hebrew_skipped_no_strongs": len(skipped)}
    return problems, stats
