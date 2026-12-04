# Mark: every name, checked by Claude

Mark is the third book with names indexed, after Acts and Ruth. It is slice 2 of `docs/relations-plan.md`: a book's
names come before its relationships. Claude (Claude Code), not a person, read every mention in Mark in its verse. This
file records the verdict for each entity, and `tests/test_mark.py` fails if an entity named in Mark is missing here.
Counts are mentions in Mark: 420 mentions of 94 entities.

Every capitalised name token in Mark has an id (`tests/name_scan.py`, gate 3), and every TIPNR reference in Mark has a
KJV surface form (`dist/build-report.json`). Each name's mention count equals the number of times it occurs in the KJV
text of Mark. The exceptions are the divine names, which are tagged only where TIPNR tags them, and 'Christ' in
13:6 and 13:21 (see Jesus). Adding Mark changes no mention, entity or edge in Acts or Ruth.

## People

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jesus` | Christ, Jesus, Lord | 104 | correct. 'Jesus' (97), 'Christ' (6) and 'Lord' (10:51, the blind man to Jesus). Ten verses name Jesus only in the KJV (Textus Receptus), for example 1:41 and 16:9; they are added in `mention_corrections.csv`. 12:29 links only 'Jesus': the 'Lord' of the Shema he quotes is God. 'Christ' in 13:6 and 13:21 is the title as false claimants use it ('I am Christ', 'Lo, here is Christ'), so it is not linked; 13:22 'false Christs' likewise. |
| `peter` | Peter, Simon, Simon’s | 25 | correct. 'Simon' until 3:16 ('Simon he surnamed Peter'), then 'Peter', and 'Simon' again when Jesus addresses him (14:37). TIPNR also lists 16:6; the KJV names him in 16:7 ('tell his disciples and Peter'), so the 16:6 reference is dropped. |
| `john-the-baptist` | John, John the Baptist | 16 | correct. 'John the Baptist' is one mention where the KJV writes the title (6:14, 6:24, 6:25, 8:28); 'John' alone in 1:4 to 1:14, 2:18 (twice), 6:16 to 6:20 and 11:30 to 11:32 is the Baptist by context. |
| `james-son-of-zebedee` | James | 11 | correct. Both Jameses in 3:17 ('James the son of Zebedee, and John the brother of James') and in 5:37 are the son of Zebedee. |
| `john-the-apostle` | John | 10 | correct. The son of Zebedee, from 1:19 on, and 9:38 ('John answered him'). TIPNR files 'Boanerges' (3:17) under him; it is split out as a group for both brothers (see `boanerges`). |
| `pilate` | Pilate | 10 | correct. Pontius Pilate, chapter 15. |
| `elijah` | Elias | 9 | correct. The KJV writes 'Elias' (6:15, 8:28, chapter 9, 15:35-36). |
| `herod-antipas` | Herod | 8 | correct. 'King Herod' who beheaded John (6:14 to 6:22), and 'the leaven of Herod' (8:15). |
| `moses` | Moses | 8 | correct. Moses the lawgiver (1:44, 7:10, 9:4-5, 10:3-4, 12:19, 12:26). |
| `david` | David | 7 | correct. King David. |
| `judas-iscariot` | Iscariot, Judas | 5 | correct. 'Judas Iscariot' (3:19, 14:10) is two mentions, as in Acts; 'Judas' alone in 14:43. |
| `andrew` | Andrew | 4 | correct. Simon's brother (1:16). |
| `mary-magdalene` | Mary | 4 | correct. The first Mary of 15:40, 15:47 and 16:1, and 16:9. The word 'Magdalene' is TIPNR's place Magdala (see `magdala`). The entity was first added for John's speakers (`entities_more.csv`); TIPNR's record now supplies it, with the same id and label. |
| `zebedee` | Zebedee | 4 | correct. Father of James and John. |
| `barabbas` | Barabbas | 3 | correct. TIPNR lists 'Jesus' among Barabbas's names (a reading of some manuscripts of Matthew 27:16); as a KJV spelling it tagged Jesus in 15:15, so it is dropped (`form_drops.csv`). |
| `herodias` | Herodias, Herodias’ | 3 | correct. 6:17, 6:19, 6:22. |
| `james-son-of-alphaeus` | James | 3 | correct for 3:18 ('James the son of Alphaeus'). 15:40 'James the less' and 16:1 'Mary the mother of James' are linked to him because TIPNR identifies James the less with the son of Alphaeus; Mark does not say so. |
| `mary-mother-of-james` | Mary | 3 | correct. The second Mary of 15:40, 15:47 and 16:1. Each of these verses names two Marys, settled one occurrence at a time in `occurrence_choices.csv`. |
| `alphaeus` | Alphaeus | 2 | correct as TIPNR has it: one Alphaeus, father of Levi (2:14) and of James (3:18). Mark does not say the two are one man. |
| `joseph-of-arimathaea` | Joseph | 2 | correct. 15:43, 15:45. |
| `joses-son-of-mary` | Joses | 2 | correct. 15:40 'Mary the mother of James the less and of Joses' and 15:47 'Mary the mother of Joses'. A separate id from Jesus's brother Joses (6:3): Mark does not say they are one man. |
| `matthew` | Levi, Matthew | 2 | correct as TIPNR has it. 'Levi the son of Alphaeus' (2:14) is linked to Matthew (3:18) because TIPNR identifies them, as Matthew 9:9 does; Mark itself does not. |
| `salome` | Salome | 2 | correct. 15:40 and 16:1, with the two Marys. |
| `abiathar` | Abiathar | 1 | correct. 2:26 'in the days of Abiathar the high priest'. |
| `abraham` | Abraham | 1 | correct. 12:26. |
| `alexander-son-of-simon` | Alexander | 1 | correct. 15:21. Not Alexander of Ephesus or of the high priest's family (Acts). |
| `bartholomew` | Bartholomew | 1 | correct. 3:18. |
| `bartimaeus` | Bartimaeus | 1 | correct. 10:46. |
| `daniel` | Daniel | 1 | correct. 13:14 'spoken of by Daniel the prophet'. TIPNR's form 'Belteshazzar' does not occur. |
| `isaac` | Isaac | 1 | correct. 12:26. |
| `isaiah` | Esaias | 1 | correct. The KJV writes 'Esaias' (7:6). TIPNR also lists 1:2; the KJV (Textus Receptus) reads 'in the prophets' there, so that reference is dropped. |
| `jacob` | Jacob | 1 | correct. 12:26 'the God of Jacob': the patriarch. |
| `jairus` | Jairus | 1 | correct. 5:22, 'one of the rulers of the synagogue'. |
| `james-brother-of-jesus` | James | 1 | correct. 6:3 'the brother of James, and Joses, and of Juda, and Simon'. |
| `joses-brother-of-jesus` | Joses | 1 | correct. 6:3. |
| `juda-brother-of-jesus` | Juda | 1 | correct. The KJV spells him 'Juda' in 6:3. TIPNR's record for him is also Jude, the writer of the letter. |
| `judas-the-apostle` | Thaddaeus | 1 | correct as TIPNR has it. The KJV names him 'Thaddaeus' in 3:18; TIPNR identifies Thaddaeus with Judas the brother of James (Luke 6:16, Acts 1:13). |
| `mary-mother-of-jesus` | Mary | 1 | correct. 6:3 'the son of Mary'. TIPNR also lists her at 15:47; that Mary is 'the mother of Joses', whom 15:40 calls 'the mother of James the less and of Joses', so 15:47 goes to `mary-mother-of-james` (`occurrence_choices.csv`). |
| `philip-brother-of-herod` | Philip’s | 1 | correct. 6:17 'his brother Philip's wife': Herodias's first husband, not the apostle. |
| `philip-the-apostle` | Philip | 1 | correct. 3:18. |
| `rufus` | Rufus | 1 | correct. 15:21. TIPNR keeps him apart from the Rufus of Romans 16:13. |
| `simon-brother-of-jesus` | Simon | 1 | correct. 6:3. |
| `simon-of-cyrene` | Simon | 1 | correct. 15:21 'one Simon a Cyrenian ... the father of Alexander and Rufus'. |
| `simon-the-leper` | Simon | 1 | correct. 14:3 'in the house of Simon the leper' at Bethany. |
| `simon-the-zealot` | Simon | 1 | correct. 'Simon the Canaanite' (3:18); see `zealot` for the second word. |
| `thomas` | Thomas | 1 | correct. 3:18. |
| `timaeus` | Timaeus | 1 | correct. 10:46, Bartimaeus's father. |

## Places

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jerusalem` | Jerusalem | 11 | correct. |
| `galilee` | Galilee | 10 | correct. The region. TIPNR's Galilee and Judea records each list the other's name as a spelling (a variant reading of Luke 4:44); both spellings are dropped (`form_drops.csv`), or 'Galilee' in 3:7 was claimed by Judea. 'Galilee' in 'the sea of Galilee' is the lake (see `sea-of-galilee`). 14:70 'a Galilaean' goes to `galileans`. |
| `magdala` | Dalmanutha, Magdalene | 5 | correct as TIPNR has it. 'the parts of Dalmanutha' (8:10) is linked to Magdala, as TIPNR places it. 'Magdalene' in 'Mary Magdalene' (of Magdala) is filed here too, as TIPNR does, the way 'Ruth the Moabitess' links 'Moabitess' to the Moabites. |
| `nazareth` | Nazareth | 5 | correct. 'Jesus of Nazareth' and 1:9 'from Nazareth of Galilee'. |
| `bethany` | Bethany | 4 | correct. Near Jerusalem (11:1). |
| `jordan` | Jordan | 4 | correct. The river. |
| `judea` | Judaea | 4 | correct. The KJV writes 'Judaea'. |
| `capernaum` | Capernaum | 3 | correct. |
| `olives-mount` | Olives | 3 | correct. 'the mount of Olives'. The label is as in Acts. |
| `sea-of-galilee` | Gennesaret, sea of Galilee | 3 | correct. 'the sea of Galilee' is one mention (1:16, 7:31). TIPNR's record (Chinnereth) also covers 'the land of Gennesaret' (6:53), the plain on its shore. |
| `sidon` | Sidon | 3 | correct. 3:8, 7:24, 7:31. |
| `tyre` | Tyre | 3 | correct. 3:8, 7:24, 7:31. |
| `bethsaida` | Bethsaida | 2 | correct. 6:45, 8:22. |
| `decapolis` | Decapolis | 2 | correct. 5:20, 7:31. |
| `jericho` | Jericho | 2 | correct. Twice in 10:46. |
| `arimathaea` | Arimathaea | 1 | correct. 15:43 'Joseph of Arimathaea'. TIPNR files Arimathea under Mizpah, along with Ramah and Ramathaim-zophim. The KJV names only Arimathaea, so it is split out as its own place (`form_splits.csv`), without the identification. |
| `bethphage` | Bethphage | 1 | correct. 11:1. |
| `caesarea-philippi` | Caesarea Philippi | 1 | correct. 8:27, not Caesarea on the coast (Acts). |
| `gerasa` | Gadarenes | 1 | correct as TIPNR has it. 5:1 'the country of the Gadarenes': the KJV (Textus Receptus) reads Gadarenes, and TIPNR files the Gadarenes, Gergesenes and Gerasenes under one place. The label says so. |
| `gethsemane` | Gethsemane | 1 | correct. 14:32. |
| `golgotha` | Golgotha | 1 | correct. 15:22. TIPNR's second reference there is to 'The place of a skull', which is a translation, not a name. |
| `gomorrah` | Gomorrha | 1 | correct. The KJV writes 'Gomorrha' (6:11). |
| `idumea` | Idumaea | 1 | correct. The KJV spells it 'Idumaea' (3:8), added in `kjv_forms.csv`. |
| `praetorium` | Praetorium | 1 | correct. 15:16 'the hall, called Praetorium'. TIPNR has no record for it, so it is added in `extra_entities.csv`. |
| `sodom` | Sodom | 1 | correct. 6:11 (the verse is in the KJV, not in critical Greek texts). |

