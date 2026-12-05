# Sample check: the names of God, KJV to Hebrew

The alignment links every KJV word for God in the Old Testament to the Hebrew word under it. The words are LORD,
GOD, God, Lord, Almighty, JEHOVAH, JAH, "most High" (taken as one unit, in either case) and "hosts" in "LORD of hosts".
The table is `hebrew_alignments`, method `model1-names`, basis `drafted`.

It is a machine draft, made the way the Greek layer's is (`build/hebrew_align.py`). IBM Model 1 runs over every OT
verse, between those English words and the Hebrew words whose root is a name or title the KJV renders that way:
YHWH H3068 and H3069, Yah H3050, Elohim H0430, El H0410, Eloah H0433, Elah H0426 (Aramaic), Adonai H0136, adon H0113,
Shaddai H7706, Elyon H5945 (Aramaic H5943, H5946), Tsebaoth H6635 and mare H4756 (Aramaic).

Two things settle which word is which: where each word sits in its verse (the Greek layer's word-order prior), and an
8x hint where STEPBible's gloss for the Hebrew is the KJV word. The Greek layer uses the same hint; here it also counts
when the KJV word spells the lemma (JEHOVAH for ye.ho.vah, JAH for yah). The model is normalised per English form
(t(h|e)). Normalised the other way, JEHOVAH's 4 uses drown under LORD's 6,500 and fall to Yah. Each Hebrew word takes
at most one link in a verse.

"God forbid", "would God" and "God save the king" (26 words) are never linked. No Hebrew name stands under them: they
render chalilah, mi yitten and yechi ha-melekh.

Claude (Claude Code), not a person, checked the samples. Claude also wrote the drafting code, but the links are made by
the EM model, not by Claude. Every row below gives the Hebrew word and its Strong's number, so anyone can recheck it in
a minute.

Samples are drawn with `python tests/samples.py hebrew-names`, at seeds 20261204 (all forms) and 1204 (rare forms).

**Result: 40 of 40 correct in the random sample, and 20 of 20 in a second sample of the rarer forms** (every form but
LORD and God). Where a verse has the same word twice, the table says which occurrence was checked, and that it went to
the right Hebrew word, not just the right name. All 4 JEHOVAH links and the one JAH link were also checked: all right.

## How many words are linked

| KJV form | Words in the OT | Linked | Mostly to |
|---|---|---|---|
| LORD | 6625 | 6613 | H3068 6493, H0136 72, H3050 48 |
| God | 2721 | 2687 | H0430 2337, H0410 210, H0426 80, H0433 50 |
| Lord | 408 | 399 | H0136 366, H0113 19, H3068 12, H4756 2 |
| GOD | 300 | 300 | H3069 296, H0430 3, H3068 1 |
| hosts | 284 | 283 | H6635 283 |
| Almighty | 48 | 48 | H7706 48 |
| most High | 43 | 39 | H5945 26, H5943 9, H5946 4 |
| JEHOVAH | 4 | 4 | H3068 4 |
| JAH | 1 | 1 | H3050 1 |
| God (idiom) | 26 | 0 | none, on purpose |

The 60 words left unlinked are mostly words with no name under them in the Hebrew:
- 2 Kgs 19:31 "the LORD of hosts": the Ketiv has no Tsebaoth;
- Lev 24:11 "the name of the LORD": the Hebrew has only "the Name";
- Hos 11:7 "the most High": Hebrew 'al;
- Ps 56:2: marom.

A few are misses. In Isa 1:24 the first "LORD" sits over ha-adon and was not linked.

## The random sample (seed 20261204)

| # | Verse | KJV word | Hebrew | dStrong | TBESH gloss | Score | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Lev.6.25 | LORD | יְהוָ֔ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 2 | 1Chr.21.12 | LORD (2 of 2) | יְהוָ֔ה (Yah.weh) | H3068G | LORD | 0.6224 | correct |
| 3 | Isa.54.1 | LORD | יְהוָֽה (Yah.weh) | H3068G | LORD | 1.0 | correct |
| 4 | 2Chr.29.16 | LORD (3 of 3) | יְהוָ֑ה (Yah.weh) | H3068G | LORD | 0.5909 | correct |
| 5 | Eccl.3.15 | God | וְהָאֱלֹהִ֖ים (ve./ha./'E.lo.Him) | H0430G | God | 0.9997 | correct |
| 6 | Deut.24.13 | God | אֱלֹהֶֽיךָ ('e.lo.Hei./kha) | H0430G | God | 0.9997 | correct |
| 7 | 2Kgs.10.10 | LORD (1 of 3) | יְהוָה֙ (Yah.weh) | H3068G | LORD | 0.3592 | correct |
| 8 | Num.31.50 | LORD (2 of 2) | יְהוָֽה (Yah.weh) | H3068G | LORD | 0.9655 | correct |
| 9 | Ps.138.5 | LORD (1 of 2) | יְהוָ֑ה (Yah.weh) | H3068G | LORD | 0.7498 | correct |
| 10 | Eccl.2.24 | God | הָאֱלֹהִ֖ים (ha./'E.lo.Him) | H0430G | God | 0.9996 | correct |
| 11 | Jer.2.19 | God | אֱלֹהָ֑יִךְ ('e.lo.Ha.yi/kh) | H0430G | God | 0.9981 | correct |
| 12 | Deut.27.15 | LORD | יְהוָ֗ה (Yah.weh) | H3068G | LORD | 1.0 | correct |
| 13 | Ps.118.15 | LORD | יְ֝הוָה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 14 | Isa.30.15 | Lord | אֲדֹנָ֨י ('a.do.Nai) | H0136 | Lord | 0.999 | correct |
| 15 | 1Kgs.13.21 | God (2 of 2) | אֱלֹהֶֽיךָ ('e.lo.Hei./kha) | H0430G | God | 0.9551 | correct |
| 16 | Jer.19.6 | LORD | יְהוָ֔ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 17 | Zech.8.11 | LORD | יְהוָ֥ה (Yah.weh) | H3068G | LORD | 1.0 | correct |
| 18 | 2Chr.22.12 | God | הָֽאֱלֹהִ֔ים (ha./'E.lo.Him) | H0430G | God | 0.9992 | correct |
| 19 | Ps.6.2 | LORD (1 of 2) | יְהוָה֮ (Yah.weh) | H3068G | LORD | 0.7086 | correct |
| 20 | Deut.29.22 | LORD | יְהוָ֖ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 21 | Jer.23.34 | LORD | יְהוָ֑ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 22 | Ps.53.5 | God (2 of 2) | אֱלֹהִ֥ים ('E.lo.Him) | H0430G | God | 0.8226 | correct |
| 23 | 1Chr.21.16 | LORD | יְהוָה֙ (Yah.weh) | H3068G | LORD | 1.0 | correct |
| 24 | Judg.8.19 | LORD | יְהוָ֗ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 25 | Mic.6.8 | LORD | יְהוָ֞ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 26 | Ps.118.20 | LORD | לַיהוָ֑ה (la./Yah.weh) | H3068G | LORD | 1.0 | correct |
| 27 | Jer.38.17 | hosts | צְבָא֜וֹת (tze.va.'ot) | H6635B | Hosts | 0.9994 | correct |
| 28 | Deut.6.22 | LORD | יְהוָ֡ה (Yah.weh) | H3068G | LORD | 1.0 | correct |
| 29 | 1Chr.15.1 | God | הָֽאֱלֹהִ֔ים (ha./'E.lo.Him) | H0430G | God | 0.9997 | correct |
| 30 | Ps.147.7 | God | לֵאלֹהֵ֣ינוּ (le./lo.Hei./nu) | H0430G | God | 0.9993 | correct |
| 31 | Gen.2.8 | God | אֱלֹהִ֛ים ('E.lo.Him) | H0430G | God | 0.9996 | correct |
| 32 | Ezek.36.23 | Lord | אֲדֹנָ֣י ('a.do.Nai) | H0136 | Lord | 0.9961 | correct |
| 33 | Deut.16.2 | LORD (2 of 2) | יְהוָ֔ה (Yah.weh) | H3068G | LORD | 0.9116 | correct |
| 34 | Mic.4.10 | LORD | יְהוָ֔ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 35 | 1Sam.14.23 | LORD | יְהוָ֛ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 36 | Ps.27.6 | LORD | לַיהוָֽה (la./Yah.weh) | H3068G | LORD | 1.0 | correct |
| 37 | Deut.8.19 | LORD | יְהוָ֣ה (Yah.weh) | H3068G | LORD | 0.9999 | correct |
| 38 | 2Chr.24.24 | LORD (1 of 2) | וַֽיהוָה֙ (va./Yah.weh) | H3068G | LORD | 0.7156 | correct |
| 39 | 1Chr.6.48 | God | הָאֱלֹהִֽים (ha./'E.lo.Him) | H0430G | God | 0.9997 | correct |
| 40 | Ezek.32.14 | GOD | יְהוִֽה (Yah.weh) | H3069 | YHWH/God | 0.6244 | correct |

## The rarer forms (seed 1204: Lord, GOD, Almighty, most High, hosts, JEHOVAH, JAH)

| # | Verse | KJV word | Hebrew | dStrong | TBESH gloss | Score | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Jer.44.11 | hosts | צְבָאוֹת֙ (tze.va.'Ot) | H6635B | Hosts | 0.9995 | correct |
| 2 | Jer.49.5 | GOD | יְהוִ֛ה (Yah.weh) | H3069 | YHWH/God | 0.4362 | correct |
| 3 | Isa.19.17 | hosts | צְבָא֔וֹת (tze.va.'ot) | H6635B | Hosts | 0.9996 | correct |
| 4 | Ezek.39.17 | GOD | יְהֹוִ֗ה (Yah.weh) | H3069 | YHWH/God | 0.4804 | correct |
| 5 | Mic.4.13 | Lord | לַאֲד֥וֹן (la./'a.Don) | H0113 | lord | 0.9494 | correct |
| 6 | Ezek.20.3 | GOD (1 of 2) | יְהוִ֔ה (Yah.weh) | H3069 | YHWH/God | 0.4105 | correct |
| 7 | Jer.49.7 | hosts | צְבָא֔וֹת (tze.va.'ot) | H6635B | Hosts | 0.9996 | correct |
| 8 | Hag.1.14 | hosts | צְבָא֖וֹת (tze.va.'ot) | H6635B | Hosts | 0.9996 | correct |
| 9 | Ezek.21.13 | Lord | אֲדֹנָ֥י ('a.do.Nai) | H0136 | Lord | 0.9991 | correct |
| 10 | Jer.51.58 | hosts | צְבָא֗וֹת (tze.va.'ot) | H6635B | Hosts | 0.9995 | correct |
| 11 | Isa.26.4 | JEHOVAH | יְהוָ֔ה (Yah.weh) | H3068G | LORD | 0.9241 | correct |
| 12 | Ezek.32.11 | Lord | אֲדֹנָ֣י ('a.do.Nai) | H0136 | Lord | 0.9987 | correct |
| 13 | Ezek.28.2 | Lord | אֲדֹנָ֣י ('a.do.Nai) | H0136 | Lord | 0.999 | correct |
| 14 | Ezek.12.25 | Lord | אֲדֹנָ֥י ('a.do.Nai) | H0136 | Lord | 0.999 | correct |
| 15 | 1Kgs.19.10 | hosts | צְבָא֗וֹת (tze.va.'ot) | H6635B | Hosts | 0.9996 | correct |
| 16 | Ezek.25.3 | Lord (2 of 2) | אֲדֹנָ֣י ('a.do.Nai) | H0136 | Lord | 0.6221 | correct |
| 17 | Isa.29.6 | hosts | צְבָאוֹת֙ (tze.va.'Ot) | H6635B | Hosts | 0.9996 | correct |
| 18 | Amos.3.7 | GOD | יְהוִ֖ה (Yah.weh) | H3069 | YHWH/God | 0.4198 | correct |
| 19 | Ezek.44.12 | Lord | אֲדֹנָ֣י ('a.do.Nai) | H0136 | Lord | 0.9991 | correct |
| 20 | Ezek.17.9 | Lord | אֲדֹנָ֥י ('a.do.Nai) | H0136 | Lord | 0.9992 | correct |

## Errors seen outside the samples

- **Hab 3:19**, "The LORD God is my strength": the Hebrew is YHWH (H3069) then Adonai, and the draft links LORD to
  Adonai and God to YHWH. That is the wrong way round. The word-order prior loses to the "Lord GOD" pattern, where
  Adonai comes first.
- **Ezek 28:2**, "I am a God": the link to el is right, but TAHOT's sense is H0410K "a god", the prince of Tyre's
  boast. The link says which Hebrew word stands there. Whether it names the God of Israel is in `dstrong` and
  `hebrew_senses`, not in the KJV's capital.

## Where our KJV text's capitals and the Hebrew disagree

The KJV text we build from (Arul John's JSON) does not always have the capitals of the printed KJV. Because the
alignment follows the Hebrew, it shows where the two part:

| KJV word in our text | Hebrew under it | Places | Examples |
|---|---|---|---|
| LORD | H0136 Adonai | 72 | 1Kgs 2:26, 1Kgs 22:6, 1Kgs 3:10, 1Kgs 3:15, 1Kgs 8:53 |
| Lord | H3068 YHWH | 12 | Dan 9:8, Isa 10:16, Isa 25:1, Num 31:28, Ps 131:1 |
| God | H3069 YHWH pointed as Elohim ("Lord GOD") | 10 | 1Kgs 2:26, 1Kgs 8:53, 2Sam 7:22, Gen 15:2, Gen 15:8 |
| GOD | H3068 YHWH | 1 | 2Sam 12:22 |
| GOD | H0430 Elohim | 3 | Deut 28:58, Ps 70:1, Ps 79:1 |

- **Gen 15:2** and Gen 15:8 read "LORD God" in our text over Adonai YHWH, where the printed KJV has "Lord GOD".
- **Six of the 12 "Lord over YHWH" rows** are a psalm's first word: Ps 3:1, 15:1, 85:1, 131:1, 132:1 and 141:1. Each
  reads "Lord," in our text where the printed KJV has "LORD,". The other six were not looked into.
- **Deut 28:58, Ps 70:1 and Ps 79:1** have GOD in capitals over Elohim. The first prints "THE LORD THY GOD" all in
  capitals; the two psalm verses look like opening words set in capitals. They are not YHWH.
- Not checked: a pass that reads capital LORD or GOD as YHWH would be wrong at these places. The printed-KJV readings
  above are from memory of the 1769 text, not checked against a scan. 1 Kgs 3:10 and the other "LORD over Adonai"
  rows may be some of the places the scribes wrote Adonai for YHWH, which other editions print differently.

## Joining to the catalogue of names

`hebrew_alignments.name_strong` is the plain Strong's number (H3068, H0430...), so it joins to `curation/divine_names.csv`
(column `strong`). The exception is H3069, YHWH pointed as Elohim, which TBESH calls "a Spelling of H3068G". Its
`name_strong` is H3068, so "Lord GOD" joins to `yhwh`. Several numbers here are not in that catalogue: Elah H0426, adon
H0113, the Aramaic Most High H5943/H5946 and mare H4756. Their rows join to nothing until the catalogue adds them.
`tests/test_hebrew_names.py` checks the join whenever the catalogue file is on the branch.

The gold set in `tests/test_hebrew_names.py` (14 verses) passes in full. It covers:
- Isa 12:2 and 26:4, "the LORD JEHOVAH" = Yah YHWH;
- Ps 106:1, Hallelujah = "Praise ye the LORD" (Yah);
- Gen 14:18, El Elyon = "the most high God", in the other order;
- Exod 6:3 and Ps 83:18 (JEHOVAH), Ps 68:4 (JAH), Ezek 25:3 ("Lord GOD" twice), Dan 2:47 (Aramaic elah and mare);
- "God forbid" and "God save the king", left unlinked.
