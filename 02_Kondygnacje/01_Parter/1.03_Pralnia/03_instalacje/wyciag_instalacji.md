# Wyciąg instalacji — 1.03 Pralnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (21 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `C430` | H | 11810, -7830, 1000 | E | RPral | — / GW-RPral | Krótka pionowa magistrala RS-485 między RPral a LS02 (wewnątrz R-TECH!) |
| `CO02` | H | 11810, -7830, 550 | E | LS02 | — / siłowniki ← LS02 | Rozdzielacz CO02 (12 obw. InoxFlow) na dole szafy technicznej R-TECH (SW09, pod szczelną przegrodą!) |
| `CZ1` | K | 12950, -6400, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO1.DI07 | Czujnik obecności PIR/HF 24V DC na suficie (automatyczne światło przy wejściu z koszem) |
| `GN3` | G | 11675, -6090, 320 | E | RPral | RPral-Q05 / — | Pralka, dostęp przez wypinaną szufladę pod podestem od strony sortownika |
| `GN4` | G | 11675, -5460, 320 | E | RPral | RPral-Q06 / — | Suszarka, dostęp przez wypinaną szufladę pod podestem przy oknie |
| `GN5` | G | 11675, -6600, 1100 | E | RPral | RPral-Q07 / — | Gniazdo nad blatem po stronie pralki, poza strefą prętów do suszenia |
| `GN54` | G | 13645, -7300, 300 | W | RPral | RPral-Q07 / — | Gniazdo gospodarcze poza otwartym skrzydłem D-1.03 |
| `GN6` | G | 13645, -6400, 1100 | W | RPral | RPral-Q07 / — | Podwójne gniazdo żelazka obok nasady składanej deski, poza jej ruchem |
| `KL-1.03` | K | 12460, -8304, 1050 | N | RPral | SELV 24V / IO1.DI08 | Przycisk 2-klaw. przy drzwiach po lewej (SW10): k1 ręczne Pr1/LED, k2 BOOST wentylacji |
| `KT02` | T | 13060, -4780, 1100 | S | SATEL | — (SATEL) / Z02 | Kontaktron okna północnego O3-1.03 |
| `LS02` | H | 11810, -7830, 820 | E | RPral | RPral-Q15 / Modbus → GW-RPral (C430) | Listwa strefowa 230/24 V (8 stref) w górnej części komory CO02 |
| `PS24-RPral` | G | 11810, -7830, 1200 | E | RPral | RPral-Q16 / — | Zasilacz 24V DC 10A + DC-UPS + akumulator 7Ah wewnątrz RPral (nad CO02) |
| `Pr-LED` | LED | 11990, -5770, 1950 | E | RPral | RPral-Q01 / IO1.DO05/lok. | LED podszafkowy 3000K CRI≥95 pod szafkami wiszącymi nad pralką i suszarką (125 cm) |
| `Pr1a` | L | 12950, -5650, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa pralki, suszarki i deski) |
| `Pr1b` | L | 12950, -7150, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa blatu, zsypu i szafy CO02/RPral) |
| `TH01` | H | 12460, -8304, 1560 | N | RPral | — / GW-RPral (RS-485) | Czujnik RH/T Modbus RTU (auto-BOOST rekuperacji W-1.03 przy suszeniu prania!) |
| `TP07` | H | 12850, -6650, 0 | W | TS03 | — / → TS03 wejście FS | Czujnik podłogowy NTC w rurce Ø16 (pętla CO02.02) |
| `TS03` | H | 12460, -8304, 1480 | N | LS02 | — (24 V z LS) / → LS02 strefa Z6 (sterujący) | Czujnik temp. podtynkowy na ścianie S (sterujący pętlą podłogową CO02.02 pralni) |
| `UP-RPral` | T | 11810, -7830, 1850 | E | RACK | — / SW-DIN-RPral port 7 → SW-A, port 8 → SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RPral (2×Cat.6A RSTP → SW-A/SW-B w 1.14) |
| `ZA01` | T | 12050, -6090, 0 | E | SATEL | — (SATEL) / Z34 | Czujnik zalania pod pralką od strony sortownika, odcięcie W7 |
| `ZRZUT-RPral` | G | 11810, -7830, 1550 | E | RG | — / RG/IO2.DO01 → K-B2 RPral • także PMS 22 kW st. 7 (praca sieciowa) [rev2] | Linia ZRZUT 24V fail-safe RG → RPral (zarządzanie mocą 22 kW / EPS) |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `PR1` | Pralka i kondensat suszarki przy KS1. Zawór i syfon za zdejmowaną maskownicą R07 od strony okna. Sprawdzić długość węży i wysokość odpływu względem podestu. | DN50 | TAK / — / — | 1100 | KS1 | PW IS + założenie 1.03 W3 do uzgodnienia z IS |
| `WP1` | Wpust podłogowy HL510NPr Ø50 suchy syfon w strefie mokrej przed pralką/suszarką (ochrona przy AGD i CO02) | DN50 | — / — / — | 0 | KS1 | PW IS + 1.03 W2 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.02` | CO02 | podlogowe | 150 mm | 29.8 m | 162 W | NIE | TS03 (LS02.Z6) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.03` | Wywiew | 50 | 2 szt. | 13000, -7600 | Wywiew pralni nad strefą wilgotną |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (1 punkt)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `KS-ZB` | WOD-KAN | kanalizacja sanitarna do zbiornika szczelnego | 11900, -4280 | w gruncie | KS1 | z pionu KS1 (1.03) prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba; 1,5 m od naroża ławy skrzydła wsch. | — |
