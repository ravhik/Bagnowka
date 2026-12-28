# Wyciąg instalacji — 1.10 Jadalnia i schody

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (30 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AP01` | T | 10640, -11100, 2800 | SUFIT | RACK | — / SW-A PoE+; VLAN 10/20/30/50 (trunk) | Punkt dostępowy Wi-Fi PoE, jadalnia |
| `AP04` | T | 7720, -13610, 1100 | N | RACK | — / SW-A PoE+ + SPD-ETH; VLAN 10/20/30/50 (trunk) | Punkt dostępowy Wi-Fi PoE, elewacja południowa nad P4. |
| `AU04` | T | 6180, -13630, 2500 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Głośnik, strefa 3, taras L. |
| `AU05` | T | 8410, -13630, 2500 | SUFIT | AUDIO-1.14 | — / wzmacniacz strefowy AUDIO-1.14 | Głośnik, strefa 3, taras P. |
| `GN17` | G | 6720, -9250, 750 | E | R-AUT | RA-Q05 / — | Stacja robota: gniazdo na przegrodzie, 35 cm od frontu, nad poziomem wody; osprzęt IP44 |
| `GN48` | G | 8710, -13635, 600 | N | RG | RG-Q08 / — | Gniazdo tarasowe IP55 z klapką (P4) = TAR na E01 |
| `GN82` | G | 7338, -9130, 1200 | S | R-AUT | RA-Q05 / — | Ładowarka odkurzacza pionowego w szafie gospodarczej |
| `GN84` | G | 8820, -13190, 2700 | SUFIT | R-AUT | RA-Q05 / IO1.DO26 | Gniazdo na lampki świąteczne w maskownicy J3, włączane sceną przez przekaźnik 16 A |
| `GN92` | G | 11525, -10500, 300 | W | R-AUT | RA-Q05 / — | Podwójne gniazdo jadalni pod panelem HA1: odkurzacz, laptop, choinka |
| `HA1` | T | 11525, -10500, 1450 | W | R-AUT | RA-Q01 / — | Główny panel Home Assistant 8″ PoE (200 × 125) na ścianie WC od strony jadalni; 230 V w puszce jako rezerwa |
| `J1` | L | 8250, -11610, 1650 | N | R-AUT | RA-Q01 / DIM2.O1 (J1) | Płaski klosz Ø 60 z tkaniny nad środkiem stołu; spód 90 cm nad blatem; światło w dół i rozproszone |
| `J2` | L | 5900, -9078, 2660 | SUFIT | R-AUT | RA-Q01 / PWM1.CH1-2 (C) | LED pod noskami 15 stopni (rev2) |
| `J3` | L | 5600, -13190, 2660 | SUFIT | R-AUT | RA-Q03 / PWM1.CH3 (A) | LED w maskownicy karnisza (D1, bez sufitu podwieszanego) nad przeszkleniem HS: świecąca zasłona — brak efektu czarnego lustra |
| `J4a` | L | 7200, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / DIM3.O1 (J4) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m — jeden ciąg z Ku4a i Ku4b |
| `J4b` | L | 8700, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / DIM3.O1 (J4) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m; między J4a i J4b nawiew 1.10 |
| `J4c` | L | 10200, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / DIM3.O1 (J4) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m — 0,32 m za pierwszym stopniem: oświetla wejście na schody |
| `J4d` | L | 10945, -12305, 2800 | SUFIT | R-AUT | RA-Q01 / DIM3.O1 (J4) | Tuba natynkowa, wys. ok. 120 mm. Przejście jadalnia–salon: 0,60 m od ściany WC (11,54); wolna także przy stole rozłożonym do 340 cm (koniec 10,25) |
| `KL10` | K | 11525, -10100, 1100 | W | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI01; k2→PWM1.IN1 | Stacja 2-klaw. przy schodach: k1 J1, k2 J2 schody |
| `KL11` | K | 9150, -13185, 1100 | W | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI02; k2→PWM1.IN2; k3→IO1.DI16; k4→IO1.DI17 | Stacja 4-klaw. na filarku przy tarasie: k1 J1, k2 J3, k3 N7+N8 otwórz, k4 N7+N8 zamknij |
| `KT09` | T | 7240, -13340, 2280 | N | SATEL | — (SATEL) / Z09 | Kontaktron, przeszklenie tarasowe |
| `MW5` | K | 11180, -9490, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / Z89 → INT-IORS → IO1.DI07 + PWM1.IN4 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło schodów J2 |
| `N7` | K | 8750, -13140, 2300 | N | R-AUT | RA-Q06 / IO1.DO21 ZAŁ / DO22 KIER | Żaluzja fasadowa przeszklenie jadalni, 230 V |
| `N8` | K | 5640, -13080, 2300 | E | R-AUT | RA-Q06 / IO1.DO23 ZAŁ / DO24 KIER | Karnisz elektryczny jadalni, napęd nad filarem między półwyspem a oknem, 230 V |
| `PIR04` | T | 11525, -10120, 2400 | W | SATEL | — (SATEL) / Z25 | Czujka ruchu SATEL GREY Plus (podczerwień i mikrofala) na ścianie WC: drzwi tarasowe HS, kuchnia. Obok klimatyzator W3, dlatego dwa tory detekcji |
| `TP04` | H | 10700, -11630, 0 | W | TS09 | — / → TS09 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS09` | H | 11525, -10029, 1100 | W | LS01 | — (24 V z LS) / → LS01 strefa Z2 (sterujący) | Czujnik temperatury w ramce KL10 za płaską zaślepką ze szczelinami, bez nastawy na miejscu (P-281); strefy LS01.Z2 i Z3 (1.10 + 1.11) |
| `W19` | G | 6610, -13630, 2500 | N | RG | RG-Q07 / — | Pergola P4 (= PER na E01): puszka IP65 3F |
| `W3` | G | 11540, -10984, 2350 | W | RPral | z AC-Z / — | Jedn. wewn. klimatyzacji 1.10 na ścianie WC; rury, kabel 4G1,5 i skropliny według IS-K1 |
| `ZA04` | T | 7200, -8600, 0 | S | SATEL | — (SATEL) / Z37 | Czujnik zalania za stacją robota; sygnał do odcięcia wody |
| `ZB01` | T | 11080, -11100, 2800 | SUFIT | RACK | — / SW-A PoE; VLAN 30 | Tylko kabel z zapasem obok AP01. Koordynatora Zigbee nie kupujemy, dopóki nie pojawi się urządzenie, które go wymaga |

## 2. Instalacje sanitarne WOD-KAN (1 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `RB1` | Stacja robota Roborock (ZW 16×2 + DN50 pod posadzką) | DN50 | TAK / — / — | 350 | Kolektor K1 | P4 F — ZGODA Z-4 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.01` | CO01 | podlogowe | 200 mm | 92.9 m | 413 W | TAK | TS09 (LS01.Z2) |
| `CO01.02` | CO01 | podlogowe | 200 mm | 52.5 m | 253 W | TAK | TS09 (LS01.Z2) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.10` | Nawiew | 90 | 3 szt. | 7950, -10070 | Między J4a i J4b w pasie komunikacji (nie nad stołem) |

## 5. Połączenia z terenem i ogrodem — E6 rev. L (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
