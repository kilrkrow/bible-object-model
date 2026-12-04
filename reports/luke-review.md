# Luke: every name, checked by Claude

Luke is the fifth book with names indexed, after Acts, Ruth, Mark and Matthew. It is the "names first" half of slice 7
of `docs/relations-plan.md`: no relationship is drafted here. Claude (Claude Code), not a person, read every mention in
Luke in its verse. This file records the verdict for each entity, and `tests/test_luke.py` fails if an entity named in
Luke is missing here. Counts are mentions in Luke: 703 mentions of 193 entities.

Every capitalised name token in Luke has an id (`tests/name_scan.py`, gate 3), and every TIPNR reference in Luke has a
KJV surface form or a dropped reference with its reason (`dist/build-report.json`, `curation/mention_corrections.csv`).
Each name's mention count equals the number of times it occurs in the KJV text of Luke, except the divine names (tagged
only where TIPNR tags them), 'a devil' where it means a demon (see Satan), and 'Christ' in 21:8 (see Jesus). Adding
Luke changes no mention, entity or edge in Acts, Ruth, Mark or Matthew.

The genealogy (3:23-38) runs from Joseph back to Adam. Most of its men are named nowhere else, and several share a name
with another man in the same list (two Josephs, two Levis, two Matthats, two Melchis, two Mattathiases, two Judas and
two Cainans). Each gets the id of his own TIPNR record; where TIPNR's name alone would collide with another person, the
id says whose son he is (`ids.csv`). TIPNR's labels follow the Greek or Hebrew form ('Joanan', 'Naggai'); the KJV
forms column shows what the KJV prints.

