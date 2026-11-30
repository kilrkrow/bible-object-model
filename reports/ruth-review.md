# Ruth: every name, checked by Claude

Ruth is the second book with names indexed (after Acts). Every mention in Ruth was read in its verse by Claude (Claude Code), not by a person; this file records the
verdict for each entity, and `tests/test_ruth.py` fails if an entity named in Ruth is missing here. Counts are mentions in
Ruth. The mention count equals the number of times the name occurs in the KJV text of Ruth for every name except
`LORD` (see "Open decisions").

## People

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `naomi` | Naomi, Naomi’s, Mara | 22 | correct. 'Call me Mara' (1:20) is Naomi naming herself, and TIPNR files Mara under her. |
| `boaz` | Boaz | 20 | correct. Boaz of Bethlehem, kinsman of Elimelech (2:1). |
| `ruth` | Ruth | 12 | correct. |
| `elimelech` | Elimelech, Elimelech’s | 6 | correct. |
| `mahlon` | Mahlon, Mahlon’s | 4 | correct. |
| `chilion` | Chilion, Chilion’s | 3 | correct. |
| `orpah` | Orpah | 2 | correct. |
| `obed` | Obed | 3 | correct. Son of Boaz and Ruth. |
| `jesse` | Jesse | 3 | correct. Father of David. |
| `david` | David | 2 | correct. King David (4:17, 4:22). |
| `perez` | Pharez | 3 | correct. The KJV spells Perez 'Pharez'. Son of Judah and Tamar. |
| `hezron` | Hezron | 2 | correct. Hezron son of Perez (not Hezron son of Reuben). |
| `ram` | Ram | 2 | correct. Ram son of Hezron. |
| `amminadab` | Amminadab | 2 | correct. |
| `nahshon` | Nahshon | 2 | correct. |
| `salmon` | Salmon | 2 | correct. |
| `tamar` | Tamar | 1 | correct. Judah's daughter-in-law, mother of Perez (not David's daughter). |
| `judah` | Judah | 1 | correct, after the split below. 4:12 'whom Tamar bare unto Judah' is the patriarch. TIPNR's brief for this record ('Israelite tribe, kingdom, and province') describes the tribe; the label says 'son of Jacob'. |
| `rachel` | Rachel | 1 | correct. Jacob's wife (4:11). |
| `leah` | Leah | 1 | correct. Jacob's wife (4:11). |

## Places

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `moab` | Moab | 8 | correct. 'the country of Moab', 'the women of Moab'. |
| `bethlehem` | Bethlehem, Bethlehemjudah, Ephratah | 8 | correct. The KJV writes 'Bethlehemjudah' as one word (1:1, 1:2), so it is one mention of Bethlehem (`curation/kjv_forms.csv`). TIPNR files 'Ephratah' (4:11) under Bethlehem. |
| `judah-land` | Judah | 1 | correct. 'the land of Judah' (1:7) is the territory. TIPNR files it under the patriarch; it is split out by `curation/extra_entities.csv` and a `retarget` in `curation/mention_corrections.csv`. |

## Groups and others

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `moabites` | Moabitess, Moabitish | 6 | correct. 'Ruth the Moabitess', 'the Moabitish damsel'. These are gentilic forms (`curation/gentilics.csv`), and they are what TIPNR's Moab references at 2:2, 2:21, 4:5 and 4:10 point to. |
| `ephrathites` | Ephrathites | 1 | correct. 'Ephrathites of Bethlehemjudah' (1:2): the clan of Ephrathah, that is Bethlehem. |
| `israel` | Israel | 5 | correct as the people (2:12, 4:7 twice, 4:14). 4:11 'build the house of Israel' could also be read as Jacob's household; it stays with the people, like every other bare 'Israel'. |
| `lord` | LORD, Almighty | 4 | the four tagged are correct (1:20, 1:21), but only these are tagged: see "Open decisions". |

## Corrections made for Ruth

- `judah` at Ruth 1:1 and 1:2 is dropped. TIPNR links the land of Judah inside the KJV compound 'Bethlehemjudah', which is one word and is linked to Bethlehem.
- `judah` at Ruth 1:7 is retargeted to `judah-land`.
- 'Bethlehemjudah' is added as a KJV spelling of Bethlehem.
- 'Moabitess', 'Moabitish' and 'Ephrathite' are added as gentilic forms.

After these, every TIPNR reference in Ruth has a KJV surface form (`dist/build-report.json`), and the Acts mentions are
unchanged.

## Relationships

There are 26 relationships in `curation/edges.csv`, each with its verse and exact quote:

- The family of Elimelech: wife, two sons, brothers.
- The marriages: Mahlon and Ruth (4:10), Boaz and Ruth (4:13), Chilion and Orpah.
- Boaz as kin of Elimelech (2:1).
- The genealogy of 4:18 to 22, Pharez to David, and Tamar and Judah as Pharez's parents (4:12).
- Ruth as Obed's mother (4:13, named in 4:17).
- The journeys: Moab (1:2) and back to Bethlehem (1:19).

One relationship is inferred, not stated, and says so in its `basis`. Chilion and Orpah: 1:4 names the two sons' wives
without pairing them, and 4:10 makes Ruth Mahlon's wife.

Left out on purpose: 'There is a son born to Naomi' (4:17) is not parentage, and Rachel and Leah 'did build the house of
Israel' (4:11) does not state a marriage in this verse.

## Open decisions

- **Divine names.** TIPNR tags 'LORD' and 'Almighty' only in Naomi's lament (1:20, 1:21), so 4 of the 20 divine names
  in Ruth are mentions (18 'LORD', 2 'Almighty'). Acts has the same partial tagging (`lord` at 7:48 and 16:17). The
  plan in `tests/name_scan.py` is to model divine names as their own layer later, not to patch one book.
- **No Hebrew word layer.** Names show TIPNR's Strong's numbers (H…), but no Hebrew word or lemma.
