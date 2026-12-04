"""Gate 3 helper: find every capitalised name in the KJV text of the indexed books (Acts, Ruth and the four Gospels) and check it has an id.

A token counts as a name candidate when it is capitalised and its lower-case form never
occurs anywhere in the indexed books (so sentence-initial 'And', 'Then' drop out by themselves).
Divine titles and ordinary words that only happen to start a sentence are listed in
NOT_NAMES with the reason. A candidate is covered when a mention in that same verse
has a surface form containing it.
"""
import re, sqlite3, sys, collections

NOT_NAMES = {
    # divine titles: modelled later as the Godhead, not as Acts people
    "God": "divine title", "God’s": "divine title", "Godhead": "divine title", "Ghost": "divine title (Holy Ghost)",
    "Saviour": "title of Jesus", "Prince": "title of Jesus (Prince of life)", "Highest": "divine title",
    # ordinary words that only ever occur capitalised at the start of a sentence
    **{w: "sentence-initial word" for w in "Beware Canst Commanding Especially Fare Gird Howbeit Nevertheless "
       "Notwithstanding Opening Refrain Revilest Separate Sorrowing Testifying Understandest Whereupon Whiles "
       "Surely Intreat Hearest Ho "
       "Stretch Whoso Making Thefts Yes Defraud Render Although Answerest Hail Ah Amen "
       "Hallowed Wherewithal Sufficient Exact Launch Increase Occupy Settle Certainly Murmur".split()},
    "Comforter": "a title of the Holy Spirit (John 14:16; 14:26; 15:26; 16:7); divine names and titles are left to a layer of their own",
    # Aramaic words of Jesus, translated in the same verse (Mark 5:41; 7:34)
    "Talitha": "Aramaic word ('Talitha cumi ... Damsel, I say unto thee, arise')",
    "Ephphatha": "Aramaic word ('Ephphatha, that is, Be opened')",
    "Christs": "the title in the plural ('false Christs', Mark 13:22), not a person",
}
# A word that is a name elsewhere but not in one verse: (ref, word) -> why
NOT_NAMES_AT = {
    ("Mark.13.6", "Christ"): "the title as false claimants use it ('saying, I am Christ'), not Jesus",
    ("Mark.13.21", "Christ"): "the title as false claimants use it ('Lo, here is Christ'), not Jesus",
    ("Matt.24.5", "Christ"): "the title as false claimants use it ('saying, I am Christ'), not Jesus",
    ("Matt.24.23", "Christ"): "the title as false claimants use it ('Lo, here is Christ, or there'), not Jesus",
    ("Luke.21.8", "Christ"): "the title as false claimants use it ('saying, I am Christ'), not Jesus",
}


def scan(db_path):
    db = sqlite3.connect(db_path)
    # every book whose names are indexed (those with mentions); the lower-case test runs over all of their text
    books = sorted({r.split(".")[0] for (r,) in db.execute("SELECT DISTINCT ref FROM mentions")})
    verses = db.execute(f"SELECT ref, text FROM verses WHERE translation='KJV' AND book IN ({','.join('?' * len(books))}) "
                        "ORDER BY book, chapter, verse", books).fetchall()
    alltext = " ".join(t for _, t in verses)
    lower = set(re.findall(r"\b[a-z]+\b", alltext))
    surf = collections.defaultdict(list)
    for eid, ref, s in db.execute("SELECT entity_id, ref, surface FROM mentions WHERE surface IS NOT NULL"):
        surf[ref].append((eid, s))
    found, covered, uncovered = 0, 0, []
    for ref, text in verses:
        for m in re.finditer(r"\b[A-Z][a-z]+(?:[’'][a-z]+)?\b", text):
            w = m.group(0)
            base = re.sub(r"[’']s$", "", w)
            if w.lower() in lower or base.lower() in lower or w in NOT_NAMES or base in NOT_NAMES                     or (ref, w) in NOT_NAMES_AT:
                continue
            found += 1
            if any(base in s or w in s for _, s in surf[ref]):
                covered += 1
            else:
                uncovered.append((ref, w))
    return found, covered, uncovered


if __name__ == "__main__":
    f, c, u = scan(sys.argv[1] if len(sys.argv) > 1 else "dist/acts-core.sqlite")
    print(f"name tokens: {f}, covered: {c} ({100*c/f:.2f}%), uncovered: {len(u)}")
    for r, w in u:
        print("  ", r, w)