## Groups and others

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `sabbath` | sabbath, week | 13 | correct. The KJV writes 'sabbath' in lower case (`kjv_forms.csv`). In 16:2 and 16:9 'the first day of the week' translates the same Greek word, so 'week' is the mention there, as in Acts 20:7. |
| `pharisee` | Pharisees | 12 | correct. The sect. |
| `lord` | Abba, Eloi, God | 7 | only the divine names TIPNR tags are linked: 'God' in 5:7 and 15:34, 'Abba' (14:36) and 'Eloi' (15:34). See Open decisions. |
| `satan` | Beelzebub, Satan | 7 | correct. 'Satan' (1:13, 3:23, 3:26, 4:15, 8:33) and 'Beelzebub' (3:22), which TIPNR files under Satan; Jesus's answer in 3:23 treats them as one. |
| `jews` | JEWS, Jews | 6 | correct. 'the Jews' (7:3) and 'the King of the Jews' (chapter 15). 15:26 prints it in capitals ('THE KING OF THE JEWS'); TIPNR has the tribe of Judah there, and it is retargeted to the people. |
| `passover` | passover | 5 | correct. The KJV writes 'passover' in lower case (14:1, 14:12 twice, 14:14, 14:16), like 'sabbath', so the lower-case spelling is added (`kjv_forms.csv`). |
| `caesar` | Caesar, Caesar’s | 4 | correct. 12:14 to 12:17, the reigning emperor, settled by the `*` row in `occurrence_choices.csv` as in Acts (TIPNR lists Tiberius). |
| `sheol` | hell | 3 | linked as TIPNR has it, but see Open decisions. 'hell' in 9:43, 9:45 and 9:47 translates Gehenna, and TIPNR files it under Sheol. The KJV form 'hell' was added for Acts 2:27 (Hades). |
| `gentiles` | Gentiles | 2 | correct. 10:33, 10:42. |
| `herodian` | Herodians | 2 | correct. 'the Herodians' (3:6, 12:13). |
| `hosanna` | Hosanna | 2 | correct as TIPNR has it (an expression, kind other). 11:9, 11:10. |
| `israel` | Israel | 2 | correct. The people: 12:29 'Hear, O Israel' and 15:32 'the King of Israel'. |
| `boanerges` | Boanerges | 1 | correct. 3:17 'he surnamed them Boanerges': a name for both James and John, so a group of its own (`form_splits.csv`), not John alone as TIPNR files it. |
| `corban` | Corban | 1 | correct. 7:11 'It is Corban, that is to say, a gift'. TIPNR files it as a place (the temple treasury); its kind is set to other (`ids.csv`). |
| `cyrenians` | Cyrenian | 1 | correct. 15:21 'Simon a Cyrenian' (the gentilic, as in Acts). |
| `galileans` | Galilaean | 1 | correct. 14:70 'thou art a Galilaean'. |
| `greeks` | Greek | 1 | correct. 7:26 'The woman was a Greek' (TIPNR files it under Javan; the gentilic rule gives it to the Greeks, as in Acts). |
| `legion` | Legion | 1 | correct as TIPNR has it. 5:9 'My name is Legion: for we are many'. |
| `preparation-festival` | preparation | 1 | correct. 15:42 'it was the preparation, that is, the day before the sabbath', in lower case. |
| `sadducee` | Sadducees | 1 | correct. 12:18. |
| `syrophenicians` | Syrophenician | 1 | correct. 7:26 'a Syrophenician by nation'. A new gentilic (`gentilics.csv`), with Syria, under which TIPNR files it, as the parent. |
| `zealot` | Canaanite | 1 | correct as TIPNR has it. 'Simon the Canaanite' (3:18): TIPNR reads 'Canaanite' (Cananaean) as Zealot, the party, not the land of Canaan. |


