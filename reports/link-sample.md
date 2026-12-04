# Gate 5: random sample of 20 links, checked by Claude

Who checked: Claude (Claude Code), not a person. The maintainer's spot check is separate and not recorded here.

Drawn by `tests/link_sample.py` with seed 20261124: 8 name mentions, 6 travel stops, 6 family links. Each was read against its verse. The test fails if the sample changes and this file is not redone.

| # | Kind | Link | Verse | Verdict | Why |
|---|---|---|---|---|---|
| 1 | mention | 'Gentiles' in Acts.26.23 is Gentiles (gentiles) | Acts.26.23 | correct | The Gentiles as a people: 'shew light unto the people, and to the Gentiles'. |
| 2 | mention | 'Pharisees' in Matt.15.12 is Pharisee (pharisee) | Matt.15.12 | correct | The Pharisees, offended at Jesus's saying about what defiles a man. |
| 3 | mention | 'Abraham' in Acts.7.16 is Abraham (abraham) | Acts.7.16 | correct | The patriarch Abraham, in Stephen's speech ('the sepulchre that Abraham bought'). |
| 4 | mention | 'Barjesus' in Acts.13.6 is Bar-jesus (bar-jesus) | Acts.13.6 | correct | 'whose name was Barjesus': the sorcerer Elymas at Paphos. |
| 5 | mention | 'Pharisees' in Mark.2.18 is Pharisee (pharisee) | Mark.2.18 | correct | The Pharisees, whose disciples fasted. |
| 6 | mention | 'Zacchaeus' in Luke.19.2 is Zacchaeus (zacchaeus) | Luke.19.2 | correct | Zacchaeus, the chief publican at Jericho. |
| 7 | mention | 'Pilate' in Luke.23.13 is Pilate (pilate) | Luke.23.13 | correct | Pontius Pilate, calling the chief priests together at Jesus's trial. |
| 8 | mention | 'Elisabeth' in Luke.1.41 is Elizabeth (elizabeth) | Luke.1.41 | correct | Elisabeth, mother of John the Baptist; the KJV spells her 'Elisabeth'. |
| 9 | itinerary | Paul (Saul) stop 60: Caesarea  ("when they came to Caesarea") | Acts.23.33 | correct | Caesarea Maritima, the governor's seat, where Paul is brought under guard. |
| 10 | itinerary | Paul (Saul) stop 63: Cnidus  ("over against Cnidus") | Acts.27.7 | correct | Cnidus, the headland off which the ship struggles on the voyage to Rome. |
| 11 | itinerary | Paul (Saul) stop 21: Attalia  ("they went down into Attalia") | Acts.14.25 | correct | Attalia, the port in Pamphylia, at the end of the first journey. |
| 12 | itinerary | Paul (Saul) stop 57: Caesarea  ("came unto Caesarea") | Acts.21.8 | correct | Caesarea Maritima, where Philip the evangelist lived: the right Caesarea, not Caesarea Philippi. |
| 13 | itinerary | Paul (Saul) stop 55: Tyre  ("landed at Tyre") | Acts.21.3 | correct | Tyre, where the ship unloaded on the way to Jerusalem. |
| 14 | itinerary | Paul (Saul) stop 32: Apollonia  ("and Apollonia") | Acts.17.1 | correct | Apollonia, passed through on the road to Thessalonica. |
| 15 | family | Aquila spouse of Priscilla  ("with his wife Priscilla") | Acts.18.2 | correct | Aquila and 'his wife Priscilla': spouse, stated directly. |
| 16 | family | Abraham parent of Isaac  ("Abraham begat Isaac") | Acts.7.8 | correct | 'Abraham begat Isaac': parent of, stated directly. |
| 17 | family | Salmon parent of Boaz  ("Salmon begat Boaz") | Ruth.4.21 | correct | 'Salmon begat Boaz': parent of, stated directly. |
| 18 | family | Ananias (husband of Sapphira) spouse of Sapphira  ("Ananias, with Sapphira his wife") | Acts.5.1 | correct | Ananias 'with Sapphira his wife': spouse, stated directly. |
| 19 | family | Elimelech parent of Chilion  ("the name of his two sons Mahlon and Chilion") | Ruth.1.2 | correct | Elimelech's 'two sons Mahlon and Chilion': parent of Chilion, stated directly. |
| 20 | family | Nahshon parent of Salmon  ("Nahshon begat Salmon") | Ruth.4.20 | correct | 'Nahshon begat Salmon': parent of, stated directly. |

