# Gate 5: random sample of 20 links, checked by Claude

Who checked: Claude (Claude Code), not a person. The maintainer's spot check is separate and not recorded here.

Drawn by `tests/link_sample.py` with seed 20261124: 8 name mentions, 6 travel stops, 6 family links. Each was read against its verse. The test fails if the sample changes and this file is not redone.

| # | Kind | Link | Verse | Verdict | Why |
|---|---|---|---|---|---|
| 1 | mention | 'Pharaoh' in Acts.7.13 is Pharaoh (of Joseph's time) (pharaoh-of-joseph) | Acts.7.13 | correct | The Pharaoh of Joseph's time, in Stephen's speech ('Joseph's kindred was made known unto Pharaoh'). |
| 2 | mention | 'Galilee' in John.7.52 is Galilee (galilee) | John.7.52 | correct | Galilee, the region: 'Art thou also of Galilee?' |
| 3 | mention | 'Mesopotamia' in Acts.7.2 is Mesopotamia (mesopotamia) | Acts.7.2 | correct | Mesopotamia, where God appeared to Abraham, in Stephen's speech. |
| 4 | mention | 'Simon' in Matt.27.32 is Simon of Cyrene (simon-of-cyrene) | Matt.27.32 | correct | 'a man of Cyrene, Simon by name', who carried the cross: Simon of Cyrene, not Peter. |
| 5 | mention | 'Abraham' in Acts.7.16 is Abraham (abraham) | Acts.7.16 | correct | The patriarch Abraham, in Stephen's speech ('the sepulchre that Abraham bought'). |
| 6 | mention | 'Asia' in Acts.6.9 is Asia (asia) | Acts.6.9 | correct | The Roman province of Asia, whose Jews disputed with Stephen. |
| 7 | mention | 'Matthew' in Luke.6.15 is Matthew (matthew) | Luke.6.15 | correct | Matthew the apostle, in the list of the twelve. |
| 8 | mention | 'Peter' in John.20.6 is Peter (Simon Peter) (peter) | John.20.6 | correct | 'Simon Peter following him' into the sepulchre: the apostle Peter. |
| 9 | itinerary | Paul (Saul) stop 18: Iconium  ("and to Iconium") | Acts.14.21 | correct | Iconium, revisited on the return leg of the first journey. |
| 10 | itinerary | Paul (Saul) stop 60: Caesarea  ("when they came to Caesarea") | Acts.23.33 | correct | Caesarea Maritima, the governor's seat, where Paul is brought under guard. |
| 11 | itinerary | Paul (Saul) stop 63: Cnidus  ("over against Cnidus") | Acts.27.7 | correct | Cnidus, the headland off which the ship struggles on the voyage to Rome. |
| 12 | itinerary | Paul (Saul) stop 21: Attalia  ("they went down into Attalia") | Acts.14.25 | correct | Attalia, the port in Pamphylia, at the end of the first journey. |
| 13 | itinerary | Paul (Saul) stop 57: Caesarea  ("came unto Caesarea") | Acts.21.8 | correct | Caesarea Maritima, where Philip the evangelist lived: the right Caesarea, not Caesarea Philippi. |
| 14 | itinerary | Paul (Saul) stop 55: Tyre  ("landed at Tyre") | Acts.21.3 | correct | Tyre, where the ship unloaded on the way to Jerusalem. |
| 15 | family | Shem parent of Arpachshad  ("Arphaxad, which was the son of Sem") | Luke.3.36 | correct | Luke's chain reads backwards: 'Arphaxad, which was the son of Sem', so Sem (Shem) is Arphaxad's parent. Found by the genealogy pattern. |
| 16 | family | Jehoshaphat parent of Jehoram  ("Josaphat begat Joram") | Matt.1.8 | correct | 'Josaphat begat Joram': parent of, stated directly (Jehoshaphat and Jehoram). Found by the genealogy pattern. |
| 17 | family | Azor parent of Zadok (son of Azor)  ("Azor begat Sadoc") | Matt.1.14 | correct | 'Azor begat Sadoc': this Sadoc is Azor's son in Matthew's line, rightly a separate id from Zadok the priest. Found by the genealogy pattern. |
| 18 | family | Abijah parent of Asa  ("Abia begat Asa") | Matt.1.7 | correct | 'Abia begat Asa': parent of, stated directly (Abijah). Found by the genealogy pattern. |
| 19 | family | Tamar parent of Perez  ("Judas begat Phares and Zara of Thamar") | Matt.1.3 | correct | 'Judas begat Phares and Zara of Thamar': 'of Thamar' makes Tamar the mother of Perez. Found by the genealogy pattern. |
| 20 | family | Shealtiel parent of Zerubbabel  ("Salathiel begat Zorobabel") | Matt.1.12 | correct | 'Salathiel begat Zorobabel': stated directly in Matthew (1 Chronicles 3:19 differs; the link follows this verse). Found by the genealogy pattern. |

