# John: every name, checked by Claude

John is the sixth book with names indexed, after Acts, Ruth, Mark, Matthew and Luke. It is the "names first" half of
slice 8 of `docs/relations-plan.md`: no relationship is drafted here. John already had its Greek and speaker layers;
now its names are indexed too. Claude (Claude Code), not a person, read every mention in John in its verse. This file
records the verdict for each entity, and `tests/test_john.py` fails if an entity named in John is missing here. Counts
are mentions in John: 778 mentions of 82 entities.

Every capitalised name token in John has an id (`tests/name_scan.py`, gate 3), and every TIPNR reference in John has a
KJV surface form or a dropped reference with its reason (`dist/build-report.json`, `curation/mention_corrections.csv`).
Each name's mention count equals the number of times it occurs in the KJV text of John, except the divine names
(tagged only where TIPNR tags them, which in John is nowhere), 'a devil' where it is not Satan (see Satan), and
'Galilee' inside 'the sea of Galilee'. Adding John changes no mention, entity or edge in Acts, Ruth, Mark, Matthew or
Luke. The speakers John's speech layer already named (Nicodemus, Nathanael, Martha, Mary of Bethany, Mary Magdalene)
keep their ids; TIPNR's records now supply those entities.

## People

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jesus` | Christ, JESUS, Jesus, Jesus’, Lord | 291 | correct. 'Jesus', 'Christ', 'JESUS' (19:19, the title on the cross) and 'Lord' where it is said to him (for example 11:21, 13:6-9, 21:15-21) or of him (21:7 'It is the Lord'). Seven verses name Jesus only in the KJV (Textus Receptus), for example 4:46, 8:20 and 11:45, and two read 'Christ' (4:42, 6:69); they are added in `mention_corrections.csv`. 'the Christ' in the Baptist's denials (1:20, 1:25, 3:28) and the crowd's questions (7:26-42) is linked as TIPNR has it: the Messiah they speak of is Jesus. 'Messias' (1:41, 4:25) is TIPNR's separate title (see `messiah`). |
| `peter` | Cephas, Peter, Peter’s, Simon | 57 | correct. 'Simon', 'Simon Peter' (two mentions each time), 'Peter' and 'Cephas' (1:42). 'Simon, son of Jonas' (21:15-17) is Peter, and 'Jonas' is his father. |
| `pilate` | Pilate | 21 | correct. Chapters 18 and 19. 19:5 'And Pilate saith unto them' names him only in the KJV (Textus Receptus) and is added. |
| `john-the-baptist` | John, John’s | 20 | correct. Every 'John' in John is the Baptist: 1:6 'a man sent from God, whose name was John', chapters 1, 3, 4, 5 and 10. The apostle John is not named in this gospel. |
| `judas-iscariot` | Iscariot, Judas | 13 | correct. 'Judas Iscariot' (6:71, 12:4, 13:2, 13:26) is two mentions; 'Judas' in 13:29 and 18:2-5. 14:22 'Judas saith unto him, not Iscariot': the word 'Iscariot' there is linked to him, as the name of the one Judas is not; the 'Judas' who speaks is the other apostle (`occurrence_choices.csv`). |
| `moses` | Moses, Moses’ | 13 | correct. Moses the lawgiver. |
| `philip-the-apostle` | Philip | 12 | correct. 1:43-48, 6:5-7, 12:21-22, 14:8-9. |
| `abraham` | Abraham, Abraham’s | 11 | correct. The patriarch (chapter 8). |
| `lazarus-of-bethany` | Lazarus | 11 | correct. Chapters 11 and 12. A new id (`ids.csv`): TIPNR's name alone would read 'lazarus', easily taken for the beggar of Luke 16 (`lazarus-the-beggar`). |
| `thomas` | Didymus, Thomas | 11 | correct. 'Thomas' and 'Didymus' (11:16, 20:24, 21:2), two names of one man, so two mentions where both stand. |
| `martha` | Martha | 9 | correct. Chapters 11 and 12. The id is the one John's speakers use (`entities_more.csv`), as in Luke. |
| `mary-of-bethany` | Mary | 9 | correct. Chapter 11 and 12:3. 11:2 'It was that Mary which anointed the Lord'. |
| `nathanael` | Nathanael | 6 | correct. 1:45-49 and 21:2 'Nathanael of Cana in Galilee'. The id is the one John's speakers use. |
| `andrew` | Andrew | 5 | correct. 1:40, 1:44, 6:8, 12:22 (twice). |
| `caiaphas` | Caiaphas | 5 | correct. 11:49, 18:13-14, 18:24, 18:28. |
| `mary-magdalene` | Mary | 5 | correct. 19:25 'Mary Magdalene' (the second Mary of the verse, `occurrence_choices.csv`), 20:1, 20:11, 20:16, 20:18. |
| `nicodemus` | Nicodemus | 5 | correct. 3:1-9, 7:50, 19:39. The id is the one John's speakers use. |
| `isaiah` | Esaias | 4 | correct. The KJV writes 'Esaias' (1:23, 12:38-41). |
| `jona-father-of-peter` | Jona, Jonas | 4 | correct. 1:42 'Simon the son of Jona' and 21:15-17 'Simon, son of Jonas'. TIPNR's name for him is John (the Greek of the critical text reads Ioannes); the KJV (Textus Receptus) reads Jona, so the id and label give the KJV name (`ids.csv`). |
| `simon-father-of-judas` | Simon, Simon’s | 4 | correct. 6:71 'Judas Iscariot the son of Simon', 12:4 and 13:2 'Simon's son', 13:26. A new id (`ids.csv`), not any other Simon. |
| `jacob` | Jacob, Jacob’s | 3 | correct. The patriarch: 4:5 'the parcel of ground that Jacob gave to his son Joseph', 4:6 'Jacob's well', 4:12 'our father Jacob'. 1:47 'an Israelite indeed', which TIPNR lists under Jacob (Israel), goes to the people (see `israel`). |
| `annas` | Annas | 2 | correct. 18:13, 18:24. |
| `barabbas` | Barabbas | 2 | correct. 18:40 twice. |
| `david` | David | 2 | correct. 7:42 'the seed of David ... where David was'. |
| `elijah` | Elias | 2 | correct. 'Art thou Elias?' (1:21, 1:25). |
| `joseph-husband-of-mary` | Joseph | 2 | correct. 1:45 and 6:42 'the son of Joseph'. |
| `alphaeus` | Cleophas | 1 | correct as TIPNR has it, but see Open decisions. 19:25 'Mary the wife of Cleophas': TIPNR identifies Cleophas (Clopas) with Alphaeus. John does not say so. Luke's Cleopas (24:18) is split out as his own person; Clopas is kept here because the Mary of this verse is linked, as TIPNR has it, to the mother of James. |
| `joseph-of-arimathaea` | Joseph | 1 | correct. 19:38. |
| `joseph-son-of-jacob` | Joseph | 1 | correct. 4:5 'his son Joseph': the patriarch, with the id from Acts. |
| `judas-the-apostle` | Judas | 1 | correct. 14:22 'Judas saith unto him, not Iscariot': the apostle who is not Iscariot (`occurrence_choices.csv`). |
| `malchus` | Malchus | 1 | correct. 18:10 'The servant's name was Malchus'. |
| `mary-mother-of-james` | Mary | 1 | correct as TIPNR has it. 19:25 'Mary the wife of Cleophas', the first Mary of the verse (`occurrence_choices.csv`). TIPNR identifies her with Mary the mother of James the less and of Joses (Mark 15:40); John does not say so. See Open decisions. |
| `solomon` | Solomon’s | 1 | correct. 10:23 'Solomon's porch'. |
| `zebedee` | Zebedee | 1 | correct. 21:2 'the sons of Zebedee'. |

## Places

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `galilee` | Galilee | 16 | correct. The region, including 'Cana of Galilee' and 'Bethsaida of Galilee'. 'Galilee' in 'the sea of Galilee' (6:1) is the lake. |
| `jerusalem` | Jerusalem, Sion | 14 | correct. 'Jerusalem', and 'daughter of Sion' (12:15), which TIPNR files under Jerusalem. |
| `judea` | Jewry, Judaea | 7 | correct. 'Judaea', and 'Jewry' (7:1 'he would not walk in Jewry'). 3:22 'the land of Judaea', which TIPNR lists under the tribe of Judah, is retargeted here: the KJV spells it Judaea, as everywhere else in John. |
| `capernaum` | Capernaum | 5 | correct. 2:12, 4:46, 6:17, 6:24, 6:59. |
| `nazareth` | NAZARETH, Nazareth | 5 | correct. 'Jesus of Nazareth' and 'NAZARETH' on the cross (19:19), in capitals (`kjv_forms.csv`). |
| `samaria` | Samaria | 5 | correct. 4:4-9 ('a woman of Samaria' twice in 4:9). |
| `cana` | Cana | 4 | correct. 'Cana of Galilee' (2:1, 2:11, 4:46, 21:2). TIPNR files it under Kanah (Joshua 19:28); the id and label give the name John uses (`ids.csv`). |
| `bethany` | Bethany | 3 | correct. Lazarus's town (11:1, 11:18, 12:1). Not Bethabara beyond Jordan (1:28). |
| `jordan` | Jordan | 3 | correct. 'beyond Jordan' (1:28, 3:26, 10:40). |
| `magdala` | Magdalene | 3 | correct as TIPNR has it. 'Magdalene' in 19:25, 20:1, 20:18, as in the other gospels. |
| `sea-of-galilee` | Tiberias, sea of Galilee | 3 | correct. 6:1 'the sea of Galilee, which is the sea of Tiberias' (two names, two mentions) and 21:1 'the sea of Tiberias'. |
| `bethsaida` | Bethsaida | 2 | correct. 1:44, 12:21. |
| `gabbatha` | Gabbatha, Pavement | 2 | correct. 19:13 'a place that is called the Pavement, but in the Hebrew, Gabbatha': the two names of one place, so two mentions. |
| `siloam` | Siloam | 2 | correct. 9:7 and 9:11 'the pool of Siloam'. The id is from Luke 13:4 (the tower in Siloam). |
| `aenon` | Aenon | 1 | correct. 3:23 'Aenon near to Salim'. |
| `arimathaea` | Arimathaea | 1 | correct. 19:38. |
| `beth-barah` | Bethabara | 1 | correct as TIPNR has it. 1:28 'Bethabara beyond Jordan', which TIPNR files under Beth-barah (Judges 7:24); the label gives the KJV name (`ids.csv`). |
| `bethesda` | Bethesda | 1 | correct. 5:2 'called in the Hebrew tongue Bethesda'. |
| `bethlehem` | Bethlehem | 1 | correct. 7:42. |
| `ephraim` | Ephraim | 1 | correct. 11:54 'a city called Ephraim'. |
| `golgotha` | Golgotha | 1 | correct. 19:17 'called in the Hebrew Golgotha'. |
| `kidron` | Cedron | 1 | correct. 18:1 'the brook Cedron'. |
| `olives-mount` | Olives | 1 | correct. 8:1 'the mount of Olives'. |
| `salim` | Salim | 1 | correct. 3:23. |
| `sheep-gate` | sheep market | 1 | correct as TIPNR has it. 5:2 'by the sheep market a pool': TIPNR's Sheep Gate (Nehemiah 3:1). The KJV writes it in lower case and supplies 'market', so the surface is the phrase (`mention_corrections.csv`). |
| `sychar` | Sychar | 1 | correct. 4:5. |
| `tiberias` | Tiberias | 1 | correct. 6:23 'there came other boats from Tiberias': the town. TIPNR files it under Rakkath (Joshua 19:35); the id and label give the name John uses (`ids.csv`). 'the sea of Tiberias' is the lake (see `sea-of-galilee`). |

## Groups and others

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jews` | JEWS, Jew, Jews, Jews’ | 70 | correct. 'the Jews' (70 mentions in all), 'a Jew' (4:9, 18:35), 'the Jews' passover' and 'THE KING OF THE JEWS' (19:19), which TIPNR lists under the tribe of Judah and is retargeted to the people, as in Mark 15:26. |
| `pharisee` | Pharisees | 20 | correct. The sect. |
| `sabbath` | sabbath, week | 13 | correct. 'sabbath' in lower case; 'week' in 20:1 and 20:19 ('the first day of the week'), as in Acts 20:7. |
| `passover` | passover | 10 | correct. In lower case. |
| `rabbi` | Rabbi, Rabboni | 6 | correct. 'Rabbi' (1:38, 1:49, 3:2, 3:26, 6:25) and 'Rabboni' (20:16). TIPNR also lists 4:31, 9:2 and 11:8, where the KJV translates the word as 'Master'; those references are dropped. |
| `israel` | Israel, Israelite | 5 | correct. The people: 1:31, 1:49 and 12:13 'King of Israel', 3:10 'a master of Israel', and 1:47 'an Israelite indeed', now a gentilic of Israel (`gentilics.csv`) rather than the patriarch, as TIPNR lists it. |
| `hebrews` | Hebrew | 4 | correct by the rule Acts uses. 'in the Hebrew tongue' (5:2), 'in the Hebrew' (19:13, 19:17) and 19:20 'written in Hebrew': the language, linked to the Hebrews as in Acts 21:40. |
| `samaritans` | Samaritan, Samaritans | 4 | correct. 4:9, 4:39-40, and 8:48 'thou art a Samaritan'. |
| `caesar` | Caesar, Caesar’s | 3 | correct. 19:12 twice ('Caesar's friend', 'speaketh against Caesar'), 19:15. |
| `preparation-festival` | preparation | 3 | correct. 19:14 'the preparation of the passover', 19:31, 19:42 'the Jews' preparation day'. |
| `satan` | Satan, devil | 3 | correct. 'Satan' (13:27) and 'the devil' where it is Satan: 8:44 'your father the devil' and 13:2. 'a devil' elsewhere is not linked: a demon in 7:20, 8:48-52 and 10:20-21, and 6:70 'one of you is a devil', said of Judas. |
| `gentiles` | Gentiles | 2 | correct. 7:35 twice. |
| `greeks` | Greek, Greeks | 2 | correct. 12:20 'certain Greeks', and 19:20 'in ... Greek' (the language, as in Acts). |
| `messiah` | Messias | 2 | correct as TIPNR has it. 1:41 'We have found the Messias' and 4:25 'I know that Messias cometh': TIPNR files the title on its own, not under Jesus. The 'Christ' that interprets it in the same verses is linked to Jesus. |
| `booths-festival` | tabernacles | 1 | correct. 7:2 'the Jews' feast of tabernacles', in lower case (`kjv_forms.csv`). |
| `dedication-festival` | dedication | 1 | correct. 10:22 'the feast of the dedication', in lower case (`kjv_forms.csv`). |
| `galileans` | Galilaeans | 1 | correct. 4:45 'the Galilaeans received him'. |
| `hosanna` | Hosanna | 1 | correct as TIPNR has it. 12:13. |
| `latin` | Latin | 1 | correct. 19:20. |
| `levites` | Levites | 1 | correct. 1:19. |
| `romans` | Romans | 1 | correct. 11:48 'the Romans shall come'. |

## Dropped references

TIPNR references in John with no name in the KJV verse are dropped in `curation/mention_corrections.csv`, each with its
reason. They are Annas's daughter (18:13), the Aramaic of 20:16 (the KJV does not say what language she spoke), and
three places where 'Rabbi' is translated 'Master'. The unnamed people need rows in `curation/unnamed.csv` before John's
relationships are drafted: the woman of Samaria, the nobleman and his son, the man at Bethesda, the man born blind, the
disciple whom Jesus loved, Jesus's mother (named only as 'the mother of Jesus' in John) and her sister.

## Open decisions

- **Divine names.** TIPNR tags no divine name in John, so 'God', 'the Father' and 'Lord' (where it is God) are not
  mentions. 'Comforter' (14:16, 14:26, 15:26, 16:7), the Holy Spirit, is left out of the name scan for the same
  reason (`tests/name_scan.py`).
- **TIPNR's identifications** kept here: Cleophas with Alphaeus, and so Mary the wife of Cleophas with Mary the mother
  of James (19:25), as in the other gospels. Luke's Cleopas is split out because nothing links him to either; here
  the link runs through the Mary of 19:25, and splitting it would mean a fourth Mary as well. A reader who wants the
  three Marys of 19:25 kept apart from the synoptic women would split both.
- **Languages.** 'Hebrew' and 'Greek' are linked to the peoples, as in Acts; only 'Latin' has a language entity.
