# Wyciąg instalacji — 1.05 Łazienka rodziców

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (20 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AU03` | T | 17110, -9090, 2800 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Głośnik, strefa 2, sufit. |
| `CAM03` | T | 17910, -9970, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, bok wschodni. |
| `GN50` | G | 17450, -7620, 970 | S | RPral | RPral-Q10 / — | Podwójne gniazdo IP44 przy zabudowie umywalkowej |
| `GN89` | G | 16620, -7620, 1500 | S | RPral | RPral-Q10 / stałe | Szafka lustrzana 2×2P+Z IP44 (dawniej GN81) |
| `GN9` | G | 15897, -7777, 500 | S | RPral | RPral-Q10 / — | Dwa gniazda 2P+Z w szafce umywalkowej (strefa 3, IP44) |
| `GN90` | G | 17610, -9220, 400 | W | RPral | RPral-Q10 / stałe | Rezerwa WC/bidetta IP44 (dawniej GN82) |
| `KL5` | K | 15630, -9430, 1050 | E | RPral | — (SELV 24 V z PS24) / k1→IO2.DI01; k2→IO2.DI02; k3→PWM1.IN1 | Stacja 3-klaw.: k1 Ł1, k2 lustro: krótko LED Ł2, długo mata W1 (30 min), k3 Ł3 / tryb dzień-noc-ręczny [rev2] |
| `KT05` | T | 17760, -8670, 1100 | W | SATEL | — (SATEL) / Z05 | Kontaktron, okno łazienki. |
| `MW3` | K | 16200, -8760, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO2.DI10 + PWM1.IN3 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → Ł1/Ł3 dzień-noc |
| `PN1` | G | 15630, -9690, 1450 | E | RPral | RPral-Q03 / — | Tablet PoE 8–10″ w puszce głębokiej 2×Ø60 (rezerwa 230 V w drugiej komorze, zaślepiona) |
| `TP02` | H | 16340, -9500, 0 | E | TS05 | — / → TS05 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS05` | H | 15630, -10150, 1500 | E | LS02 | — (24 V z LS) / → LS02 strefa Z2 (sterujący) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS02.Z2 (1.05) [rev2] |
| `W1` | G | 16594, -7636, 2000 | S | RPral | RPral-Q03 / IO2.DO10 (osobne wyjście) [rev2] | Mata antyparowa za lustrem — zasilana z puszki lustra Ł2 |
| `ZA02` | T | 16900, -8210, 0 | S | SATEL | — (SATEL) / Z35 | Czujnik zalania, umywalka; sygnał do odcięcia wody. |
| `Ł1a` | L | 16170, -8100, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight 36° • Oś umywalki zach. (16,17); nad przednią połową blatu (−7,66…−8,24) — umywalka i twarz z góry-przodu (z boków światło lustra Ł2) |
| `Ł1b` | L | 17070, -8100, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight 36° • Oś umywalki wsch. (17,07); w tej samej linii Ł6 nad kabiną |
| `Ł1c` | L | 16170, -10110, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight 60° • Oś umywalki zach. (16,17) — środek wolnej posadzki przy kabinie (15,64–16,62 × −9,24…−10,98); zabudowa z LED Ł3 |
| `Ł2` | L | 16620, -7640, 1500 | S | RPral | RPral-Q03 / IO2.DO02 | LED lustra (pionowe pasy) • Szafka lustrzana 1,80 m nad dwiema umywalkami: pionowe pasy LED na obu skrajach i pośrodku (x 15,72 / 16,62 / 17,52) — każda osoba ma światło z obu stron twarzy |
| `Ł3` | L | 16620, -8120, 350 | S | RPral | RPral-Q02 / PWM1.CH1-2 | Taśma LED CCT nocna w zabudowie, ≈2 m, ≤30 W, IP65 |
| `Ł6` | L | 17070, -10480, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight 60° • Kabina 100 × 100: y = środek kabiny (−10,48), x = oś umywalki wsch. (17,07; środek kabiny 17,12 — odchyłka 5 cm dla jednej linii) |

## 2. Instalacje sanitarne WOD-KAN (5 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `BD1` | Bidetta podtynkowa Hansgrohe (ZW+CW) | DN0 | TAK / TAK / — | 650 | — | E5-05 WS-E5-37 |
| `N1` | Kabina Radaway 100×100 + odpływ liniowy Viega + Raindance | DN50 | TAK / TAK / TAK | 1000 | Kolektor K2 | E5-05 K3 |
| `U1A` | Umywalka Corian zach. (blat 180, bateria Hansgrohe) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | E5-05 WS-E5-36 |
| `U1B` | Umywalka Corian wsch. (blat 180, bateria Hansgrohe) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | E5-05 WS-E5-36 |
| `WC1` | Miska WC V&B na stelażu Geberit Duofix z AAV | DN110 | TAK / — / — | 1000 | Kolektor K2 | PW IS + E5-05 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.05` | CO02 | podlogowe | 100 mm | 58.8 m | 256 W | NIE | TS05 (LS02.Z2) |
| `CO02.06` | CO02 | scienne | 100 mm | 46.9 m | 229 W | NIE | TS05 (LS02.Z2) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.05` | Wywiew | 60 | 2 szt. | 16300, -9200 | Wywiew łazienki przed kabiną |

## 5. Połączenia z terenem i ogrodem — E6 rev. I, czeka na akceptację (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `EL5` | oświetlenie | kinkiet ogrodu, grupa ELW | 18100, -10500 | 2150 | RG-Q42 | ściana wsch. między oknami 1.05 i 1.06, nad jednostką AC-Z — stożek światła pada na jej wierzch | — |
| `AC-Z` | klimatyzacja | jednostka zewn. na ścianie | 18275, -10400 | — | RPral-Q14 | jednostka zewn. multi-split na wsporniku, ściana wsch.; nad nią kinkiet EL5 (WE-E6-29); w E6 bez gniazda serwisowego GZ02 (WE-E6-21: inwestor nie chce gniazd na elewacji) | — |
