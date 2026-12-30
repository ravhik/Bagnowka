# Wyciąg instalacji — 1.10 Jadalnia i schody

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (26 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AP01` | T | 10640, -11100, 2800 | SUFIT | RACK | — / SW-A PoE+; VLAN 10/20/30/50 (trunk) | Punkt dostępowy Wi-Fi PoE, jadalnia |
| `GN17` | G | 6720, -9250, 750 | E | R-AUT | RA-Q05 / — | Stacja robota: gniazdo na przegrodzie, 35 cm od frontu, nad poziomem wody; osprzęt IP44 |
| `GN48` | G | 8710, -13635, 600 | N | RG | RG-Q08 / — | Gniazdo tarasowe IP55 z klapką (P4) = TAR na E01 |
| `GN82` | G | 7338, -9130, 1200 | S | R-AUT | RA-Q05 / — | Ładowarka odkurzacza pionowego w szafie gospodarczej |
| `GN84` | G | 8820, -13190, 2700 | SUFIT | R-AUT | RA-Q05 / IO1.DO26 | Gniazdo na lampki świąteczne w maskownicy J3, włączane sceną przez przekaźnik 16 A |
| `GN92` | G | 11525, -10225, 300 | W | R-AUT | RA-Q05 / — | Podwójne gniazdo jadalni wyśrodkowane pod zestawem KL10 + HA1 (Y -10225, H +300): odkurzacz, laptop, choinka |
| `HA1` | T | 11525, -10380, 1350 | W | R-AUT | RA-Q01 / — | Główny panel Home Assistant 8″ PoE (200 × 125) wpuszczany na płasko na ścianie WC (tapeta Vinylpex Henry) obok klawiszy KL10 (Y -10380, H +1350, przerwa 165 mm); 230 V w puszce jako rezerwa |
| `J1` | L | 8250, -11610, 1650 | N | R-AUT | RA-Q01 / DIM2.O1 (J1) | Płaski klosz Ø 60 z tkaniny nad środkiem stołu; spód 90 cm nad blatem; światło w dół i rozproszone |
| `J2` | L | 5900, -9078, 2660 | SUFIT | R-AUT | RA-Q01 / PWM1.CH1-2 (C) | LED pod noskami 15 stopni (rev2) |
| `J3` | L | 5600, -13190, 2660 | SUFIT | R-AUT | RA-Q03 / PWM1.CH3 (A) | LED w maskownicy karnisza (D1, bez sufitu podwieszanego) nad przeszkleniem HS: świecąca zasłona — brak efektu czarnego lustra |
| `J4a` | L | 7200, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / IO1.DO12 (R-AUT/IO1, ON/OFF) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m — jeden ciąg z Ku4a i Ku4b |
| `J4b` | L | 8700, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / IO1.DO12 (R-AUT/IO1, ON/OFF) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m; między J4a i J4b nawiew 1.10 |
| `J4c` | L | 10200, -10070, 2800 | SUFIT | R-AUT | RA-Q01 / IO1.DO12 (R-AUT/IO1, ON/OFF) | Tuba natynkowa, wys. ok. 120 mm. Oś komunikacji, rytm 1,50 m — 0,32 m za pierwszym stopniem: oświetla wejście na schody |
| `J4d` | L | 11120, -12300, 2800 | SUFIT | R-AUT | RA-Q01 / IO1.DO12 (R-AUT/IO1, ON/OFF) | Tuba natynkowa, wys. ok. 120 mm. Przejście jadalnia–salon: pierwsza w linii lamp salonu, 0,40 m od ściany WC; wolna także przy stole rozłożonym do 340 cm (koniec 10,25) |
| `KL10` | K | 11525, -10070, 1315 | W | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI02 + PWM1.IN1 + PWM2.IN3; k2→IO1.DI01; k3→IO1.DI03; k4→PWM2.IN1 + IO1.DI04; k5→IO1.DI18; k6→IO1.DI19; k7→IO1.DI16; k8→IO1.DI17 | 8 klawiszy na ścianie WC (tapeta Vinylpex Henry) przy zaobleniu R 80 mm obok tabletu HA1, 2 × TP4.01/142 w pionowej ramce TR2 (oś Y -10070, H +1315/+1386 — wspólny środek +1350 z HA1). Światło: k1 J4 (długo: wszystko wył., dwuklik: J2), k2 J1, k3 S1, k4 LED salonu i kominka (S3–S6). Osłony: k5/k6 N5+N6, k7/k8 N7+N8. TS09 pod dolnym klawiszem |
| `KT09` | T | 7240, -13340, 2280 | N | SATEL | — (SATEL) / Z09 | Kontaktron, przeszklenie tarasowe |
| `MW5` | K | 11180, -9490, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / Z89 → INT-IORS → IO1.DI07 + PWM1.IN4 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło schodów J2 |
| `N7` | K | 8750, -13140, 2300 | N | R-AUT | RA-Q06 / IO1.DO21 ZAŁ / DO22 KIER | Żaluzja fasadowa przeszklenie jadalni, 230 V |
| `N8` | K | 5640, -13080, 2300 | E | R-AUT | RA-Q06 / IO1.DO23 ZAŁ / DO24 KIER | Karnisz elektryczny jadalni, napęd nad filarem między półwyspem a oknem, 230 V |
| `PIR04` | T | 11525, -10070, 2350 | W | SATEL | — (SATEL) / Z25 | Czujka ruchu SATEL GREY Plus (podczerwień i mikrofala) na ścianie WC, w osi klawiszy KL10 (Y -10070) i na wysokości klimatyzatora W3 (H +2350): drzwi tarasowe HS, kuchnia |
| `TP04` | H | 10700, -11630, 0 | W | TS09 | — / → TS09 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS09` | H | 11525, -10070, 1315 | W | LS01 | — (24 V z LS) / → LS01 strefa Z2 (sterujący) | Czujnik temperatury NTC w dolnej puszce KL10 (H +1315), za mechanizmem klawisza, niewidoczny (P-333, P-334). Dno i boki puszki izolowane, wylot rury uszczelniony, korekta wskazania po pomiarze; strefy LS01.Z2 i Z3 (1.10 + 1.11) |
| `W19` | G | 6610, -13630, 2500 | N | RG | RG-Q07 / — | Pergola P4 (= PER na E01): puszka IP65 3F |
| `W3` | G | 11540, -10984, 2350 | W | RPral | z AC-W3 / — | Jedn. wewn. klimatyzacji 1.10 na ścianie WC; rury, kabel 4G1,5 i skropliny według IS-K1 |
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

## 4. Wentylacja / Rekuperacja (2 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.10` | Nawiew | 45 | 1 szt. | 9500, -12402 | Jadalnia, 25 cm za wschodnim końcem stołu, 63 cm od karnisza K-O6; sektor od strony okna zaślepiony, żeby nie ruszać zasłony (P-327) |
| `N-1.10b` | Nawiew | 45 | 1 szt. | 7000, -12402 | Jadalnia, 25 cm przed zachodnim końcem stołu, symetrycznie do N-1.10; sektor od strony okna zaślepiony (P-327) |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
