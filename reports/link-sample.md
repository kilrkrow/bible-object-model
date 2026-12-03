# Gate 5: random sample of 20 links, checked by Claude

Who checked: Claude (Claude Code), not a person. The maintainer's spot check is separate and not recorded here.

Drawn by `tests/link_sample.py` with seed 20261124: 8 name mentions, 6 travel stops, 6 family links. Each was read against its verse. The test fails if the sample changes and this file is not redone.

| # | Kind | Link | Verse | Verdict | Why |
|---|---|---|---|---|---|
| 1 | mention | 'Festus' in Acts.25.13 is Festus (festus) | Acts.25.13 | correct | Porcius Festus, the governor, whom Agrippa and Bernice come to greet at Caesarea. |
| 2 | mention | 'Silas' in Acts.17.10 is Silas (silas) | Acts.17.10 | correct | Silas, sent away with Paul by night from Thessalonica to Berea. |
| 3 | mention | 'Abraham' in Acts.7.32 is Abraham (abraham) | Acts.7.32 | correct | The patriarch Abraham, in 'the God of Abraham, Isaac and Jacob'. |
| 4 | mention | 'Asia' in Acts.21.27 is Asia (asia) | Acts.21.27 | correct | The Roman province of Asia: the Jews 'which were of Asia' who stir up the crowd in the temple. |
| 5 | mention | 'Silas' in Acts.15.27 is Silas (silas) | Acts.15.27 | correct | Silas, sent from Jerusalem with Judas (Barsabas) to Antioch. |
| 6 | mention | 'Syracuse' in Acts.28.12 is Syracuse (syracuse) | Acts.28.12 | correct | Syracuse on Sicily, where the ship from Malta stays three days. |
| 7 | mention | 'David' in Acts.2.34 is David (david) | Acts.2.34 | correct | King David, as the speaker of Psalm 110. |
| 8 | mention | 'Pharisees' in Acts.15.5 is Pharisee (pharisee) | Acts.15.5 | correct | The Pharisees as a group: 'the sect of the Pharisees which believed'. |
| 9 | itinerary | Paul (Saul) stop 60: Caesarea  ("when they came to Caesarea") | Acts.23.33 | correct | Caesarea Maritima, the governor's seat, where Paul is brought under guard. |
| 10 | itinerary | Paul (Saul) stop 63: Cnidus  ("over against Cnidus") | Acts.27.7 | correct | Cnidus, the headland off which the ship struggles on the voyage to Rome. |
| 11 | itinerary | Paul (Saul) stop 21: Attalia  ("they went down into Attalia") | Acts.14.25 | correct | Attalia, the port in Pamphylia, at the end of the first journey. |
| 12 | itinerary | Paul (Saul) stop 57: Caesarea  ("came unto Caesarea") | Acts.21.8 | correct | Caesarea Maritima, where Philip the evangelist lived: the right Caesarea, not Caesarea Philippi. |
| 13 | itinerary | Paul (Saul) stop 55: Tyre  ("landed at Tyre") | Acts.21.3 | correct | Tyre, where the ship unloaded on the way to Jerusalem. |
| 14 | itinerary | Paul (Saul) stop 32: Apollonia  ("and Apollonia") | Acts.17.1 | correct | Apollonia in Macedonia, passed through between Amphipolis and Thessalonica. |
| 15 | family | Aquila spouse of Priscilla  ("with his wife Priscilla") | Acts.18.2 | correct | Aquila and 'his wife Priscilla': spouse, stated directly. |
| 16 | family | Abraham parent of Isaac  ("Abraham begat Isaac") | Acts.7.8 | correct | Abraham begat Isaac: parent of, stated directly. |
| 17 | family | Salmon parent of Boaz  ("Salmon begat Boaz") | Ruth.4.21 | correct | Salmon begat Boaz, in the genealogy at the end of Ruth. |
| 18 | family | Ananias (husband of Sapphira) spouse of Sapphira  ("Ananias, with Sapphira his wife") | Acts.5.1 | correct | Ananias 'with Sapphira his wife': spouse, stated directly. |
| 19 | family | Elimelech parent of Chilion  ("the name of his two sons Mahlon and Chilion") | Ruth.1.2 | correct | Elimelech's 'two sons Mahlon and Chilion': parent of Chilion, stated directly. |
| 20 | family | Nahshon parent of Salmon  ("Nahshon begat Salmon") | Ruth.4.20 | correct | Nahshon begat Salmon, in the genealogy at the end of Ruth. |

Result: 20 of 20 correct.

This is the third draw. The sample is drawn from the mentions and links, so it changes whenever they change. It was redrawn after `curation/form_drops.csv` removed 19 wrong 'God' mentions from Jacob, and again when Ruth was indexed (Ruth's links join the pool, so the same seed picks a new set). Every row was read again. None of the eight mention rows fell in Ruth this time, so every name in Ruth is also checked by Claude, entity by entity, in `reports/ruth-review.md`.

An earlier draw (before the one-name-one-person fix) was also 20 of 20, but the gate 4 tests then found that TIPNR lists several people with the same name at some verses (three Jameses and two Simons in Acts 1:13 and 10:32, Claudius at verses where 'Caesar' is the reigning emperor). Those are now settled one occurrence at a time in `curation/occurrence_choices.csv`, and the build refuses to run if any name is claimed twice.

## Verse texts

- **Acts.25.13** And after certain days king Agrippa and Bernice came unto Caesarea to salute Festus.
- **Acts.17.10** And the brethren immediately sent away Paul and Silas by night unto Berea: who coming thither went into the synagogue of the Jews.
- **Acts.7.32** Saying, I am the God of thy fathers, the God of Abraham, and the God of Isaac, and the God of Jacob. Then Moses trembled, and durst not behold.
- **Acts.21.27** And when the seven days were almost ended, the Jews which were of Asia, when they saw him in the temple, stirred up all the people, and laid hands on him,
- **Acts.15.27** We have sent therefore Judas and Silas, who shall also tell you the same things by mouth.
- **Acts.28.12** And landing at Syracuse, we tarried there three days.
- **Acts.2.34** For David is not ascended into the heavens: but he saith himself, The Lord said unto my Lord, Sit thou on my right hand,
- **Acts.15.5** But there rose up certain of the sect of the Pharisees which believed, saying, That it was needful to circumcise them, and to command them to keep the law of Moses.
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
