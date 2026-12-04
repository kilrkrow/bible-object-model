# Plan: relationships for the whole Bible, Gospels first

**Status:** slices 0, 1, 2, 3 and 5 built (Mark's names: `reports/mark-review.md`), and the names of slices 6 to 8 (Matthew, Luke and John: `reports/matthew-review.md`, `reports/luke-review.md`, `reports/john-review.md`); open questions decided 2026-11-29. **Written:** 2026-11-29.

## Why

The graph has 157 edges, and most of them come from Acts and Ruth. Searching for Jesus finds him, but only 12 edges:
descended from David, child of Mary, one prayer, seven sermons and two speeches in John. Nothing in Matthew, Mark or
Luke has been read for relationships. A reader expects the graph to show who Jesus called, healed, taught and ate
with, who questioned and tried him, and where he went. This plan extends the typed graph book by book, without
weakening the rule that every edge quotes its verse.

## What the build already enforces (keep all of it)

- Each edge has a subject, type, object, ref, an exact quote and its character span, and a basis.
- The build stops if a quote is not in its verse, or if either end has no mention at that ref.
- Types come from `curation/edge_types.csv`, an open list. No code names a type.
- A word belongs to one entity, and same-name people stay separate (`occurrence_choices.csv`).
- Core data is CC BY 4.0. Theographic (CC BY-SA) stays in its own file and is **not** an input to core edges.

The mention rule means **a book's names must be indexed before its relationships can be added.** Today only Acts and
Ruth are indexed (Ruth in #11, which also makes the build handle more than one book). So every book below goes
through two steps: names, then relationships.

## Approach

### Two kinds of extraction

1. **Deterministic patterns** for text with a fixed shape:
   - genealogies: "X begat Y" (Matthew 1, Genesis 5 and 11, Ruth 4, 1 Chronicles 1–9) and "which was the son of"
     (Luke 3);
   - letter openings: "Paul … unto the church … at Corinth" (mostly done);
   - travel formulas such as "came to X" and "went down to X", proposed as drafts only, because the subject often
     has to be resolved.

   A script writes these rows, and the same checks as hand rows apply.
2. **A frontier-model draft pass** for narrative. A model reads one chapter with its mentions (entity ids at
   character spans) and proposes edges. Each proposal names the types, the two ends from that chapter's mentions,
   the exact quote, and a one-line reason. Proposals go to `curation/drafts/<Book>.csv`, never straight into
   `edges.csv`.

The model never runs inside the build. Drafts are committed data, so the build stays offline and reproducible (gate
1).

### Drafted versus curated

This follows what speakers already do (curated spans plus drafted spans, with the sample accuracy reported):

- Edges carry a basis of `curated`, `pattern` or `drafted`. Draft rows that pass every build check ship as
  `drafted`. The graph and the reader draw them dashed and hide them by default, with a switch to show them.
- A person promotes a draft to `curated` by moving the row to `edges.csv`. Rejections go to
  `curation/drafts/rejected.csv` with a reason, so a later pass doesn't propose the same edge again.
- Each book's gate reports a random sample of drafted edges checked by hand, with the count right.

### What a draft may claim

- Only what the verse states. No theology, no inference across chapters, no tradition such as "Mark wrote for Peter".
- Both ends must be mentioned in the quoted verse, or one end is a pronoun resolved to a mention in the same or
  previous verse (basis `drafted+pronoun`, with the antecedent recorded).
- Parallel accounts (the same healing in Matthew, Mark and Luke) each get their own edge with their own verse. Linking
  parallels is a separate, later layer.
- Groups count as ends ("the disciples", "the Pharisees") only where the group is an entity.
- Unnamed people ("a leper", "Peter's wife's mother") need an entity first. The Gospels have many, so slice 1 adds an
  `unnamed` entity kind. See Decisions for the id scheme and for how parallel accounts are linked.

## New edge types the Gospels need

These are proposed. Each needs a row in `edge_types.csv` with an inverse, kinds and a description in plain words:

| type | inverse | meaning |
|---|---|---|
| `called` | `called_by` | subject called the object to follow (Mark 1:17, 2:14) |
| `followed` | `followed_by` | text says the subject followed the object |
| `questioned` | `questioned_by` | subject asked the object a challenging question |
| `accused` | `accused_by` | accusation before an authority |
| `betrayed` | `betrayed_by` | Judas and Jesus |
| `denied` | `denied_by` | Peter's denials |
| `tried` | `tried_by` | stood before a judge or council |
| `crucified` | `crucified_by` | including the two thieves |
| `anointed` | `anointed_by` | anointing with oil or ointment |
| `ate_with` | `ate_with` | shared a meal (symmetric) |
| `forgave` | `forgiven_by` | the text says sins were forgiven |
| `sent` | `sent_by` | sent on an errand or mission |
| `born_in` | `birthplace_of` | person and place |
| `lived_in` | `home_of` | person and place, where the text states it |

`healed`, `raised`, `taught`, `baptized`, `chose`, `visited`, `spoke` and `preached` already exist and cover much of
the narrative.

Slice 3 added all fourteen, in the categories Calling and following (`called`, `followed`, `sent`), Opposition and
trial (`questioned`, `accused`, `betrayed`, `denied`, `tried`, `crucified`), Acts done to people (`anointed`,
`ate_with`, `forgave`) and Where people lived (`born_in`, `lived_in`). `born_in` has no verse in Mark; it is there for
Matthew and Luke. The types an unnamed person can take part in (healed, raised, forgiven, crucified, a parent or
child, and others) list `unnamed` in their kinds, and the build now checks every edge's ends against its type's
kinds. In `tried`, the subject is the judge or council and the object stands trial.

Before adding them: give `edge_types.csv` a `category` column (Family, Travel and letters, Speaking, Acts done to
people, Opposition and trial, ...). The viewer then builds its filter groups from data instead of the hard-coded
`GROUPS` in `build/make_graph.py`. This is the "family tag" agreed earlier: it groups types and never replaces the
relationship itself.

## Order of books

1. **Mark** (678 verses). The shortest Gospel, mostly narrative. It sets the conventions and the gold set.
2. **Matthew** (1,071). The genealogy pattern in chapter 1, then narrative; many parallels with Mark.
3. **Luke** (1,151). The genealogy in chapter 3, birth narratives, travel.
4. **John** (879). Speeches and speakers are already done; add the narrative edges.
5. **Genesis**. Family structure for the whole Old Testament: genealogies by pattern, the patriarch narratives by draft.
6. Exodus to 2 Kings, then 1–2 Chronicles (genealogies by pattern; the build must handle hundreds of parent_of rows).
7. Prophets, the rest of the letters (`wrote_to` is mostly done), then poetry and wisdom books, which have few
   relationships.

## Slices, each a PR

| # | Slice | Done when |
|---|---|---|
| 0 | `category` column in `edge_types.csv`; the viewer reads groups from data | the viewer's groups match today's; a test fails if a type has no category |
| 1 | `unnamed` entity kind and `curation/parallels.csv` (`same_as`); basis values `pattern`, `drafted`, `drafted+pronoun`; a `curation/drafts/` loader with the same checks as `edges.csv` | a draft row with a wrong quote or a missing mention fails the build; drafted edges are queryable and filterable |
| 2 | Index the names of Mark (as Ruth did in #11) | every name token in Mark has an id; same-name people separated by hand |
| 3 | The Gospel edge types above (the subset Mark needs) | each has its inverse, kinds, category and description |
| 4 | Mark relationships: model draft plus review | Mark gold set passes (below); a random 40 drafted edges checked by hand, at least 38 right; the report is in `reports/` |
| 5 | Genealogy pattern script (Matthew 1, Luke 3, Genesis 5 and 11, Ruth 4 as the test) | Ruth 4's existing hand edges are reproduced exactly by the script |
| 6–8 | Matthew, Luke, John narrative edges, each with names first | the same gates as Mark |
| 9 | Graph scale: open centred on a search result with its neighbours (one or two hops); a book filter; drafted edges shown dashed | the page stays responsive with 5,000+ edges; Jesus's neighbourhood loads from the search box |

Slice 9 can run alongside 2–4, because today's graph draws everything at once and won't cope with thousands of edges.

Slice 5 is `build/genealogy.py` (see `curation/patterns/README.md`). It finds 145 links in Matthew 1, Luke 3 and
Genesis 5 and 11, and reproduces the nine "begat" rows of Ruth 4:18-22 exactly. Until Matthew, Luke and Genesis are
name-indexed, those links wait in `curation/patterns/waiting.csv`; rerun the script after indexing to load them.

## The Mark gold set (written before the draft pass is run)

A fixed list of edges the pass must find, each with its verse. It includes at least:

- John baptized Jesus (1:9)
- Jesus called Simon and Andrew (1:16–17), and James and John (1:19–20)
- Jesus healed Simon's wife's mother (1:30–31), the leper (1:40–42) and the paralytic (2:3–12, together with
  forgiving him)
- Jesus called Levi (2:14) and ate with publicans and sinners (2:15)
- Jesus chose the twelve (3:14–19)
- Jairus's daughter raised (5:41–42)
- Herod killed John (6:16–27)
- Peter denied Jesus (14:66–72), Judas betrayed him (14:44–46), he was tried before the council (14:53–64) and before
  Pilate (15:1–15), and crucified (15:24)

The list is written into a test before the pass runs, so the pass is measured against it, not tuned to it.

## Running the model pass

- Input per chapter: the KJV text with mention spans and ids, the edge-type list with descriptions, and these rules.
  Output: CSV rows only.
- One chapter per call, and Mark is 16 calls, so a person can review the run. Drafting uses a frontier model (Grok
  Bot), and checking uses a different one (Claude Code). A local model (Ollama) may give a second opinion, but its
  disagreements are only flags for review.
- Record the model, date and prompt version in a header comment of each draft file. That describes how the draft was
  made, not the build.

## Non-goals

- Linking parallel passages beyond `same_as` for unnamed people, dating events, and sequence-of-events (a later
  layer; the reader already reserves a tile).
- Any edge from Theographic or other share-alike data in core.
- Copying any commercial study Bible's categories, colours or tagged data.

## Who does what

Rule: **the model that drafts edges never grades them.**

| Work | Who |
|---|---|
| Slices 0, 1, 2, 3, 5, 9 (code and name indexing) | Claude Code |
| Mark gold set, written from the text before the pipeline exists; Claude reviews it, then it goes into the test | Grok Bot |
| Draft pass (slice 4, later 6–8), one chapter per run, to `curation/drafts/<Book>.csv` with model, date and prompt version in the header | Grok Bot |
| The 40-edge hand check of each book's drafts | Claude Code |
| Optional local Ollama second opinion (review flags only) | either |
| Deploys of the live site | Grok Bot |

Order: merge this plan, then slices 0 and 1 (Claude) alongside the gold set (Grok), then slice 2, then slice 4.

## Decisions (2026-11-29)

1. **Drafted edges in the public graph:** they ship drawn dashed and hidden by default until curated.
2. **Review:** a second frontier model cross-checks, as in "Who does what", plus a maintainer spot sample.
3. **Unnamed people:**
   - **One id per account, never renamed.** The id is a short description plus the verse that introduces the person
     in that account: `leper-mark-1-40`, `leper-matt-8-2`, `leper-luke-5-12`. Ids stay stable when accounts are
     linked later.
   - **Mentions work without a Strong's number.** A mention is a character span, so the noun phrase ("a leper") and
     the pronouns that follow ("him", basis `drafted+pronoun`) link to the id as names do. The Greek layer can still
     align "leper" to its lemma, but the link doesn't depend on it.
   - **Parallels are linked by a `same_as` edge, not by merging ids.** `curation/parallels.csv` gives the two ids, a
     ref and quote from each account, and a reason. The reader and graph show a linked group as one person, labelled
     "The leper (Mark 1:40; Matt 8:2; Luke 5:12)", and you can expand it to each account.
   - **Why not one shared id:** the accounts don't always agree on who or how many. Mark has one demoniac at Gadara
     and Matthew has two. Mark has one blind man at Jericho (Bartimaeus) and Matthew has two. There are several
     anointing women. A shared id would force a harmonisation the text doesn't state. A `same_as` edge records it as
     a claim, and where the accounts differ in number it is simply left out.
   - **Label:** a lowercase description from the text, never an invented name ("the leper", "Peter's wife's
     mother", "the woman with an issue of blood").
