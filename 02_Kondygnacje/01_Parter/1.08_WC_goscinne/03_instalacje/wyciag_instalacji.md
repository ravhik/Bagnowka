# Wyciąg instalacji — 1.08 WC gościnne

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (10 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `GN13` | G | 12205, -11634, 300 | N | RPral | RPral-Q13 / — | Dyskretne gniazdo serwisowe IP44 (Simon 55 Line kaszmir) nisko na gładkim gresie ściany S (h=+30 cm pod relingiem ręcznika AK3 — ZERO gniazd na ryflach!) |
| `GN91` | G | 12050, -10044, 300 | S | RPral | RPral-Q13 / stałe | Rezerwa przy WC IP44 (ściana N obok zabudowy W01, h+300 mm) |
| `KL9` | K | 12320, -10044, 1100 | S | RPral | — (SELV 24 V z PS24) / k1→IO2.DI08; k2→PWM1.IN2 | Stacja 2-klaw. Simon 55 Line kaszmir: k1 Dzień (WC1+WC3+WC2b), k2 Wieczór/Noc LED (WC2a+WC2b) |
| `MW4` | K | 12200, -10420, 2660 | SUFIT | RPral | — (SELV 24 V z PS24) / Z84 → INT-IORS → IO2.DI11 + PWM1.IN4 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło WC dzień i noc; wpuszczany w sufit GK +2,66 m, otwór Ø45 |
| `TP03` | H | 12300, -11030, 0 | N | TS07 | — / → TS07 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS07` | H | 12249, -10044, 1100 | S | LS02 | — (24 V z LS) / → LS02 strefa Z4 (sterujący) | Czujnik temperatury w ramce KL9 za płaską zaślepką ze szczelinami, bez nastawy na miejscu (P-281) — STERUJĄCY strefę LS02.Z4 (1.08, wyłącznie podłogówka CO02.10) |
| `WC1` | L | 13010, -11050, 2660 | SUFIT | RPral | RPral-Q03 / IO2.DO08 | lampa wpuszczana w sufit GK +2,66 m, gł. ≤75 mm • Oś umywalki 13,01; 0,14 m przed krawędzią konsoli 96 cm — umywalka i twarz przy lustrze; nie nad głową na WC |
| `WC2` | L | 12950, -11280, 545 | N | RPral | RPral-Q02 / PWM1.CH3-4 | LED 2700K/3000K 2-strefowy (CH3: WC2a pod lewitującą konsolą 96 cm h+545 IP65 nocny; CH4: WC3 ściemniane obwodowe HALO LED za okrągłym ściętym lustrem Ø112 przy narożniku E, BEZ LED nad Geberitem!), ≤30 W |
| `WC3` | L | 13035, -11600, 1780 | N | RPral | RPral-Q02 / PWM1.CH4 | Designerskie bezramowe lustro okrągłe ścięte Ø 112 cm (R=56 cm, ścięte 16 cm NIE przez środek — prosta krawędź przylega do narożnika ściany E, szer. 96 cm równo z konsolą, +122..+234 cm na malowanej ścianie 2 cm nad płytkami — ZERO chlapania!) z ściemnianym HALO LED 3000K CRI≥95 |
| `ZA03` | T | 13000, -11430, 0 | N | SATEL | — (SATEL) / Z36 | Czujnik zalania, umywalka; sygnał do odcięcia wody. |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `U2` | Umywalka Corian Glacier White (konsola 96 cm, bateria nablatowa stojąca PVD, oś 13010) | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | E5-06 WS-E5-38 + W3 2026-12-25 |
| `WC2` | Miska WC Geberit Acanto rimless (gładka ceramika jak w 1.05) na stelażu Geberit Duofix z AAV | DN110 | TAK / — / — | 1000 | Kolektor K2 | PW IS + E5-06 + W2 2026-12-25 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.10` | CO02 | podlogowe | 100 mm | 29.1 m | 245 W | NIE | TS07 (LS02.Z4) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.08` | Wywiew | 40 | 1 szt. | 12600, -10700 | Wywiew WC gościnnego |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
