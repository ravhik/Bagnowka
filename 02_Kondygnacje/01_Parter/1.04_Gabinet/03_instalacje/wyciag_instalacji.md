# Wyciąg instalacji — 1.04 Gabinet / pokój gościnny

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (24 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM02` | T | 17820, -3400, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, strefa wejścia. |
| `G1a` | L | 14800, -5810, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO06 | downlight 60° • Strefa regału i wejścia: 0,58 m przed frontem regału (14,22; y −4,79…−5,84), w linii G1b; y −5,81 = środek pasa krzesło (−5,16) – sofa (−6,47) |
| `G1b` | L | 16400, -5810, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO06 | downlight 60° • Oś zestawu biurko – krzesło – sofa (x 16,36…16,47); nawiew 1.04 w osi, w połowie między G1a i G1b |
| `G2` | L | 14030, -4030, 1100 | E | RPral | RPral-Q01 / stałe (kontaktron 24 V) | LED szafy; zasilacz 24 V 30 W w górnej blendzie, kontaktron |
| `G3a` | L | 14540, -3850, 1100 | S | RPral | RPral-Q02 / PWM2.CH5 | profil LED • LED w maskownicy karnisza nad oknem płn. (D1): zasłona zamiast czarnej szyby |
| `G3b` | L | 17550, -4700, 1100 | W | RPral | RPral-Q02 / PWM2.CH5 | profil LED • LED w maskownicy karnisza nad oknem wsch. (D1) |
| `G4` | L | 16360, -4250, 2800 | SUFIT | RPral | RPral-Q01 / RPral/IO1.DO08 (KL3.k1 długo) | oprawa liniowa • Nad środkiem biurka (−3,92…−4,57), równolegle do monitora, przed użytkownikiem — odbicie oprawy w ekranie poza kątem widzenia; mikropryzmat UGR < 16 |
| `GN51` | G | 14035, -6312, 300 | E | RPral | RPral-Q08 / — | Podwójne gniazdo przy RTV 1.04 |
| `GN52` | G | 13920, -6040, 300 | E | RPral | RPral-Q08 / — | Podwójne gniazdo, ściana zachodnia 1.04 |
| `GN53` | G | 15227, -7225, 300 | N | RPral | RPral-Q08 / — | Podwójne gniazdo przy wejściu 1.04 |
| `GN7` | G | 16550, -3790, 300 | S | RPral | RPral-Q08 / — | Biurko: 4 × 2P+Z (ramka 4×) |
| `GN8` | G | 17620, -6600, 750 | W | RPral | RPral-Q08 / — | Sofa / łóżko: 2P+Z + USB-C PD 45 W |
| `HD04` | T | 14024, -5878, 1200 | E | lokalnie | — / przepust ekran ↔ szafka RTV | Lokalny przepust HDMI między ekranem i szafką w 1.04. |
| `KL3` | K | 15100, -7340, 1050 | N | RPral | — (SELV 24 V z PS24) / k1→IO1.DI04; k2→IO3.DI01; k3→IO3.DI02; k4→PWM2.IN6 | Stacja 4-klaw. przy wejściu: k1 G1, k2 N1+N2 ↑, k3 N1+N2 ↓, k4 LED karnisza G3 [rev2] |
| `KL4` | K | 17431, -5809, 700 | W | RPral | — (SELV 24 V z PS24) / k1→IO1.DI05; k2→PWM2.IN7 | Stacja 2-klaw. przy sofie: k1 G1, k2 LED karnisza G3 [rev2] |
| `KT03` | T | 14920, -3540, 1100 | S | SATEL | — (SATEL) / Z03 | Kontaktron, okno północne. |
| `KT04` | T | 17760, -5200, 1100 | W | SATEL | — (SATEL) / Z04 | Kontaktron, okno wschodnie. |
| `LAN01` | T | 16200, -3790, 300 | S | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | Biurko, dwa niezależne porty. |
| `LAN08` | T | 14035, -5644, 300 | E | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | Dwa niezależne porty RJ45 przy nowej lokalizacji RTV. |
| `LN01` | L | 17620, -6900, 250 | W | RPral | RPral-Q01 / IO1.DO07 | nocna dopuszkowa • Ściana wsch. przy końcu sofy-łóżka, h 0,25 — nocna droga do drzwi i łazienki |
| `N1` | K | 17605, -4730, 1100 | W | RPral | RPral-Q09 / IO3.DO01 ZAŁ / DO02 KIER | Żaluzja fasadowa okno wschodnie, napęd 230 V |
| `N2` | K | 15660, -3800, 1100 | S | RPral | RPral-Q09 / IO3.DO03 ZAŁ / DO04 KIER | Żaluzja fasadowa okno północne, napęd 230 V |
| `PNO01` | K | 16300, -6466, 200 | N | RPral | — (SELV 24 V z PS24) / IO1.DI08 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN01 |
| `TS04` | H | 15100, -7040, 1500 | N | LS02 | — (24 V z LS) / → LS02 strefa Z1 (sterujący) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS02.Z1 (1.04) [rev2] |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.03` | CO02 | podlogowe | 100 mm | 65.2 m | 279 W | TAK | TS04 (LS02.Z1) |
| `CO02.04` | CO02 | podlogowe | 100 mm | 61.2 m | 279 W | TAK | TS04 (LS02.Z1) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.04` | Nawiew | 60 | 2 szt. | 15600, -5810 | Oś między oprawami G1a/G1b (≥400 mm), z dala od biurka |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-W2` | elektryka | gniazdo na elewacji | 13440, -4000 | 400 | RG-Q14, RG-Q13 | wnęka wejściowa, ściana boczna skrzydła wsch., naprzeciw GN-W1: jak GN-W1; rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.4) | — |
| `EL4` | oświetlenie | kinkiet ogrodu, grupa ELW | 18100, -7000 | 2150 | RG-Q42 | ściana wsch. między oknami 1.04 i 1.05 | — |
