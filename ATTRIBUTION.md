# Attribution and licences

This project builds two data files from seven sources, plus a map background. Each source is pinned
to an exact commit in `sources.lock.json`, and every file used is checked by SHA-256 before a build.

## Core file: `dist/acts-core.sqlite` (and the Obsidian vault, maps and MCP answers made from it)

Licence of the core file as a whole: **CC BY 4.0**, because it adapts two CC BY 4.0 sources.
Nothing share-alike is in it.

| Source | What we use | Licence | Pinned at |
|---|---|---|---|
| King James Version text, JSON by Arul John, https://github.com/aruljohn/Bible-kjv | The text of all 66 books, verse by verse | Text: public domain (Crown rights apply in the UK). JSON packaging: MIT | `a9aa4e55afbb3e095f57e4b14cd1f22c5ee8d7c9` |
| STEPBible TIPNR, Tyndale House Cambridge, https://github.com/STEPBible/STEPBible-Data | Who and where each name is, descriptions, Strong's numbers, references | CC BY 4.0 | `5de0a47f35f0fc13dfe1430d104e5db8a4285f9c` |
| OpenBible.info Bible Geocoding Data, https://github.com/openbibleinfo/Bible-Geocoding-Data | Coordinates and confidence for places; their Wikidata and Pleiades IDs (`place_links`); the photo OpenBible chose for each place (the volume shows it from Wikimedia Commons with its credit) | CC BY 4.0 | `7eb18a5ee62f27b9b93bd6689ea272d76dd23b8f` |
| STEPBible TAGNT (Translators Amalgamated Greek NT) and TBESG (Translators Brief lexicon of Extended Strongs for Greek), Tyndale House Cambridge, https://github.com/STEPBible/STEPBible-Data | The Greek words of the NT with Strong's numbers, morphology and English glosses (we keep the Textus Receptus readings, the KJV's Greek base), and the Greek lemma for each Strong's number | CC BY 4.0 | `5de0a47f35f0fc13dfe1430d104e5db8a4285f9c` |
| STEPBible TAHOT (Translators Amalgamated Hebrew OT) and TBESH (Translators Brief lexicon of Extended Strongs for Hebrew), Tyndale House Cambridge, https://github.com/STEPBible/STEPBible-Data | The Hebrew words of the whole OT with Strong's numbers (plain and disambiguated), prefixes and suffixes, ETCBC morphology and English glosses, filed under the English verse numbers; the Hebrew lemma and gloss for each number | CC BY 4.0 | `5de0a47f35f0fc13dfe1430d104e5db8a4285f9c` |
| KJV in OSIS XML from the open-bibles collection, https://github.com/seven1m/open-bibles | Its red-letter markup (which words of John and Acts are Jesus speaking); for the laid-out edition of Ruth (`dist/edition/`), also its paragraphs and the italic supplied words | public domain | `8b330654ade69f7c96268c761da18dc83a1f49b7` |
| Hand curation for this project (`curation/`) | Ids for hard names, KJV spellings, people groups, corrections, the typed relationships (`edges.csv`, `relations.csv`, `paul_itinerary.csv`; Ruth's are in `edges.csv`), the open list of relationship types (`edge_types.csv`), speech boundaries (`speeches.csv`) | CC BY 4.0 | this repository |

Required credit lines:

- "Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table."
- "Geocoding data from OpenBible.info, CC BY 4.0."
- "Greek New Testament and lexicon data from STEPBible.org, Tyndale House, Cambridge (TAGNT, TBESG), CC BY 4.0."
- "Hebrew Old Testament and lexicon data from STEPBible.org, Tyndale House, Cambridge (TAHOT, TBESH), CC BY 4.0."

STEPBible's licence asks that changes be noted. From TAHOT we leave out 14 word lines that are empty Qere/Ketiv
placeholders with no Strong's number, keep only the first of two root numbers in `strong` and `dstrong` for the 37
words that have two (both stay in `parts`), and drop the punctuation marks from the Hebrew word. For 21 numbers TAHOT
uses and TBESH does not list (H0430J "gods", for one), the lemma and gloss come from TAHOT's own expanded tags, and
`hebrew_senses.source` says `TAHOT`.

TIPNR's licence asks that changes be noted. Every change we make to TIPNR's verse links is a row in
`curation/mention_corrections.csv` with a reason, and is copied into the `corrections` table of the data file.
A spelling TIPNR lists that we do not use as a KJV name for that entity (for example 'God', an ESV/NIV rendering in
the Israel record) is a row in `curation/form_drops.csv`, copied into `corrections` as action `drop-form`.

Three layers are made by this project's own code from those sources, and are machine drafts, not checked data:
the KJV-to-Greek word alignment (`alignments`, method `model1` or `model1+gloss`), the KJV-to-Hebrew links for the
names of God (`hebrew_alignments`, method `model1-names`, basis `drafted`) and the speakers with basis `drafted` in
`utterances`. Each row says which it is.

The MIT licence of the KJV JSON packaging (copyright Arul John) requires its notice to travel with copies of
that packaging. We ship the verse text, not the JSON files; the notice is in `sources/kjv/LICENSE` after a fetch.

## Optional layer: `dist/acts-theographic.sqlite`

| Source | What we use | Licence | Pinned at |
|---|---|---|---|
| Theographic Bible Metadata, Robert Rouse, https://github.com/robertrouse/theographic-bible-metadata | A cross-reference to Theographic ids, and its birth and death years as labelled chronology views (Floyd Nolen Jones chronology) | CC BY-SA 4.0 | `b75c2689bbc396def2b22b4abf4e756ad2732742` |

This layer is a **separate file** on purpose. CC BY-SA 4.0 is share-alike: anything published that adapts it
must also be CC BY-SA 4.0. The core file does not depend on it and builds without it
(`python build/build.py --no-theographic`). The query layer loads it only if it is present. Whether to ship it,
and under which licence the combined work goes out, is still the maintainer's decision.

Credit line: "Chronology views from Theographic Bible Metadata by Robert Rouse, CC BY-SA 4.0."

## Maps only

| Source | What we use | Licence | Pinned at |
|---|---|---|---|
| Natural Earth 1:50m land, https://github.com/nvkelso/natural-earth-vector | Land outlines in `dist/maps/paul-journeys.svg` and `dist/volume/land.json` | public domain | `ca96624a56bd078437bca8184e78163e5039ad19` |

The place volume `dist/volume/index.html` loads three.js (MIT) from jsDelivr when it is opened. Its Images thread
searches these open collections live from the viewer's browser, keyless, and shows each result's thumbnail (hot-linked
from the collection's own image server) with the credit and licence the collection gives for it, linking to the item
page. Every result is labelled "found by search, not checked". No image or record is stored in this repository or its
outputs.

| Collection | How the volume searches it | Licence shown per result |
|---|---|---|
| Wikimedia Commons, https://commons.wikimedia.org (API) | Files tagged as depicting the place's Wikidata item; its Commons category only when that finds little | The file's own licence and author, as Commons gives them |
| The Metropolitan Museum of Art Collection API, https://metmuseum.github.io/ | The place's name (and Wikidata label); only open-access objects (`isPublicDomain`) | Public domain, The Met Open Access (CC0), with the object's credit line |
| Library of Congress JSON API, https://www.loc.gov/apis/ | The place's name, filtered to items the Library files under that location, dated 1400 to 1950 | The item's rights advisory; for maps without one, the Geography and Map Division's statement ("free to use and reuse unless a Rights Advisory statement is present") |
| David Rumsey Map Collection (LUNA API), https://www.davidrumsey.com | The place's name (and Wikidata label) | CC BY-NC-SA 3.0, the collection's licence, credited "David Rumsey Map Collection, David Rumsey Map Center, Stanford Libraries" |

The volume is non-commercial, as the David Rumsey licence requires. The Library of Congress asks API users to keep to
about 20 calls a minute; the volume makes one per place opened.

The interactive map `dist/maps/paul-journeys.html` loads Leaflet (BSD-2-Clause) from cdnjs and map tiles from
OpenStreetMap (data ODbL, "© OpenStreetMap contributors", shown on the map) when it is opened.

## Graph viewer only

`dist/graph/index.html` inlines vis-network 10.1.5 (https://github.com/visjs/vis-network), dual licensed
Apache-2.0 or MIT, copyright Almende B.V. and the visjs contributors. The copy used is
`build/vendor/vis-network.min.js` (SHA-256 `b427322a…ddf2c`) with its MIT notice in
`build/vendor/vis-network.LICENSE-MIT`; the notice also stays in the file's header.

## Reader

`dist/reader/index.html` is a single-file, offline book companion built from the core file only
(`dist/acts-core.sqlite`, CC BY 4.0). The share-alike Theographic layer is not opened. The page
shows KJV verse text, names and places from STEPBible TIPNR, and the relationships
curated for this project in `curation/` (`edges.csv`, `relations.csv`, `paul_itinerary.csv`, `edge_types.csv`).

The reader credit line uses this TIPNR wording, and also credits the curated relationships
(CC BY 4.0) and the KJV text (public domain):

- "Proper-name data from STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table."

## This project's own code

The scripts in `build/`, `bibleobj/`, `mcp_server/` and `tests/` are licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE). Official compiled releases may be used under the freeware notice in LICENSE-BINARIES.md. This covers the code only; the Bible text and data keep their own source terms, as set out in this file.
