# Gate 5: random sample of 20 links, checked by Claude

Who checked: Claude (Claude Code), not a person. The maintainer's spot check is separate and not recorded here.

Drawn by `tests/link_sample.py` with seed 20261124: 8 name mentions, 6 travel stops, 6 family links. Each was read against its verse. The test fails if the sample changes and this file is not redone.

| # | Kind | Link | Verse | Verdict | Why |
|---|---|---|---|---|---|
| 1 | mention | 'Isaac' in Matt.22.32 is Isaac (isaac) | Matt.22.32 | correct | The patriarch Isaac: 'the God of Abraham, and the God of Isaac, and the God of Jacob', which Jesus quotes. |
| 2 | mention | 'Abraham' in Acts.7.8 is Abraham (abraham) | Acts.7.8 | correct | The patriarch Abraham, in Stephen's speech ('Abraham begat Isaac'). |
| 3 | mention | 'Barnabas' in Acts.15.39 is Barnabas (barnabas) | Acts.15.39 | correct | Barnabas, parting from Paul and sailing to Cyprus with Mark. |
| 4 | mention | 'Gentiles' in Acts.11.18 is Gentiles (gentiles) | Acts.11.18 | correct | The Gentiles as a people: 'to the Gentiles granted repentance unto life'. |
| 5 | mention | 'Simon' in Acts.1.13 is Simon the Zealot (simon-the-zealot) | Acts.1.13 | correct | 'Simon Zelotes' in the list of the eleven: the Zealot, not Peter, who is named first in the same verse. |
| 6 | mention | 'Paul' in Acts.16.9 is Paul (Saul) (paul) | Acts.16.9 | correct | Paul, to whom the vision of the man of Macedonia appeared. |
| 7 | mention | 'Paul' in Acts.27.9 is Paul (Saul) (paul) | Acts.27.9 | correct | Paul, warning the crew on the voyage to Rome. |
| 8 | mention | 'Herod' in Matt.14.6 is Herod Antipas (herod-antipas) | Matt.14.6 | correct | Herod the tetrarch (14:1), whose birthday it was and who beheaded John: Antipas, not Herod the Great of chapter 2. |
| 9 | itinerary | Paul (Saul) stop 57: Caesarea  ("came unto Caesarea") | Acts.21.8 | correct | Caesarea Maritima, where Philip the evangelist lived: the right Caesarea, not Caesarea Philippi. |
| 10 | itinerary | Paul (Saul) stop 55: Tyre  ("landed at Tyre") | Acts.21.3 | correct | Tyre, where the ship unloaded on the way to Jerusalem. |
| 11 | itinerary | Paul (Saul) stop 32: Apollonia  ("and Apollonia") | Acts.17.1 | correct | Apollonia, passed through on the road to Thessalonica. |
| 12 | itinerary | Paul (Saul) stop 10: Salamis  ("when they were at Salamis") | Acts.13.5 | correct | Salamis in Cyprus, the first stop of the first journey. |
| 13 | itinerary | Paul (Saul) stop 1: Jerusalem  ("bring them bound unto Jerusalem") | Acts.9.2 | correct | Jerusalem, where Saul meant to bring the prisoners from Damascus: the start of his route. |
| 14 | itinerary | Paul (Saul) stop 8: Antioch (Syria)  ("the church that was at Antioch") | Acts.13.1 | correct | Antioch in Syria, the church that sent Barnabas and Saul out. |
| 15 | family | Elimelech parent of Chilion  ("the name of his two sons Mahlon and Chilion") | Ruth.1.2 | correct | Elimelech's 'two sons Mahlon and Chilion': parent of Chilion, stated directly. |
| 16 | family | Nahshon parent of Salmon  ("Nahshon begat Salmon") | Ruth.4.20 | correct | 'Nahshon begat Salmon': parent of, stated directly. |
| 17 | family | Jesse parent of David  ("Jesse begat David") | Ruth.4.22 | correct | 'Jesse begat David': parent of, stated directly. |
| 18 | family | Alphaeus parent of James son of Alphaeus  ("James the son of Alphaeus") | Acts.1.13 | correct | 'James the son of Alphaeus': parent of, stated directly. |
| 19 | family | Judas the apostle (not Iscariot) kin of James (relative of Judas)  ("Judas the brother of James") | Acts.1.13 | correct | 'Judas the brother of James': kin, as the KJV words it (the Greek reads only 'Judas of James'). |
| 20 | family | Jacob (Israel) parent of Joseph son of Jacob  ("called his father Jacob") | Acts.7.14 | correct | Joseph 'called his father Jacob': parent of, stated directly. |

