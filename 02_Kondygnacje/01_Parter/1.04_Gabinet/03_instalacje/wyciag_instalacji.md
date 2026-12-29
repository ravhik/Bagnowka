# Wyciąg instalacji — 1.04 Gabinet / pokój gościnny

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (29 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM02` | T | 13440, -4200, 2150 | E | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE we wnęce wejściowej, na ścianie bocznej pod podsufitką: drzwi, podest, dojście, furtka. |
| `CAM03` | T | 18150, -4100, 2600 | W | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, wzdłuż ściany wschodniej: okna 1.04, 1.05 i 1.06. |
| `CAM08` | T | 17450, -3309, 2600 | S | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, front: okno gabinetu, trawnik i dojście. |
| `CZ11` | K | 16700, -5600, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / Z87 → INT-IORS → IO1.DI12 | Czujnik ruchu SATEL AQUA S 24 V na uchwycie, soczewka kurtynowa, pole zwrócone na podłogę: podłoga przy boku kanapy → LN01. Linia SATEL bez funkcji alarmu |
| `DET09` | T | 14800, -6250, 2800 | SUFIT | SATEL | — (SATEL) / Z42 | Czujka dymu optyczna nad wnęką drukarki (≥ 1 m od nawiewu, ≥ 0,5 m od ścian i oprawy) • Czujka SATEL TSD-1, tryb dym |
| `G1` | L | 15770, -5569, 2800 | SUFIT | RPral | RPral-Q01 / DIM2.O1 (SW1 ← IO1.DO06) | Oprawa centralna Ø 600, ściemniana, 3000 K, ≥ 5000 lm (puszka w stropie przed betonowaniem) |
| `G5` | L | 13915, -4224, 2180 | E | RPral | RPral-Q02 / PWM2.CH8 | Wypust 24 V za wieńcem witryny → 6 profili LED pod półkami (≈ 35 W) |
| `G6` | L | 13915, -4774, 400 | E | RPral | RPral-Q01 / IO1.DO11 | Wypust 230 V w komodzie M3 → zasilacz 24 V 30 W za rewizją → LED halo zabudowy TV |
| `GN3D` | G | 13915, -5881, 300 | E | RPral | RPral-Q17 / K-3D ← IO1.DO10 i SATEL OUT12 (NC) | 2P+Z sterowane — drukarka 3D, we wnęce M1 obok drukarki (nie za nią), oznaczone |
| `GN51` | G | 13915, -5824, 1350 | E | RPral | RPral-Q08 / — | RTV 3 × 2P+Z (ramka pozioma) w wycięciu zabudowy, obok uchwytu TV |
| `GN53` | G | 15166, -7354, 300 | N | RPral | RPral-Q08 / — | 2P+Z ogólne przy wejściu (odkurzacz, sprzątanie, dodatkowy odbiornik) — jedyne gniazdo bez mebla przed sobą |
| `GN7` | G | 17425, -3784, 300 | S | RPral | RPral-Q08 / — | 4 × 2P+Z w ramce POZIOMEJ 303 × 90 na ścianie za biurkiem → listwa w koszu kablowym, napęd biurka, 2 wolne |
| `GN8` | G | 17625, -5840, 700 | W | RPral | RPral-Q08 / — | 2P+Z z USB-C (≥ 20 W) w jednym module, ramka pozioma z KL4 nad stoliczkiem / szafką nocną (puszka z przegrodą SELV / 230 V) |
| `GN8a` | G | 17625, -5770, 300 | W | RPral | RPral-Q01 / IO1.DO09 | 2P+Z sterowane — lampka (oznaczone), za stoliczkiem / szafką, ramka pozioma z GN8b |
| `GN8b` | G | 17625, -5840, 300 | W | RPral | RPral-Q08 / — | 2P+Z stałe za stoliczkiem / szafką: ładowarka gościa, napęd łóżka regulowanego w wariancie S |
| `HD04` | T | 13915, -5524, 1150 | E | lokalnie | — / przepust ekran ↔ komoda M3 | Przepust w wycięciu zabudowy → przestrzeń 50 za zabudową → przepust 80 × 40 w blacie → komoda M3 (HDMI, zasilanie) |
| `KL3` | K | 15094, -7354, 1100 | N | RPral | — (SELV 24 V z PS24) / k1→IO1.DI04; k2→IO1.DI10 + PWM2.IN6 | Moduł ŚWIATŁA przy wejściu, 2 duże klawisze, bliżej drzwi: k1 G1 (przytrzymanie — ściemnianie), k2 Wieczór (przytrzymanie — wyłącz wszystko) |
| `KL3-ROL` | K | 15166, -7354, 1100 | N | RPral | — (SELV 24 V z PS24) / k1→IO3.DI01; k2→IO3.DI03; k3→IO3.DI02; k4→IO3.DI04 | Moduł ŻALUZJI FASADOWYCH przy wejściu, 4 klawisze: lewa kolumna okno O3 (N1) ↑/↓, prawa okno O4 (N2) ↑/↓ — jedna ramka z KL3 |
| `KL4` | K | 17625, -5770, 700 | W | RPral | — (SELV 24 V z PS24) / k1→IO1.DI05; k2→IO1.DI11 + IO3.DI10 + PWM2.IN7 | 2 klawisze nad stoliczkiem / szafką nocną, od strony okna (97 mm wolnego od zagłówka wariantu S): k1 G1 (przytrzymanie — ściemnianie), k2 lampka GN8a (przytrzymanie — Dobranoc) |
| `KT03` | T | 15150, -3540, 1100 | S | SATEL | — (SATEL) / Z03 | Kontaktron okna O4 |
| `KT04` | T | 17760, -5200, 1100 | W | SATEL | — (SATEL) / Z04 | Kontaktron okna O3 |
| `LAN01` | T | 17180, -3784, 300 | S | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | 2 × RJ45 na ścianie za biurkiem, w jednej linii z GN7 (VLAN 20; port 2 — VLAN 60 serwer/laboratorium) |
| `LAN08` | T | 13915, -5224, 1350 | E | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | 2 × RJ45 za TV (TV, konsola / komputer), w linii z GN51 |
| `LN01` | L | 15094, -7354, 300 | N | RPral | RPral-Q01 / IO1.DO07 | Oprawa nocna dopuszkowa w jednej ramce z GN53 — podłoga przy drzwiach (puszka z przegrodą, opis dwóch obwodów) |
| `N1` | K | 17625, -4700, 2450 | W | RPral | RPral-Q09 / IO3.DO01 ZAŁ / DO02 KIER | Zasilanie żaluzji fasadowej O3 — puszka nad nadprożem przy ościeżu płn. |
| `N2` | K | 14540, -3784, 2450 | S | RPral | RPral-Q09 / IO3.DO03 ZAŁ / DO04 KIER | Zasilanie żaluzji fasadowej O4 — puszka nad nadprożem przy ościeżu zach. (nad blendą witryny) |
| `PIR09` | T | 14150, -3309, 2400 | S | SATEL | — (SATEL) / Z93 → INT-IORS → RG/IO1.DI15 | Czujka ruchu zewnętrzna SATEL OPAL Plus: dojście i podest, tylko światło (P-301) |
| `TH08` | H | 15308, -7354, 1100 | N | RPral | — (SELV 24 V z PS24) / RPral/IO2 RS-485 | Czujnik CO2/RH/T (NDIR) Modbus RTU 24 V w ramce RM2, skrajne pole od kanapy (P-281) — kilka godzin pracy, wideorozmowy |
| `TS04` | H | 15236, -7354, 1100 | N | LS02 | — (24 V z LS) / → LS02 strefa Z1 (sterujący) | Czujnik temperatury strefy LS02.Z1 w ramce RM2 obok KL3-ROL (P-281; ściana wewn. od komunikacji 1.02, z dala od drukarki, komputera i słońca) |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.03` | CO02 | podlogowe | 100 mm | 86.1 m | 372 W | TAK | TS04 (LS02.Z1) |
| `CO02.04` | CO02 | podlogowe | 100 mm | 72.2 m | 278 W | TAK | TS04 (LS02.Z1) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.04` | Nawiew | 60 | 2 szt. | 15150, -4800 | Przed oknem O4, 0,99 m od oprawy G1, strumień na szybę; otwór Ø150 w płycie przed betonowaniem (P-164, IS-1.04) |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-W2` | elektryka | gniazdo na elewacji | 13440, -4000 | 400 | RG-Q14, RG-Q13 | wnęka wejściowa, ściana boczna skrzydła wsch., naprzeciw GN-W1: jak GN-W1; rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.4) | — |
| `EL4` | oświetlenie | kinkiet ogrodu, grupa ELW | 18100, -7000 | 2150 | RG-Q12 | ściana wsch. między oknami 1.04 i 1.05 | — |
