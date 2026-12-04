# Gate 5: random sample of 20 links, checked by Claude

Who checked: Claude (Claude Code), not a person. The maintainer's spot check is separate and not recorded here.

Drawn by `tests/link_sample.py` with seed 20261124: 8 name mentions, 6 travel stops, 6 family links. Each was read against its verse. The test fails if the sample changes and this file is not redone.

| # | Kind | Link | Verse | Verdict | Why |
|---|---|---|---|---|---|
| 1 | mention | 'Ruth' in Ruth.1.14 is Ruth (ruth) | Ruth.1.14 | correct | Ruth herself: 'Ruth clave unto her'. |
| 2 | mention | 'Egyptian' in Acts.7.24 is Egyptians (egyptians) | Acts.7.24 | correct | The Egyptian Moses killed. The man is not named, so the word goes to the Egyptians as a people (the gentilic rule). |
| 3 | mention | 'Paul' in Acts.18.9 is Paul (Saul) (paul) | Acts.18.9 | correct | Paul, to whom the Lord spoke in a vision at Corinth. |
| 4 | mention | 'Abraham' in Acts.7.2 is Abraham (abraham) | Acts.7.2 | correct | The patriarch Abraham, in Stephen's speech ('our father Abraham, when he was in Mesopotamia'). |
| 5 | mention | 'Asia' in Acts.16.6 is Asia (asia) | Acts.16.6 | correct | The Roman province of Asia, where they were forbidden to preach. |
| 6 | mention | 'Paul' in Acts.17.33 is Paul (Saul) (paul) | Acts.17.33 | correct | Paul, leaving the Areopagus at Athens. |
| 7 | mention | 'Phenice' in Acts.27.12 is Phoenix (phoenix) | Acts.27.12 | correct | Phenice, the haven of Crete (Phoenix), not Phoenicia: 'which is an haven of Crete'. |
| 8 | mention | 'Paul' in Acts.22.30 is Paul (Saul) (paul) | Acts.22.30 | correct | Paul, brought down before the council by the chief captain. |
| 9 | itinerary | Paul (Saul) stop 18: Iconium  ("and to Iconium") | Acts.14.21 | correct | Iconium, revisited on the return leg of the first journey. |
| 10 | itinerary | Paul (Saul) stop 60: Caesarea  ("when they came to Caesarea") | Acts.23.33 | correct | Caesarea Maritima, the governor's seat, where Paul is brought under guard. |
| 11 | itinerary | Paul (Saul) stop 63: Cnidus  ("over against Cnidus") | Acts.27.7 | correct | Cnidus, the headland off which the ship struggles on the voyage to Rome. |
| 12 | itinerary | Paul (Saul) stop 21: Attalia  ("they went down into Attalia") | Acts.14.25 | correct | Attalia, the port in Pamphylia, at the end of the first journey. |
| 13 | itinerary | Paul (Saul) stop 57: Caesarea  ("came unto Caesarea") | Acts.21.8 | correct | Caesarea Maritima, where Philip the evangelist lived: the right Caesarea, not Caesarea Philippi. |
| 14 | itinerary | Paul (Saul) stop 55: Tyre  ("landed at Tyre") | Acts.21.3 | correct | Tyre, where the ship unloaded on the way to Jerusalem. |
| 15 | family | Saul descendant of Benjamin  ("a man of the tribe of Benjamin") | Acts.13.21 | correct | King Saul 'the son of Cis, a man of the tribe of Benjamin': descended from the tribe, stated directly. |
| 16 | family | Isaac parent of Jacob (Israel)  ("Isaac begat Jacob") | Acts.7.8 | correct | Isaac begat Jacob: parent of, stated directly. |
| 17 | family | Aquila spouse of Priscilla  ("with his wife Priscilla") | Acts.18.2 | correct | Aquila and 'his wife Priscilla': spouse, stated directly. |
| 18 | family | Abraham parent of Isaac  ("Abraham begat Isaac") | Acts.7.8 | correct | Abraham begat Isaac: parent of, stated directly. |
| 19 | family | Ananias (husband of Sapphira) spouse of Sapphira  ("Ananias, with Sapphira his wife") | Acts.5.1 | correct | Ananias 'with Sapphira his wife': spouse, stated directly. |
| 20 | family | Elimelech parent of Chilion  ("the name of his two sons Mahlon and Chilion") | Ruth.1.2 | correct | Elimelech's 'two sons Mahlon and Chilion': parent of Chilion, stated directly. |

