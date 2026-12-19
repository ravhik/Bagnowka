# Wyciąg instalacji — 1.03 Pralnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (21 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `C430` | H | 11850, -8170, 1050 | N | RPral | — / GW-RPral | Magistrala Modbus RTU RS-485 między RPral a szafką CO02/LS02 |
| `CO02` | H | 13520, -6725, 725 | W | LS02 | — / siłowniki ← LS02 | Rozdzielacz CO podłogówki (12 czynnych + 1 wolny po 1.05!) w przedściance GK 125 mm |
| `CZ1` | K | 12880, -6280, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO1.DI07 | Czujnik obecności PIR/HF 24V DC na suficie (automatyczne światło przy wejściu z koszem) |
| `GN3` | G | 11685, -5780, 500 | E | RPral | RPral-Q05 / — | Pralka Bosch Serie 8 (obwód wydzielony, IP44 w szafce R04 obok słupka — dostęp bez wysuwania AGD!) |
| `GN4` | G | 11685, -5780, 620 | E | RPral | RPral-Q06 / — | Suszarka Bosch Serie 8 (obwód wydzielony, IP44 w szafce R04 obok słupka — dostęp bez wysuwania AGD!) |
| `GN5` | G | 11685, -7280, 1200 | E | RPral | RPral-Q07 / — | Ładowarka odkurzacza pionowego wewnątrz szafy gospodarczej R03 |
| `GN54` | G | 13520, -5550, 1080 | W | RPral | RPral-Q07 / — | Gniazdo 2P+Z 16A nad składanym blatem R06 (żelazko / stacja parowa) |
| `GN6` | G | 11685, -5100, 1120 | E | RPral | RPral-Q07 / — | Gniazdo podwójne 2×2P+Z IP44 nad blatem pralni (strefa N nad KS1, ≥60 cm od baterii ZG1) |
| `KL-1.03` | K | 12615, -8044, 1050 | N | RPral | SELV 24V / IO1.DI08 | Przycisk 2-klaw. przy drzwiach (bok/ramka przy RPral): k1 ręczne Pr1/LED, k2 BOOST wentylacji |
| `KT02` | T | 13060, -4780, 1100 | S | SATEL | — (SATEL) / Z02 | Kontaktron okna północnego O3-1.03 |
| `LS02` | H | 13520, -6725, 1020 | W | RPral | RPral-Q15 / Modbus → GW-RPral (C430) | Listwa strefowa 230/24 V (8 stref) w górnej strefie szafki CO02 |
| `PS24-RPral` | G | 12150, -8170, 1200 | N | RPral | RPral-Q16 / — | Zasilacz 24V DC 10A + DC-UPS + akumulator 7Ah wewnątrz RPral |
| `Pr-LED` | LED | 11990, -5480, 1520 | E | RPral | RPral-Q01 / IO1.DO05/lok. | LED podszafkowy 3000K CRI≥95 IP65 pod szafką nad zlewem gospodarczym ZG1 (90 cm) |
| `Pr1a` | L | 12880, -5550, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa zlewu, pralki i blatu) |
| `Pr1b` | L | 12880, -7000, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO05 | Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa zsypu, szafy i RPral/CO02) |
| `TH01` | H | 13520, -6050, 1580 | W | RPral | — / GW-RPral (RS-485) | Czujnik RH/T Modbus RTU (auto-BOOST rekuperacji W-1.03 przy suszeniu prania!) |
| `TP07` | H | 12880, -6350, 0 | W | TS03 | — / → TS03 wejście FS | Czujnik podłogowy NTC w rurce Ø16 (pętla CO02.02) |
| `TS03` | H | 13520, -6050, 1500 | W | LS02 | — (24 V z LS) / → LS02 strefa Z6 (sterujący) | Czujnik temp. podtynkowy (sterujący pętlą podłogową CO02.02 pralni) |
| `UP-RPral` | T | 12150, -8170, 1550 | N | RACK | — / SW-DIN-RPral port 7 → SW-A, port 8 → SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RPral (2×Cat.6A RSTP → SW-A/SW-B w 1.14) |
| `ZA01` | T | 12150, -6150, 0 | E | SATEL | — (SATEL) / Z34 | Czujnik zalania pod cokołem pralki/zlewu → sprzętowe zamknięcie elektrozaworu W7 |
| `ZRZUT-RPral` | G | 12150, -8170, 900 | N | RG | — / RG/IO2.DO01 → K-B2 RPral • także PMS 22 kW st. 7 (praca sieciowa) [rev2] | Linia ZRZUT 24V fail-safe RG → RPral (zarządzanie mocą 22 kW / EPS) |

## 2. Instalacje sanitarne WOD-KAN (3 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `PR1` | Pralka Bosch Serie 8 (podejście podtynkowe z zaworem w szafce zlewowej R04 obok słupka AGD) | DN50 | TAK / — / — | 550 | KS1 | PW IS + 1.03 W1 |
| `WP1` | Wpust podłogowy HL510NPr Ø50 suchy syfon w strefie mokrej przed pralką/zlewem (z dala od RPral!) | DN50 | — / — / — | 0 | KS1 | PW IS + 1.03 W1 |
| `ZG1` | Zlew gospodarczy BLANCO LEMIS 50×40 na ścianie W przy pionie KS1 (najkrótsze podejście DN50!) | DN50 | TAK / TAK / — | 500 | KS1 | PW IS + 1.03 W1 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.02` | CO02 | podlogowe | 150 mm | 28.5 m | 155 W | NIE | TS03 (LS02.Z6) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.03` | Wywiew | 50 | 2 szt. | 13000, -7600 | Wywiew pralni nad strefą wilgotną |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (1 punkt)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `KS-ZB` | WOD-KAN | kanalizacja sanitarna do zbiornika szczelnego | 11900, -4280 | w gruncie | KS1 | z pionu KS1 (1.03) prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba; 1,5 m od naroża ławy skrzydła wsch. | — |