## People

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jesus` | Christ, JESUS, Jesus, Jesus’, Lord | 119 | correct. 'Jesus', 'JESUS' (the name given, 1:31 and 2:21, in capitals), 'Christ' and 'Lord' where it is said of or to him (2:11 'Christ the Lord', 5:8, 5:12, 7:6, 23:42, 24:3 'the Lord Jesus'). Six verses name Jesus only in the KJV (Textus Receptus), for example 7:37, 19:1 and 23:43; they are added in `mention_corrections.csv`. In 4:8, 4:12 and 10:21 only 'Jesus' is his, since the 'Lord' he quotes, or 'O Father, Lord of heaven and earth', is God; in 2:26 'the Lord's Christ' only 'Christ' is his. 'Christ' in 21:8 ('saying, I am Christ') is the title as false claimants use it and is not linked, as in Mark 13 and Matthew 24. |
| `peter` | Peter, Simon, Simon’s | 32 | correct. 'Simon' in chapters 4 and 5, 'Simon Peter' (5:8) and 6:14 'Simon, (whom he also named Peter,)': two mentions each. 'Peter' from 8:45 on, and 'Simon' again where Jesus or the eleven name him so (22:31 twice, 24:34). 4:38 'Simon's house ... Simon's wife's mother' is two mentions. |
| `john-the-baptist` | John, John Baptist, John the Baptist | 24 | correct. 'John' in chapters 1, 3, 5, 7, 9, 11, 16 and 20 is the Baptist by context, from 'thou shalt call his name John' (1:13). 'John Baptist' (7:20) and 'John the Baptist' (7:28, 7:33, 9:19) are one mention each. |
| `abraham` | Abraham, Abraham’s | 15 | correct. The patriarch, including the parable of the rich man and Lazarus (16:22-30, 'Abraham's bosom'). |
| `david` | David, David’s | 13 | correct. King David: 'the house of David', 'the city of David' (2:4, 2:11), 'son of David' (18:38-39, 20:41-44) and the genealogy (3:31). |
| `herod-antipas` | Herod, Herod’s | 13 | correct. 'Herod being tetrarch of Galilee' (3:1), who imprisoned John (3:19-20), and the Herod of the trial (23:7-15). 8:3 'Chuza Herod's steward' is his household too. |
| `pilate` | Pilate, Pontius | 13 | correct. 'Pontius Pilate' (3:1) is two mentions; 13:1 and chapter 23. |
| `mary-mother-of-jesus` | Mary | 12 | correct. Chapters 1 and 2. |
| `moses` | Moses | 10 | correct. Moses the lawgiver. |
| `elizabeth` | Elisabeth, Elisabeth’s | 9 | correct. The KJV writes 'Elisabeth' (chapter 1). |
| `zacharias-father-of-john` | Zacharias | 9 | correct. The priest of 1:5, John's father; 3:2 'John the son of Zacharias'. 1:59 'they called him Zacharias, after the name of his father' names the father's name, so it is linked to him. A new id (`ids.csv`): TIPNR's name alone would collide with Zacharias son of Barachias (11:51), who is `zechariah`. |
| `elijah` | Elias | 8 | correct. The KJV writes 'Elias'. |
| `john-the-apostle` | John | 7 | correct. The son of Zebedee (5:10, 6:14, 8:51, 9:28, 9:49, 9:54, 22:8). |
| `joseph-husband-of-mary` | Joseph, Joseph’s | 7 | correct. 1:27, chapter 2, 3:23 'the son of Joseph' and 4:22 'Joseph's son'. The id is from Matthew. |
| `judas-iscariot` | Iscariot, Judas | 6 | correct. 'Judas Iscariot' (6:16) and 'Judas surnamed Iscariot' (22:3) are two mentions each; 22:47-48. 6:16 names two Judases, settled one occurrence at a time in `occurrence_choices.csv`. |
| `james-son-of-zebedee` | James | 5 | correct. 5:10 'James, and John, the sons of Zebedee', 6:14, 8:51, 9:28, 9:54. |
| `jacob` | Jacob | 4 | correct. The patriarch: 'the house of Jacob' (1:33), 13:28, 20:37, and the genealogy (3:34). |
| `jonah` | Jonas | 4 | correct. The KJV writes 'Jonas' (11:29-32). |
| `lazarus-the-beggar` | Lazarus | 4 | correct. The beggar of the parable (16:20-25). A new id (`ids.csv`), so he is not taken for Lazarus of Bethany (John 11). |
| `martha` | Martha | 4 | correct. 10:38-41 ('Martha, Martha' is two mentions). The id is the one John's speakers use (`entities_more.csv`); TIPNR's record now supplies the entity. |
| `isaac` | Isaac | 3 | correct. The patriarch. |
| `lot` | Lot, Lot’s | 3 | correct. 17:28-32 'the days of Lot', 'Remember Lot's wife'. |
| `matthew` | Levi, Matthew | 3 | correct as TIPNR has it. 'a publican, named Levi' (5:27, 5:29) is linked to Matthew (6:15) because TIPNR identifies them, as Matthew 9:9 does; Luke itself does not. |
| `noah` | Noe | 3 | correct. The KJV writes 'Noe' (3:36, 17:26-27). |
| `simon-the-pharisee` | Simon | 3 | correct, a split from TIPNR. 7:40-44: the Pharisee in whose house a woman anointed Jesus's feet (7:36-39). TIPNR files him under Simon the leper, whose house in Bethany is the scene in Matthew 26:6 and Mark 14:3. Luke does not say they are one man (the place, the time and the host differ), so he is added as his own person (`extra_entities.csv`) and TIPNR's three references to Simon the leper are dropped. |
| `solomon` | Solomon | 3 | correct. 11:31 twice, 12:27. |
| `zacchaeus` | Zacchaeus | 3 | correct. 19:2, 19:5, 19:8. |
| `isaiah` | Esaias | 2 | correct. The KJV writes 'Esaias' (3:4, 4:17). |
| `james-son-of-alphaeus` | James | 2 | correct for 6:15 ('James the son of Alphaeus'). 24:10 'Mary the mother of James' is linked to him because TIPNR identifies James the less with the son of Alphaeus, as in Mark and Matthew; Luke does not say so. |
| `joanna` | Joanna | 2 | correct. 8:3 'Joanna the wife of Chuza' and 24:10. Not Joanna (Joanan) of the genealogy (3:27), who is `joanan`. |
| `mary-magdalene` | Mary | 2 | correct. 8:2 'Mary called Magdalene' and the first Mary of 24:10 (`occurrence_choices.csv`). |
| `mary-of-bethany` | Mary | 2 | correct. 10:39 'she had a sister called Mary' and 10:42. TIPNR's record is given the id that John's speakers already use (`ids.csv`). |
| `simeon-of-jerusalem` | Simeon | 2 | correct. 2:25 'a man in Jerusalem, whose name was Simeon', 2:34. A new id (`ids.csv`): not Simeon Niger (Acts 13:1), who keeps the id `simeon`, nor Simeon of the genealogy (3:30). |
| `simon-the-zealot` | Simon, Zelotes | 2 | correct. 6:15 'Simon called Zelotes': both words are his, as in Acts 1:13. |
| `aaron` | Aaron | 1 | correct. 1:5 'the daughters of Aaron'. |
| `abel` | Abel | 1 | correct. 11:51. |
| `abijah-priest` | Abia | 1 | correct. 1:5 'of the course of Abia': the priestly course named after Abijah (1 Chronicles 24:10). A new id (`ids.csv`): not King Abijah of Matthew 1:7. |
| `adam` | Adam | 1 | correct. The genealogy (3:38). 'Adam, which was the son of God'. |
| `addi` | Addi | 1 | correct. The genealogy (3:28). |
| `alphaeus` | Alphaeus | 1 | correct. 6:15 'James the son of Alphaeus'. TIPNR's record also covers Cleopas (24:18); that form is split out (see `cleopas`). |
| `amminadab` | Aminadab | 1 | correct. The genealogy (3:33); the KJV writes 'Aminadab'. |
| `amos-son-of-naum` | Amos | 1 | correct. The genealogy (3:25). The id says whose son he is, so he is not taken for the prophet Amos (`ids.csv`). |
| `andrew` | Andrew | 1 | correct. 6:14. |
| `anna` | Anna | 1 | correct. 2:36 'one Anna, a prophetess'. |
| `annas` | Annas | 1 | correct. 3:2 'Annas and Caiaphas being the high priests'. |
| `arpachshad` | Arphaxad | 1 | correct. The genealogy (3:36); the KJV writes 'Arphaxad'. |
| `asher` | Aser | 1 | correct. 2:36 'of the tribe of Aser': the tribe, filed under the patriarch Asher as TIPNR has it. The KJV writes 'Aser'. |
| `augustus` | Augustus | 1 | correct. 2:1 'Caesar Augustus' ('Caesar' is the title; see `caesar`). |
| `barabbas` | Barabbas | 1 | correct. 23:18. |
| `bartholomew` | Bartholomew | 1 | correct. 6:14. |
| `boaz` | Booz | 1 | correct. The genealogy (3:32); the KJV writes 'Booz'. |
| `caiaphas` | Caiaphas | 1 | correct. 3:2. |
| `cainan` | Cainan | 1 | correct. The genealogy (3:36). Cainan son of Arphaxad, who is in the Greek Old Testament but not the Hebrew. Not the Cainan of 3:37 (`kenan`). |
| `chuza` | Chuza | 1 | correct. 8:3 'Chuza Herod's steward'. |
| `cleopas` | Cleopas | 1 | correct, a split from TIPNR. 24:18 'one of them, whose name was Cleopas', on the road to Emmaus. TIPNR identifies Cleopas with Clopas (John 19:25) and with Alphaeus; Luke does not say so, so the form is split out as its own person (`form_splits.csv`). |
| `cosam` | Cosam | 1 | correct. The genealogy (3:28). |
| `eber` | Heber | 1 | correct. The genealogy (3:35); the KJV writes 'Heber'. The KJV spelling is added in `kjv_forms.csv`. |
| `eliakim-son-of-melea` | Eliakim | 1 | correct. The genealogy (3:30). Not Eliakim son of Abiud (Matthew 1:13); the id says so. |
| `eliezer-son-of-jorim` | Eliezer | 1 | correct. The genealogy (3:29). Not Abraham's steward; the id says so. |
| `elisha` | Eliseus | 1 | correct. 4:27 'in the time of Eliseus the prophet'. |
| `elmadam` | Elmodam | 1 | correct. The genealogy (3:28); the KJV writes 'Elmodam'. |
| `enoch` | Enoch | 1 | correct. The genealogy (3:37). |
| `enosh` | Enos | 1 | correct. The genealogy (3:38); the KJV writes 'Enos'. |
| `er-son-of-elmodam` | Er | 1 | correct. The genealogy (3:28). Not Judah's son Er; the id says so. |
| `esli` | Esli | 1 | correct. The genealogy (3:25). |
| `heli` | Heli | 1 | correct. The genealogy (3:23). 'Joseph, which was the son of Heli'. |
| `herod-the-great` | Herod | 1 | correct. 1:5 'in the days of Herod, the king of Judaea'. |
| `herodias` | Herodias | 1 | correct. 3:19 'Herodias his brother Philip's wife'. |
| `hezron` | Esrom | 1 | correct. The genealogy (3:33); the KJV writes 'Esrom'. |
| `jairus` | Jairus | 1 | correct. 8:41. |
| `james-father-of-judas` | James | 1 | correct, with the id from Acts. 6:16 'Judas the brother of James': the KJV says brother, the Greek only 'Judas of James' (see Acts 1:13). |
| `jannai` | Janna | 1 | correct. The genealogy (3:24); the KJV writes 'Janna'. |
| `jared` | Jared | 1 | correct. The genealogy (3:37). |
| `jesse` | Jesse | 1 | correct. The genealogy (3:32). |
| `joanan` | Joanna | 1 | correct. The genealogy (3:27); the KJV writes 'Joanna'. A man, son of Rhesa; not Joanna the wife of Chuza. |
| `joda` | Juda | 1 | correct. The genealogy (3:26); the KJV writes 'Juda'. Not the patriarch (3:33) or Juda son of Joseph (3:30). |
| `jonam` | Jonan | 1 | correct. The genealogy (3:30); the KJV writes 'Jonan'. |
| `jorim` | Jorim | 1 | correct. The genealogy (3:29). |
| `jose-son-of-eliezer` | Jose | 1 | correct. The genealogy (3:29); the KJV writes 'Jose'. TIPNR's name for him is Joshua; the id gives the KJV name. |
| `josech` | Joseph | 1 | correct. The genealogy (3:26); the KJV writes 'Joseph'. TIPNR follows the Greek reading Josech; the KJV (Textus Receptus) reads Joseph. Not Joseph the husband of Mary (3:23). |
| `joseph-of-arimathaea` | Joseph | 1 | correct. 23:50 'a man named Joseph, a counsellor'; 23:51 'of Arimathaea'. |
| `joseph-son-of-jonan` | Joseph | 1 | correct. The genealogy (3:30). |
| `joseph-son-of-mattathias` | Joseph | 1 | correct. The genealogy (3:24). |
| `juda-son-of-joseph` | Juda | 1 | correct. The genealogy (3:30). |
| `judah` | Juda | 1 | correct. The patriarch, in the genealogy (3:33 'Juda'). 1:39 'a city of Juda' is the land (see `judah-land`). |
| `judas-the-apostle` | Judas | 1 | correct. 6:16 'Judas the brother of James': the first Judas of the verse, the apostle who is not Iscariot (`occurrence_choices.csv`). |
| `kenan` | Cainan | 1 | correct. The genealogy (3:37); the KJV writes 'Cainan'. Cainan son of Enos (Genesis 5's Kenan); not the Cainan of 3:36. |
| `lamech` | Lamech | 1 | correct. The genealogy (3:36). |
| `levi-son-of-melchi` | Levi | 1 | correct. The genealogy (3:24). |
| `levi-son-of-simeon` | Levi | 1 | correct. The genealogy (3:29). |
| `lysanias` | Lysanias | 1 | correct. 3:1 'Lysanias the tetrarch of Abilene'. |
| `maath` | Maath | 1 | correct. The genealogy (3:26). |
| `mahalalel` | Maleleel | 1 | correct. The genealogy (3:37); the KJV writes 'Maleleel'. |
| `mary-mother-of-james` | Mary | 1 | correct. 24:10 'Mary the mother of James', the second Mary of the verse (`occurrence_choices.csv`), as in Mark 16:1. |
| `mattatha` | Mattatha | 1 | correct. The genealogy (3:31). |
| `mattathias-son-of-amos` | Mattathias | 1 | correct. The genealogy (3:25). |
| `mattathias-son-of-semei` | Mattathias | 1 | correct. The genealogy (3:26). |
| `matthat-father-of-heli` | Matthat | 1 | correct. The genealogy (3:24). |
| `matthat-father-of-jorim` | Matthat | 1 | correct. The genealogy (3:29). |
| `melchi-son-of-addi` | Melchi | 1 | correct. The genealogy (3:28). |
| `melchi-son-of-janna` | Melchi | 1 | correct. The genealogy (3:24). |
| `melea` | Melea | 1 | correct. The genealogy (3:31). |
| `menna` | Menan | 1 | correct. The genealogy (3:31); the KJV writes 'Menan'. |
| `methuselah` | Mathusala | 1 | correct. The genealogy (3:37); the KJV writes 'Mathusala'. |
| `naaman` | Naaman | 1 | correct. 4:27 'Naaman the Syrian'. |
| `naggai` | Nagge | 1 | correct. The genealogy (3:25); the KJV writes 'Nagge'. |
| `nahor` | Nachor | 1 | correct. The genealogy (3:34); the KJV writes 'Nachor'. Abraham's grandfather, as TIPNR has it. |
| `nahshon` | Naasson | 1 | correct. The genealogy (3:32); the KJV writes 'Naasson'. |
| `nathan-son-of-david` | Nathan | 1 | correct. The genealogy (3:31). David's son, not the prophet; the id says so. |
| `naum-son-of-esli` | Naum | 1 | correct. The genealogy (3:25); the KJV writes 'Naum'. TIPNR's name for him is Nahum; he is not the prophet, so the id gives the KJV name. |
| `neri` | Neri | 1 | correct. The genealogy (3:27). |
| `obed` | Obed | 1 | correct. The genealogy (3:32). |
| `peleg` | Phalec | 1 | correct. The genealogy (3:35); the KJV writes 'Phalec'. |
| `perez` | Phares | 1 | correct. The genealogy (3:33); the KJV writes 'Phares'. |
| `phanuel` | Phanuel | 1 | correct. 2:36 'the daughter of Phanuel'. |
| `philip-brother-of-herod` | Philip’s | 1 | correct. 3:19 'Herodias his brother Philip's wife', as in Mark 6:17. |
| `philip-the-apostle` | Philip | 1 | correct. 6:14. |
| `philip-the-tetrarch` | Philip | 1 | correct. 3:1 'his brother Philip tetrarch of Ituraea'. A new id (`ids.csv`); not the apostle nor Herodias's first husband. |
| `quirinius` | Cyrenius | 1 | correct. 2:2 'when Cyrenius was governor of Syria'. |
| `ram` | Aram | 1 | correct. The genealogy (3:33); the KJV writes 'Aram'. |
| `reu` | Ragau | 1 | correct. The genealogy (3:35); the KJV writes 'Ragau'. |
| `rhesa` | Rhesa | 1 | correct. The genealogy (3:27). |
| `salathiel-son-of-neri` | Salathiel | 1 | correct. The genealogy (3:27); the KJV writes 'Salathiel'. TIPNR keeps him apart from Salathiel son of Jechonias (Matthew 1:12); so does the id. |
| `salmon` | Salmon | 1 | correct. The genealogy (3:32). |
| `semein` | Semei | 1 | correct. The genealogy (3:26); the KJV writes 'Semei'. |
| `serug` | Saruch | 1 | correct. The genealogy (3:35); the KJV writes 'Saruch'. |
| `seth` | Seth | 1 | correct. The genealogy (3:38). |
| `shelah` | Sala | 1 | correct. The genealogy (3:35); the KJV writes 'Sala'. The son of Cainan. TIPNR's other Shelah, the pool, is Siloam (see `siloam`). |
| `shem` | Sem | 1 | correct. The genealogy (3:36); the KJV writes 'Sem'. |
| `simeon-son-of-juda` | Simeon | 1 | correct. The genealogy (3:30). |
| `simon-of-cyrene` | Simon | 1 | correct. 23:26 'one Simon, a Cyrenian'. |
| `susanna` | Susanna | 1 | correct. 8:3. |
| `terah` | Thara | 1 | correct. The genealogy (3:34); the KJV writes 'Thara'. |
| `theophilus` | Theophilus | 1 | correct. 1:3 'most excellent Theophilus'. |
| `thomas` | Thomas | 1 | correct. 6:15. |
| `tiberius` | Tiberius | 1 | correct. 3:1 'Tiberius Caesar'. |
| `zebedee` | Zebedee | 1 | correct. 5:10 'the sons of Zebedee'. |
| `zechariah` | Zacharias | 1 | correct as TIPNR has it. 11:51 'the blood of Zacharias, which perished between the altar and the temple': the priest of 2 Chronicles 24, as in Matthew 23:35. Not the Baptist's father. |
| `zorobabel-son-of-salathiel` | Zorobabel | 1 | correct. The genealogy (3:27); the KJV writes 'Zorobabel'. TIPNR keeps him apart from Zerubbabel the governor (Matthew 1:12); so does the id. |

## Places

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jerusalem` | Jerusalem | 33 | correct. 2:42 'they went up to Jerusalem' names it only in the KJV (Textus Receptus) and is added. 13:34 'O Jerusalem, Jerusalem' is two mentions. |
| `galilee` | Galilee | 15 | correct. The region. 4:44 'the synagogues of Galilee' is Galilee in the KJV (Textus Receptus); TIPNR's Judea reference there is dropped. 13:1, 13:2 and 22:59 'Galilaean(s)' go to the Galileans. |
| `judea` | Jewry, Judaea | 9 | correct. 'Judaea', and 'Jewry' (23:5 'throughout all Jewry'), which TIPNR files here. |
| `nazareth` | Nazareth | 8 | correct. |
| `capernaum` | Capernaum | 4 | correct. 4:23, 4:31, 7:1, 10:15. |
| `olives-mount` | Olives | 4 | correct. 'the mount of Olives' (19:29, 19:37, 21:37, 22:39). |
| `sidon` | Sidon | 4 | correct. 4:26 'Sarepta, a city of Sidon', 6:17, 10:13-14. |
| `jericho` | Jericho | 3 | correct. 10:30, 18:35, 19:1. |
| `tyre` | Tyre | 3 | correct. 6:17, 10:13-14. |
| `bethany` | Bethany | 2 | correct. 19:29, 24:50. |
| `bethlehem` | Bethlehem | 2 | correct. 2:4, 2:15. |
| `bethsaida` | Bethsaida | 2 | correct. 9:10, 10:13. |
| `gerasa` | Gadarenes | 2 | correct as TIPNR has it. 8:26 and 8:37 'the country of the Gadarenes', as in Mark 5:1. |
| `jordan` | Jordan | 2 | correct. The river (3:3, 4:1). |
| `magdala` | Magdalene | 2 | correct as TIPNR has it. 'Magdalene' in 8:2 and 24:10, as in Mark and Matthew. |
| `nineveh` | Nineve, Ninevites | 2 | correct as TIPNR has it. 11:32 'The men of Nineve' and 11:30 'a sign unto the Ninevites', which TIPNR files under the city (there is no Ninevites group). |
| `sodom` | Sodom | 2 | correct. 10:12, 17:29. |
| `syria` | Syria, Syrian | 2 | correct as TIPNR has it. 2:2 'governor of Syria', and 4:27 'Naaman the Syrian', which TIPNR files under Syria. |
| `abilene` | Abilene | 1 | correct. 3:1. |
| `arimathaea` | Arimathaea | 1 | correct. 23:51 'he was of Arimathaea, a city of the Jews'. |
| `bethphage` | Bethphage | 1 | correct. 19:29. |
| `chorazin` | Chorazin | 1 | correct. 10:13. |
| `emmaus` | Emmaus | 1 | correct. 24:13. |
| `golgotha` | Calvary | 1 | correct. 23:33 'the place, which is called Calvary': the KJV's Latin name for Golgotha, as TIPNR files it. |
| `jetur` | Ituraea | 1 | correct as TIPNR has it. 3:1 'Ituraea', which TIPNR files under Jetur, the son of Ishmael whose descendants gave the region its name. |
| `judah-land` | Juda | 1 | correct. 1:39 'a city of Juda': the territory. TIPNR lists the patriarch; the reference is retargeted, as in Matthew 2:6. |
| `nain` | Nain | 1 | correct. 7:11. |
| `samaria` | Samaria | 1 | correct. 17:11 'through the midst of Samaria and Galilee'. |
| `sea-of-galilee` | Gennesaret | 1 | correct. 5:1 'the lake of Gennesaret'. |
| `siloam` | Siloam | 1 | correct. 13:4 'the tower in Siloam'. TIPNR's record is the pool of Shelah (Nehemiah 3:15); a new id and label (`ids.csv`), so it is not taken for Shelah in the genealogy. |
| `trachonitis` | Trachonitis | 1 | correct. 3:1. |
| `zarephath` | Sarepta | 1 | correct. 4:26 'Sarepta, a city of Sidon'. |

