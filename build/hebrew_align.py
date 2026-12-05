"""KJV-to-Hebrew alignment for the names and titles of God in the OT (machine-drafted).

Called from layers.build after the Hebrew words are loaded. Writes `hebrew_alignments`.

The English side is every KJV word the translators used for a divine name: LORD, GOD, God, Lord, Almighty, JEHOVAH,
JAH, "most High" (as one unit), and "hosts" in "LORD of hosts". The Hebrew side is every word of the same verse whose
root is one of the names, titles or words the KJV translates that way (YHWH, Yah, Elohim, El, Eloah, the Aramaic
Elah, Adonai, adon, Shaddai, Elyon, Tsebaoth, the Aramaic mare). Which English word goes with which Hebrew word is
learned, not written down: IBM Model 1 (normalised per English form) over those pairs in every OT verse, with the same word-order prior and the same
8x hint where STEPBible's gloss for the Hebrew is the KJV word as the Greek layer (layers.align), plus a hint where
the KJV word spells the lemma (JEHOVAH for ye.ho.vah), so "the LORD God" in Gen 2:4 links LORD to YHWH and God to Elohim because of what the two
words do across the whole OT and where each sits in the verse. A KJV word with no likely Hebrew word under it ("God
forbid", "God save the king") is left without a link.
"""
import math, re
from collections import defaultdict

WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
FORMS = {"LORD", "GOD", "God", "Lord", "Almighty", "JEHOVAH", "JAH"}
# roots the KJV renders with those words, by plain Strong's number
CANDIDATES = {
    "H3068": "YHWH", "H3069": "YHWH (pointed as Elohim, after Adonai)", "H3050": "Yah", "H0430": "Elohim",
    "H0410": "El", "H0433": "Eloah", "H0426": "Elah (Aramaic)", "H0136": "Adonai", "H0113": "adon",
    "H7706": "Shaddai", "H5945": "Elyon", "H5943": "Illay (Aramaic, Most High)", "H5946": "Elyon (Aramaic)",
    "H6635": "Tsebaoth", "H4756": "mare (Aramaic, lord)",
}
NULL = "(none)"
# KJV idioms where "God" stands for no Hebrew word: "God forbid" (chalilah, "far be it"), "would God" (mi yitten,
# "who will give"), "God save the king" (yechi ha-melekh, "let the king live"). They stay units, never linked.
IDIOM = re.compile(r"\bGod forbid\b|\b[Ww]ould God\b|\bGod save\b")
SCHEMA = """
CREATE TABLE hebrew_alignments(ref TEXT, token_idx INT, start INT, "end" INT, kjv TEXT, hebrew_idx INT, strong TEXT,
  dstrong TEXT, name_strong TEXT, score REAL, method TEXT, basis TEXT, PRIMARY KEY(ref, token_idx));
CREATE INDEX hebrew_al_strong ON hebrew_alignments(name_strong);
"""


def english_units(text):
    """-> [(token_idx, start, end, surface, form)]: the divine-name words of one KJV verse."""
    toks = list(WORD_RE.finditer(text))
    idiom = {m.start() + m.group(0).index("God") for m in IDIOM.finditer(text)}
    out, skip = [], set()
    for i, m in enumerate(toks):
        if i in skip:
            continue
        w = re.sub(r"['’][sS]$", "", m.group(0))
        if w in ("most", "Most") and i + 1 < len(toks) and toks[i + 1].group(0) in ("High", "high"):
            # "the most High", "the most high God" (Gen 14:18): one unit; Model 1 decides if Elyon is under it
            out.append((i, m.start(), toks[i + 1].end(), text[m.start():toks[i + 1].end()], "most High"))
            skip.add(i + 1)
        elif w in FORMS:
            out.append((i, m.start(), m.end(), m.group(0), "God (idiom)" if m.start() in idiom else w))
        elif w == "hosts" and i >= 2 and toks[i - 1].group(0) == "of" and \
                re.sub(r"['’][sS]$", "", toks[i - 2].group(0)) in ("LORD", "GOD", "God"):
            out.append((i, m.start(), m.end(), m.group(0), "hosts"))
    return out, len(toks)


def roots(parts):
    return re.findall(r"\{(H\d{4}[A-Za-z]?)\}", parts)


def _letters(x):
    return re.sub(r"[^a-z]", "", x.lower()).replace("y", "j")


def hinted(form, gloss, translit):
    """Does STEPBible say this Hebrew word is that KJV word? The Greek layer's gloss hint, plus transliteration.

    Gloss: every word of the KJV form is a word of the sense's English gloss, case aside, except that a word in
    capitals must be in capitals there too (LORD is H3068G's gloss "LORD", not H0136's "Lord"). Transliteration: the
    KJV form spells the lemma, reading y as j (JEHOVAH for ye.ho.vah, JAH for yah)."""
    gw = re.findall(r"[A-Za-z]+", gloss or "")
    ok = all(any(w.lower() == g.lower() and (w.isupper() == g.isupper() or len(w) == 1) for g in gw) for w in form.split())
    return ok or (form.isupper() and _letters(form) == _letters(translit or ""))


