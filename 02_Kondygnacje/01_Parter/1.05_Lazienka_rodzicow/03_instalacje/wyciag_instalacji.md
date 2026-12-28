# Wyciąg instalacji — 1.05 Łazienka rodziców

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (25 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AU03` | T | 16980, -10250, 2660 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy RACK 1.14 (AirPlay 2 / Spotify Connect) | Głośnik sufitowy stereo-single IP65 z backboxem akustycznym w suficie GK nad prysznicem (sterowanie z telefonu) |
| `CAM03` | T | 17910, -9970, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, bok wschodni. |
| `GN-WC` | G | 17515, -9169, 760 | W | RPral | RPral-Q10 / — | Dyskretne gniazdo 2P+Z + USB-C IP44 z klapką NA PÓŁNOCNYM BOKU przedścianki WC (niewidoczne z frontu Geberitu!, h+76 tuż za rogiem przy półeczce tel. w ściennym uchwycie papieru na Gebericie, strefa 3) |
| `GN50a` | G | 15820, -7740, 1150 | S | RPral | RPral-Q10 / — | 2×2P+Z IP44 UKRYTE od spodu szafki lustrzanej — strona LEWA (strefa 3) |
| `GN50b` | G | 17420, -7740, 1150 | S | RPral | RPral-Q10 / — | 2×2P+Z IP44 UKRYTE od spodu szafki lustrzanej — strona PRAWA (strefa 3) |
| `GN89a` | G | 15880, -7634, 1350 | S | RPral | RPral-Q10 / stałe | 1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej — strona LEWA (szczoteczka/golarka) |
| `GN89b` | G | 17360, -7634, 1350 | S | RPral | RPral-Q10 / stałe | 1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej — strona PRAWA (szczoteczka/golarka) |
| `GN90` | G | 17430, -9320, 400 | W | RPral | RPral-Q10 / stałe | Rezerwa IP44 pod deskę myjącą w przedściance WC |
| `KL5` | K | 15625, -9370, 1100 | E | RPral | — (SELV 24 V z PS24) / k1→IO2.DI01; k2→IO2.DI02 + PWM1.IN1; k3→IO2.DI03 + PWM1.IN5; k4→IO2.DI04 | Przycisk 4-klaw. monostabilny (zamiast tabletu PN1): k1 Dzień/Główne, k2 Relaks (+dł. mata W1), k3 Noc LED, k4 Audio/BOOST |
| `KL5-ROL` | K | 15625, -9370, 1171 | E | RPral | — (SELV 24 V z PS24) / IO2.DI05-06 | Przycisk 2-klaw. góra/dół (w 1 ramce z KL5): roleta/żaluzja okna O3-1.05 — lokalnie na BoneIO |
| `KT05` | T | 17760, -8670, 1100 | W | SATEL | — (SATEL) / Z05 | Kontaktron, okno łazienki. |
| `MW3` | K | 16150, -8760, 2660 | SUFIT | RPral | — (SELV 24 V z PS24) / Z83 → INT-IORS → IO2.DI10 + PWM1.IN3 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło łazienki, świeci także podczas kąpieli bez ruchu; wpuszczany w sufit GK +2,66 m, otwór Ø45 |
| `RH05` | H | 16150, -9480, 2660 | SUFIT | RPral | — (24 V DC) / RPral/IO3 RS-485 | Szybki czujnik wilgoci względnej RH+T przy wywiewie W-1.05 → automatyczny BOOST rekuperacji przy prysznicu |
| `TP02` | H | 16340, -9500, 0 | E | TS05 | — / → TS05 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS05` | H | 15625, -8235, 1480 | E | LS02 | — (24 V z LS) / → LS02 strefa Z2 (sterujący) | Czujnik temp. podtynkowy na pasie W między blatem a drzwiami D-1.05 (przeniesiony poza kabinę 181×110!) |
| `W1` | G | 16594, -7636, 2000 | S | RPral | RPral-Q03 / IO2.DO10 (osobne wyjście) [rev2] | Mata antyparowa za lustrem — zasilana z puszki lustra Ł2 |
| `ZA02` | T | 16900, -8210, 0 | S | SATEL | — (SATEL) / Z35 | Czujnik zalania, umywalka; sygnał do odcięcia wody. |
| `Ł1a` | L | 16170, -8100, 2660 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | Oprawa wpuszczana w sufit GK H2 IP44 36° (oś umywalki W) |
| `Ł1b` | L | 17070, -8100, 2660 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | Oprawa wpuszczana w sufit GK H2 IP44 36° (oś umywalki E) |
| `Ł1c` | L | 16550, -9150, 2660 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | Oprawa wpuszczana w sufit GK H2 IP44 60° (strefa centralna) |
| `Ł2d` | L | 16620, -7755, 1150 | S | RPral | RPral-Q02 / PWM2.CH3 | Taśma LED 3000K CRI≥95 POD szafką lustrzaną 196 cm (gładkie lustra bez LED na szkle!) |
| `Ł2g` | L | 16620, -7720, 2660 | SUFIT | RPral | RPral-Q02 / PWM2.CH3 | Taśma LED 3000K CRI≥95 w zabudowie sufitu GK NAD szafką lustrzaną 196 cm |
| `Ł3` | L | 16620, -8120, 250 | S | RPral | RPral-Q02 / PWM1.CH1-2 | Taśma LED CCT nocna pod szafką umywalkową 196 cm (h+25), ≈1,9 m, IP65 |
| `Ł6` | L | 16170, -10430, 2660 | SUFIT | RPral | RPral-Q03 / IO2.DO01 | Oprawa wpuszczana w sufit GK IP65 24V SELV 60° (kabina W) |
| `Ł6-LED` | L | 16520, -10920, 2660 | SUFIT | RPral | RPral-Q02 / PWM1.CH5 | Klimatyczny LED 2700K TYLKO przy ścianie S (SW14, od garderoby 1.06): nisza sufitu GK 179 cm + wnęka kosmetyczna 179 cm IP67 (24V SELV) |

## 2. Instalacje sanitarne WOD-KAN (5 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `BD1` | Bidetta podtynkowa Hansgrohe stal szczotkowana (ZW+CW, przedścianka WC) | DN0 | TAK / TAK / — | 680 | — | E5-05 + Decyzja W2 2026-12-19 |
| `N1` | Kabina Radaway Essenza Pro DWJ 179×200 drzwi uchylne (stal szczotk.) + Viega 800 + Raindance S 300 | DN50 | TAK / TAK / TAK | 1150 | Kolektor K2 | 00_Bagnówka (1).pdf + Decyzja W2 2026-12-19 |
| `U1A` | Umywalka Corian zach. ZATW. (blat 196, bateria Hansgrohe Talis E 110 stal szczotkowana) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | Spotkanie 09.11.2026 + Decyzja W2 2026-12-19 |
| `U1B` | Umywalka Corian wsch. ZATW. (blat 196, bateria Hansgrohe Talis E 110 stal szczotkowana) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | Spotkanie 09.11.2026 + Decyzja W2 2026-12-19 |
| `WC1` | Miska WC Geberit Acanto gładka rimless na stelażu Duofix Sigma 112 (przedścianka 20 cm) | DN110 | TAK / — / — | 1000 | Kolektor K2 | PW IS + Decyzja W2 2026-12-19 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.05` | CO02 | podlogowe | 100 mm | 80.1 m | 484 W | NIE | TS05 (LS02.Z2) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.05` | Wywiew | 60 | 2 szt. | 16150, -9480 | Wywiew łazienki bezpośrednio przed wejściem do kabiny 181×110 (≥500 mm od opraw i MW3) |

## 5. Połączenia z terenem i ogrodem — E6 rev. L (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `EL5` | oświetlenie | kinkiet ogrodu, grupa ELW | 18100, -10500 | 2150 | RG-Q12 | ściana wsch. między oknami 1.05 i 1.06, nad jednostką AC-Z — stożek światła pada na jej wierzch | — |
| `AC-Z` | klimatyzacja | jednostka zewn. na ścianie | 18275, -10400 | — | RPral-Q14 | jednostka zewn. multi-split na wsporniku, ściana wsch.; nad nią kinkiet EL5 (WE-E6-29); w E6 bez gniazda serwisowego GZ02 (WE-E6-21: inwestor nie chce gniazd na elewacji) | — |