## People who share a name

These are settled one occurrence at a time. Each is checked in `tests/test_mark.py`.

- **Mary (three in Mark).** Mary the mother of Jesus (6:3); Mary Magdalene; and Mary the mother of James the less and
  of Joses. 15:40, 15:47 and 16:1 each name two Marys, and `occurrence_choices.csv` assigns each
  one. In 15:47 TIPNR has the mother of Jesus, but she is 'the mother of Joses' three verses after 15:40 calls her
  'the mother of James the less and of Joses', so she is the same Mary as in 15:40.
- **Simon (five).** Simon Peter, Simon the Canaanite (Zealot), Simon the brother of Jesus, Simon the leper and Simon
  of Cyrene. New ids in `ids.csv` replace the bare `simon` that TIPNR's three Simons would otherwise share.
- **James (three) and Joses (two).** James son of Zebedee, James son of Alphaeus ('the less', as TIPNR identifies
  him) and James the brother of Jesus. Joses the brother of Jesus and Joses the son of the other Mary stay apart,
  because Mark does not say they are one man.
- **John (two).** The Baptist and the son of Zebedee.
- **Philip (two).** The apostle (3:18) and Herod's brother (6:17).
- **Judas (two) and Juda.** Iscariot; the apostle the KJV calls Thaddaeus; and Juda the brother of Jesus.

