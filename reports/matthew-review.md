# Matthew: every name, checked by Claude

Matthew is the fourth book with names indexed, after Acts, Ruth and Mark. It is the "names first" half of slice 6 of
`docs/relations-plan.md`: a book's names come before its relationships, and no relationship is drafted here. Claude
(Claude Code), not a person, read every mention in Matthew in its verse. This file records the verdict for each entity,
and `tests/test_matthew.py` fails if an entity named in Matthew is missing here. Counts are mentions in Matthew:
710 mentions of 145 entities.

Every capitalised name token in Matthew has an id (`tests/name_scan.py`, gate 3), and every TIPNR reference in Matthew
has a KJV surface form or a dropped reference with its reason (`dist/build-report.json`,
`curation/mention_corrections.csv`). Each name's mention count equals the number of times it occurs in the KJV text of
Matthew. The exceptions are the divine names, which are tagged only where TIPNR tags them; 'devil' where it means a
demon (see Satan); and 'Christ' in 24:5 and 24:23 (see Jesus). Adding Matthew changes no mention, entity or edge in
Acts, Ruth or Mark.

The genealogy (1:1-17) gives most of the people: forty-odd names, nearly all in the KJV's Greek spellings ('Booz',
'Esrom', 'Ozias', 'Jechonias'). Each is linked to TIPNR's record for the Old Testament person, as the label shows.

