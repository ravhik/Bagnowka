# Wyciąg instalacji — 1.13 Spiżarnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (11 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CZ4` | K | 4945, -8120, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / Z91 → INT-IORS → IO1.DI09 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło spiżarni Sp1, Sp2 |
| `DET03` | T | 4945, -7320, 2800 | SUFIT | SATEL | — (SATEL) / Z30 | Czujka ciepła SATEL Z30 w osi sufitu x=4945 w głębi przy strefie AGD • Czujka SATEL TSD-1, tryb ciepło |
| `GN27` | G | 6305, -8100, 460 | W | R-AUT | RA-Q08 / — | Chłodziarka podblatowa (róg SE): gniazdo 2P+Z 16 A na ścianie wsch. za otwartą półką podblatową PB-U (dostęp bez odsuwania) |
| `GN28` | G | 6305, -7320, 1100 | W | R-AUT | RA-Q26 / — | Ściana wsch. (róg NE) nad blatem (2×2P+Z 16 A): AirFryer + rezerwa (dedykowany obwód RA-Q26) |
| `GN29` | G | 3735, -7920, 1100 | E | R-AUT | RA-Q27 / — | Ściana zach. nad blatem za mikrofalówką (2×2P+Z 16 A, h +1100): mikrofalówka + rezerwa (obwód RA-Q27) |
| `GN83` | G | 6305, -8180, 1100 | W | R-AUT | RA-Q26 / — | Ściana wsch. nad blatem AGD (2×2P+Z 16 A): opiekacz, blender, robot planetarny (przeniesione spod okna O11!) |
| `KL-Sp` | K | 4750, -8825, 1100 | N | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI09 (równolegle z CZ4) | Przycisk 1-klawiszowy 24 V wewnątrz spiżarni (ściana SW05a, 13,5 cm od otworu D4, biały w kolorze ściany, niewidoczny z kuchni): ręczne zał./wył. Sp1+Sp2 (U/UTP Cat.6 C484, P-234) |
| `Sp1` | L | 4945, -7820, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO04 (Sp1) | Oprawa sufitowa liniowa LED 4000 K w osi przejścia x=4945 — równomiernie oświetla oba ciągi PW i PE |
| `Sp2a` | L | 6005, -7920, 1512 | W | R-AUT | RA-Q02 / 24 V z zasilacza Sp2b (IO1.DO06) | Profil LED 24 V po całej długości pod dolną półką wschodnią PE1 (177 cm, 4000 K); 24 V z zasilacza przy Sp2b |
| `Sp2b` | L | 5020, -7235, 2092 | S | R-AUT | RA-Q02 / IO1.DO06 | Profil LED 24 V po całej szerokości pod półką U nad oknem O11 (185 cm, 4000 K). Zasilacz 24 V 60 W na górnej półce nad oknem zasila Sp2a, Sp2b i Sp2c |
| `Sp2c` | L | 4035, -7920, 1512 | E | R-AUT | RA-Q02 / 24 V z zasilacza Sp2b (IO1.DO06) | Profil LED 24 V po całej długości pod dolną półką zachodnią PW1 (177 cm, 4000 K); 24 V z zasilacza przy Sp2b |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (0 pętli)
_Brak pętli CO._

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.13` | Wywiew | 50 | 2 szt. | 5880, -7380 | Bezpośrednio nad AirFryerem w rogu wsch. NE, przed licem górnych półek (stałe 50 m³/h, 2 kanały Flat 51 nad stropem, P-237; okno O11 wolne) |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