## Groups and others

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `pharisee` | Pharisee, Pharisees, Pharisee’s | 28 | correct. The sect. |
| `sabbath` | sabbath, week | 20 | correct. 'sabbath' in lower case, and 'week' in 18:12 ('I fast twice in the week') and 24:1 ('the first day of the week'), which translate the same Greek word, as in Acts 20:7. |
| `satan` | Beelzebub, Satan, devil | 15 | correct. 'Satan', 'Beelzebub' (11:15-19) and 'the devil' where the Greek is diabolos (4:2-13, 8:12). 'a devil' or 'the devil' in 4:33, 4:35, 7:33, 8:29, 9:42 and 11:14 is a demon (daimonion) and is not linked. |
| `israel` | Israel | 12 | correct. The people. |
| `lord` | God, Highest, Lord | 9 | only the divine names TIPNR tags are linked: 'the Highest' (1:32, 1:35, 1:76, 6:35), 'the Lord God' (1:32), 'the Son of God' (1:35), 1:76 'the face of the Lord', and 8:28 'Son of God most high'. See Open decisions. |
| `caesar` | Caesar, Caesar’s | 7 | correct. The title: 'Caesar Augustus' (2:1), 'Tiberius Caesar' (3:1), the tribute question (20:22-25) and 23:2. |
| `passover` | Passover, passover | 7 | correct. 2:41, 22:1 ('the Passover', capitalised), 22:7-15. |
| `galileans` | Galilaean, Galilaeans | 5 | correct. 13:1-2 'the Galilaeans', 22:59 and 23:6 'a Galilaean'. TIPNR files the three in 13:1-2 and 22:59 under Galilee; those references are dropped and the gentilic rule gives the word to the group, as in Mark 14:70. |
| `gentiles` | Gentiles | 5 | correct. 2:32, 18:32, 21:24 twice, 22:25. |
| `jews` | JEWS, Jews | 5 | correct. 7:3, 23:3, 23:37, 23:51 'a city of the Jews', and 23:38 'THE KING OF THE JEWS' in capitals, which TIPNR does not list and is added. |
| `samaritans` | Samaritan, Samaritans | 3 | correct. 9:52, 10:33 'a certain Samaritan', 17:16. |
| `sheol` | hell | 3 | linked as TIPNR has it, but see Open decisions. 'hell' is Hades in 10:15 and 16:23 and Gehenna in 12:5. |
| `gabriel` | Gabriel | 2 | correct. 1:19, 1:26. |
| `book-of-psalms` | Psalms | 1 | correct. 20:42 'in the book of Psalms'. |
| `cyrenians` | Cyrenian | 1 | correct. 23:26 'a Cyrenian'. |
| `greeks` | Greek | 1 | correct by the rule Acts uses. 23:38 'in letters of Greek': the language, linked to the Greeks as Acts 21:37 'Canst thou speak Greek?' is. |
| `hebrews` | Hebrew | 1 | correct by the rule Acts uses. 23:38 'and Hebrew': the language, linked to the Hebrews as 'the Hebrew tongue' is in Acts 21:40. |
| `latin` | Latin | 1 | correct. 23:38 'and Latin'. |
| `legion` | Legion | 1 | correct as TIPNR has it. 8:30 'he said, Legion'. |
| `levites` | Levite | 1 | correct. 10:32 'a Levite'. |
| `preparation-festival` | preparation | 1 | correct. 23:54 'that day was the preparation'. |
| `sadducee` | Sadducees | 1 | correct. 20:27. |

