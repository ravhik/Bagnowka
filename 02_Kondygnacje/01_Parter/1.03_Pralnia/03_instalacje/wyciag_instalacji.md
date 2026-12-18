# Wyciąg instalacji — 1.03 Pralnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (19 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `C430` | H | 11830, -7720, 1100 | E | RPral | — / GW-RPral | Magistrala RS-485 LS02 ↔ GW-RPral |
| `CO02` | H | 13585, -6750, 700 | W | LS02 | — / siłowniki ← LS02 | Rozdzielacz CO podłogówki, siłowniki NO 24 V na każdej pętli strefy |
| `CZ1` | K | 13110, -6510, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO1.DI07 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Pr1 |
| `GN3` | G | 11685, -5640, 1150 | E | RPral | RPral-Q05 / — | Pralka, gniazdo 2P+Z 16 A, obwód wydzielony |
| `GN4` | G | 11685, -5850, 900 | E | RPral | RPral-Q06 / — | Suszarka, gniazdo 2P+Z 16 A, obwód wydzielony |
| `GN5` | G | 11685, -7100, 1200 | E | RPral | RPral-Q07 / — | Ładowarka odkurzacza pionowego w szafie |
| `GN54` | G | 13553, -7507, 300 | W | RPral | RPral-Q07 / — | Gniazdo 2P+Z przy zabudowie pralni |
| `GN6` | G | 13580, -5345, 1100 | W | RPral | RPral-Q07 / — | Gniazdo podwójne nad blatem pralni |
| `KT02` | T | 12940, -4770, 1100 | S | SATEL | — (SATEL) / Z02 | Kontaktron, okno północne. |
| `LS02` | H | 13585, -7350, 1100 | W | RPral | RPral-Q15 / Modbus → GW-RPral (C430) | Listwa strefowa 230/24 V (8 stref, siłowniki NO 24 V) przy rozdzielaczu CO02 |
| `PS24-RPral` | G | 12170, -8194, 1200 | N | RPral | RPral-Q16 / — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah |
| `Pr1a` | L | 12600, -5220, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | downlight 60° • x 12,60 = 0,30–0,34 m przed frontami (12,26–12,30): światło na front i wnętrze pralki; y = oś słupka pralka + suszarka (−5,22) |
| `Pr1b` | L | 12600, -6840, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | downlight 60° • Linia frontów jw.; y = oś pary szaf gospodarczych (−6,22…−7,45); kosz zrzutu (−5,89) między oprawami |
| `TH01` | H | 13580, -6830, 1500 | W | RPral | — / GW-RPral (RS-485) | Czujnik RH/T Modbus RTU 24 V |
| `TP07` | H | 12650, -6350, 0 | E | TS03 | — / → TS03 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny [rev2] |
| `TS03` | H | 13580, -6600, 1500 | W | LS02 | — (24 V z LS) / → LS02 strefa Z6 (sterujący) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS02.Z6 (1.03) [rev2] |
| `UP-RPral` | T | 12170, -8140, 1100 | N | RACK | — / SW-DIN-RPral port 7 → SW-A, port 8 → SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RPral |
| `ZA01` | T | 12200, -5410, 0 | S | SATEL | — (SATEL) / Z34 | Czujnik zalania, pralka; sygnał do odcięcia wody. |
| `ZRZUT-RPral` | G | 12170, -8140, 1100 | N | RG | — / RG/IO2.DO01 → K-B2 RPral • także PMS 22 kW st. 7 (praca sieciowa) [rev2] | Linia ZRZUT 24 V (fail-safe) RG → RPral: cewka K-B2 + wejście IO3.DI11 |

## 2. Instalacje sanitarne WOD-KAN (3 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `PR1` | Pralka Bosch Serie 8 (podejście podtynkowe z zaworem) | DN50 | TAK / — / — | 900 | KS1 | PW IS + PT02 |
| `WP1` | Wpust podłogowy HL510NPr Ø50 suchy syfon | DN50 | — / — / — | 0 | KS1 | PW IS |
| `ZG1` | Zlew gospodarczy w pralni (przed przedścianką SW11) | DN50 | TAK / TAK / — | 500 | KS1 | PW IS + PT02 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.02` | CO02 | podlogowe | 150 mm | 30.8 m | 137 W | NIE | TS03 (LS02.Z6) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.03` | Wywiew | 50 | 2 szt. | 13000, -7600 | Wywiew pralni nad strefą wilgotną |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (1 punkt)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `KS-ZB` | WOD-KAN | kanalizacja sanitarna do zbiornika szczelnego | 11900, -4280 | w gruncie | KS1 | z pionu KS1 (1.03) prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba; 1,5 m od naroża ławy skrzydła wsch. | — |
