# Wyciąg instalacji — 1.14 Pomieszczenie techniczne (maszynownia)

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (31 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AC-T` | G | 1180, -9390, 2470 | N | RG | T1-QT / regulator lokalny | Puszka rezerwowa chłodzenia technicznego (etap II jeśli potrzebne; po odchudzeniu RACK do 27U wywiew W-1.14 wystarcza) |
| `AU-AC` | G | 500, -8920, 420 | E | RG | T1-QA / ręczne odłączenie | Audio 1–3 poza UPS i EPS, osobna PDU N |
| `CAM06` | T | -340, -9300, 2600 | E | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, dojście zachodnie. |
| `CZ5` | K | 1250, -7480, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / Z92 → INT-IORS → IO1.DI10 | Czujnik ruchu SATEL AQUA Ring S 24 V, sufitowa Ø97 × 29: światło PG1. Czas świecenia i próg jasności ustawia program |
| `DET02` | T | 1500, -8140, 2800 | SUFIT | SATEL | — (SATEL) / Z29 | Czujka dymu optyczna, pom. techniczne, sufit • Czujka SATEL TSD-1, tryb dym |
| `DOL` | G | 1620, -9340, 1240 | N | RG | RG-Q18 / RG/IO1.DO03 przez separację | Dolewka z przerwą powietrzną przy ZD. Odpływ sezonowy ZS1 osobno |
| `GN30` | G | 2740, -7065, 1500 | S | R-AUT | RA-Q11 / IO1.DO25 | Pompka cyrkulacji CWU, gniazdo sterowane IO1.DO25 |
| `GN31` | G | 2740, -7065, 1320 | S | R-AUT | RA-Q11 / — | Zmiękczacz wody: 2 × 2P+Z |
| `GN32` | G | 145, -8260, 1050 | E | R-AUT | RA-Q12 / — | Gniazdo serwisowe 2P+Z |
| `HV01` | H | 3300, -8425, 1200 | W | R-AUT | — / T1 C300 TCP przez SW-DIN-RA, RG/IO2.DO03–05 SG A/B, EVU przez styki separowane | Strefa zacisków PC, dostęp z przodu. S1156-13 Modbus TCP, SG Ready, blokada i C432. Potwierdzić wejścia i dodatkowe pary T1. |
| `ISP01` | T | 480, -8920, 150 | E | RACK | — / ONT → router/firewall | C307 w posadzce z osi 830/−9130 do rewizji cokołu. Przełącznica u góry RACK. |
| `K-OK` | H | 300, -7780, 1100 | E | R-AUT | RA-Q25 / styk pomocniczy → IO1.DI12 | Stycznik okapu 20 A, cewka 24 V DC (w R-AUT) |
| `KD-T` | T | 215, -8380, 1780 | E | SATEL | T1-KD / KD01 / KD02 | Kontroler dostępu i jednostka czytnika linii papilarnych, bufor 12 V i separacja rygla |
| `PC-AUT` | G | 3300, -8425, 1350 | W | R-AUT | RA-Q10 / — | Automatyka PC + pompy obiegowe + LS01 (B1) |
| `PG1` | L | 2300, -7900, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO05 | Linia N–S nad polem pracy, PG2 osobno z łącznikiem ręcznym. |
| `PG2` | L | 1590, -9030, 2800 | SUFIT | R-AUT | RA-Q02 / Ł-T1 ręcznie | Oświetlenie robocze 4000 lm IP65, oś W–E |
| `PS24-RA` | G | 260, -7580, 1200 | E | R-AUT | RA-Q13 / — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (R-AUT) |
| `PS24-RG` | G | 300, -7900, 800 | E | RG | RG-Q37 / — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (RG-A) |
| `SAT-AC` | G | 215, -8380, 1320 | E | RG | RG-Q36 / — | SATEL OMI-4 75 VA i 17 Ah do potwierdzenia po bilansie, zmiana z 40 VA rev2 |
| `SAT-ORS` | T | 215, -8380, 1320 | E | SATEL | — / T1 OUT4 PIR02, OUT5 STOP AHU, OUT6 PIR06, OUT9 PIR07 | INT-IORS do rozdzielnic. Niezależne przekaźniki i wejścia RP1 dla PIR06/07. |
| `SAT01` | T | 215, -8380, 1520 | E | SATEL | — (SATEL) / centrala | INTEGRA 128 Plus + 8 INT-E + INT-IORS + ETHM-1 Plus (C305, VLAN 30) + INT-GSM LTE w obudowie centrali, antena na zewnątrz obudowy; bateria 17 Ah wg bilansu |
| `TH-R` | T | 680, -8780, 1040 | E | RACK | W20 / RACK I/O | Temperatura i RH przy wlocie, drugie T przy wyrzucie, alarm lokalny |
| `UP-RG` | T | 320, -7960, 850 | E | RACK | — / SW-DIN-RG → SW-A / SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RG (RG-A) |
| `W20` | G | 480, -8920, 150 | E | RG | RG-Q35 / — | RACK: UPS online 2 kVA (wejście z RG-Q35) |
| `W5` | G | 300, -7500, 1440 | E | RG | RG-Q31 / — | Pompa ciepła — sprężarka 3F (B1, EPS), ≤ 6 kW el. |
| `W6` | G | 300, -7360, 900 | E | RG | RG-Q05 / EVU + zrzut K-ZN2 ← RG/IO2.DO08 [rev2] | W6 na N. C117 pozostawić odłączony w RG. Rezerwa 6 kW do uzgodnienia z NIBE, bez drugiego zasilania pompy. |
| `W7` | G | 1265, -9340, 920 | N | SATEL | T1 bufor 12 V SATEL / interfejs W7 / T1 osobne OUT7/8 przez interfejs napędu, krańcówki RG/IO2.DI12-13 i Z49 | Zawór główny wody z napędem 12 V DC (2 krańcówki) — w zestawie wodomierzowym przyłącza wody, wnęka w narożniku płd.-wsch. [rev2] |
| `WM` | H | 1130, -9340, 920 | N | RG | — (SELV 24 V z PS24) / RG/IO1.DI10 | Wodomierz główny z nadajnikiem impulsów — zestaw wodomierzowy przyłącza wody, wnęka w narożniku płd.-wsch. [rev2] |
| `ZA06` | T | 2750, -8070, 0 | N | SATEL | — (SATEL) / Z39 | Czujnik zalania, technologia wody; sygnał do odcięcia wody. |
| `ZA08` | T | 1340, -9300, 0 | N | SATEL | — (SATEL) / Z41 | Czujnik zalania, przyłącze wody i kolektor sond; sygnał do odcięcia wody. |
| `Ł-T1` | K | 145, -8400, 1050 | E | R-AUT | RA-Q02 / PG2 ręcznie | Łącznik bistabilny w oddzielnej puszce na ramie |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `WP2` | Wpust podłogowy HL510NPr Ø50 w centrum strefy mokrej (PC, CWU, zmiękczacz, WODA, SOL) | DN50 | — / — / — | 0 | Kolektor K1 | PW IS / T2 |
| `ZS1` | Zawór czerpalny serwisowy + napełnianie CO + wyjście ogród z podlicznikiem ogrodowym WM-OG (stacja WODA na ścianie płd., przed zmiękczaczem) | — | TAK / — / — | 1240 | — | PW IS / T5 Opcja A na przestronnej stacji WODA 76 cm (ściana płd., podlicznik WM-OG poziomo przed ZM). Napełnianie z zabezpieczeniem wg ryzyka. |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (0 pętli)
_PW IS nie przewiduje własnej pętli grzewczej w 1.14._

### Rozdzielacz CO01 w 1.14 zasilający inne pomieszczenia (8 pętli)

| Pętla | Pokój | Moc | Długość PW | Sterowanie | Chłodzenie |
|---|---|---|---|---|---|
| `CO01.01` | 1.10/1.11 | 413 W | 92.9 m | TS09 • LS01.Z2 | TAK |
| `CO01.02` | 1.10 | 253 W | 52.5 m | TS09 • LS01.Z2 | TAK |
| `CO01.03` | 1.11 | 389 W | 79.2 m | TS09 • LS01.Z3 | TAK |
| `CO01.04` | 1.15 | 1013 W | 83.6 m | TS17 • LS01.Z4 | NIE |
| `CO01.05` | 1.15 | 946 W | 73.9 m | TS17 • LS01.Z4 | NIE |
| `CO01.06` | 1.01/1.12 | 341 W | 99.8 m | TS01 • LS01.Z5 | TAK |
| `CO01.07` | 1.09 | 330 W | 96.2 m | TS08 • LS01.Z1 | TAK |
| `CO01.08` | 1.09 | 386 W | 94.7 m | TS08 • LS01.Z1 | TAK |

Razem **4071 W**. Odcinki od szafki i podział stref wg [IS-1.14](IS-1.14_T1.pdf). Długości końcowe po wyznaczeniu całych pętli w pokojach.

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.14` | Wywiew | 30 | 1 szt. | 3000, -8000 | Wywiew kotłowni / techniki |

## 5. Połączenia z terenem i ogrodem — E6 rev. M (3 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `WYJ-OG` | WOD-KAN | wyjście linii ogrodowej z domu | 400, -9900 | w gruncie | ZS1 | przez ścianę płd. 1.14 (PW IS: x 2,20 — pod ścianą kuchni); z zaworu ZS1 / zestawu wodomierzowego WODA | — |
| `DOL` | WOD-KAN | dolewka wody z sieci do ZD | 700, -9900 | w gruncie | — | PE 25 z elektrozaworu DOL w 1.14 (rev2: 2,25; −8,95), sterowanie RG/IO1.DO03; wylot w szyjce zbiornika nad P153,40 (przerwa powietrzna także przy cofce), zawór zwrotny EA, odcięcie i króciec do przedmuchania w 1.14; korytarz zach. i płd. do ZD, ok. 38 m; rev. I: wyjście x 0,00 → 0,70 (x 0,00 biegło wzdłuż muru SZ9) | — |
| `SOL-IN` | dolne źródło PC | przejście rur solanki 3 sond | 1400, -9900 | w gruncie | SOL | przez ścianę płd. 1.14 pod kolektor sond SOL | — |
