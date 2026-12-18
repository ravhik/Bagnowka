# Wyciąg instalacji — 1.09 Salon

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (26 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM05` | T | 9030, -17660, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, taras i ogród. |
| `DET06` | T | 11600, -13690, 2800 | SUFIT | SATEL | — (SATEL) / Z33 | Czujka dymu + CO przy strefie kominka, sufit ≥ 1,5 m od paleniska |
| `GN14` | G | 13445, -14670, 300 | W | R-AUT | RA-Q04 / — | RTV: 4 × 2P+Z (ramka 4×) w szafce RTV |
| `GN15` | G | 13445, -15350, 1200 | W | R-AUT | RA-Q04 / — | RTV: 2 × 2P+Z za ekranem |
| `GN16` | G | 9275, -13467, 300 | E | R-AUT | RA-Q05 / — | Gniazda przy sofie: 2 × 2P+Z |
| `GN59` | G | 9275, -16700, 300 | E | R-AUT | RA-Q05 / — | Gniazda przy sofie (południe): 2 × 2P+Z |
| `GN85` | G | 12860, -17150, 2700 | SUFIT | R-AUT | RA-Q05 / stałe | Rezerwa dekoracji w maskownicy S3 |
| `HD02` | T | 13440, -15370, 1200 | W | lokalnie | — / przepust ekran ↔ szafka RTV | Przepust HDMI między ekranem a szafką RTV. |
| `KG1` | T | 13175, -13625, 0 | W | RTV | audio / stereo L | Wylot głośnikowy L (OFC 2×2,5 w peszlu Ø25) |
| `KG2` | T | 13175, -16485, 0 | W | RTV | audio / stereo P | Wylot głośnikowy P (OFC 2×2,5 w peszlu Ø25) |
| `KL24` | K | 13445, -13100, 1050 | W | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI03; k2→IO1.DI04; k3→PWM2.IN1; k4→PWM2.IN2; k5→IO2.DI03; k6→IO2.DI04 | Stacja 6-klaw. salonu (3×2) obok PN3: k1 S1, k2 S2, k3 S3, k4 S4, k5 N5+N6 otwórz, k6 N5+N6 zamknij |
| `KT08` | T | 11370, -17450, 2280 | N | SATEL | — (SATEL) / Z08 | Kontaktron, okno salonu |
| `LAN03` | T | 13445, -15000, 300 | W | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | RTV, dwa niezależne porty |
| `N5` | K | 12880, -17260, 2300 | N | R-AUT | RA-Q06 / IO2.DO01 ZAŁ / DO02 KIER | Żaluzja fasadowa przeszklenie salonu, 230 V |
| `N6` | K | 10030, -17060, 2300 | N | R-AUT | RA-Q06 / IO2.DO03 ZAŁ / DO04 KIER | Karnisz elektryczny salonu, 230 V |
| `PIR03` | T | 9275, -13670, 2400 | E | SATEL | — (SATEL) / Z24 | Czujka PIR/dualna na ścianie zach. salonu (pole do sprawdzenia) |
| `PN3` | G | 13445, -13380, 1450 | W | R-AUT | RA-Q01 / — | Tablet PoE 10″ (rezerwa 230 V), obok KL24 |
| `S1a` | L | 11250, -15060, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Nad środkiem stolika kawowego, na osi TV; 0,9 m od głów na szezlongu |
| `S1b` | L | 12490, -12900, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Oś kominka (11,52…13,46); 0,29 m od lica — światło ślizgowe na okładzinie |
| `S2a` | L | 12300, -13760, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O2 (S2) | x: połowa odstępu stolik–szafka RTV; y: oś TV + 1,30 = linia boku szafki RTV; 0,62 m od głowy w fotelu |
| `S2b` | L | 12300, -16360, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O2 (S2) | Symetrycznie: oś TV − 1,30 = linia drugiego boku szafki |
| `S3` | L | 9280, -17150, 2660 | SUFIT | R-AUT | RA-Q01 / PWM2.CH1-2 (C) | LED w maskownicy karnisza nad przeszkleniem płd. (D1): świecąca zasłona wieczorem; nad sofą sufit gładki (nadciąg Poz-0.1 — brak podciągu do maskowania) |
| `S4` | L | 13420, -16280, 2660 | SUFIT | R-AUT | RA-Q01 / PWM2.CH3-4 (C) | Dwie linie LED we wnękach płytkiej zabudowy TV Ś8 (D2): górna świeci na ścianę do sufitu, dolna na szafkę RTV; 2 × 300 lm/m; w scenie Film tło za ekranem (bias light) |
| `TH03` | H | 9275, -13400, 1500 | E | R-AUT | — / GW-R-AUT (RS-485) | Czujnik CO₂/RH/T (Modbus RTU) na ścianie zach., nad końcem sofy |
| `TK01` | H | 13260, -12299, 2300 | S | R-AUT | — (24 V PS24-RA) / w szereg z cewką K-OK; stan → IO1.DI11 | Termostat bimetaliczny NC 24 V przy czopuchu kominka (próg 60 °C): rozwiera cewkę K-OK okapu |
| `TS08` | H | 13445, -13590, 1500 | W | LS02 | — (24 V z LS) / LS02.Z7 (propozycja P-152 dla CO02.12–13) | Czujnik temperatury strefy salonu (sterujący LS01.Z1), za panelem PN3 |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.12` | CO02 | podlogowe | 150 mm | 82.1 m | 358 W | TAK | TS08 (LS02.Z7) |
| `CO02.13` | CO02 | podlogowe | 150 mm | 77.1 m | 358 W | TAK | TS08 (LS02.Z7) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.09` | Nawiew | 90 | 3 szt. | 12300, -15060 | Oś strefy TV między S2a i S2b (≥450 mm od opraw) |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (3 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-K1` | elektryka | gniazdo na elewacji | 8800, -15400 | 450 | RG-Q08 | taras, ściana zach. salonu, po lewej stronie kanapy: podwójne IP44 z klapką | — |
| `GN-K2` | elektryka | gniazdo na elewacji | 8800, -17690 | 450 | RG-Q08 | taras, ściana zach. salonu, po prawej stronie kanapy: podwójne IP44 z klapką; za puszką narożnik ocieplenia — przepust przez mur SZ5 na y −17,25, kabel 0,44 m w warstwie EPS do puszki na bloczku montażowym (rev. I, KT-10) | — |
| `EL1` | oświetlenie | kinkiet ogrodu, grupa EL | 13250, -17780 | 2150 | RG-Q42 | lamele między wyjściem z salonu i z sypialni; rev. I: 0,31 m na zach. od osi ściany nośnej SW18 (rev. H: w osi SW18, x 13,56) | — |