## People

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `jesus` | Christ, Emmanuel, JESUS, Jesus, Jesus’, Lord | 191 | correct. 'Jesus', 'Christ', 'JESUS' (the name given in 1:21 and 1:25, and the title on the cross in 27:37, in capitals; `kjv_forms.csv`), 'Emmanuel' (1:23) and 'Lord' where it is said to him (9:28, 17:4, 20:30). Fourteen verses name Jesus only in the KJV (Textus Receptus), for example 8:5, 14:22 and 18:2, and 23:8 'even Christ'; they are added in `mention_corrections.csv`. In 4:7, 4:10, 11:25, 21:42 and 22:37 only 'Jesus' is his: the 'Lord' of the scripture he quotes, or 'O Father, Lord of heaven and earth', is God. 'Christ' in 24:5 and 24:23 is the title as false claimants use it ('I am Christ', 'Lo, here is Christ'), so it is not linked (as Mark 13:6 and 13:21); 24:24 'false Christs' likewise. |
| `peter` | Barjona, Peter, Peter’s, Simon | 30 | correct. 'Simon' (4:18, 10:2, 16:16-17, and 17:25 when Jesus addresses him), 'Peter' and 'Simon Barjona' (16:17). The KJV writes 'Barjona' as one word; it is linked to Peter, as TIPNR's Peter record has 'Bar-Jona' (`kjv_forms.csv`). TIPNR also lists Peter's father John at 16:17; that reference is dropped, since the one word is Peter's name. |
| `john-the-baptist` | John, John Baptist’s, John the Baptist | 23 | correct. 'John the Baptist' is one mention where the KJV writes the title (3:1, 11:11, 11:12, 14:2, 16:14, 17:13), and 'John Baptist's head' (14:8) likewise (`kjv_forms.csv`). 'John' alone in chapters 3, 4, 9, 11, 14 and 21 is the Baptist by context. |
| `david` | David | 17 | correct. King David: the genealogy, 'son of David' as a title of Jesus (9:27, 12:23, 15:22, 20:30-31, 21:9, 21:15), 12:3 and 22:42-45. 1:20 'Joseph, thou son of David' is David too. |
| `pilate` | Pilate, Pontius | 10 | correct. 'Pontius Pilate' (27:2) is two mentions, as 'Judas Iscariot' is; 'Pilate' alone in chapter 27. |
| `elijah` | Elias | 9 | correct. The KJV writes 'Elias' (11:14, 16:14, chapter 17, 27:47, 27:49). |
| `herod-the-great` | Herod | 9 | correct. 'Herod the king' of chapter 2, who killed the children of Bethlehem and died (2:19); 2:22 'his father Herod'. |
| `abraham` | Abraham | 7 | correct. The patriarch: 1:1-2, 1:17, 3:9 (twice), 8:11, 22:32. |
| `joseph-husband-of-mary` | Joseph | 7 | correct. 'Joseph the husband of Mary' (1:16), in chapters 1 and 2. A new id and label (`ids.csv`): TIPNR's name alone would read 'joseph', which is easily mistaken for the patriarch (`joseph-son-of-jacob`). |
| `judas-iscariot` | Iscariot, Judas | 7 | correct. 'Judas Iscariot' (10:4, 26:14) is two mentions; 'Judas' alone in 26:25, 26:47 and 27:3. |
| `moses` | Moses, Moses’ | 7 | correct. Moses the lawgiver (8:4, 17:3-4, 19:7-8, 22:24, 23:2 'Moses' seat'). |
| `isaiah` | Esaias | 6 | correct. The KJV writes 'Esaias' (3:3, 4:14, 8:17, 12:17, 13:14, 15:7). |
| `zebedee` | Zebedee, Zebedee’s | 6 | correct. Father of James and John (4:21 twice, 10:2), and 'the mother of Zebedee's children' (20:20, 27:56), 'the two sons of Zebedee' (26:37). |
| `barabbas` | Barabbas | 5 | correct. 27:16-26. The KJV does not call him 'Jesus Barabbas'; TIPNR's 'Jesus' form for him is dropped (`form_drops.csv`, since Mark). |
| `jonah` | Jonas | 5 | correct. The KJV writes 'Jonas': 'the sign of the prophet Jonas' (12:39-41, 16:4). 'Barjona' (16:17) is Peter (see `peter`). |
| `mary-mother-of-jesus` | Mary | 5 | correct. 1:16, 1:18, 1:20, 2:11 and 13:55 'is not his mother called Mary?'. |
| `solomon` | Solomon | 5 | correct. 1:6-7, 6:29, and 12:42 twice. |
| `herod-antipas` | Herod, Herod’s | 4 | correct. 'Herod the tetrarch' (14:1), who imprisoned and beheaded John (14:3, 14:6 twice). Not Herod the Great of chapter 2. |
| `isaac` | Isaac | 4 | correct. The patriarch (1:2 twice, 8:11, 22:32). |
| `jacob` | Jacob | 4 | correct. The patriarch: 1:2 (twice), 8:11, and 22:32 'the God of Jacob'. Not Joseph's father Jacob (1:15-16), who has his own id. |
| `james-son-of-zebedee` | James | 3 | correct. 4:21 and 10:2 'James the son of Zebedee', and 17:1 'Peter, James, and John his brother'. |
| `jeremiah` | Jeremias, Jeremy | 3 | correct. The KJV writes 'Jeremy' (2:17, 27:9) and 'Jeremias' (16:14). |
| `john-the-apostle` | John | 3 | correct. The son of Zebedee: 'John his brother' (4:21, 10:2, 17:1). |
| `mary-magdalene` | Mary | 3 | correct. The first Mary of 27:56, 27:61 and 28:1. The word 'Magdalene' goes to Magdala (see `magdala`), as in Mark. |
| `mary-mother-of-james` | Mary | 3 | correct. 27:56 'Mary the mother of James and Joses', and 'the other Mary' beside Mary Magdalene in 27:61 and 28:1. Each of these verses names two Marys, settled one occurrence at a time in `occurrence_choices.csv`. TIPNR lists both Marys at each of them. |
| `abijah` | Abia | 2 | correct. The genealogy (1:7); the KJV writes 'Abia'. |
| `abiud` | Abiud | 2 | correct. The genealogy (1:13). |
| `achim` | Achim | 2 | correct. The genealogy (1:14). |
| `ahaz` | Achaz | 2 | correct. The genealogy (1:9); the KJV writes 'Achaz'. |
| `amminadab` | Aminadab | 2 | correct. The genealogy (1:4); the KJV writes 'Aminadab'. |
| `amon` | Amon | 2 | correct. The genealogy (1:10). King Amon of Judah. |
| `andrew` | Andrew | 2 | correct. Simon Peter's brother (4:18, 10:2). |
| `asa` | Asa | 2 | correct. The genealogy (1:7-8). King Asa of Judah. |
| `azor` | Azor | 2 | correct. The genealogy (1:13-14). |
| `boaz` | Booz | 2 | correct. The genealogy (1:5); the KJV writes 'Booz'. |
| `caiaphas` | Caiaphas | 2 | correct. The high priest (26:3, 26:57). |
| `eleazar-son-of-eliud` | Eleazar | 2 | correct. The genealogy (1:15). TIPNR's record is this ancestor of Joseph, not Aaron's son; the id says so (`ids.csv`). |
| `eliakim-son-of-abiud` | Eliakim | 2 | correct. The genealogy (1:13). TIPNR's record is this ancestor of Joseph, not Hezekiah's steward; the id says so (`ids.csv`). |
| `eliud` | Eliud | 2 | correct. The genealogy (1:14-15). |
| `herodias` | Herodias, Herodias’ | 2 | correct. 14:3 'for Herodias' sake, his brother Philip's wife', 14:6 'the daughter of Herodias'. TIPNR names the daughter Salome (from Josephus); the KJV does not, so that reference is dropped. |
| `hezekiah` | Ezekias | 2 | correct. The genealogy (1:9-10); the KJV writes 'Ezekias'. |
| `hezron` | Esrom | 2 | correct. The genealogy (1:3); the KJV writes 'Esrom'. |
| `jacob-father-of-joseph` | Jacob | 2 | correct. 1:15 'Matthan begat Jacob' and 1:16 'Jacob begat Joseph the husband of Mary'. A new id (`ids.csv`): TIPNR's name alone would collide with the patriarch. TIPNR also lists nine generations it infers between Matthan and Jacob from Luke 3 (Unnamed#1-9 at 1:15); no word in the verse names them, so those references are dropped. |
| `james-son-of-alphaeus` | James | 2 | correct for 10:3 ('James the son of Alphaeus'). 27:56 'Mary the mother of James and Joses' is linked to him because TIPNR identifies this James (James the less, Mark 15:40) with the son of Alphaeus; Matthew does not say so. The same choice as Mark. |
| `jehoiachin` | Jechonias | 2 | correct. The genealogy (1:11-12); the KJV writes 'Jechonias'. |
| `jehoram` | Joram | 2 | correct. The genealogy (1:8); the KJV writes 'Joram'. |
| `jehoshaphat` | Josaphat | 2 | correct. The genealogy (1:8); the KJV writes 'Josaphat'. |
| `jesse` | Jesse | 2 | correct. The genealogy (1:5-6). |
| `joseph-of-arimathaea` | Joseph | 2 | correct. 27:57 'a rich man of Arimathaea, named Joseph', 27:59. |
| `josiah` | Josias | 2 | correct. The genealogy (1:10-11); the KJV writes 'Josias'. |
| `jotham` | Joatham | 2 | correct. The genealogy (1:9); the KJV writes 'Joatham'. |
| `judah` | Judas | 2 | correct. The patriarch, son of Jacob: the genealogy (1:2-3), where the KJV writes 'Judas'. 'Juda' in 2:6 is the land (see `judah-land`), and 'JEWS' in 27:37, which TIPNR lists under Judah, is the people (see `jews`). |
| `judas-the-apostle` | Lebbaeus, Thaddaeus | 2 | correct as TIPNR has it. 10:3 'Lebbaeus, whose surname was Thaddaeus': two names of one man, so two mentions. 'Lebbaeus' is the KJV spelling, added in `kjv_forms.csv`. TIPNR identifies Thaddaeus with Judas the brother of James (Luke 6:16, Acts 1:13). |
| `manasseh` | Manasses | 2 | correct. The genealogy (1:10); the KJV writes 'Manasses'. King Manasseh of Judah, not the son of Joseph. |
| `matthan` | Matthan | 2 | correct. The genealogy (1:15). |
| `matthew` | Matthew | 2 | correct. 9:9 'a man, named Matthew, sitting at the receipt of custom' and 10:3 'Matthew the publican'. |
| `nahshon` | Naasson | 2 | correct. The genealogy (1:4); the KJV writes 'Naasson'. |
| `noah` | Noe | 2 | correct. The KJV writes 'Noe' (24:37-38). |
| `obed` | Obed | 2 | correct. The genealogy (1:5). |
| `perez` | Phares | 2 | correct. The genealogy (1:3); the KJV writes 'Phares'. |
| `ram` | Aram | 2 | correct. The genealogy (1:3-4); the KJV writes 'Aram'. Ram, son of Hezron, not the land of Aram (Syria). |
| `rehoboam` | Roboam | 2 | correct. The genealogy (1:7); the KJV writes 'Roboam'. |
| `salmon` | Salmon | 2 | correct. The genealogy (1:4-5). |
| `shealtiel` | Salathiel | 2 | correct. The genealogy (1:12); the KJV writes 'Salathiel'. |
| `uzziah` | Ozias | 2 | correct. The genealogy (1:8-9); the KJV writes 'Ozias'. |
| `zadok-son-of-azor` | Sadoc | 2 | correct. The genealogy (1:14); the KJV writes 'Sadoc'. TIPNR's record is this ancestor of Joseph, not David's priest; the id says so (`ids.csv`). |
| `zerubbabel` | Zorobabel | 2 | correct. The genealogy (1:12-13); the KJV writes 'Zorobabel'. |
| `abel` | Abel | 1 | correct. 23:35 'the blood of righteous Abel'. |
| `alphaeus` | Alphaeus | 1 | correct. 10:3 'James the son of Alphaeus'. |
| `archelaus` | Archelaus | 1 | correct. 2:22 'Archelaus did reign in Judaea in the room of his father Herod'. |
| `bartholomew` | Bartholomew | 1 | correct. 10:3. |
| `daniel` | Daniel | 1 | correct. 24:15 'spoken of by Daniel the prophet'. |
| `james-brother-of-jesus` | James | 1 | correct. 13:55 'his brethren, James, and Joses, and Simon, and Judas'. |
| `jehoiada` | Barachias | 1 | correct as TIPNR has it, but see Open decisions. 23:35 'Zacharias son of Barachias': TIPNR identifies this Zacharias with the priest of 2 Chronicles 24:20, the son of Jehoiada, and files 'Barachias' under Jehoiada. The KJV word is 'Barachias'. |
| `joses-brother-of-jesus` | Joses | 1 | correct. 13:55. |
| `joses-son-of-mary` | Joses | 1 | correct. 27:56 'Mary the mother of James and Joses'. A separate id from Jesus's brother Joses (13:55), as in Mark: Matthew does not say they are one man. |
| `juda-brother-of-jesus` | Judas | 1 | correct. 13:55 '... and Simon, and Judas'. The KJV spells him 'Judas' here and 'Juda' in Mark 6:3; the id and label are from Mark. |
| `philip-brother-of-herod` | Philip’s | 1 | correct. 14:3 'his brother Philip's wife': Herodias's first husband, not the apostle. |
| `philip-the-apostle` | Philip | 1 | correct. 10:3. |
| `rachel` | Rachel | 1 | correct. 2:18 'Rachel weeping for her children' (Jeremiah 31:15). |
| `rahab` | Rachab | 1 | correct. The genealogy (1:5); the KJV writes 'Rachab'. Rahab of Jericho, as TIPNR has it. |
| `ruth` | Ruth | 1 | correct. The genealogy (1:5). Ruth the Moabitess, 'Booz begat Obed of Ruth'. |
| `simon-brother-of-jesus` | Simon | 1 | correct. 13:55. |
| `simon-of-cyrene` | Simon | 1 | correct. 27:32 'a man of Cyrene, Simon by name'. |
| `simon-the-leper` | Simon | 1 | correct. 26:6 'in the house of Simon the leper' at Bethany. |
| `simon-the-zealot` | Simon | 1 | correct. 'Simon the Canaanite' (10:4); see `zealot` for the second word. |
| `tamar` | Thamar | 1 | correct. The genealogy (1:3); the KJV writes 'Thamar'. |
| `thomas` | Thomas | 1 | correct. 10:3. |
| `uriah` | Urias | 1 | correct. The genealogy (1:6); the KJV writes 'Urias'. 'her that had been the wife of Urias'. |
| `zechariah` | Zacharias | 1 | correct as TIPNR has it. 23:35 'Zacharias son of Barachias, whom ye slew between the temple and the altar': TIPNR's record is the priest stoned in the temple court (2 Chronicles 24:20-21). Not Zacharias the father of John the Baptist (Luke 1). See `jehoiada`. |
| `zerah` | Zara | 1 | correct. The genealogy (1:3); the KJV writes 'Zara'. |

## Places

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `galilee` | Galilee | 15 | correct. The region. 'Galilee' in 'the sea of Galilee' (4:18, 15:29) is the lake (see `sea-of-galilee`). 26:69 'Jesus of Galilee' and 4:15 'Galilee of the Gentiles' are the region. |
| `jerusalem` | Jerusalem, Sion | 14 | correct. 'Jerusalem', and 'the daughter of Sion' (21:5), which TIPNR files under Jerusalem. 23:37 'O Jerusalem, Jerusalem' is two mentions. |
| `judea` | Judaea | 8 | correct. The KJV writes 'Judaea' (2:1, 2:5, 2:22, 3:1, 3:5, 4:25, 19:1, 24:16). |
| `jordan` | Jordan | 6 | correct. The river (3:5-6, 3:13, 4:15, 4:25, 19:1). |
| `bethlehem` | Bethlehem | 5 | correct. 'Bethlehem of Judaea' (2:1, 2:5), 2:6, 2:8, 2:16. |
| `babylon` | Babylon | 4 | correct. 'the carrying away into Babylon' (1:11-12, 1:17 twice). |
| `capernaum` | Capernaum | 4 | correct. 4:13, 8:5, 11:23, 17:24. |
| `egypt` | Egypt | 4 | correct. The flight into Egypt (2:13-15, 2:19). |
| `magdala` | Magdala, Magdalene | 4 | correct as TIPNR has it. 15:39 'the coasts of Magdala', and 'Magdalene' in 'Mary Magdalene' (27:56, 27:61, 28:1), filed here as in Mark. |
| `nazareth` | Nazareth | 4 | correct. 2:23, 4:13, 21:11 'Jesus the prophet of Nazareth of Galilee', 26:71 'Jesus of Nazareth'. |
| `olives-mount` | Olives | 3 | correct. 'the mount of Olives' (21:1, 24:3, 26:30). |
| `sea-of-galilee` | Gennesaret, sea of Galilee | 3 | correct. 'the sea of Galilee' is one mention (4:18, 15:29). 14:34 'the land of Gennesaret', the plain on its shore, is filed under the same TIPNR record, as in Mark. |
| `sidon` | Sidon | 3 | correct. 11:21-22, 15:21. |
| `sodom` | Sodom | 3 | correct. 10:15, 11:23-24. |
| `tyre` | Tyre | 3 | correct. 11:21-22, 15:21. |
| `bethany` | Bethany | 2 | correct. Near Jerusalem (21:17, 26:6). |
| `judah-land` | Juda | 2 | correct. 2:6 'Bethlehem, in the land of Juda ... among the princes of Juda' (Micah 5:2): the territory, not the patriarch, as in Ruth 1:7. TIPNR lists the patriarch; the reference is retargeted (`mention_corrections.csv`), and the KJV spelling 'Juda' added (`kjv_forms.csv`). |
| `naphtali-land` | Nephthalim | 2 | correct. 4:13 'the borders of Zabulon and Nephthalim' and 4:15 'the land of Nephthalim': the tribe's territory. TIPNR files it under the patriarch Naphtali; the KJV form 'Nephthalim' is split out as a place (`form_splits.csv`), as Judah's land is. |
| `zebulun-land` | Zabulon | 2 | correct. 4:13 and 4:15 'The land of Zabulon': the tribe's territory, split out from the patriarch Zebulun like `naphtali-land`. |
| `arimathaea` | Arimathaea | 1 | correct. 27:57 'a rich man of Arimathaea'. Split out from TIPNR's Mizpah record, as in Mark. |
| `bethphage` | Bethphage | 1 | correct. 21:1. |
| `bethsaida` | Bethsaida | 1 | correct. 11:21 'woe unto thee, Bethsaida'. |
| `caesarea-philippi` | Caesarea Philippi | 1 | correct. 16:13, not Caesarea on the coast (Acts). |
| `canaan` | Canaan | 1 | correct. 15:22 'a woman of Canaan' (Mark 7:26 calls her a Syrophenician). |
| `chorazin` | Chorazin | 1 | correct. 11:21. |
| `cyrene` | Cyrene | 1 | correct. 27:32 'a man of Cyrene'. (Mark 15:21 has the gentilic 'a Cyrenian'.) |
| `decapolis` | Decapolis | 1 | correct. 4:25. |
| `gerasa` | Gergesenes | 1 | correct as TIPNR has it. 8:28 'the country of the Gergesenes': TIPNR files the Gadarenes, Gergesenes and Gerasenes under one place, labelled from Mark ('Gerasa (country of the Gadarenes)'). |
| `gethsemane` | Gethsemane | 1 | correct. 26:36. |
| `golgotha` | Golgotha | 1 | correct. 27:33 'a place called Golgotha, that is to say, a place of a skull'. |
| `gomorrah` | Gomorrha | 1 | correct. The KJV writes 'Gomorrha' (10:15). |
| `jericho` | Jericho | 1 | correct. 20:29. |
| `nineveh` | Nineveh | 1 | correct. 12:41 'The men of Nineveh'. |
| `ramah` | Rama | 1 | correct. 2:18 'In Rama was there a voice heard' (Jeremiah 31:15). |
| `syria` | Syria | 1 | correct. 4:24 'his fame went throughout all Syria'. |

## Groups and others

| Entity | KJV forms | Mentions | Verdict |
|---|---|---|---|
| `pharisee` | Pharisee, Pharisees | 30 | correct. The sect. |
| `satan` | Beelzebub, Satan, devil | 13 | correct. 'Satan' (4:10, 12:26 twice, 16:23), 'Beelzebub' (10:25, 12:24, 12:27), and 'the devil' (4:1, 4:5, 4:8, 4:11, 13:39, 25:41), where the Greek is diabolos. 'a devil' in 9:32-33, 11:18, 12:22, 15:22 and 17:18 is a demon (daimonion), not Satan, and is not linked. |
| `israel` | Israel | 12 | correct, with one open point. The people: 'the house of Israel', 'the King of Israel', 'the God of Israel', 'the children of Israel'. 2:20 and 2:21 'the land of Israel' are linked to the people too; there is no separate land entity (see Open decisions). |
| `sabbath` | sabbath | 10 | correct. The KJV writes 'sabbath' in lower case (chapter 12, 24:20, 28:1). |
| `sheol` | hell | 9 | linked as TIPNR has it, but see Open decisions. 'hell' translates Gehenna in 5:22, 5:29-30, 10:28, 18:9, 23:15 and 23:33, and Hades in 11:23 and 16:18; TIPNR files both under Sheol. TIPNR's reference to 23:25 has no 'hell' and is moved to 23:15 ('twofold more the child of hell'). |
| `gentiles` | Gentiles | 8 | correct. 4:15, 6:32, 10:5, 10:18, 12:18, 12:21, 20:19, 20:25. TIPNR also lists 5:47 (the KJV reads 'publicans'), and 6:7 and 18:17, where the KJV translates the word as 'heathen'; those references are dropped. |
| `sadducee` | Sadducees | 7 | correct. 3:7, chapter 16, 22:23, 22:34. |
| `jews` | JEWS, Jews | 5 | correct. 'King of the Jews' (2:2, 27:11, 27:29), 28:15, and 27:37 'THE KING OF THE JEWS' in capitals, which TIPNR lists under the tribe of Judah and is retargeted to the people, as in Mark 15:26. |
| `lord` | Eli, God, LORD | 5 | only the divine names TIPNR tags are linked: 'the angel of the LORD' (1:20), and 'Eli, Eli ... My God, my God' (27:46). See Open decisions. |
| `caesar` | Caesar, Caesar’s | 4 | correct. 22:17 and 22:21 (three times), the reigning emperor, as in Mark 12. |
| `passover` | passover | 4 | correct. In lower case (26:2, 26:17-19). |
| `hosanna` | Hosanna | 3 | correct as TIPNR has it (an expression, kind other). 21:9 twice, 21:15. |
| `rabbi` | Rabbi | 3 | correct. 23:7 'Rabbi, Rabbi' and 23:8. TIPNR also lists 26:25 and 26:49, where the KJV translates Rabbi as 'Master'; those references are dropped, as in Mark. |
| `herodian` | Herodians | 1 | correct. 22:16 'with the Herodians'. |
| `nazarenes` | Nazarene | 1 | correct by the gentilic rule. 2:23 'He shall be called a Nazarene': a description of Jesus, the man from Nazareth, so it goes to the group, as 'Simon a Cyrenian' does in Mark. |
| `preparation-festival` | preparation | 1 | correct. 27:62 'the day that followed the day of the preparation', in lower case. |
| `raca` | Raca | 1 | correct as TIPNR has it. 5:22 'whosoever shall say to his brother, Raca'. |
| `samaritans` | Samaritans | 1 | correct. 10:5 'any city of the Samaritans'. |
| `zealot` | Canaanite | 1 | correct as TIPNR has it. 'Simon the Canaanite' (10:4): the party, not the land of Canaan, as in Mark. |

## Dropped references

TIPNR references in Matthew with no name in the KJV verse are dropped in `curation/mention_corrections.csv`, each with
its reason: Peter's wife and his wife's mother (8:14), the potter's field that TIPNR calls Aceldama (27:7-10), 'the
treasury' for Corban (27:6), 'the queen of the south' (12:42), the mother of Zebedee's children (20:20) and the
daughter of Herodias (14:6), whom TIPNR names Salome, the nine inferred generations at 1:15, and the Gentiles, Rabbi
and Peter's father where the KJV translates or reads otherwise. The unnamed people among them (Peter's wife's mother,
the daughter of Herodias, the mother of Zebedee's children) need rows in `curation/unnamed.csv` before Matthew's
relationships are drafted.

## Open decisions

- **Divine names.** As in Acts, Ruth and Mark, only the divine names TIPNR tags are linked. Most 'God' and 'Lord' in
  Matthew are not mentions, and neither is 'Lord' said to Jesus where TIPNR does not tag it ('Lord, save us', 8:25).
  The plan is still a divine-names layer of its own, not patches book by book.
- **'hell'** translates Gehenna and Hades, and TIPNR files both under Sheol. Separate Gehenna and Hades entities would
  be more exact.
- **'the land of Israel'** (2:20, 2:21) is linked to `israel`, the people. A land entity would split it as `judah-land`
  does for Judah.
- **Zacharias son of Barachias** (23:35). TIPNR reads him as the priest of 2 Chronicles 24, son of Jehoiada, and files
  'Barachias' under Jehoiada; the KJV text says Barachias, and some read the prophet Zechariah son of Berechiah. Kept
  as TIPNR has it.
- **TIPNR's identifications** that Matthew does not state are kept, as in Mark: James the son of Mary with James son
  of Alphaeus, Thaddaeus and Lebbaeus with Judas the apostle, 'Canaanite' as Zealot, the Gergesenes with Gerasa,
  Gennesaret with the Sea of Galilee.
