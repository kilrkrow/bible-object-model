"""Unnamed people, parallel accounts and drafted edges: the checks the build runs on them.

Three curation inputs, each held to the same rules as `curation/edges.csv`:

  curation/unnamed.csv      people the text describes but does not name ("a certain man lame from his mother's womb").
                            One id per account, never renamed: a short description plus the verse that introduces the
                            person in that account (`lame-man-acts-3-2`). Each row is one mention: the exact phrase at
                            its verse. The first row of an id (in Bible order) must be the verse its id names.
  curation/parallels.csv    `same_as` links between two unnamed ids from different accounts, each side with its own
                            verse and quote, and a reason. A claim, not a merge: both ids stay.
  curation/drafts/*.csv     edges proposed by a model, one file per book, never mixed into edges.csv. They ship with
                            basis `drafted` or `drafted+pronoun` and are hidden by default in the graph and the reader.
                            curation/drafts/rejected.csv lists drafts a person turned down, so they are not proposed again.

Every function here is pure (rows in, rows and problems out), so the tests can feed it bad rows directly.
"""
import csv, io, re

DRAFT_BASES = ("drafted", "drafted+pronoun")
PATTERN_BASIS = "pattern"
PRONOUNS = {"he", "him", "his", "himself", "she", "her", "hers", "herself", "they", "them", "their", "theirs",
            "themselves", "it", "its", "thee", "thou", "thy", "ye", "you", "your", "i", "me", "my", "we", "us", "our"}
WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")


def tier(basis):
    """Which of the three tiers an edge's basis puts it in: curated, pattern or drafted."""
    b = (basis or "").strip()
    if b in DRAFT_BASES:
        return "drafted"
    if b == PATTERN_BASIS:
        return "pattern"
    return "curated"


