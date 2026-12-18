# Wyciąg instalacji — 1.15 Garaż dwustanowiskowy

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (24 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `BR01` | T | 540, -570, 1100 | E | SATEL | — (SATEL) / Z21 | Niezależna krańcówka bramy garażowej, pełne zamknięcie. |
| `BR02` | T | 5900, -570, 1100 | S | SATEL | — (SATEL) / Z51 | Niezależna krańcówka bramy garażowej, pełne otwarcie. |
| `CAM01` | T | 50000, 220000, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, podjazd i brama. |
| `CAM07` | T | 7270, -750, 2800 | SUFIT | RACK | — / SW-A PoE; VLAN 40 | Kamera IP PoE, wnętrze garażu. |
| `DET01` | T | 3470, -4930, 2800 | SUFIT | SATEL | — (SATEL) / Z28 | Czujka ciepła (klasa A2) w garażu, sufit, ≥ 50 cm od ścian |
| `GN33` | G | 140000, -6070, 1100 | W | RG | RG-Q16 / — | Gniazda garażu IP44: 2 × 2P+Z (lewa) |
| `GN34` | G | 7600, -3190, 1100 | W | RG | RG-Q16 / — | Gniazda garażu IP44: 2 × 2P+Z (prawa) |
| `Gr1a` | L | 1820, -3200, 2800 | SUFIT | RG | RG-Q38 / IO1.DO01 | oprawa liniowa • Rząd płn.: między końcem otwartej bramy segmentowej (≈ −2,90) a podciągiem Poz-0.4 (−3,53); oś stanowiska A; w poprzek auta — światło na oba boki |
| `Gr1b` | L | 5130, -3200, 2800 | SUFIT | RG | RG-Q38 / IO1.DO01 | oprawa liniowa • Rząd płn.; oś stanowiska B |
| `Gr2a` | L | 1820, -4930, 2800 | SUFIT | RG | RG-Q38 / IO1.DO02 | oprawa liniowa • Rząd płd.: środek pasa podciąg (−3,77) – fronty szaf (−6,10); oś stanowiska A |
| `Gr2b` | L | 5130, -4930, 2800 | SUFIT | RG | RG-Q38 / IO1.DO02 | oprawa liniowa • Rząd płd.; oś stanowiska B |
| `Gr3` | L | 6970, -5460, 2800 | SUFIT | RG | RG-Q38 / IO1.DO01 | downlight 60° • Pas komunikacji wsch. (6,35…7,60) w osi drzwi do domu (−5,46) — próg i stopień |
| `KL13` | K | 7480, -5860, 1050 | N | RG | — (SELV 24 V z PS24) / k1→IO1.DI02; k2→IO1.DI03 | Stacja 2-klaw.: k1 Gr1, k2 Gr2 |
| `KT13` | T | -80000, -3060, 1100 | E | SATEL | — (SATEL) / Z13 | Kontaktron, okno garażu. |
| `PIR05` | T | 7150, -6030, 2400 | N | SATEL | — (SATEL) / Z26 | Czujka alarmowa PIR/dualna. Zweryfikować pole detekcji. |
| `PS24-RG` | G | 3205, -6545, 1200 | N | RG | RG-Q37 / — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (RG-A) |
| `SY01` | T | 7890, -700, 1100 | W | SATEL | — (SATEL) / OUT1/OUT2 | Sygnalizator zewnętrzny. Lokalizacja do uzgodnienia. |
| `TS17` | H | 7600, -4950, 1500 | S | LS01 | 24 V LS / LS01.Z4 (propozycja P-151) | Termostat garażu CO01.04–06 (8–12 °C) |
| `UP-RG` | T | 900, -6550, 1100 | E | RACK | — / SW-DIN-RG → SW-A / SW-B (RSTP); VLAN 10/30 | Uplinki switcha DIN RG (RG-A) |
| `W10` | G | 4130, -6515, 1500 | N | RG | RG-Q19 / RG-Q22 / Modbus → GW-RG; EPS-STATUS/SOC-LOW/ALARM → RG IO2.DI01–03 | Falownik hybrydowy 3F + BESS LFP 15–20 kWh |
| `W11` | G | 3300, -2550, 2800 | SUFIT | RG | RG-Q39 / impuls RG/IO1.DO09; stan W11-S → IO1.DI05; KL12 | Napęd bramy garażowej 230 V (sufit, oś prowadnicy) |
| `W12` | G | 141000, -5420, 1100 | W | RG | RG-Q15 / — | Gniazdo 3F CEE 16 A 5P IP44 |
| `W8` | G | 145000, -4460, 1200 | W | RG | RG-Q03 / DLB z LM01: I(EV) ≤ 0,9×32 A − I(reszta) + W8-EN ← RG/IO2.DO06 [rev2] | Wallbox 11 kW 3F, OCPP 1.6J lokalnie, RDC-DD 6 mA |
| `W9` | G | 7500, -4172, 1200 | N | RG | RG-Q04 (rezerwa, bez aparatu) / — | Wallbox 2 — rezerwa: peszel Ø50 + pilot + Cat.6 w peszlu Ø25, puszka |

## 2. Instalacje sanitarne WOD-KAN (1 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `ZG2` | Zlew gospodarczy w garażu z CWU | DN50 | TAK / TAK / — | 500 | Kolektor K1 | PW IS D7 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (3 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.04` | CO01 | podlogowe | 200 mm | 84.8 m | 653 W | NIE | TS17 (LS01.Z4) |
| `CO01.05` | CO01 | podlogowe | 200 mm | 79.6 m | 653 W | NIE | TS17 (LS01.Z4) |
| `CO01.06` | CO01 | podlogowe | 200 mm | 79.2 m | 653 W | NIE | TS17 (LS01.Z4) |

## 4. Wentylacja / Rekuperacja (0 punktów)
_Brak punktów wentylacyjnych._

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (4 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-W1` | elektryka | gniazdo na elewacji | 8080, -4000 | 400 | RG-Q14, RG-Q13 | wnęka wejściowa, ściana boczna (lico garażu), na lewo od doświetla Dz1: podwójne IP44 z klapką; jedno stałe (RG-Q14), drugie sterowane — świąteczne (RG-Q13); rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.3) | — |
| `LB` | oświetlenie | grupa LB: LED nad bramą garażową (52,8 W) | — | — | RG-Q42 | ZAS-G1 w RG (A), RG/PWM1.CH1, kabel K24-LB; profil 5,5 m w nadprożu | — |
| `K-Z` | elektryka | przepust trasy kablowej do ogrodu | -340, -6500 | w gruncie | — | z RG przez ścianę zach. garażu — przepust zbiorczy na y −6,50 (rev. H: y −7,00 na styku SZ9 i SW01c), wzdłuż rabaty zach. do słupka SL1; w tym samym przepuście K-SL3 i kable 24 V K24-SL2, K24-SL4, K24-ZACH (10,5 m) | — |
| `K-SL3` | elektryka | przepust trasy kablowej do ogrodu | -340, -6500 | w gruncie | — | rev. I: z RG przez przepust K-Z w garażu (rev. H: przez naroże SZ9/SZ19 w 1.14, za szafą RACK), pod chodnikiem x −0,55 do słupka przy grillu; od y −10,12 w jednym wykopie z wodą (8,0 m) | — |
