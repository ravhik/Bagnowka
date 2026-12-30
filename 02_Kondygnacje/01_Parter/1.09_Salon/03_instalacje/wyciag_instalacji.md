# Wyciąg instalacji — 1.09 Salon

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (28 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AP04` | T | 8800, -14200, 2350 | E | RACK | — / SW-A PoE+ + SPD-ETH; VLAN 10/20/30/50 (trunk) | Punkt dostępowy Wi-Fi PoE, ściana salonu pod pergolą. |
| `CAM05` | T | 8800, -16900, 2350 | E | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE na ścianie salonu pod pergolą: taras, drzwi O6 i O7. Nagrywa tylko przy uzbrojonym alarmie. |
| `DET06` | T | 11120, -15675, 2800 | SUFIT | SATEL | — (SATEL) / Z33 | Czujka dymu SATEL TSD-1, tryb dym, w linii lamp salonu, między S1a i S1d, 3 m od wkładu |
| `DET14` | T | 9275, -13335, 1500 | E | SATEL | — (SATEL) / Z60 | Czujka czadu SATEL DG-1 CO w osi nad klawiszem KL24, wysokość 1,5 m wg karty |
| `GN14` | G | 13445, -14670, 300 | W | R-AUT | RA-Q04 / — | RTV: 4 × 2P+Z (ramka 4×) w szafce RTV |
| `GN15` | G | 13445, -15350, 1200 | W | R-AUT | RA-Q04 / — | RTV: 2 × 2P+Z za ekranem |
| `GN16` | G | 9275, -13335, 300 | E | R-AUT | RA-Q05 / — | Gniazda przy sofie: 2 × 2P+Z, w osi KL24 i DET14 |
| `GN59` | G | 9275, -17005, 300 | E | R-AUT | RA-Q05 / — | Podwójne gniazdo za sofą, 30 cm od rogu i 30 cm od podłogi; wtyczka płaska, za oparciem jest 50 mm |
| `GN85` | G | 12860, -17150, 2700 | SUFIT | R-AUT | RA-Q05 / IO1.DO27 | Gniazdo na lampki świąteczne w maskownicy S3, włączane sceną przez przekaźnik 16 A |
| `HD02` | T | 13440, -14450, 1200 | W | lokalnie | — / przepust ekran ↔ szafka RTV | HDMI w demontowalnym panelu do szafki, oddzielnie od GN15. Uzgodnić z uchwytem TV. |
| `KG1` | T | 13175, -13625, 0 | W | RTV | audio / stereo L | Wylot głośnikowy L (OFC 2×2,5 w peszlu Ø25) |
| `KG2` | T | 13175, -16485, 0 | W | RTV | audio / stereo P | Wylot głośnikowy P (OFC 2×2,5 w peszlu Ø25) |
| `KL24` | K | 9275, -13335, 1100 | E | R-AUT | — (SELV 24 V z PS24) / k1→PWM2.IN1 + IO1.DI04 | Jeden klawisz TP1.01/142 na SZ4 od salonu, 150 mm od naroża: wszystkie LED salonu i kominka S3, S4, S5, S6. Krótko zał./wył., długo ściemnianie, dwuklik Film. TS08 pod klawiszem |
| `KT08` | T | 11370, -17450, 2280 | N | SATEL | — (SATEL) / Z08 | Kontaktron, okno salonu |
| `LAN03` | T | 13445, -15200, 300 | W | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | Dwa porty RTV w strefie serwisowej, poza osią przegrody. |
| `N5` | K | 12880, -17260, 2300 | N | R-AUT | RA-Q06 / IO1.DO17 ZAŁ / DO18 KIER | Żaluzja fasadowa przeszklenie salonu, 230 V |
| `N6` | K | 10030, -17060, 2300 | N | R-AUT | RA-Q06 / IO1.DO19 ZAŁ / DO20 KIER | Karnisz elektryczny salonu, 230 V |
| `PIR03` | T | 13445, -12913, 2400 | W | SATEL | — (SATEL) / Z24 | Czujka ruchu SATEL GREY Plus (podczerwień i mikrofala) na ścianie przy kominku, 300 mm od obudowy, oś 45° na okno tarasowe O5. Wkład zostaje za polem widzenia |
| `S1a` | L | 11120, -15000, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Linia lamp salonu X 11120, rytm 1350 mm razem z J4d; tuba natynkowa, optyka 36° cofnięta w matowej tulei. Nad środkiem stolika. |
| `S1b` | L | 12490, -12900, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Akcent na spiek kominka, wiązka 20° w stronę ściany, poza szybą. |
| `S1c` | L | 11120, -13650, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Linia lamp salonu X 11120, rytm 1350 mm razem z J4d; tuba natynkowa, optyka 36° cofnięta w matowej tulei. |
| `S1d` | L | 11120, -16350, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Linia lamp salonu X 11120, rytm 1350 mm razem z J4d; tuba natynkowa, optyka 36° cofnięta w matowej tulei. |
| `S3` | L | 9280, -17150, 2660 | SUFIT | R-AUT | RA-Q01 / PWM2.CH1-2 (C) | LED w maskownicy karnisza nad przeszkleniem płd. (D1): świecąca zasłona wieczorem; nad sofą sufit gładki (nadciąg Poz-0.1 — brak podciągu do maskowania) |
| `S4` | L | 13420, -16240, 2030 | W | R-AUT | RA-Q01 / PWM2.CH3-4 (C) | Zasilanie za panelem. Dwa ukryte profile 2360 mm po 300 lm/m na ścianę, góra i dół. Film 10%. |
| `S5` | L | 12480, -12500, 110 | S | R-AUT | RA-Q01 / PWM2.CH5 (przez LZ-S) | LED we wnęce pod kominkiem, dwa boki 1,8 + 0,7 m, pod krawędzią, świeci na tył wnęki; 24 V z zasilacza LZ-S w szafce RTV |
| `S6` | L | 11552, -11830, 1420 | S | R-AUT | RA-Q01 / PWM2.CH6 (przez LZ-S) | Pionowy ukryty LED 3000 K (2,70 m, 18 W) za skrzydełkiem GK ściany WC myjący kafelki cofniętego kominka; 24 V z zasilacza LZ-S w szafce RTV |
| `TK01` | H | 13260, -12299, 2300 | S | R-AUT | — (24 V PS24-RA) / stan → IO1.DI11 | Termostat bimetaliczny NC 24 V przy czopuchu kominka (próg 60 °C): informacja, że w kominku się pali |
| `TS08` | H | 9275, -13335, 1100 | E | LS01 | — (24 V z LS) / → LS01 strefa Z1 (sterujący) | Czujnik temperatury NTC w puszce KL24, za mechanizmem klawisza, niewidoczny (P-333). Dno i boki puszki izolowane, wylot rury uszczelniony, korekta wskazania po pomiarze; ściana zachodnia salonu; pętle CO01.07 i CO01.08 |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.07` | CO01 | podlogowe | 135 mm | 96.2 m | 330 W | TAK | TS08 (LS01.Z1) |
| `CO01.08` | CO01 | podlogowe | 215 mm | 94.7 m | 386 W | TAK | TS08 (LS01.Z1) |

## 4. Wentylacja / Rekuperacja (2 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.09` | Nawiew | 45 | 1 szt. | 12300, -15060 | Strefa TV, na osi telewizora; drugi nawiew N-1.09b (P-327) |
| `N-1.09b` | Nawiew | 45 | 1 szt. | 12300, -16650 | Drugi nawiew salonu, strefa okna tarasowego (P-327) |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (3 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-K1` | elektryka | gniazdo na elewacji | 8800, -15400 | 450 | RG-Q08 | taras, ściana zach. salonu, po lewej stronie kanapy: podwójne IP44 z klapką | — |
| `GN-K2` | elektryka | gniazdo na elewacji | 8800, -17690 | 450 | RG-Q08 | taras, ściana zach. salonu, po prawej stronie kanapy: podwójne IP44 z klapką; za puszką narożnik ocieplenia — przepust przez mur SZ5 na y −17,25, kabel 0,44 m w warstwie EPS do puszki na bloczku montażowym (rev. I, KT-10) | — |
| `EL1` | oświetlenie | kinkiet ogrodu, grupa EL | 13250, -17780 | 2150 | RG-Q12 | lamele między wyjściem z salonu i z sypialni; rev. I: 0,31 m na zach. od osi ściany nośnej SW18 (rev. H: w osi SW18, x 13,56) | — |