Result: 20 of 20 correct.

This is the eighth draw. The sample is drawn from the mentions and links, so it changes whenever they change. It was redrawn when the genealogy pattern (slice 5) added 118 parent links from Matthew 1 and Luke 3 to the family links; rows 15 to 20 are now six of those, each read against its verse. Rows 1 to 14 did not change. It was redrawn after `curation/form_drops.csv` removed 19 wrong 'God' mentions from Jacob, and again as each book's names were indexed: Ruth, Mark, Matthew, Luke and John (each new book's mentions join the pool, so the same seed picks a new set). Every row was read again. Four of the eight mention rows fell in the Gospels this time (rows 2, 4, 7 and 8, one in Matthew, one in Luke and two in John); every name in John, Luke, Matthew, Mark and Ruth is also checked by Claude, entity by entity, in `reports/john-review.md`, `reports/luke-review.md`, `reports/matthew-review.md`, `reports/mark-review.md` and `reports/ruth-review.md`. The phrases that mention unnamed people (`curation/unnamed.csv`) are not name links and are left out of the pool.

An earlier draw (before the one-name-one-person fix) was also 20 of 20, but the gate 4 tests then found that TIPNR lists several people with the same name at some verses (three Jameses and two Simons in Acts 1:13 and 10:32, Claudius at verses where 'Caesar' is the reigning emperor). Those are now settled one occurrence at a time in `curation/occurrence_choices.csv`, and the build refuses to run if any name is claimed twice.

## Verse texts

- **Acts.7.13** And at the second time Joseph was made known to his brethren; and Joseph’s kindred was made known unto Pharaoh.
- **John.7.52** They answered and said unto him, Art thou also of Galilee? Search, and look: for out of Galilee ariseth no prophet.
- **Acts.7.2** And he said, Men, brethren, and fathers, hearken; The God of glory appeared unto our father Abraham, when he was in Mesopotamia, before he dwelt in Charran,
- **Matt.27.32** And as they came out, they found a man of Cyrene, Simon by name: him they compelled to bear his cross.
- **Acts.7.16** And were carried over into Sychem, and laid in the sepulchre that Abraham bought for a sum of money of the sons of Emmor the father of Sychem.
- **Acts.6.9** Then there arose certain of the synagogue, which is called the synagogue of the Libertines, and Cyrenians, and Alexandrians, and of them of Cilicia and of Asia, disputing with Stephen.
- **Luke.6.15** Matthew and Thomas, James the son of Alphaeus, and Simon called Zelotes,
- **John.20.6** Then cometh Simon Peter following him, and went into the sepulchre, and seeth the linen clothes lie,
- **Acts.14.21** And when they had preached the gospel to that city, and had taught many, they returned again to Lystra, and to Iconium, and Antioch,
- **Acts.23.33** Who, when they came to Caesarea, and delivered the epistle to the governor, presented Paul also before him.
- **Acts.27.7** And when we had sailed slowly many days, and scarce were come over against Cnidus, the wind not suffering us, we sailed under Crete, over against Salmone;
- **Acts.14.25** And when they had preached the word in Perga, they went down into Attalia:
- **Acts.21.8** And the next day we that were of Paul’s company departed, and came unto Caesarea: and we entered into the house of Philip the evangelist, which was one of the seven; and abode with him.
- **Acts.21.3** Now when we had discovered Cyprus, we left it on the left hand, and sailed into Syria, and landed at Tyre: for there the ship was to unlade her burden.
- **Luke.3.36** Which was the son of Cainan, which was the son of Arphaxad, which was the son of Sem, which was the son of Noe, which was the son of Lamech,
- **Matt.1.8** And Asa begat Josaphat; and Josaphat begat Joram; and Joram begat Ozias;
- **Matt.1.14** And Azor begat Sadoc; and Sadoc begat Achim; and Achim begat Eliud;
- **Matt.1.7** And Solomon begat Roboam; and Roboam begat Abia; and Abia begat Asa;
- **Matt.1.3** And Judas begat Phares and Zara of Thamar; and Phares begat Esrom; and Esrom begat Aram;
- **Matt.1.12** And after they were brought to Babylon, Jechonias begat Salathiel; and Salathiel begat Zorobabel;
