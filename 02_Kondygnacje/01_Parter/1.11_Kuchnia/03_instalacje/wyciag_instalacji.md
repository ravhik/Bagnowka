# Wyciąg instalacji — 1.11 Kuchnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (31 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AU01` | T | 3910, -10270, 2800 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Głośnik natynkowy sufitowy, strefa 1, lewy |
| `AU02` | T | 3910, -11670, 2800 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Głośnik natynkowy sufitowy, strefa 1, prawy |
| `AU04` | T | 5080, -13660, 2550 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Jedyny głośnik zewnętrzny, w belce pergoli przy domu, mono, IP65 (GL-P). |
| `DET04` | T | 4950, -10070, 2800 | SUFIT | SATEL | — (SATEL) / Z31 | Czujka ciepła (A2R) w kuchni, ≥ 1,5 m od płyty, sufit • Czujka SATEL TSD-1, tryb ciepło |
| `GN18` | G | 4230, -8975, 2400 | S | R-AUT | RA-Q07 / — | Lodówka — gniazdo w nadstawce nad lodówką (dostęp bez odsuwania) |
| `GN19` | G | 2635, -9800, 720 | E | R-AUT | RA-Q23 / — | Zmywarka — gniazdo w szafce narożnej obok, nad filtrem RO (dostęp po otwarciu frontu KA-6) |
| `GN20` | G | 2635, -11280, 500 | E | R-AUT | RA-Q25 / — | Pod zlewem, bok szafki: rezerwa — napęd otwierania frontu z segregacją; osprzęt IP44 |
| `GN21` | G | 6180, -8975, 500 | S | R-AUT | RA-Q22 / — | Piekarnik — gniazdo za szufladą pod piekarnikiem, w osi słupka |
| `GN22` | G | 2635, -12270, 2200 | E | R-AUT | RA-Q25 / — | Okap (pochłaniacz) — gniazdo w obudowie okapu, w osi płyty |
| `GN23` | G | 2655, -12890, 1100 | E | R-AUT | RA-Q09 / — | Blat przy płycie: 2 × 2P+Z, 30 cm od krawędzi płyty |
| `GN24` | G | 3620, -8995, 1100 | S | R-AUT | RA-Q24 / — | Kącik kawowy: 4 × 2P+Z (ekspres, młynek, spieniacz, rezerwa) obok urządzeń |
| `GN25` | G | 5177, -11985, 750 | N | R-AUT | RA-Q29 / — | Półwysep od strony hokerów: 2 × 2P+Z + USB-C na panelu tylnym pod nawisem |
| `GN80` | G | 2655, -9850, 1100 | E | R-AUT | RA-Q09 / — | Blat między oknem a kącikiem: 2 × 2P+Z (czajnik) |
| `GN81` | G | 4790, -13185, 1100 | N | R-AUT | RA-Q29 / — | Koniec półwyspu na ścianie płd.: 2 × 2P+Z nad blatem (małe AGD) |
| `KL25` | K | 5790, -9615, 1100 | S | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI05; k1→PWM1.IN3; k2→PWM1.IN5; k3→IO1.DI02 + PWM1.IN1 + PWM2.IN3; k4→IO1.DI01; k5→IO1.DI14; k6→IO1.DI15; k7→IO1.DI16; k8→IO1.DI17 | 8 klawiszy w stałym panelu KB-3 (18 cm, między spiżarnią a piekarnikiem), 2 × TP4.01/142 w ramce pionowej, osie +1100 i +1171. Światło: k1 Gotowanie, k2 Nastrój, k3 J4 (długo: wszystko wył.), k4 J1. Wyżej: k5/k6 Wietrzenie start / koniec, k7/k8 N7+N8 otwórz / zamknij (długo: wszystkie) |
| `KL26` | K | 3200, -13185, 1100 | N | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI05; k1→PWM1.IN3; k2→IO1.DI06; k2→PWM1.IN6 (k1 równolegle z KL25.k1) | Włącznik 2-klaw. przy drzwiach tarasowych O7 (strona klamki): k1 Gotowanie jak KL25.k1, k2 wyłącz kuchnię, długo: taras i ogród Kolacja albo wyłącz |
| `KT10` | T | 2430, -10970, 2240 | E | SATEL | — (SATEL) / Z10 | O1 jest oknem stałym — kontaktron zbędny; w puszce akustyczna czujka zbicia szkła na tym samym przewodzie (P-32) |
| `KT11` | T | 3800, -13400, 2280 | N | SATEL | — (SATEL) / Z11 | Kontaktron, okno kuchni południowe |
| `Ku1a` | L | 3000, -12870, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO01 (Ku1) | Tuba natynkowa, wys. ok. 120 mm. Linia blatu; oś szafki 60 przy płycie od płd.; nad płytą (−11,97…−12,57) tylko światło okapu |
| `Ku1b` | L | 3000, -11670, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO01 (Ku1) | Tuba natynkowa, wys. ok. 120 mm. Linia blatu; oś szafki 60 między zlewem a płytą — główny blat roboczy |
| `Ku1c` | L | 3000, -10970, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO01 (Ku1) | Tuba natynkowa, wys. ok. 120 mm. Linia blatu; oś zlewu 80 = oś okna O1 |
| `Ku1d` | L | 3000, -10030, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO01 (Ku1) | Tuba natynkowa, wys. ok. 120 mm. Linia blatu przy zmywarce; 3 cm poza klapą szafek kącika kawowego |
| `Ku2` | L | 5058, -11985, 1710 | N | R-AUT | RA-Q03 / PWM1.CH6 (Ku2) | Smukła lampa 140 cm w osi i w środku blatu; spód 80 cm nad blatem; 24 V — ściemnianie w R-AUT/PWM1 |
| `Ku3` | L | 5200, -13185, 860 | N | R-AUT | RA-Q03 / PWM1.CH4 (A) | LED pod blatem lady barowej, przy panelu od strony hokerów, 1,8 m, profil z kloszem opalowym |
| `Ku4a` | L | 4200, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / IO1.DO13 (Ku4) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji y −10,07, rytm 1,50 m; 0,46 m przed frontami piekarnika i lodówki; w jednej linii z wywiewem 1.11 (x 4,20) |
| `Ku4b` | L | 5700, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / IO1.DO13 (Ku4) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m — przy wejściu z płn. i końcu półwyspu |
| `Ku6` | L | 2830, -9346, 1552 | E | R-AUT | RA-Q03 / PWM1.CH7 (A) | LED w spodzie szafek nad kącikiem kawowym, profil wpuszczany przy froncie, 91 cm, klosz opalowy |
| `TH03` | H | 4740, -11100, 2800 | SUFIT | RG | — / RG/IO1 RS-485 | Czujnik CO₂/RH/T (Modbus RTU), sonda w skrzynce rozprężnej wywiewu W-1.11, niewidoczna, dostęp po wyjęciu anemostatu (P-333). Mierzy powietrze zebrane z 1.09–1.11 |
| `TP05` | H | 4010, -11170, 0 | E | LS01 | — / → LS01 wejście FS strefy Z3 | Czujnik podłogowy NTC w rurce osłonowej Ø16 zaślepionej, wymienny od strony szafki CO01 |
| `W4` | G | 2635, -12270, 600 | E | R-AUT | RA-Q21 / — | Płyta indukcyjna 3F — puszka w osi płyty za szufladą |
| `ZA05` | T | 2960, -11200, 0 | E | SATEL | — (SATEL) / Z38 | Czujnik zalania, pod zlewem; sygnał do odcięcia wody |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `Z1` | Zlewozmywak BLANCO ETAGON 700-U + filtr Morion | DN50 | TAK / TAK / TAK | 500 | Kolektor K1 | P4 F / E5 |
| `ZM1` | Zmywarka Bosch 60 (przyłącze w szafce zlewowej) | DN50 | TAK / — / — | 500 | Z1 | P4 F / E5 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.01` | CO01 | podlogowe | 200 mm | 92.9 m | 413 W | TAK | TS09 (LS01.Z2) |
| `CO01.03` | CO01 | podlogowe | 200 mm | 79.2 m | 389 W | TAK | TS09 (LS01.Z3) |

## 4. Wentylacja / Rekuperacja (2 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.11` | Wywiew | 40 | 1 szt. | 4740, -11100 | Wywiew kuchni nad półwyspem; opary znad płyty zbiera pochłaniacz (P-324, P-327). W skrzynce rozprężnej sonda TH03 (P-333) |
| `W-1.11b` | Wywiew | 40 | 1 szt. | 4740, -12310 | Drugi wywiew kuchni nad półwyspem (P-327) |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (8 punktów)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `GN-T` | elektryka | gniazdo na elewacji | 5080, -13660 | 1100 | RG-Q08 | filar między drzwiami kuchni O7 i HS jadalni O6, w polu lameli, nad skrzynią-siedziskiem: podwójne IP44 | — |
| `W19` | elektryka | zasilanie pergoli 3F | 5080, -13660 | 2500 | RG-Q07, RG-Q12 | puszka IP65 3F pod belką pergoli: L1 silniki dachu; L2 rolety ZIP; L3 promiennik 2 kW; czujnik wiatru i deszczu w komplecie z pergolą (P-304). Rev. L: obok W19 puszka LZ-PG — dwa zasilacze 24 V IP67 po 40 W (PG1, PG3) i zaciski 230 V dla PG2 i EL3; z RG przez ten sam przepust YDY 7×1,5 (K23-PG) | — |
| `GL-P` | elektryka | głośnik pergoli 1 szt. | 5080, -13660 | 2550 | — | jedyny głośnik na zewnątrz (decyzja inwestora 28.12.2026, P-311): w belce pergoli przy domu, skierowany na taras; w bazie parteru AU04, wzmacniacz w 1.14, sygnał mono | — |
| `KL-T` | elektryka | klawisz scen oświetlenia ogrodu (4 pola) | 4620, -13660 | 1100 | — | filar między drzwiami kuchni O7 i HS jadalni O6, na lewo od GN-T: Kolacja, Ogród, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta); L1 — bez LAN i HA, wejścia i wyjścia w RG/IO1 | — |
| `EL3` | oświetlenie | kinkiet ogrodu, grupa EL | 5080, -13660 | 2000 | RG-Q12 | lamele tarasu głównego między drzwiami kuchni a HS jadalni, nad GN-T | — |
| `PG2` | oświetlenie | grupa PG2: reflektory stołu (6,0 W) | — | — | RG-Q12 | oprawy 230 V, RG/IO1.DO06, kabel K23-PG; PG2.1, PG2.2 | — |
| `PG1` | oświetlenie | grupa PG1: LED pergoli, belka od domu (24,0 W) | — | — | RG-Q12 | LZ-PG1, RG/IO1.DO13, kabel K23-PG; LED w belce płn., 10,0 m | — |
| `PG3` | oświetlenie | grupa PG3: LED pergoli, belka od ogrodu (24,0 W) | — | — | RG-Q12 | LZ-PG3, RG/IO1.DO14, kabel K23-PG; LED w belce płd., 10,0 m | — |