Result: 20 of 20 correct.

This is the sixth draw. The sample is drawn from the mentions and links, so it changes whenever they change. It was redrawn after `curation/form_drops.csv` removed 19 wrong 'God' mentions from Jacob, when Ruth was indexed, when Mark was indexed, when Matthew was indexed, and again when Luke was indexed (each new book's mentions join the pool, so the same seed picks a new set). Every row was read again. One of the eight mention rows fell in Matthew (row 2) and three in Luke (rows 6 to 8); every name in Luke, Matthew, Mark and Ruth is also checked by Claude, entity by entity, in `reports/luke-review.md`, `reports/matthew-review.md`, `reports/mark-review.md` and `reports/ruth-review.md`. The phrases that mention unnamed people (`curation/unnamed.csv`) are not name links and are left out of the pool.

An earlier draw (before the one-name-one-person fix) was also 20 of 20, but the gate 4 tests then found that TIPNR lists several people with the same name at some verses (three Jameses and two Simons in Acts 1:13 and 10:32, Claudius at verses where 'Caesar' is the reigning emperor). Those are now settled one occurrence at a time in `curation/occurrence_choices.csv`, and the build refuses to run if any name is claimed twice.

## Verse texts

- **Acts.26.23** That Christ should suffer, and that he should be the first that should rise from the dead, and should shew light unto the people, and to the Gentiles.
- **Matt.15.12** Then came his disciples, and said unto him, Knowest thou that the Pharisees were offended, after they heard this saying?
- **Acts.7.16** And were carried over into Sychem, and laid in the sepulchre that Abraham bought for a sum of money of the sons of Emmor the father of Sychem.
- **Acts.13.6** And when they had gone through the isle unto Paphos, they found a certain sorcerer, a false prophet, a Jew, whose name was Barjesus:
- **Mark.2.18** And the disciples of John and of the Pharisees used to fast: and they come and say unto him, Why do the disciples of John and of the Pharisees fast, but thy disciples fast not?
- **Luke.19.2** And, behold, there was a man named Zacchaeus, which was the chief among the publicans, and he was rich.
- **Luke.23.13** And Pilate, when he had called together the chief priests and the rulers and the people,
- **Luke.1.41** And it came to pass, that, when Elisabeth heard the salutation of Mary, the babe leaped in her womb; and Elisabeth was filled with the Holy Ghost:
- **Acts.23.33** Who, when they came to Caesarea, and delivered the epistle to the governor, presented Paul also before him.
- **Acts.27.7** And when we had sailed slowly many days, and scarce were come over against Cnidus, the wind not suffering us, we sailed under Crete, over against Salmone;
- **Acts.14.25** And when they had preached the word in Perga, they went down into Attalia:
- **Acts.21.8** And the next day we that were of Paul’s company departed, and came unto Caesarea: and we entered into the house of Philip the evangelist, which was one of the seven; and abode with him.
- **Acts.21.3** Now when we had discovered Cyprus, we left it on the left hand, and sailed into Syria, and landed at Tyre: for there the ship was to unlade her burden.
- **Acts.17.1** Now when they had passed through Amphipolis and Apollonia, they came to Thessalonica, where was a synagogue of the Jews:
- **Acts.18.2** And found a certain Jew named Aquila, born in Pontus, lately come from Italy, with his wife Priscilla; (because that Claudius had commanded all Jews to depart from Rome:) and came unto them.
- **Acts.7.8** And he gave him the covenant of circumcision: and so Abraham begat Isaac, and circumcised him the eighth day; and Isaac begat Jacob; and Jacob begat the twelve patriarchs.
- **Ruth.4.21** And Salmon begat Boaz, and Boaz begat Obed,
- **Acts.5.1** But a certain man named Ananias, with Sapphira his wife, sold a possession,
- **Ruth.1.2** And the name of the man was Elimelech, and the name of his wife Naomi, and the name of his two sons Mahlon and Chilion, Ephrathites of Bethlehemjudah. And they came into the country of Moab, and continued there.
- **Ruth.4.20** And Amminadab begat Nahshon, and Nahshon begat Salmon,