def align(vtext, hebrew, senses=None, iters=6, alpha=4.0, threshold=0.3):
    """vtext {ref: KJV text}; hebrew {ref: [(idx, parts)]} in verse order; senses {dstrong: (gloss, translit)}.

    Returns ({ref: [(token_idx, start, end, surface, hebrew_idx, dstrong, score)]}, {form: [units, aligned]})."""
    pairs, cover = [], defaultdict(lambda: [0, 0])
    for ref in sorted(hebrew):
        if ref not in vtext:
            continue  # Psalm titles: no KJV verse
        units, n_tok = english_units(vtext[ref])
        if not units:
            continue
        hw = hebrew[ref]
        hs = []
        for k, (idx, parts) in enumerate(hw):
            cand = [d for d in roots(parts) if d[:5] in CANDIDATES]
            if cand:
                hs.append((idx, cand[0][:5], cand[0], k / max(1, len(hw) - 1)))
        for u in units:
            cover[u[4]][0] += 1
        es = [(u, u[4], u[0] / max(1, n_tok - 1)) for u in units if u[4] != "God (idiom)"]
        pairs.append((ref, es, hs))

    senses = senses or {}
    hint = {}

    def boost(e, d):
        if (e, d) not in hint:
            hint[(e, d)] = 8.0 if hinted(e, *senses.get(d, ("", ""))) else 1.0
        return hint[(e, d)]

    def weights(e, pe, hs, t, first):
        ws = [(1.0 if first else t[(e, h)]) * boost(e, d) * math.exp(-alpha * abs(pe - ph)) for _, h, d, ph in hs]
        return ws + [(1.0 if first else t[(e, NULL)]) * 0.2]  # the NULL word: a KJV word with nothing under it

    t = None
    for it in range(iters):
        count, total = defaultdict(float), defaultdict(float)
        for ref, es, hs in pairs:
            for _, e, pe in es:
                ws = weights(e, pe, hs, t, it == 0)
                z = sum(ws) + 1e-12
                for w, h in zip(ws, [h for _, h, _, _ in hs] + [NULL]):
                    count[(e, h)] += w / z
                    total[e] += w / z
        # normalised per English form, t(h|e): "which Hebrew stands under JEHOVAH". Per Hebrew word, t(e|h), rare
        # renderings of a frequent name (JEHOVAH 4 times against LORD's 6,500 for YHWH) get no weight, and Yah, which
        # sits beside YHWH in "the LORD JEHOVAH", wins them.
        t = defaultdict(lambda: 1e-6, {k: v / total[k[0]] for k, v in count.items()})

    out = {}
    for ref, es, hs in pairs:
        # score = the link's posterior: its weight over all the unit's choices, the NULL word included.
        # Best links first, each Hebrew word used once: "LORD of hosts" needs YHWH and Tsebaoth, not YHWH twice.
        cands = []
        for ui, (u, e, pe) in enumerate(es):
            ws = weights(e, pe, hs, t, False)
            z = sum(ws) + 1e-12
            for k, w in enumerate(ws[:-1]):
                if w / z >= threshold:
                    cands.append((-w / z, ui, k))
        cands.sort()
        used_u, used_h, res = set(), set(), []
        for negw, ui, k in cands:
            if ui in used_u or k in used_h:
                continue
            used_u.add(ui); used_h.add(k)
            u, e, _ = es[ui]
            idx, h, d, _ = hs[k]
            res.append((u[0], u[1], u[2], u[3], idx, d, round(-negw, 4)))
        # a word whose first choice went to another: its best among the Hebrew words still free, NULL included
        for ui, (u, e, pe) in enumerate(es):
            if ui in used_u:
                continue
            free = [k for k in range(len(hs)) if k not in used_h]
            ws = weights(e, pe, [hs[k] for k in free], t, False)
            z = sum(ws) + 1e-12
            best = max(range(len(free)), key=lambda j: ws[j], default=None)
            if best is not None and ws[best] / z >= threshold:
                k = free[best]
                used_u.add(ui); used_h.add(k)
                res.append((u[0], u[1], u[2], u[3], hs[k][0], hs[k][2], round(ws[best] / z, 4)))
        for r in res:
            cover[next(e for u, e, _ in es if u[0] == r[0])][1] += 1
        out[ref] = sorted(res)
    return out, {k: v for k, v in sorted(cover.items())}


def build(db, vtext):
    db.executescript(SCHEMA)
    hebrew = defaultdict(list)
    for ref, idx, parts in db.execute("SELECT ref, idx, parts FROM hebrew_words ORDER BY ref, idx"):
        hebrew[ref].append((idx, parts))
    senses = {d: (g, tr) for d, g, tr in db.execute("SELECT dstrong, gloss, translit FROM hebrew_senses")}
    al, cover = align(vtext, hebrew, senses)
    # name_strong: the number a catalogue of names (curation/divine_names.csv) joins on. It is the plain number, except
    # where TBESH calls the word another spelling of a name: H3069, YHWH pointed as Elohim ("Lord GOD"), is
    # "a Spelling of H3068G", so it joins to H3068.
    rel = dict(db.execute("SELECT dstrong, relation FROM hebrew_senses"))
    for ref in sorted(al):
        for ti, a, b, surface, hi, d, score in al[ref]:
            m = re.match(r"a Spelling of (H\d{4})", rel.get(d) or "")
            db.execute("INSERT INTO hebrew_alignments VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (ref, ti, a, b, surface, hi, d[:5], d, m.group(1) if m else d[:5], score, "model1-names", "drafted"))
    return {"hebrew_name_units": {k: v[0] for k, v in cover.items()},
            "hebrew_name_aligned": {k: v[1] for k, v in cover.items()}}
