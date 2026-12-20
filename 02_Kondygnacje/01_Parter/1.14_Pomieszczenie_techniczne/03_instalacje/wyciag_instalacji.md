# Wyciąg instalacji — 1.14 Pomieszczenie techniczne (maszynownia)

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (27 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM06` | T | -210, -9550, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, dojście zachodnie. |
| `CO01` | H | 2400, -7085, 1100 | S | LS01 | — / siłowniki ← LS01 | Rozdzielacz CO podłogówki, siłowniki NO 24 V na każdej pętli strefy |
| `CZ5` | K | 1250, -7550, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / IO1.DI10 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → PG1 |
| `DET02` | T | 1720, -7770, 2800 | SUFIT | SATEL | — (SATEL) / Z29 | Czujka dymu optyczna, pom. techniczne, sufit |
| `GN30` | G | 2240, -7040, 1200 | S | R-AUT | RA-Q11 / IO2.DO09 | Pompka cyrkulacji CWU, gniazdo sterowane IO2.DO09 |
| `GN31` | G | 1870, -7040, 1200 | S | R-AUT | RA-Q11 / — | Zmiękczacz wody: 2 × 2P+Z |
| `GN32` | G | 635, -8400, 1100 | E | R-AUT | RA-Q12 / — | Gniazdo serwisowe 2P+Z |
| `HV01` | H | 3360, -7290, 1100 | W | R-AUT | — / GW-RA (RS-485); SG1/SG2/EVU ← RG/IO2.DO03–05 | Pompa ciepła: Modbus RTU + SG-Ready (2 styki) + EVU + zapotrzebowanie CO |
| `ISP01` | T | 830, -9130, 1100 | N | RACK | — / ONT → router/firewall | Wejście światłowodu z granicy działki do ONT w RACK. |
| `K-OK` | H | 430, -7780, 1100 | E | R-AUT | RA-Q25 / styk pomocniczy → IO1.DI12 | Stycznik okapu 20 A, cewka 24 V DC (w R-AUT) |
| `LS01` | H | 2810, -7050, 1100 | S | R-AUT | RA-Q10 / Modbus/API → GW-RA; ECO ← RA lokalnie; zapotrzebowanie → C432 do PC | Listwa strefowa 230/24 V (8 stref, siłowniki NO 24 V) przy rozdzielaczu CO01 |
| `MAN02` | T | 635, -8320, 1350 | E | SATEL | — (SATEL) / magistrala KPD | Manipulator serwisowy. |
| `PC-AUT` | G | 3360, -7390, 1200 | W | R-AUT | RA-Q10 / — | Automatyka PC + pompy obiegowe + LS01 (B1) |
| `PG1` | L | 2230, -7850, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO05 | oprawa liniowa • G3, oś N–S, przed urządzeniami, poza podciągiem Poz-0.5. Sprawdzić światło pionowe na frontach RG i RACK |
| `PS24-RA` | G | 265, -7580, 1200 | E | R-AUT | RA-Q13 / — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (R-AUT) |
| `PS24-RG` | G | 390, -7900, 800 | E | RG | RG-Q37 / — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (RG-A) |
| `SAT-AC` | G | 575, -8390, 1570 | E | RG | RG-Q36 / — | Zasilanie obudowy SATEL (transformator 40 VA + akumulator 17 Ah) |
| `SAT-ORS` | T | 575, -8250, 1690 | E | SATEL | — / OUT4 → RPral IO1.DI09 (PIR02); OUT6 → RP1 IO1.DI10/11 (PIR06/07); OUT5 → HV02 STOP | INT-ORS: wyjścia przekaźnikowe SATEL → wejścia rozdzielnic (PIR-LOG, ZRZUT alarm, STOP AHU) |
| `SAT01` | T | 575, -8350, 1700 | E | SATEL | — (SATEL) / centrala | Centrala INTEGRA 64 Plus z akumulatorem 17 Ah; integracja z HA wyłącznie przez ETHM-1 Plus (C305, LAN, VLAN 30); INT-RS Plus nie stosuje się [rev2] |
| `UP-RG` | T | 490, -7960, 850 | E | RACK | — / SW-DIN-RG → SW-A / SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RG (RG-A) |
| `W20` | G | 350, -8900, 520 | E | RG | RG-Q35 / — | RACK: UPS online 2 kVA (wejście z RG-Q35) |
| `W5` | G | 3480, -7390, 1200 | W | RG | RG-Q31 / — | Pompa ciepła — sprężarka 3F (B1, EPS), ≤ 6 kW el. |
| `W6` | G | 3480, -7720, 1200 | W | RG | RG-Q05 / EVU + zrzut K-ZN2 ← RG/IO2.DO08 [rev2] | Grzałka szczytowa PC / zasobnika 3F 6–9 kW (N, poza EPS) |
| `W7` | G | 2250, -9300, 1300 | N | SATEL | SATEL-OUT1 (bateria SATEL) / SATEL OUT1/OUT2; krańcówki → R-AUT IO2.DI07/DI08 i SATEL Z49 | Zawór główny wody z napędem 12 V DC (2 krańcówki) — w zestawie wodomierzowym przyłącza wody, wnęka w narożniku płd.-wsch. [rev2] |
| `WM` | H | 2250, -9000, 550 | W | RG | — (SELV 24 V z PS24) / IO3.DI01 | Wodomierz główny z nadajnikiem impulsów — zestaw wodomierzowy przyłącza wody, wnęka w narożniku płd.-wsch. [rev2] |
| `ZA06` | T | 3160, -7980, 0 | W | SATEL | — (SATEL) / Z39 | Czujnik zalania, technologia wody; sygnał do odcięcia wody. |
| `ZA08` | T | 2000, -9250, 0 | N | SATEL | — (SATEL) / Z41 | Czujnik zalania, przyłącze wody i kolektor sond; sygnał do odcięcia wody. |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `WP2` | Wpust podłogowy HL510NPr Ø50 (PC, zmiękczacz, zawór bezp.) | DN50 | — / — / — | 0 | Kolektor K1 | PW IS |
| `ZS1` | Zawór czerpalny serwisowy + napełnianie CO + wyjście ogród | DN0 | TAK / — / — | 500 | — | PW IS |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (0 pętli)
_Brak pętli CO._

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.14` | Wywiew | 30 | 1 szt. | 3000, -8000 | Wywiew kotłowni / techniki |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (3 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `WYJ-OG` | WOD-KAN | wyjście linii ogrodowej z domu | 400, -9900 | w gruncie | ZS1 | przez ścianę płd. 1.14 (PW IS: x 2,20 — pod ścianą kuchni); z zaworu ZS1 / zestawu wodomierzowego WODA | — |
| `DOL` | WOD-KAN | dolewka wody z sieci do ZD | 700, -9900 | w gruncie | — | PE 25 z elektrozaworu DOL w 1.14 (rev2: 2,25; −8,95, RG/IO3.DO09), korytarz zach. i płd. do ZD, ok. 38 m; rev. I: wyjście x 0,00 → 0,70 (x 0,00 biegło wzdłuż muru SZ9) | — |
| `SOL-IN` | dolne źródło PC | przejście rur solanki 3 sond | 1400, -9900 | w gruncie | SOL | przez ścianę płd. 1.14 pod kolektor sond SOL | — |
