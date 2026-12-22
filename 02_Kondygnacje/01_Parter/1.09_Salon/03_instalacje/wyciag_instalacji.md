# Wyciąg instalacji — 1.09 Salon

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (26 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM05` | T | 9030, -17660, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, taras i ogród. |
| `DET06` | T | 10900, -14050, 2800 | SUFIT | SATEL | — (SATEL) / Z33 | Z33 przy kominku. Odległość od obrysu wkładu w rzucie ≥ 1500 mm, typ i pozycja wg instrukcji czujki do weryfikacji. |
| `GN14` | G | 13445, -14670, 300 | W | R-AUT | RA-Q04 / — | RTV: 4 × 2P+Z (ramka 4×) w szafce RTV |
| `GN15` | G | 13445, -15350, 1200 | W | R-AUT | RA-Q04 / — | RTV: 2 × 2P+Z za ekranem |
| `GN16` | G | 9275, -13467, 300 | E | R-AUT | RA-Q05 / — | Gniazda przy sofie: 2 × 2P+Z |
| `GN59` | G | 9275, -16700, 900 | E | R-AUT | RA-Q05 / — | Podwójne gniazdo ponad oparciem Sofii, dostęp od szezlonga. |
| `GN85` | G | 12860, -17150, 2700 | SUFIT | R-AUT | RA-Q05 / stałe | Rezerwa dekoracji w maskownicy S3 |
| `HD02` | T | 13440, -14450, 1200 | W | lokalnie | — / przepust ekran ↔ szafka RTV | HDMI w demontowalnym panelu do szafki, oddzielnie od GN15. Uzgodnić z uchwytem TV. |
| `KG1` | T | 13175, -13625, 0 | W | RTV | audio / stereo L | Wylot głośnikowy L (OFC 2×2,5 w peszlu Ø25) |
| `KG2` | T | 13175, -16485, 0 | W | RTV | audio / stereo P | Wylot głośnikowy P (OFC 2×2,5 w peszlu Ø25) |
| `KL24` | K | 9275, -13335, 1050 | E | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI03; k2→IO1.DI04; k3→PWM2.IN1; k4→PWM2.IN2; k5→IO2.DI03; k6→IO2.DI04 | 6 klawiszy na SZ4 od salonu, 150 mm od naroża przy jadalni. K1 S1, K2 S2, K3 S3, K4 S4, K5/K6 N5+N6 otwórz/zamknij. |
| `KT08` | T | 11370, -17450, 2280 | N | SATEL | — (SATEL) / Z08 | Kontaktron, okno salonu |
| `LAN03` | T | 13445, -15200, 300 | W | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | Dwa porty RTV w strefie serwisowej, poza osią przegrody. |
| `N5` | K | 12880, -17260, 2300 | N | R-AUT | RA-Q06 / IO2.DO01 ZAŁ / DO02 KIER | Żaluzja fasadowa przeszklenie salonu, 230 V |
| `N6` | K | 10030, -17060, 2300 | N | R-AUT | RA-Q06 / IO2.DO03 ZAŁ / DO04 KIER | Karnisz elektryczny salonu, 230 V |
| `PIR03` | T | 13445, -12713, 2400 | W | SATEL | — (SATEL) / Z24 | SW18 przy kominku, 100 mm od lica. Oś ukośnie na zachód ku przejściu, sprawdzić maskowanie O5, wpływ ciepła i nawiewu. |
| `PN3` | G | 13445, -13380, 1450 | W | R-AUT | RA-Q01 / — | Tablet PoE 10″ z rezerwą 230 V po stronie TV. KL24 na przeciwległej ścianie. |
| `S1a` | L | 11120, -15000, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Oś owalu, tuba natynkowa z przesłoną, 24°. |
| `S1b` | L | 12490, -12900, 2800 | SUFIT | R-AUT | RA-Q01 / DIM1.O1 (S1) | Akcent na spiek kominka, wiązka 20° w stronę ściany, poza szybą. |
| `S2a` | L | 12300, -14210, 2800 | SUFIT | R-AUT | RA-Q01 / DIM2.O2 (S2) | Przejście przy RTV, optyka 36° cofnięta w matowej tulei. Wyłączona podczas filmu. |
| `S2b` | L | 12300, -15910, 2800 | SUFIT | R-AUT | RA-Q01 / DIM2.O2 (S2) | Przejście przy RTV, optyka 36° cofnięta w matowej tulei. Wyłączona podczas filmu. |
| `S3` | L | 9280, -17150, 2660 | SUFIT | R-AUT | RA-Q01 / PWM2.CH1-2 (C) | LED w maskownicy karnisza nad przeszkleniem płd. (D1): świecąca zasłona wieczorem; nad sofą sufit gładki (nadciąg Poz-0.1 — brak podciągu do maskowania) |
| `S4` | L | 13420, -16240, 2030 | W | R-AUT | RA-Q01 / PWM2.CH3-4 (C) | Zasilanie za panelem. Dwa ukryte profile 2360 mm po 300 lm/m na ścianę, góra i dół. Film 10%. |
| `TH03` | H | 9275, -13400, 1500 | E | R-AUT | — / GW-R-AUT (RS-485) | Czujnik CO₂/RH/T (Modbus RTU) na ścianie zach., nad końcem sofy |
| `TK01` | H | 13260, -12299, 2300 | S | R-AUT | — (24 V PS24-RA) / w szereg z cewką K-OK; stan → IO1.DI11 | Termostat bimetaliczny NC 24 V przy czopuchu kominka (próg 60 °C): rozwiera cewkę K-OK okapu |
| `TS08` | H | 13445, -13590, 1500 | W | LS02 | — (24 V z LS) / LS02.Z7 (propozycja P-152 dla CO02.12–13) | Temperatura salonu przy PN3, CO02.12–13 na LS02.Z7 wg P-152. |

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