## Corrections made for Mark

- **New ids** (`ids.csv`) for the people above, and for Joseph of Arimathaea, Alexander son of Simon, the Sea of
  Galilee, Magdala and Gerasa, whose bare TIPNR names would collide or mislead. Corban's kind is set to other.
- **KJV spellings** (`kjv_forms.csv`): 'sea of Galilee', 'John the Baptist' (the whole title), 'Idumaea',
  'Arimathaea', 'JEWS' in capitals, and 'passover' and 'preparation' in lower case.
- **Spellings dropped** (`form_drops.csv`): 'Jesus' as a name of Barabbas; 'Galilee' as a spelling of Judea and
  'Judea' as a spelling of Galilee.
- **Split out** (`form_splits.csv`): Arimathaea from Mizpah, and Boanerges from John.
- **New entities**: the Praetorium (`extra_entities.csv`); the Syrophenicians as a people (`gentilics.csv`).
- **Mention corrections** (`mention_corrections.csv`):
  - Jesus added in ten verses where only the KJV (Textus Receptus) names him: 1:41, 1:45, 5:13, 5:19, 5:24, 11:11,
    11:14, 11:15, 12:41 and 16:9. An `add` row can now name the one spelling to add, so 5:19 links 'Jesus' and not
    'the Lord', who is God there.
  - 12:29 links 'Jesus' only, not the 'Lord' of the Shema.
  - 13:21 'Christ' is dropped (the title of false claimants).
  - 15:26 'JEWS' is retargeted from the tribe of Judah to the Jews.
  - 'week' is the mention for sabbath in 16:2 and 16:9, as in Acts 20:7.
  - References with no name in the KJV verse are dropped, each with its reason:
    - Isaiah in 1:2 ('in the prophets');
    - Galilee in 14:70 (the gentilic goes to the Galileans);
    - Peter in 16:6 (named in 16:7);
    - Rabbi in 9:5, 10:51, 11:21 and 14:45 ('Master', 'Lord');
    - Peter's mother-in-law in 1:30 (not named; see below).