Result: 20 of 20 correct.

This is the fifth draw. The sample is drawn from the mentions and links, so it changes whenever they change. It was redrawn after `curation/form_drops.csv` removed 19 wrong 'God' mentions from Jacob, when Ruth was indexed, when Mark was indexed, and again when Matthew was indexed (each new book's mentions join the pool, so the same seed picks a new set). Every row was read again. Two of the eight mention rows fell in Matthew this time (rows 1 and 8); every name in Matthew is also checked by Claude, entity by entity, in `reports/matthew-review.md`, as Mark's are in `reports/mark-review.md` and Ruth's in `reports/ruth-review.md`. The phrases that mention unnamed people (`curation/unnamed.csv`) are not name links and are left out of the pool.

An earlier draw (before the one-name-one-person fix) was also 20 of 20, but the gate 4 tests then found that TIPNR lists several people with the same name at some verses (three Jameses and two Simons in Acts 1:13 and 10:32, Claudius at verses where 'Caesar' is the reigning emperor). Those are now settled one occurrence at a time in `curation/occurrence_choices.csv`, and the build refuses to run if any name is claimed twice.

## Verse texts

- **Matt.22.32** I am the God of Abraham, and the God of Isaac, and the God of Jacob? God is not the God of the dead, but of the living.
- **Acts.7.8** And he gave him the covenant of circumcision: and so Abraham begat Isaac, and circumcised him the eighth day; and Isaac begat Jacob; and Jacob begat the twelve patriarchs.
- **Acts.15.39** And the contention was so sharp between them, that they departed asunder one from the other: and so Barnabas took Mark, and sailed unto Cyprus;
- **Acts.11.18** When they heard these things, they held their peace, and glorified God, saying, Then hath God also to the Gentiles granted repentance unto life.
- **Acts.1.13** And when they were come in, they went up into an upper room, where abode both Peter, and James, and John, and Andrew, Philip, and Thomas, Bartholomew, and Matthew, James the son of Alphaeus, and Simon Zelotes, and Judas the brother of James.
- **Acts.16.9** And a vision appeared to Paul in the night; There stood a man of Macedonia, and prayed him, saying, Come over into Macedonia, and help us.
- **Acts.27.9** Now when much time was spent, and when sailing was now dangerous, because the fast was now already past, Paul admonished them,
- **Matt.14.6** But when Herod’s birthday was kept, the daughter of Herodias danced before them, and pleased Herod.
- **Acts.21.8** And the next day we that were of Paul’s company departed, and came unto Caesarea: and we entered into the house of Philip the evangelist, which was one of the seven; and abode with him.
- **Acts.21.3** Now when we had discovered Cyprus, we left it on the left hand, and sailed into Syria, and landed at Tyre: for there the ship was to unlade her burden.
- **Acts.17.1** Now when they had passed through Amphipolis and Apollonia, they came to Thessalonica, where was a synagogue of the Jews:
- **Acts.13.5** And when they were at Salamis, they preached the word of God in the synagogues of the Jews: and they had also John to their minister.
- **Acts.9.2** And desired of him letters to Damascus to the synagogues, that if he found any of this way, whether they were men or women, he might bring them bound unto Jerusalem.
- **Acts.13.1** Now there were in the church that was at Antioch certain prophets and teachers; as Barnabas, and Simeon that was called Niger, and Lucius of Cyrene, and Manaen, which had been brought up with Herod the tetrarch, and Saul.
- **Ruth.1.2** And the name of the man was Elimelech, and the name of his wife Naomi, and the name of his two sons Mahlon and Chilion, Ephrathites of Bethlehemjudah. And they came into the country of Moab, and continued there.
- **Ruth.4.20** And Amminadab begat Nahshon, and Nahshon begat Salmon,
- **Ruth.4.22** And Obed begat Jesse, and Jesse begat David.
- **Acts.7.14** Then sent Joseph, and called his father Jacob to him, and all his kindred, threescore and fifteen souls.