## Dropped references

TIPNR references in Luke with no name in the KJV verse are dropped in `curation/mention_corrections.csv`, each with its
reason. They are Elisabeth's parents (1:5), the father of Martha and Mary (10:39), Simon's wife's mother (4:38), the
queen of the south and Sheba (11:31), and three Galilee references where the KJV has the gentilic. The unnamed people
need rows in `curation/unnamed.csv` before Luke's relationships are drafted: Simon's wife's mother, the widow of Nain's
son, the woman who was a sinner (7:37), the rich man of 16:19 and others.

## Open decisions

- **Divine names.** As in the other books, only the divine names TIPNR tags are linked. Most 'God' and 'Lord' in Luke
  are not mentions, and neither is 'Lord' said to Jesus where TIPNR does not tag it.
- **'hell'** translates Gehenna and Hades, and TIPNR files both under Sheol.
- **Two splits from TIPNR** are made here, because Luke does not state TIPNR's identification: Simon the Pharisee
  (7:40-44) from Simon the leper, and Cleopas (24:18) from Alphaeus. The other identifications are kept as TIPNR has
  them and noted above: Levi with Matthew, James the son of Mary with James son of Alphaeus, Ituraea with Jetur, and
  Calvary with Golgotha.
- **Languages.** 'Greek' and 'Hebrew' in 23:38 are linked to the peoples, as in Acts; only 'Latin' has a language
  entity. A language entity for each would be more exact.