- **Speakers**: Mary Magdalene was added for John's speakers in `entities_more.csv`. TIPNR's record now supplies her,
  and that row only adds speaker forms (the build accepts an existing id of the same kind).
- **Tests**: `tests/name_scan.py` lists Mark's sentence-initial words ('Stretch', 'Whoso', 'Answerest'...), the
  Aramaic words 'Talitha' and 'Ephphatha', 'Christs', and the two verses where 'Christ' is a false claimant's title.

## Not in this slice

- **Unnamed people.** The plan's Mark gold set needs Simon's wife's mother (1:30), the leper (1:40), the paralytic
  (2:3), Jairus's daughter and others. Each needs an id in `curation/unnamed.csv` before Mark's relationships are
  added (slice 4). TIPNR's record for Peter's mother-in-law is dropped at 1:30 for that reason: 'Simon's wife's
  mother' is a description, not a name.
- **Relationships.** No edges are added for Mark (slice 4).

## Open decisions

- **Divine names.** As in Acts and Ruth, only the divine names TIPNR tags are linked (`lord`: 'God' in 5:7 and 15:34,
  'Abba', 'Eloi'). Most 'God' and 'Lord' in Mark are not mentions. The plan is still a divine-names layer of its own,
  not patches book by book.
- **'hell' in 9:43 to 9:47** translates Gehenna, and TIPNR files it under Sheol (the record Acts uses for Hades). A
  separate Gehenna entity would be more exact.
- **TIPNR's identifications** that Mark does not state are kept, and each is noted above: Levi with Matthew, James the
  less with James son of Alphaeus, Thaddaeus with Judas the apostle, 'Canaanite' as Zealot, Dalmanutha with Magdala,
  and the Gadarenes with Gerasa.
