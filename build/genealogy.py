"""Genealogies by pattern (docs/relations-plan.md, slice 5): `parent_of` edges from text with a fixed shape.

    python build/genealogy.py          # after build/build.py: reads dist/acts-core.sqlite, writes curation/patterns/

Two shapes:

  "X begat Y"                Matthew 1, Genesis 5 and 11, Ruth 4. Also "X begat Y, Z, and W", "X begat Y of M" (M, a
                             woman, is the mother: "Booz begat Obed of Ruth"), "X lived ... years, and [he] begat Y",
                             "X was ... years old, and begat Y", and the restatement "X lived after he begat Y" (only
                             where no earlier verse of the passage states the pair: Lamech and Noah in Genesis 5:30).
  "which was the son of X"   Luke 3:23-38, a chain: each name is the parent of the name before it. When the son is
                             named at the end of the verse before ("Heli," / "Which was the son of Matthat"), the row
                             records him as its antecedent, as a drafted pronoun row would.

What it leaves out, by rule (SKIPPED): "begat a son" and "begat sons and daughters" (no name), "his brethren" (no
entity), Luke 3:23's "being (as was supposed) the son of Joseph" (the text hedges it), and Luke 3:38's "the son of God"
(God is not a parent in the sense of `parent_of`). Matthew 1:16 "Mary, of whom was born Jesus" and Genesis 5:3/5:29
("begat a son ... called his name Seth/Noah") are other shapes; the script does not read them.

Names: an end becomes an entity id only through a mention at that exact place in the verse (the mentions table). The
script never guesses an id from a spelling, because one name is often several people (four Josephs in Luke 3).

  - both ends have a mention: the row goes to curation/patterns/<Book>.csv, which the build loads with the same checks
    as curation/drafts/ (both ends mentioned in the verse; basis `pattern`);
  - a row already in curation/edges.csv (Ruth 4) is left out: the hand row stands;
  - otherwise (the book's names are not indexed yet, or one name has no mention there) the row goes to
    curation/patterns/waiting.csv with the reason. The build does not read that file. Index the names, rebuild, and
    run this script again: the rows move into <Book>.csv by themselves.
"""
import csv, io, pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PASSAGES = [("Matt", 1, 1, 17), ("Luke", 3, 23, 38), ("Gen", 5, 1, 32), ("Gen", 11, 10, 32), ("Ruth", 4, 1, 22)]
NAME = r"[A-Z][a-z]+"
NOT_NAMES = {"And", "Now", "These", "The", "Which", "After", "Of", "Who"}
SKIPPED = {
    ("Luke.3.23", "Joseph"): "the text hedges it: being (as was supposed) the son of Joseph",
    ("Luke.3.38", "God"): "the son of God: God is not a parent in the sense of parent_of",
}
HEADER = "subject,type,object,ref,quote,basis,antecedent,reason"


def _names_at(text, i):
    """Names in a list starting at text[i:]: "Abram, Nahor, and Haran". -> ([(name, pos)], end). A name followed by
    " begat" (or " the king begat") starts the next clause and is not part of the list."""
    out, j = [], i
    while True:
        m = re.match(NAME, text[j:])
        if not m or m.group(0) in NOT_NAMES:
            break
        after = text[j + m.end():]
        if re.match(r" (?:the king )?begat\b", after):
            break
        out.append((m.group(0), j))
        j += m.end()
        sep = re.match(r",? and |, ", text[j:])
        if not sep or not re.match(NAME, text[j + sep.end():]):
            break
        j += sep.end()
    end = out[-1][1] + len(out[-1][0]) if out else i
    return out, end


def begat_links(ref, text):
    """Every "begat" in one verse -> [{parent, child, quote, form}], parent and child each (name, pos)."""
    links = []
    for m in re.finditer(r"\b(?:begat|had begotten)\b", text):
        before = text[:m.start()]
        restated = bool(re.search(r"after he (?:had )?$", before))
        direct = re.search(rf"({NAME})(?: the king)? $", before)
        if direct and direct.group(1) not in NOT_NAMES:
            subj = (direct.group(1), direct.start(1))
        else:
            # "Seth lived an hundred and five years, and begat Enos": the subject opens the clause
            start = max(before.rfind(";"), before.rfind(":")) + 1
            subj = None
            for n in re.finditer(NAME, before[start:]):
                if n.group(0) not in NOT_NAMES:
                    subj = (n.group(0), start + n.start())
                    break
            if subj is None:
                continue
        kids, end = _names_at(text, m.end() + 1)
        if not kids:
            continue  # "begat a son", "begat sons and daughters", "his brethren"
        mother = None
        mm = re.match(rf" of ({NAME})", text[end:])
        if mm and mm.group(1) not in NOT_NAMES:
            mother = (mm.group(1), end + mm.start(1))
            end = end + mm.end()
        quote = text[subj[1]:end]
        form = "restated" if restated else "begat"
        for kid in kids:
            links.append({"ref": ref, "parent": subj, "child": kid, "quote": quote, "qpos": subj[1], "form": form})
            if mother:
                links.append({"ref": ref, "parent": mother, "child": kid, "quote": quote, "qpos": subj[1],
                              "form": form})
    return links


