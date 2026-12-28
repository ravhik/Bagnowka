# Wyciąg instalacji — 1.15 Garaż dwustanowiskowy

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (27 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AGR` | G | -340, -7400, 1200 | N | RG | RG-Q21 / styk obecności napięcia → RG/IO1.DI09 | Gniazdo wejściowe agregatu CEE 32 A 5P IP67 (męskie) na elewacji zachodniej, przepust wprost za RG |
| `BR01` | T | 540, -570, 1100 | E | SATEL | — (SATEL) / Z21 | Niezależna krańcówka bramy garażowej, pełne zamknięcie. |
| `CAM01` | T | 200, 340, 2600 | S | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, podjazd i brama. Przewiert Ø do 20 mm między ścianą a trzpieniem T-0.1/1. |
| `CAM07` | T | 7270, -750, 2800 | SUFIT | RACK | — / SW-A PoE; VLAN 40 | Kamera IP PoE, wnętrze garażu. |
| `CO01` | H | 5140, -6700, 450 | N | LS01 | — / siłowniki ← RG/IO2.DO17-21 (C297-S) | Rozdzielacz CO podłogówki, 8 obwodów, siłowniki NO 24 V, we wnęce pod oknem O11 |
| `DET01` | T | 3470, -4930, 2800 | SUFIT | SATEL | — (SATEL) / Z28 | Czujka ciepła (klasa A2) w garażu, sufit, ≥ 50 cm od ścian • Czujka SATEL TSD-1, tryb ciepło |
| `GN33` | G | 140, -3690, 1200 | E | RG | RG-Q16 / — | Gniazda garażu IP54: 2 × 2P+Z (ściana zach., h +1200 — praktyka garażowa) |
| `GN33b` | G | 140, -1720, 1250 | E | RG | RG-Q16 / — | Gniazda przy bramie IP54: 2 × 2P+Z (myjka/odkurzacz; 74 cm i +65 cm od kranika ZG-BR) |
| `GN34` | G | 3980, -6645, 1100 | N | RG | RG-Q16 / — | Gniazda garażu IP44: 2 × 2P+Z (warsztat) |
| `Gr1a` | L | 135, -1230, 2110 | E | RG | RG-Q38 / IO1.DO01 | kinkiet asymetryczny • Ściana pod poziomem otwartej bramy, oś 45° w dół ku przodowi auta, rozsył 90° |
| `Gr1b` | L | 7605, -1230, 2110 | W | RG | RG-Q38 / IO1.DO01 | kinkiet asymetryczny • Ściana pod poziomem otwartej bramy, oś 45° w dół ku przodowi auta, rozsył 90° |
| `Gr2a` | L | 1810, -4930, 2800 | SUFIT | RG | RG-Q38 / IO1.DO02 | oprawa liniowa • Tył stanowiska, oprawa natynkowa 110° |
| `Gr2b` | L | 4720, -4930, 2800 | SUFIT | RG | RG-Q38 / IO1.DO02 | oprawa liniowa • Tył stanowiska, oprawa natynkowa 110° |
| `Gr3` | L | 6970, -5460, 2800 | SUFIT | RG | RG-Q38 / IO1.DO01 | downlight 60° • Próg domu, oprawa natynkowa 60° |
| `Gr4` | L | 3300, -3200, 2800 | SUFIT | RG | RG-Q38 / IO1.DO01 | oprawa liniowa • Środek za napędem, przed podciągiem, 110°. Zweryfikować koniec otwartej bramy |
| `GrW` | L | 3980, -6450, 1790 | N | RG | RG-Q16 / łącznik miejscowy | listwa pod półką • Warsztat, rozsył 85°, łącznik na profilu zasilanym z GN34 |
| `KL13` | K | 7480, -5860, 1100 | N | RG | — (SELV 24 V z PS24) / k1→IO1.DI02; k2→IO1.DI03 | Stacja 2-klaw.: k1 Gr1, k2 Gr2 |
| `KT13` | T | -80, -3060, 1540 | E | SATEL | — (SATEL) / Z13 | Kontaktron, okno garażu. |
| `LS01` | H | 5140, -6700, 860 | N | R-AUT | RA-Q10 / RG/IO2 RS-485 (C297-M) | Zestaw strefowy: moduł NTC tM-TH8, zasilacz 24 V i zaciski, w szafce CO01 pod oknem O11; miejsce na listwę 230 mm |
| `PIR05` | T | 7620, -5900, 2400 | W | SATEL | — (SATEL) / Z26 | Czujka ruchu SATEL GREY Plus (podczerwień i mikrofala) w narożniku garażu nad drzwiami do domu: brama, okno O2, drzwi 1.14 i do domu |
| `SY01` | T | 7890, -700, 2700 | SUFIT | SATEL | — (SATEL) / OUT1/OUT2 | Sygnalizator zewnętrzny SATEL SP-4006 R z własnym akumulatorem, wysoko na ścianie garażu przy wejściu |
| `TS17` | H | 6700, -6060, 1500 | N | LS01 | 24 V LS / → LS01 strefa Z4 (sterujący) | Czujnik temperatury w puszce pod zaślepką ze szczelinami, bez pokrętła i nastawy na miejscu, na ścianie południowej garażu, między PIR05 a regałem; strefa LS01.Z4, 8–12 °C |
| `W10` | G | 2124, -6555, 2050 | N | RG | RG-Q19 / RG-Q22 / LAN (C304) → HA; EPS-STATUS/SOC-LOW/ALARM → RG IO2.DI01–03 | Falownik hybrydowy 3F 12 kW (2 MPPT: 15-16 pan. S 7,2-8,0 kWp + rez. W) + BESS LFP 13,8 kWh (rez. 16,6) |
| `W11` | G | 3300, -2550, 2800 | SUFIT | RG | RG-Q39 / impuls RG/IO1.DO09; stan W11-S → IO1.DI05; KL12 | Napęd bramy garażowej 230 V (sufit, oś prowadnicy) |
| `W12` | G | 141, -3960, 1200 | E | RG | RG-Q15 / — | Gniazdo 3F CEE 16 A 5P IP44 (h +1200 — praktyka garażowa) |
| `W8` | G | 145, -4460, 1200 | E | RG | RG-Q03 / DLB z LM01: I(EV) ≤ 0,9×32 A − I(reszta) + W8-EN ← RG/IO2.DO06 [rev2] | Wallbox 11 kW 3F, OCPP 1.6J lokalnie, RDC-DD 6 mA |
| `W9` | G | 7500, -4780, 1200 | W | RG | RG-Q04 (rezerwa, bez aparatu) / — | Wallbox 2 — rezerwa: peszel Ø50 + pilot + Cat.6 w peszlu Ø25, puszka |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `ZG-BR` | Kranik czerpalny wody surowej (sprzed zmiękczacza) przy bramie garażowej z szybkozłączką pod wąż/myjkę, zawór odcinający i spustowy w 1.14 | DN0 | TAK / — / — | 600 | — | Decyzja inwestora G4 26.12.2026 (ściana zach. 85 cm od bramy DG1; ≥ 70 cm od gniazda GN33b h+1250) |
| `ZG2` | Zlew gospodarczy w garażu w zabudowanej szafce narożnej 80×50 w samym rogu SW z CWU i wyciąganą słuchawką (P-221, G5) | DN50 | TAK / TAK / — | 500 | Kolektor K1 | PW IS D7 / G5 (szafka narożna 80×50 w rogu SW, komora przesunięta 15 cm od ściany płd., fartuch zmywalny na 2 ścianach) |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.04` | CO01 | podlogowe | 300 mm | 83.6 m | 1013 W | NIE | TS17 (LS01.Z4) |
| `CO01.05` | CO01 | podlogowe | 300 mm | 73.9 m | 946 W | NIE | TS17 (LS01.Z4) |

## 4. Wentylacja / Rekuperacja (0 punktów)
_Brak punktów wentylacyjnych._

## 5. Połączenia z terenem i ogrodem — E6 rev. O (5 punktów)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-W1` | elektryka | gniazdo na elewacji | 8080, -4000 | 400 | RG-Q14, RG-Q13 | wnęka wejściowa, ściana boczna (lico garażu), na lewo od doświetla Dz1: podwójne IP44 z klapką; jedno stałe (RG-Q14), drugie sterowane — świąteczne (RG-Q13); rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.3) | — |
| `LB` | oświetlenie | grupa LB: LED nad bramą garażową (16,5 W) | — | — | RG-Q42 | LZ-LB w garażu, RG/IO1.DO15, kabel K23-LB; profil 5,5 m w nadprożu | — |
| `LW` | oświetlenie | grupa LW: LED we wnęce wejściowej (21,0 W) | — | — | RG-Q42 | LZ-LW w garażu, RG/IO1.DO16, kabel K23-LW; profil 5,2 m w podsufitce +2,30 | — |
| `K-Z` | elektryka | przepust trasy kablowej do ogrodu | -340, -6500 | w gruncie | — | z RG przez ścianę zach. garażu — przepust zbiorczy na y −6,50 (rev. H: y −7,00 na styku SZ9 i SW01c), wzdłuż rabaty zach. do słupka SL1; w tym samym przepuście K-SL3 i kabel K23-ZACH (10,5 m) | — |
| `K-SL3` | elektryka | przepust trasy kablowej do ogrodu | -340, -6500 | w gruncie | — | rev. I: z RG przez przepust K-Z w garażu (rev. H: przez naroże SZ9/SZ19 w 1.14, za szafą RACK), pod chodnikiem x −0,55 do słupka przy grillu; od y −10,12 w jednym wykopie z wodą (8,0 m) | — |
