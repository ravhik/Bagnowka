# Wyciąg instalacji — 1.03 Pralnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (22 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `C430` | H | 11745, -7220, 750 | E | RPral | — / RPral/IO3 RS-485 | Odcinek RS-485 do LS02 z RPral na SW09. Przepust poza strefą armatury do uzgodnienia. |
| `CO02` | H | 11745, -7220, 490 | E | LS02 | — / siłowniki ← RPral/IO3.DO17-22 (C298-S) | Rozdzielacz 12 obwodów na SW09 przy szafie RPral, za koszami 1–2. Osłona zdejmowana. |
| `CZ1` | K | 12950, -6400, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO1.DI07 | Czujnik obecności PIR/HF 24V DC na suficie (automatyczne światło przy wejściu z koszem) |
| `GN3` | G | 11675, -6725, 755 | E | RPral | RPral-Q05 / — | Pralka. Pod blatem za koszem 4, nad półką okapową, IP44, RCBO. Dostęp po wyjęciu kosza 4 i zdjęciu osłony. |
| `GN4` | G | 11675, -6635, 755 | E | RPral | RPral-Q06 / — | Suszarka. Pod blatem za koszem 4 obok GN3, IP44, RCBO. Dostęp jak do GN3. |
| `GN5` | G | 11675, -6690, 1100 | E | RPral | RPral-Q07 / — | Gniazdo nad blatem przy zsypie, odsunięte od boku słupka AGD. |
| `GN54` | G | 13645, -7300, 300 | W | RPral | RPral-Q07 / — | Gniazdo gospodarcze poza otwartym skrzydłem D-1.03 |
| `GN6` | G | 13645, -5520, 1100 | W | RPral | RPral-Q07 / — | Podwójne gniazdo stacji parowej obok okna, nad złożoną deską, poza jej ruchem. |
| `KL-1.03` | K | 12490, -8304, 1100 | N | RPral | SELV 24V / k1→IO1.DI08; k2→IO1.DI14 | Przycisk 2-klaw. przy drzwiach po lewej (SW10): k1 ręczne Pr1/LED, k2 BOOST wentylacji |
| `KT02` | T | 13060, -4780, 1100 | S | SATEL | — (SATEL) / Z02 | Kontaktron okna północnego O3-1.03 |
| `LS02` | H | 11745, -7220, 780 | E | RPral | RPral-Q15 / RPral/IO3 RS-485 (C430) | Zestaw strefowy LS02: moduł NTC tM-TH8, zasilacz 24 V i zaciski, w komorze CO02 pod blatem przy szafie RPral; miejsce na listwę 230 mm. Położenie do potwierdzenia IS/WE. |
| `PS24-RPral` | G | 11940, -8010, 1260 | E | RPral | RPral-Q16 / — | PS24 i DC-UPS RPral. Pole akumulatorów oddzielnie do uzgodnienia WE. |
| `Pr-LED` | LED | 11990, -7325, 1654 | E | RPral | RPral-Q01 / IO1.DO05/lok. | LED 3000 K CRI≥95 pod szafką otwartą nad blatem, odcinek 600. Zasilacz lokalny wspólny z Pr-LED2. |
| `Pr-LED2` | LED | 11940, -5512, 2254 | E | RPral | RPral-Q01 / IO1.DO05/lok. | LED 3000 K CRI≥95 pod półką +2260 nad suszarkami, odcinek 760. Wspólny obwód i zasilacz z Pr-LED. |
| `Pr1a` | L | 12950, -5650, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa pralki, suszarki i deski) |
| `Pr1b` | L | 12950, -7150, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa blatu, zsypu i szafki z RPral) |
| `TH01` | H | 12348, -8304, 1100 | N | RPral | — / RPral/IO3 RS-485 | Czujnik RH/T Modbus RTU w ramce KL-1.03 (P-281), wentylacja przy suszeniu prania |
| `TP07` | H | 12850, -6650, 0 | W | TS03 | — / → TS03 wejście FS | Czujnik podłogowy NTC w rurce Ø16 (pętla CO02.02) |
| `TS03` | H | 12419, -8304, 1100 | N | LS02 | — (24 V z LS) / → LS02 strefa Z6 (sterujący) | Czujnik temperatury w ramce KL-1.03 za płaską zaślepką ze szczelinami, bez nastawy na miejscu (P-281); pętla CO02.02 pralni |
| `UP-RPral` | T | 11940, -7950, 1210 | E | RACK | — / SW-DIN-RPral port 7 → SW-A, port 8 → SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RPral (2×Cat.6A RSTP → SW-A/SW-B w 1.14) |
| `ZA01` | T | 12050, -6051, 0 | E | SATEL | — (SATEL) / Z34 | Czujnik zalania pod pralką od strony koszy, odcięcie W7 |
| `ZRZUT-RPral` | G | 11940, -7950, 1750 | E | RG | — / RG/IO2.DO01 → K-B2 RPral • także PMS 22 kW st. 7 (praca sieciowa) [rev2] | Linia ZRZUT 24V fail-safe RG → RPral (zarządzanie mocą 22 kW / EPS) |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `PR1` | Pralka i kondensat suszarki. Zawór +500 i syfon +600 pod blatem za koszem 4, za zdejmowaną osłoną. Pętla węży za pralką +850 (karta Bosch 800–1000). Odpływ DN50 do kolektora KA pod posadzką wzdłuż SW09. | DN50 | TAK / — / — | 600 | KS1 | 1.03 W7 zatwierdzona 2026-12-21 (RAPORT_W7.md), trasa ZW i odejście DN50 do uzgodnienia z IS |
| `WP1` | Wpust podłogowy HL510NPr Ø50 suchy syfon w strefie mokrej przed pralką/suszarką (ochrona przy AGD i CO02) | DN50 | — / — / — | 0 | KS1 | PW IS + 1.03 W2 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.02` | CO02 | podlogowe | 150 mm | 31.4 m | 137 W | NIE | TS03 (LS02.Z6) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.03` | Wywiew | 50 | 2 szt. | 13000, -7600 | Wywiew pralni nad strefą wilgotną |

## 5. Połączenia z terenem i ogrodem — E6 rev. K, czeka na akceptację (1 punkt)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `KS-ZB` | WOD-KAN | kanalizacja sanitarna do zbiornika szczelnego | 11900, -4280 | w gruncie | KS1 | z pionu KS1 (1.03) prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba; 1,5 m od naroża ławy skrzydła wsch. | — |
