# Ruth as a laid-out edition, built by pgDoc

How close can this project's data, plus [pgDoc](https://github.com/kilrkrow/programmatic-document-creation) as it stands, get
to a freshly laid-out Bible, the kind with readable paragraphs and genealogies set as lists? This folder is the answer
for Ruth. It uses our own rules and our own look. It copies no other edition's palette, categories or layout rules, and
it is not offered as an alternative to any product.

| | |
|---|---|
| ![Ruth, page 1](images/ruth-page-1.png) | ![Ruth 4:18-22, one generation per line](images/ruth-genealogy-split.png) |
| Page 1: KJV paragraphs, chapter opening, verse numbers, LORD in small capitals, the translators' supplied words in italic, people, places and groups marked. | Ruth 4:18-22 one generation per line. This needs pgDoc's `split` action, which is a prototype and not in pgDoc yet (see below). |

![pgDoc's editor with the Ruth project open](images/pgdoc-editor-ruth.png)

pgDoc's desktop editor with `ruth.pgproj` open. The styles of this edition are on the left with their counts, the
rules below them, the document in the middle with every span marked, and "0 gaps" at the bottom.

## How it works

The page is not laid out here. This project writes what pgDoc reads, and pgDoc's own ingest does the layout.

1. **Source** (`ruth-kjv-source.docx`): the KJV as plainly published. It has the book title, a heading per chapter,
   the KJV's own paragraphs, verse numbers in superscript and supplied words in italic, all taken from the
   open-bibles OSIS file. It holds no layout decisions.
2. **Template** (`ruth-template.docx`): this edition's look. A 6 x 9 in page, a running head, page numbers, and the
   paragraph and character styles the rules assign.
3. **Rules** (`ruth.pgrules.yaml`): the layout, written as pgDoc rules.
   [`ruth-base.pgrules.yaml`](ruth-base.pgrules.yaml) is written by hand: title, chapters as sections, the first
   paragraph unindented, the genealogy set apart, verse numbers, LORD. The name rules are generated from the index
   of Ruth.

```
python build/make_edition.py                                   # source, template, rules -> dist/edition/ruth/
python build/make_edition.py --pgdoc D:/_dev/programmatic-document-creation
                                                               # also: pgDoc ingest + generate, and ruth.pgproj
python build/make_edition.py --split --pgdoc <pgDoc with split>   # one generation per line -> dist/edition/ruth-split/
```

With `--pgdoc` the output is `ruth-edition.docx`, `ruth.pgdoc`, `ingest-report.json`, and `ruth.pgproj`, a project
the desktop editor opens with the source linked live. The ingest runs with `--strict`, so a gap or a style missing
from the template fails the build.

**Names.** pgDoc's rules can only look at a paragraph's text, so the index is turned into span rules:

- A name gets a word rule only when every whole-word occurrence of it in Ruth is a mention of one kind.
- Otherwise each mention gets a rule anchored on the words just before it. For example, "land of Judah" (1:7) is
  a place and "unto Judah" (4:12) is a person.
- The build replays the rules the way pgDoc applies them, and fails unless they style exactly the 123 indexed
  people, places and groups.
- LORD and Almighty are not painted as names. LORD gets the small capitals of KJV printings.

## What is done, and with what

| Feature | Status |
|---|---|
| The KJV's own paragraphs, not a verse per line | done, stock pgDoc |
| Book title, chapter openings, first paragraph unindented, running head, page numbers, 6 x 9 in page | done, stock pgDoc |
| Verse numbers small and grey; LORD in small capitals; supplied words in italic | done, stock pgDoc (span rules) |
| People, places and groups marked, exactly as indexed (Judah the land vs Judah the patriarch) | done, stock pgDoc (generated span rules) |
| Genealogy set off from the story | done, stock pgDoc |
| Genealogy one generation per line | prototype: needs pgDoc's `split` action |
| Credits for the text and the name data | done, carried in the source for now |
| Opens and edits in pgDoc's editor, 0 gaps | done (`ruth.pgproj`) |

## What pgDoc needs next, found by doing this

1. **Spaces next to styled words are lost** (a bug). pgDoc writes run text without `xml:space="preserve"`, so Word
   drops the space at the edge of every styled run: "of Moab" prints as "ofMoab"
   ([what stock pgDoc prints](images/ruth-page-1-stock-pgdoc.png)). It hits any document with mid-sentence bold,
   italic or span styles. The fix is one line in `InlineFormatter.ToRuns`.
2. **`split`**, one paragraph per list item. INGEST-RULES lists it as an action. A prototype was written to make the
   pictures above: `then: { style: GenealogyList, split: { before: <pattern>, style: GenealogyItem } }`. It cuts
   before each match, and the first piece keeps the rule's style. Emphasis and spans are clipped to each piece.
3. **Annotation sources** (INGEST-RULES slice 10). They would replace the generated name rules with the index joined
   by verse and character span. They would also let a genealogy be found by its `parent_of` edges rather than by
   the word "begat".
4. **Generated attribution and indexes** (slice 11). Credits that travel with the data, and a names index at the
   back. For now the credits are part of the source.
5. **A chapter style other than Heading 1.** Sections always come out as Heading 1, so the template's Heading 1 is
   the chapter opening.

Beyond pgDoc, more of a fresh layout needs data this project does not have for Ruth yet:

- Poetry lines, such as Ruth 1:16-17 set as verse.
- Who is speaking. Curated speeches exist for Acts only.
- Section headings of our own writing.