def son_of_links(verses):
    """Luke 3's chain over [(ref, text)] in order -> links; the first child is the first name before the chain."""
    links, prev = [], None
    for ref, text in verses:
        for m in re.finditer(rf"(?:(?:[Ww]hich was|being \(as was supposed\)) )?the son of ({NAME})", text):
            name = (m.group(1), m.start(1))
            if prev is None:
                n = re.search(NAME + r"(?= himself)", text[:m.start()]) or None
                prev = (ref, (n.group(0), n.start())) if n else None
            if prev is not None:
                cref, child = prev
                if cref == ref:
                    links.append({"ref": ref, "parent": name, "child": child, "quote": text[child[1]:m.end()],
                                  "qpos": child[1], "form": "son_of"})
                else:
                    links.append({"ref": ref, "parent": name, "child": child, "child_ref": cref,
                                  "quote": text[m.start():m.end()], "qpos": m.start(), "form": "son_of"})
            prev = (ref, name)
    return links


def extract(verses):
    """[(ref, text)] of one passage, in order -> (links, skipped). Restated pairs already stated are dropped."""
    if any("the son of" in t for _, t in verses) and not any("begat" in t for _, t in verses):
        links = son_of_links(verses)
    else:
        links = [l for ref, t in verses for l in begat_links(ref, t)]
    out, skipped, seen = [], [], set()
    for l in links:
        pair = (l["parent"][0], l["child"][0])
        why = SKIPPED.get((l["ref"], l["parent"][0]))
        if why:
            skipped.append((l, why))
            continue
        if l["form"] == "restated" and pair in seen:
            continue
        seen.add(pair)
        out.append(l)
    return out, skipped


def resolve(links, mention_at, indexed_books):
    """-> (rows, waiting). mention_at: {(ref, pos, surface): entity_id}. A row is ready when both ends are mentions."""
    rows, waiting = [], []
    for l in links:
        ref = l["ref"]
        cref = l.get("child_ref", ref)
        pid = mention_at.get((ref, l["parent"][1], l["parent"][0]))
        cid = mention_at.get((cref, l["child"][1], l["child"][0]))
        book = ref.split(".")[0]
        base = {"ref": ref, "parent": l["parent"][0], "child": l["child"][0], "quote": l["quote"],
                "antecedent": f"{l['child'][0]}@{cref}" if cref != ref else ""}
        if pid and cid:
            rows.append(dict(base, subject=pid, object=cid, antecedent=f"{cid}@{cref}" if cref != ref else ""))
        elif book not in indexed_books:
            waiting.append(dict(base, why=f"{book} is not name-indexed yet"))
        else:
            missing = [f"{n} at {r}" for (n, _), r, got in ((l["parent"], ref, pid), (l["child"], cref, cid)) if not got]
            waiting.append(dict(base, why="no mention for " + " and ".join(missing)))
    return rows, waiting


def run(db, curated_keys):
    """-> ({book: [row]}, waiting rows, skipped). db: the built data file."""
    mention_at = {(r, p, s): e for e, r, p, s in db.execute("SELECT entity_id, ref, pos, surface FROM mentions")}
    indexed = {r.split(".")[0] for r, _, _ in mention_at}
    by_book, waiting, skipped = {}, [], []
    for book, ch, lo, hi in PASSAGES:
        verses = db.execute("SELECT ref, text FROM verses WHERE book=? AND chapter=? AND verse BETWEEN ? AND ? "
                            "ORDER BY verse", (book, ch, lo, hi)).fetchall()
        links, sk = extract(verses)
        skipped += sk
        rows, wait = resolve(links, mention_at, indexed)
        waiting += wait
        for r in rows:
            if (r["subject"], "parent_of", r["object"], r["ref"]) not in curated_keys:
                by_book.setdefault(book, []).append(r)
    return by_book, waiting, skipped


def _csv(header, rows, cols):
    buf = io.StringIO()
    buf.write("".join(f"# {h}\n" for h in header))
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
    return buf.getvalue()


def files(by_book, waiting):
    """-> {file name: text} for curation/patterns/."""
    out = {}
    for book, rows in by_book.items():
        out[f"{book}.csv"] = _csv(
            ["written by build/genealogy.py from the text's fixed shapes; do not edit by hand, run the script again",
             "prompt: none (a deterministic pattern, not a model)"],
            [dict(r, type="parent_of", basis="pattern",
                  reason=f"{r['parent']} is named as {r['child']}'s parent in the genealogy") for r in rows],
            HEADER.split(","))
    out["waiting.csv"] = _csv(
        ["written by build/genealogy.py: genealogy links whose names are not indexed yet; the build does not read this",
         "index the names, rebuild, and run the script again; the rows then move into <Book>.csv"],
        waiting, ["ref", "parent", "child", "quote", "antecedent", "why"])
    return out


def main():
    core = ROOT / "dist/acts-core.sqlite"
    if not core.exists():
        sys.exit("run build/build.py first: the script reads the names from dist/acts-core.sqlite")
    with open(ROOT / "curation/edges.csv", encoding="utf-8", newline="") as f:
        curated = {(r["subject"], r["type"], r["object"], r["ref"]) for r in csv.DictReader(f)}
    by_book, waiting, skipped = run(sqlite3.connect(core), curated)
    d = ROOT / "curation/patterns"
    d.mkdir(exist_ok=True)
    want = files(by_book, waiting)
    for f in d.glob("*.csv"):
        if f.name not in want:
            f.unlink()
    for name, text in want.items():
        (d / name).write_text(text, encoding="utf-8", newline="")
    n = sum(len(v) for v in by_book.values())
    print(f"genealogy: {n} parent_of rows ready, {len(waiting)} waiting for names, {len(skipped)} skipped by rule")


if __name__ == "__main__":
    main()