Result: 20 of 20 correct.

This is the fourth draw. The sample is drawn from the mentions and links, so it changes whenever they change. It was redrawn after `curation/form_drops.csv` removed 19 wrong 'God' mentions from Jacob, when Ruth was indexed, and again when Mark was indexed (Mark's mentions join the pool, so the same seed picks a new set). Every row was read again. None of the eight mention rows fell in Mark this time, so every name in Mark is also checked by Claude, entity by entity, in `reports/mark-review.md`; Ruth's are in `reports/ruth-review.md`. The phrases that mention unnamed people (`curation/unnamed.csv`) are not name links and are left out of the pool.

An earlier draw (before the one-name-one-person fix) was also 20 of 20, but the gate 4 tests then found that TIPNR lists several people with the same name at some verses (three Jameses and two Simons in Acts 1:13 and 10:32, Claudius at verses where 'Caesar' is the reigning emperor). Those are now settled one occurrence at a time in `curation/occurrence_choices.csv`, and the build refuses to run if any name is claimed twice.

## Verse texts

- **Ruth.1.14** And they lifted up their voice, and wept again: and Orpah kissed her mother in law; but Ruth clave unto her.
- **Acts.7.24** And seeing one of them suffer wrong, he defended him, and avenged him that was oppressed, and smote the Egyptian:
- **Acts.18.9** Then spake the Lord to Paul in the night by a vision, Be not afraid, but speak, and hold not thy peace:
- **Acts.7.2** And he said, Men, brethren, and fathers, hearken; The God of glory appeared unto our father Abraham, when he was in Mesopotamia, before he dwelt in Charran,
- **Acts.16.6** Now when they had gone throughout Phrygia and the region of Galatia, and were forbidden of the Holy Ghost to preach the word in Asia,
- **Acts.17.33** So Paul departed from among them.
- **Acts.27.12** And because the haven was not commodious to winter in, the more part advised to depart thence also, if by any means they might attain to Phenice, and there to winter; which is an haven of Crete, and lieth toward the south west and north west.
- **Acts.22.30** On the morrow, because he would have known the certainty wherefore he was accused of the Jews, he loosed him from his bands, and commanded the chief priests and all their council to appear, and brought Paul down, and set him before them.
- **Acts.14.21** And when they had preached the gospel to that city, and had taught many, they returned again to Lystra, and to Iconium, and Antioch,
- **Acts.23.33** Who, when they came to Caesarea, and delivered the epistle to the governor, presented Paul also before him.
- **Acts.27.7** And when we had sailed slowly many days, and scarce were come over against Cnidus, the wind not suffering us, we sailed under Crete, over against Salmone;
- **Acts.14.25** And when they had preached the word in Perga, they went down into Attalia:
- **Acts.21.8** And the next day we that were of Paul’s company departed, and came unto Caesarea: and we entered into the house of Philip the evangelist, which was one of the seven; and abode with him.
- **Acts.21.3** Now when we had discovered Cyprus, we left it on the left hand, and sailed into Syria, and landed at Tyre: for there the ship was to unlade her burden.
- **Acts.13.21** And afterward they desired a king: and God gave unto them Saul the son of Cis, a man of the tribe of Benjamin, by the space of forty years.
- **Acts.7.8** And he gave him the covenant of circumcision: and so Abraham begat Isaac, and circumcised him the eighth day; and Isaac begat Jacob; and Jacob begat the twelve patriarchs.
- **Acts.18.2** And found a certain Jew named Aquila, born in Pontus, lately come from Italy, with his wife Priscilla; (because that Claudius had commanded all Jews to depart from Rome:) and came unto them.
- **Acts.5.1** But a certain man named Ananias, with Sapphira his wife, sold a possession,
- **Ruth.1.2** And the name of the man was Elimelech, and the name of his wife Naomi, and the name of his two sons Mahlon and Chilion, Ephrathites of Bethlehemjudah. And they came into the country of Moab, and continued there.
