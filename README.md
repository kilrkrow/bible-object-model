# Bible object model

The King James Bible as data you can query. The core is a **graph of typed relationships**: who wrote to whom,
who visited where, who preached which sermon, who is whose parent. Every relationship cites the verse it rests
on and the exact words in that verse. Under the English words of Acts and John sits a **Greek lemma layer**, so
"love" in John 21 resolves to agapaō or phileō, and a **speaker layer** that says who is talking. One data
file feeds a Python library, an MCP server, a graph viewer, a map of Paul's travels and an optional Obsidian vault.

Scope this round: the whole KJV as text; people, places and relationships in depth for Acts and Ruth, the names of the four Gospels (plus the
recipients of Paul's letters); Greek and speakers for Acts and John; the Hebrew words of the whole Old Testament. A book is indexed by adding it to
`INDEXED_BOOKS` in `build/build.py` and fixing what the gates report; `reports/ruth-review.md` shows what that takes.

## What is here

| Path | What it is |
|---|---|
| `dist/acts-core.sqlite` | The data file (CC BY 4.0). See "What is in the data file" below. |
| `dist/acts-theographic.sqlite` | Optional share-alike layer (CC BY-SA 4.0), separate on purpose; see ATTRIBUTION.md. |
| `dist/graph/index.html` | The relationship graph. One file, works offline. Tick relationship types on and off; click a node or a line to see the verse. Click a node (or search) to see its neighbourhood, one or two steps out; a book filter narrows any view. Built to stay quick at Gospel scale: above 1,500 relationships it opens on the most-connected node instead of drawing everything, and a two-step view over 400 nodes stays at one step. Relationships drafted by a model are drawn dashed and hidden until switched on. |
| `dist/reader/index.html` | The book companion. One file, works offline. An icon rail on the left: search everything (people, places, groups, Greek roots and the verse text; press `/`), the book's front page, and the People, Places, Groups and Greek-roots lists, each a panel that opens and folds. The front page has tiles for the cast (in order of first appearance), places, family tree, journeys, who speaks and names shared with other books; dashed tiles are held for layers not built yet (sequence of events, key words). Read a whole chapter with every name a link (`#read/Ruth.1`, `#read/Acts.3.13`); clicking a name drills down to the verse with the name marked and its page: the Greek name under the English one (Strong's number, linking to a root page `#root/G2384`), every verse it is in (in full, the name marked, the reference beside it; long lists show the first 20 and a "Show all" button), previous and next appearance, and its relationships. A breadcrumb (Book › Chapter › Name) and "Back to reading" return to the same verse. Full for Ruth, the four Gospels and Acts; other books say names are not yet indexed. Links to and from the graph (`reader/index.html#entity/paul`, `#verse/Acts.18.19?hl=4-22`, `graph/index.html#node/paul`). |
| `dist/index-acts.json` | The people/places index of Acts for the print edition (pgDoc reads it as an annotation source). Schema `bibleobj-index/1`: every entity named in Acts, A to Z by label, with each mention as `{ref, pos, len, surface}` in Bible order; the typed edges touching them (`start`/`end` span their `quote`), in Bible order; and the edge types. Positions are 0-based character offsets into `verses.text` (KJV), so `text[pos:pos+len] == surface`. An edge's other end may be an entity not named in Acts (a speech, or a place known only from the letters). Core data only, CC BY 4.0, with the credit lines in `source.attribution`. |
| `dist/volume/` | The place volume (needs internet and an http server, for example `python -m http.server -d dist`, then open `/volume/`). One place sits at the centre of a 3D view; drag to turn, scroll to zoom, click a thread to fan it out. Threads: Scripture across the whole Bible (TIPNR's references, grouped by testament, section, book and chapter), Map (OpenBible's possible sites, over a Natural Earth coastline), In the graph (stated links and names in the same verse), Images (live searches of Wikimedia Commons by the place's Wikidata ID, and of The Met, the Library of Congress and the David Rumsey Map Collection by its name; each result credited, licensed and marked as found by search; nothing is stored), Archaeology (Pleiades and Wikidata records) and Other ancient writers (not yet sourced). Every thread says what kind of link it is. Whatever you open reads in full on a flat panel. |
| `dist/drill/` | Acts, by place: the place drill (needs an http server, for example `python -m http.server -d dist`, then open `/drill/`; works offline). Click a place on the map and everything the graph knows about it opens beside it: what the graph states, the place's Greek forms, the people, places and groups named in the same verses, and who is speaking. Pick any of them, or a chapter, to narrow the verses; each pick stacks on the last, and "except" leaves verses out. Every facet says what kind of link it is (stated, same verse, spoken by). Another way to look at the same data as the reader, the graph and the volume; the reader's place pages link to it. |
| `dist/maps/` | Paul's route: `paul-journeys.svg` (offline), `paul-journeys.html` (zoomable, needs internet), GeoJSON. |
| `dist/vault/` | Obsidian vault (optional view): people, places, groups, speeches, chapters of Acts. |
| `dist/edition/ruth/` | Ruth as a laid-out edition, made by [pgDoc](https://github.com/kilrkrow/programmatic-document-creation): the KJV as plainly published (`ruth-kjv-source.docx`), this edition's template and its layout as pgDoc rules, with the names marked exactly as indexed. With `--pgdoc` also the finished `ruth-edition.docx` and a project for pgDoc's editor. See [`edition/README.md`](edition/README.md). |
| `bibleobj/` | Python library (`from bibleobj import Bible`). |
| `mcp_server/server.py` | MCP server with 21 tools, including a read-only raw SQL tool. |
| `build/` | `make_all.py` runs everything: fetch pinned sources, build, maps, vault, graph viewer, reader, index export, place volume, place drill, the inputs for the Ruth edition (`make_edition.py`). `nav.py` is the one navigation every view renders: the reader, the graph, the volume and the drill each link to the other three, and an open person or place carries across where the target view holds it. A new view is one entry in its `MODES` list. |
| `curation/` | Hand decisions, each with a reason. `edge_types.csv` is the open list of relationship types. `renamed.csv` lists verses that give a person another name (Naomi asks to be called Mara, Ruth 1:20); the reader shows them under the person's name. `unnamed.csv` holds people the text describes but does not name (one id per account, such as `lame-man-acts-3-2`), `parallels.csv` links two accounts of one unnamed person (`same_as`), `drafts/` holds model-drafted edges, one file per book (see `drafts/README.md`), and `patterns/` holds edges `build/genealogy.py` reads from "X begat Y" and Luke 3's "which was the son of" (see `patterns/README.md`). |
| `tests/` | `test_gates.py` (the ten first-pass gates), `test_layers.py` (the new layers), `test_reader.py` (the book companion's data), `test_index_export.py` (`index-acts.json`), `test_graph_search.py` (the graph search box), `test_graph_scale.py` (the graph's neighbourhoods, book filter and drafted edges), `test_ruth.py` (Ruth's names, corrections and genealogy), `test_matthew.py`, `test_mark.py`, `test_luke.py` and `test_john.py` (each Gospel's names, the people who share a name, the reader), `test_volume.py` (the place volume and `place_links`), `test_drill.py` (the place drill), `test_nav.py` (the links between the four views), `test_divine_names.py` (the names of God), `test_drafts.py` (unnamed people, parallels, drafted edges and their checks), `test_edition.py` (the Ruth edition's source, template and name rules), `test_hebrew.py` (the Hebrew words, counted against the TAHOT files) and `test_hebrew_names.py` (the names of God, KJV to Hebrew). `python -m pytest -q tests/` |
| `reports/` | Gate results, samples checked by Claude (links, word alignment, speakers), every name in Ruth and the four Gospels checked by Claude (`ruth-review.md`, `matthew-review.md`, `mark-review.md`, `luke-review.md`, `john-review.md`), the five MCP questions. |
| `docs/use-cases.md` | Use cases recorded for later, including "principles as code". |

## Run it on Windows (no WSL)

Everything is plain Python and SQLite, so it runs natively. The step-by-step guide is
[docs/build-on-windows.md](docs/build-on-windows.md); in short, after cloning, run
`powershell -ExecutionPolicy Bypass -File .\build.ps1`, which sets up its own Python environment, builds and tests.
Or by hand:

1. Install Python 3.10 or newer from python.org (tick "Add python.exe to PATH"), and Git for Windows.
2. In PowerShell, in this folder:

```
py -3 -m pip install -r requirements.txt
py -3 build\make_all.py
py -3 -m pytest -q tests\
```

The build is deterministic: same sources, same bytes. `sources.lock.json` pins every source to a commit and a
file hash, and the build stops if a file differs. Open `dist\graph\index.html` in any browser.

On macOS or Linux use `python3` in place of `py -3`.

CI runs `make_all.py` and the tests on Linux and Windows on every push and pull request (`.github/workflows/ci.yml`).

## Use it from Python

```python
from bibleobj import Bible
b = Bible.open()

b.paul.wrote_to - b.paul.visited        # who Paul wrote to but is not shown visiting: Colossae, plus people
b.jesus.sermons                         # Jesus's sermons in John (edge type `preached`)
b.colossae.written_to_by                # read any relationship from the other end
b.herod_agrippa_i.killed                # {james-son-of-zebedee}, with Acts 12:2 as evidence
(b.paul.wrote_to - b.paul.visited).to_list()   # each member with the verse and quote behind it

b.words("John 21:15")                   # each KJV word with the Greek word and lemma it translates
b.lemma_usage("G5368")                  # where phileō occurs and how the KJV renders it
b.speaker_lemma_crosstab(["agapaō", "phileō"])  # who says which, in John and Acts
b.who_speaks("Acts 2:14-16")

b.edges(type="wrote_to")                # raw edges: subject, type, object, ref, start, end, quote, basis, tier
b.edges(tier="curated")                 # leave out drafted (model-proposed, unreviewed) edges
b.peter.healed.curated()                # members only a curated edge supports
b.sql("SELECT type, count(*) FROM edges GROUP BY type")   # one read-only SELECT
```

Relationship names come from data, not code: every row of `curation/edge_types.csv` gives a type, its
inverse, and the names it is read by (`sermons`, `children`, `visitors`...). Add a row, rebuild, and the
new name works in Python, in the MCP server and in the graph viewer. Each row also says which kinds of entity each
end may be (`subject_kinds`, `object_kinds`), and the build stops on an edge whose end is another kind.

The first-pass calls still work: `passage`, `find`, `entity`, `relation_path`, `journey`, `contemporaries`,
`place_history`.

## Use it from Claude Desktop or Claude Code

1. `py -3 -m pip install "mcp>=1.2"`
2. Put this folder somewhere on the PC, for example `C:\bible-object-model`.
3. In Claude Desktop, Settings, Developer, Edit Config, add:

```json
{
  "mcpServers": {
    "bible-object-model": {
      "command": "py",
      "args": ["-3", "C:\\bible-object-model\\mcp_server\\server.py"]
    }
  }
}
```

4. Restart Claude Desktop and ask, for example, "Which places did Paul write to but never visit, with verses?"
   or "In John, who uses agapaō and who uses phileō?"

## What is in the data file

| Table | What it holds |
|---|---|
| `verses`, `books`, `chapters` | All 66 books of the KJV (31,102 verses). |
| `entities`, `aliases`, `mentions` | People, places, groups and speeches; every name occurrence in Acts, Ruth and the four Gospels with its exact position. |
| `edges`, `edge_types` | The typed relationship graph. Each edge: subject, type, object, ref, character span, quote, basis, and tier: `curated` (checked by hand), `pattern` (written by a script from a fixed shape such as "X begat Y") or `drafted` (proposed by a model, passed every build check, not yet reviewed). |
| `relations`, `itinerary` | Views over `edges` with the first pass's column names (family links; Paul's route). |
| `speeches`, `utterances` | Who speaks which characters of which verse in Acts and John, each span with a basis. |
| `tokens`, `greek_words`, `lexicon`, `alignments` | KJV words, the Greek (Textus Receptus readings), lemmas, and which Greek word each KJV word translates. |
| `hebrew_words`, `hebrew_senses` | Every word of the Hebrew OT (STEPBible TAHOT: Leningrad, following the Qere), filed under its KJV verse with the Hebrew verse beside it, Strong's number, STEPBible's disambiguated number (`dstrong`: H0430G "God" is not H0430J "gods"), prefixes and suffixes (`parts`), ETCBC morphology and STEPBible's English. `hebrew_senses` glosses each disambiguated number (TBESH); `lexicon` has one Hebrew row per Strong's number next to the Greek ones. Psalm titles are verse 0. |
| `hebrew_alignments` | Each KJV word for God in the OT (LORD, GOD, God, Lord, Almighty, most High, JEHOVAH, JAH, "hosts" in "LORD of hosts") linked to the Hebrew word under it: span, Hebrew word, Strong's and disambiguated number, `name_strong` (joins to `curation/divine_names.csv`; "Lord GOD"'s H3069 joins as H3068), score. Machine-drafted, basis `drafted`. |
| `claims`, `claim_views`, `place_sites`, `corrections` | As in the first pass. |
| `divine_names`, `divine_name_mentions` | The names of God. A catalogue (`curation/divine_names.csv`: YHWH, Yah, I AM, Jehovah-jireh and the other compounds, Elohim, Adonai, Shaddai, Elyon, Theos, Kyrios, Abba, Eloi), and every place in the whole Bible where the printed KJV shows one: its capitals (LORD and GOD stand for YHWH, about 6,900 times), its transliterations (JEHOVAH, JAH, Jehovah-jireh...) and a few phrases (LORD of hosts, I AM). Each occurrence keeps the printed form and its basis. Exceptions such as "TO THE UNKNOWN GOD" are in `curation/divine_name_exceptions.csv`, each with a reason. Names under "God", "Lord" and "Almighty" are catalogue only until the Hebrew layer. `b.divine_names()`, `b.divine_name("yhwh")`; `python build/divine_names.py` writes `reports/divine-names.md`. |
| `place_links` | Outside identifiers for each located place, from OpenBible's linked data: `scheme` (`wikidata` or `pleiades`), `value` (e.g. `Q200441`), `url`, and the OpenBible record it came from. 103 places have a Wikidata ID and 40 a Pleiades ID. |

## What is checked and what is drafted

Every row says which it is.

- **Checked:** the text; relationships (each quote is verified against its verse at build time); speech boundaries in `curation/speeches.csv`; Jesus's words (from a red-letter edition).
- **Drafted by a model:** edges with tier `drafted` (`curation/drafts/`). They pass the same checks as curated edges, and both ends must be named in the verse (or one end is a pronoun whose antecedent is named there or in the verse before, basis `drafted+pronoun`). The graph draws them dashed; the graph and the reader hide them until you ask; `b.edges(tier="curated")` and the MCP tools' `tier` leave them out. None ship yet.
- **Drafted by machine:** the KJV-to-Greek alignment (39 of 40 right in a sample checked by Claude, `reports/alignment-sample.md`) the KJV-to-Hebrew links for the names of God (40 of 40 right in a random sample and 20 of 20 in a sample of the rarer forms, checked by Claude, `reports/hebrew-names-sample.md`) and speakers with basis `drafted` (23 of 24 named speakers right; most drafted spans are left without a speaker rather than guessed, `reports/speaker-sample.md`).

## Rules the data keeps

- One occurrence of a name is one individual. Where a verse names two people called James, each occurrence is assigned one at a time, with a reason (`curation/occurrence_choices.csv`) and the build refuses to run if any word is claimed twice.
- Every relationship carries an exact quote from its verse and its character span; the build checks both.
- A person the text does not name gets an `unnamed` id per account, labelled with a lowercase description from the text, never an invented name. Its mentions are the exact describing phrase, which never shares a word with a name. Two accounts of the same person are linked by a `same_as` claim with a reason, not merged.
- One speaker per character: when Peter quotes Jesus (Acts 11:16), the quoted words stay Jesus's and are marked "quoted by peter".
- Dates: Acts states none, so birth and death are claims marked "not stated". A chronology's dates can appear only as a labelled view from the optional layer. A test scans every query result for bare years.
- "Contemporaries" means named in the same verse and placed in New Testament times by TIPNR. It does not claim the two met.

## License

Free to use for anyone, personal or business: see LICENSE-BINARIES.md. The source code is licensed under the PolyForm Noncommercial License 1.0.0 (LICENSE): you may not use or incorporate it in a commercial product or project. This license covers the code only. The Bible text and data keep their own source terms; see [ATTRIBUTION.md](ATTRIBUTION.md). For other licensing, contact kilrkrow on GitHub (https://github.com/kilrkrow).
