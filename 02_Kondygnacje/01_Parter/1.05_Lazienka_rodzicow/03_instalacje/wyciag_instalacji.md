# Wyciąg instalacji — 1.05 Łazienka rodziców

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (21 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AU03` | T | 17110, -9090, 2800 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Głośnik, strefa 2, sufit. |
| `CAM03` | T | 17910, -9970, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, bok wschodni. |
| `GN50` | G | 17495, -7634, 1010 | S | RPral | RPral-Q10 / — | Podwójne gniazdo IP44 nad prawym blatem Corian (strefa 3) |
| `GN89` | G | 16620, -7620, 1500 | S | RPral | RPral-Q10 / stałe | Szafka lustrzana 2×2P+Z IP44 (dawniej GN81) |
| `GN9` | G | 15880, -7634, 500 | S | RPral | RPral-Q10 / — | Podwójne gniazdo 2P+Z IP44 w szafce podumywalkowej (strefa 3) |
| `GN90` | G | 17430, -9320, 400 | W | RPral | RPral-Q10 / stałe | Rezerwa IP44 pod deskę myjącą w przedściance WC |
| `KL5` | K | 15625, -9385, 1050 | E | RPral | — (SELV 24 V z PS24) / k1→IO2.DI01; k2→IO2.DI02; k3→PWM1.IN1 | Stacja 3-klaw. przy drzwiach D-1.05: k1 Ł1/Ł6, k2 lustro Ł2 + mata W1, k3 Ł3/Ł6-LED noc |
| `KT05` | T | 17760, -8670, 1100 | W | SATEL | — (SATEL) / Z05 | Kontaktron, okno łazienki. |
| `MW3` | K | 16150, -8760, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO2.DI10 + PWM1.IN3 | Czujnik obecności mmWave/HF 24 V DC sufitowy (≥55 cm od Ł1a/Ł1c i W-1.05) |
| `PN1` | G | 15625, -9410, 1460 | E | RPral | RPral-Q03 / — | Tablet PoE 8″ przy drzwiach (opcjonalny — do potw. inwestora) |
| `TP02` | H | 16340, -9500, 0 | E | TS05 | — / → TS05 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS05` | H | 15625, -8235, 1480 | E | LS02 | — (24 V z LS) / → LS02 strefa Z2 (sterujący) | Czujnik temp. podtynkowy na pasie W między blatem a drzwiami D-1.05 (przeniesiony poza kabinę 181×110!) |
| `W1` | G | 16594, -7636, 2000 | S | RPral | RPral-Q03 / IO2.DO10 (osobne wyjście) [rev2] | Mata antyparowa za lustrem — zasilana z puszki lustra Ł2 |
| `ZA02` | T | 16900, -8210, 0 | S | SATEL | — (SATEL) / Z35 | Czujnik zalania, umywalka; sygnał do odcięcia wody. |
| `Ł1a` | L | 16170, -8100, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight 36° • Oś umywalki zach. (16,17); nad przednią połową blatu (−7,66…−8,24) — umywalka i twarz z góry-przodu (z boków światło lustra Ł2) |
| `Ł1b` | L | 17070, -8100, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight 36° • Oś umywalki wsch. (17,07); w tej samej linii Ł6 nad kabiną |
| `Ł1c` | L | 16550, -9150, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight IP44 60° • Środek wolnej posadzki między umywalką, WC i kabiną 181×110 (≥50 cm od MW3/W-1.05/AU03) |
| `Ł2` | L | 16620, -7640, 1650 | S | RPral | RPral-Q03 / IO2.DO02 | LED lustra (3 pionowe pasy) • Szafka lustrzana 196 cm nad dwiema umywalkami Corian (x 15,69 / 16,62 / 17,55) |
| `Ł3` | L | 16620, -8120, 250 | S | RPral | RPral-Q02 / PWM1.CH1-2 | Taśma LED CCT nocna pod szafką umywalkową 196 cm (h+25), ≈1,9 m, ≤30 W, IP65 |
| `Ł6` | L | 16170, -10430, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | downlight IP65 24V SELV 60° • Kabina 181×110 (oś Ł1a, 68 cm od deszczownicy Raindance 300 — brak cienia) |
| `Ł6-LED` | L | 16520, -10705, 2800 | SUFIT | RPral | RPral-Q02 / PWM1.CH3 | Profil LED wtynkowy 10 mm w suficie (1,4 m, IP65, bez sufitu podwiesz.) + LED wnęki SW14 (1,2 m, IP67, 24V SELV) |

## 2. Instalacje sanitarne WOD-KAN (5 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `BD1` | Bidetta podtynkowa Hansgrohe (ZW+CW, przedścianka WC) | DN0 | TAK / TAK / — | 680 | — | E5-05 WS-E5-37 |
| `N1` | Kabina zamknięta przesuwna 181×110 (ściana S) + odpływ liniowy Viega 800 + Raindance S 300 (przedścianka E) | DN50 | TAK / TAK / TAK | 1150 | Kolektor K2 | 00_Bagnówka (1).pdf + Spotkanie 09.11.2026 |
| `U1A` | Umywalka Corian zach. (blat 196 od ściany do ściany, bateria Hansgrohe Talis E 110) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | E5-05 / Spotkanie 09.11.2026 |
| `U1B` | Umywalka Corian wsch. (blat 196 od ściany do ściany, bateria Hansgrohe Talis E 110) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | E5-05 / Spotkanie 09.11.2026 |
| `WC1` | Miska WC V&B Subway 2.0 na stelażu Geberit Duofix Sigma 112 (przedścianka 20 cm) | DN110 | TAK / — / — | 1000 | Kolektor K2 | PW IS + E5-05 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.05` | CO02 | podlogowe | 100 mm | 57.5 m | 250 W | NIE | TS05 (LS02.Z2) |
| `CO02.06` | CO02 | scienne | 100 mm | 28.5 m | 195 W | NIE | TS05 (LS02.Z2) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.05` | Wywiew | 60 | 2 szt. | 16150, -9480 | Wywiew łazienki bezpośrednio przed wejściem do kabiny 181×110 (≥500 mm od opraw i MW3) |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `EL5` | oświetlenie | kinkiet ogrodu, grupa ELW | 18100, -10500 | 2150 | RG-Q42 | ściana wsch. między oknami 1.05 i 1.06, nad jednostką AC-Z — stożek światła pada na jej wierzch | — |
| `AC-Z` | klimatyzacja | jednostka zewn. na ścianie | 18275, -10400 | — | RPral-Q14 | jednostka zewn. multi-split na wsporniku, ściana wsch.; nad nią kinkiet EL5 (WE-E6-29); w E6 bez gniazda serwisowego GZ02 (WE-E6-21: inwestor nie chce gniazd na elewacji) | — |