def read_commented_csv(path):
    """A CSV whose leading lines may be `#` comments (a draft file records its model and prompt version there)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    header = [ln[1:].strip() for ln in lines if ln.startswith("#")]
    body = "\n".join(ln for ln in lines if not ln.startswith("#"))
    rows = [r for r in csv.DictReader(io.StringIO(body)) if any((v or "").strip() for v in r.values())]
    return header, rows


def ref_parts(ref):
    b, c, v = ref.split(".")
    return b, int(c), int(v)


# ----------------------------------------------------------------------- unnamed
def unnamed_entities(rows, vtext, order, indexed_books):
    """-> (entities {id: {...}}, mentions [(id, ref, pos, surface)], problems).

    vtext: {ref: text} of the indexed books. order: {ref: n} in Bible order.
    """
    problems, ents, mentions = [], {}, []
    by_id = {}
    for i, r in enumerate(rows, 2):
        eid, ref, phrase = r["id"].strip(), r["ref"].strip(), r["phrase"]
        where = f"unnamed.csv line {i} ({eid})"
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", eid):
            problems.append(f"{where}: id must be lowercase words joined by hyphens")
            continue
        if ref not in vtext:
            book = ref.split(".")[0]
            problems.append(f"{where}: {ref} is not a verse of an indexed book"
                            + ("" if book in indexed_books else f" ({book} is not in INDEXED_BOOKS)"))
            continue
        occ = int(r.get("occurrence") or 1)
        hits = [m.start() for m in re.finditer(re.escape(phrase), vtext[ref])]
        if not phrase or len(hits) < occ:
            problems.append(f"{where}: phrase {phrase!r} is not in {ref}" + (f" {occ} times" if occ > 1 else ""))
            continue
        by_id.setdefault(eid, []).append((order[ref], ref, hits[occ - 1], phrase, r))
    for eid, ms in sorted(by_id.items()):
        ms.sort()
        first = ms[0]
        b, c, v = ref_parts(first[1])
        if not eid.endswith(f"-{b.lower()}-{c}-{v}"):
            problems.append(f"unnamed {eid}: the id must end with the verse that introduces the person, "
                            f"-{b.lower()}-{c}-{v} (its first row in Bible order is {first[1]})")
        head = first[4]
        label = (head.get("label") or "").strip()
        if not label:
            problems.append(f"unnamed {eid}: its first row needs a label (a lowercase description from the text)")
        elif label[0].isupper() and not re.match(r"[A-Z][a-z]+['’]s ", label):
            problems.append(f"unnamed {eid}: label {label!r} must be a lowercase description, never an invented name")
        ents[eid] = {"id": eid, "label": label, "brief": (head.get("brief") or "").strip(), "book": b}
        for _, ref, pos, phrase, _ in ms:
            mentions.append((eid, ref, pos, phrase))
    return ents, mentions, problems


def overlapping(mentions, others):
    """Mentions (id, ref, pos, surface) that share a character with any in `others` (same shape)."""
    by_ref = {}
    for eid, ref, pos, s in others:
        by_ref.setdefault(ref, []).append((pos, pos + len(s), eid))
    out = []
    for eid, ref, pos, s in mentions:
        for a, b, other in by_ref.get(ref, []):
            if a < pos + len(s) and pos < b:
                out.append((eid, ref, s, other))
    return out


# ------------------------------------------------------------- edge-row checks
def check_ends(s, o, ref, mset):
    """Both ends must be mentioned in the verse the edge rests on."""
    return [f"{k} has no mention at {ref}" for k in (s, o) if (k, ref) not in mset]


def check_draft_rows(rows, fname, vtext, ents, types, mset, prev_ref, rejected=(), curated=(), bases=DRAFT_BASES,
                     folder="drafts"):
    """Check the rows of one curation/drafts/<Book>.csv file (or, with bases=(PATTERN_BASIS,) and folder="patterns",
    one curation/patterns/<Book>.csv file a script wrote: the same format and checks).

    -> (edges, problems), each edge a dict ready for layers.add_edge. Rules (docs/relations-plan.md):
      - basis is `drafted` or `drafted+pronoun`; the type is in edge_types.csv; both ids exist;
      - the quote is in its verse (the build records its span);
      - `drafted`: both ends are mentioned in that verse;
      - `drafted+pronoun`: `antecedent` is `<id>@<ref>`; that id is one end and is mentioned at that ref, which is the
        same verse or the one before; the other end is mentioned in the verse; the quote holds a pronoun;
      - `pattern`: both ends are mentioned in the verse, or, with an `antecedent`, as for `drafted+pronoun` but with no
        pronoun needed (Luke 3: "Which was the son of Matthat" names the son at the end of the verse before);
      - a draft is not also a curated edge, and not one a person already rejected.
    """
    problems, edges = [], []
    rejected = {tuple(k) for k in rejected}
    curated = {tuple(k) for k in curated}
    for i, r in enumerate(rows, 2):
        s, t, o, ref = (r.get(k, "").strip() for k in ("subject", "type", "object", "ref"))
        quote, basis = r.get("quote", ""), (r.get("basis") or "").strip()
        where = f"{folder}/{fname} line {i} ({s} {t} {o} {ref})"
        bad = []
        if basis not in bases:
            bad.append(f"basis must be one of {', '.join(bases)}, not {basis!r}")
        if t not in types:
            bad.append(f"type {t!r} is not in curation/edge_types.csv")
        bad += [f"unknown id {k!r}" for k in (s, o) if k not in ents]
        text = vtext.get(ref)
        if text is None:
            bad.append(f"{ref} is not a verse of an indexed book (index its names first)")
        elif not quote or quote not in text:
            bad.append(f"quote not in {ref}: {quote!r}")
        attrs = {}
        ant = (r.get("antecedent") or "").strip()
        if text is not None and basis in bases:
            if basis == "drafted" or (basis == PATTERN_BASIS and not ant):
                bad += check_ends(s, o, ref, mset)
            elif basis in ("drafted+pronoun", PATTERN_BASIS):
                m = re.fullmatch(r"([a-z0-9-]+)@(\S+)", ant)
                if not m:
                    bad.append(f"antecedent must be <id>@<ref>, not {ant!r}")
                else:
                    aid, aref = m.groups()
                    if aid not in (s, o):
                        bad.append(f"antecedent {aid} is neither end of the edge")
                    elif aref not in (ref, prev_ref(ref)):
                        bad.append(f"antecedent {aref} is not this verse or the one before")
                    elif (aid, aref) not in mset:
                        bad.append(f"antecedent {aid} has no mention at {aref}")
                    else:
                        other = o if aid == s else s
                        bad += check_ends(other, other, ref, mset)[:1]
                        if basis == "drafted+pronoun" and not {w.lower() for w in WORD_RE.findall(quote)} & PRONOUNS:
                            bad.append("basis drafted+pronoun but the quote has no pronoun")
                        attrs = {"antecedent": ant}
        if (s, t, o, ref) in curated:
            bad.append(f"already in curation/edges.csv; remove the {folder} row when promoting it")
        if (s, t, o, ref) in rejected:
            bad.append("listed in curation/drafts/rejected.csv")
        if bad:
            problems += [f"{where}: {b}" for b in bad]
            continue
        edges.append({"subject": s, "type": t, "object": o, "ref": ref, "quote": quote, "basis": basis,
                      "source": f"{folder}/{fname}", "note": (r.get("reason") or "").strip(), "attrs": attrs or None})
    return edges, problems


def check_parallels(rows, vtext, all_text, kinds, mset):
    """curation/parallels.csv -> (edges, problems). Each row links two unnamed ids from different accounts.

    vtext: text of indexed verses (mentions live there); all_text: every KJV verse (a quote is checked against it).
    """
    problems, edges = [], []
    for i, r in enumerate(rows, 2):
        a, b = r["a"].strip(), r["b"].strip()
        where = f"parallels.csv line {i} ({a} same_as {b})"
        bad = []
        for k in (a, b):
            if kinds.get(k) != "unnamed":
                bad.append(f"{k} is not an unnamed entity (link named people by their one id instead)")
        if a == b:
            bad.append("an id cannot be the same as itself")
        for k, ref, q in ((a, r["ref_a"].strip(), r["quote_a"]), (b, r["ref_b"].strip(), r["quote_b"])):
            if not q or q not in all_text.get(ref, ""):
                bad.append(f"quote not in {ref}: {q!r}")
            elif (k, ref) not in mset:
                bad.append(f"{k} has no mention at {ref}")
        if not (r.get("reason") or "").strip():
            bad.append("needs a reason")
        if bad:
            problems += [f"{where}: {x}" for x in bad]
            continue
        other = all_text[r["ref_b"].strip()]
        j = other.find(r["quote_b"])
        edges.append({"subject": a, "type": "same_as", "object": b, "ref": r["ref_a"].strip(), "quote": r["quote_a"],
                      "basis": "parallel accounts, linked by hand", "source": "curation/parallels.csv",
                      "note": r["reason"].strip(),
                      "attrs": {"other_ref": r["ref_b"].strip(), "other_quote": r["quote_b"],
                                "other_start": j, "other_end": j + len(r["quote_b"])}})
    return edges, problems


# ----------------------------------------------------------------------- renamed
def check_renamed(rows, vtext, mentions):
    """curation/renamed.csv -> (edges, problems). A person given another name in a verse (issue #23): Naomi asks to be
    called Mara (Ruth 1:20). The edge runs from the person to the same person, type `renamed`, attrs {from, to}.

    vtext: text of indexed verses. mentions: [(id, ref, pos, surface)]. Rules: the verse is in an indexed book; the quote
    is in it and holds the new name; both names are mentions of this id in the verse (so the name index agrees that
    they are one person), and the new name's mention lies inside the quote.
    """
    at = {}
    for eid, ref, pos, s in mentions:
        at.setdefault((eid, ref), []).append((pos, s))
    problems, edges = [], []
    for i, r in enumerate(rows, 2):
        eid, old, new, ref, quote = (r.get(k, "").strip() for k in ("id", "old", "new", "ref", "quote"))
        where = f"renamed.csv line {i} ({eid} {old} -> {new} {ref})"
        text = vtext.get(ref)
        bad = []
        if text is None:
            bad.append(f"{ref} is not a verse of an indexed book (index its names first)")
        elif not quote or quote not in text:
            bad.append(f"quote not in {ref}: {quote!r}")
        else:
            q0 = text.find(quote)
            ms = at.get((eid, ref), [])
            for name in (old, new):
                if not any(s == name for _, s in ms):
                    bad.append(f"{name!r} is not a mention of {eid} at {ref}")
            if new and not any(s == new and q0 <= p and p + len(s) <= q0 + len(quote) for p, s in ms):
                bad.append(f"the quote must hold the new name {new!r}")
            if old == new:
                bad.append("the old and new names are the same")
        if bad:
            problems += [f"{where}: {b}" for b in bad]
            continue
        edges.append({"subject": eid, "type": "renamed", "object": eid, "ref": ref, "quote": quote,
                      "basis": "stated in the verse", "source": "curation/renamed.csv",
                      "note": (r.get("note") or "").strip(), "attrs": {"from": old, "to": new}})
    return edges, problems
