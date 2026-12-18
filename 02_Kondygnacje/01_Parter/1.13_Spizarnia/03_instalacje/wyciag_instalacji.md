# Wyciąg instalacji — 1.13 Spiżarnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (9 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CZ4` | K | 5000, -7850, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / IO1.DI09 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Sp1, Sp2 |
| `DET03` | T | 4400, -7800, 2800 | SUFIT | SATEL | — (SATEL) / Z30 | Czujka ciepła, spiżarnia, sufit |
| `GN27` | G | 6305, -8100, 460 | W | R-AUT | RA-Q08 / — | Mała lodówka: gniazdo za półkami PE-1, dostęp bez odsuwania |
| `GN28` | G | 6305, -7800, 1100 | W | R-AUT | RA-Q26 / — | Spiżarnia, blat wsch. A: AirFryer + rezerwa (2 × 2P+Z) |
| `GN29` | G | 6305, -8250, 1100 | W | R-AUT | RA-Q27 / — | Spiżarnia, blat wsch. B: mikrofalówka + robot planetarny (2 × 2P+Z) |
| `GN83` | G | 4190, -7015, 1100 | S | R-AUT | RA-Q26 / — | Spiżarnia, blat pod oknem: rezerwa na urządzenie (2 × 2P+Z) |
| `Sp1` | L | 5000, -7880, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO04 (Sp1) | oś przejścia spiżarni |
| `Sp2a` | L | 6040, -8800, 1545 | N | R-AUT | RA-Q02 / IO1.DO06 | LED pod najniższą półką wsch. |
| `Sp2b` | L | 4170, -7240, 2045 | S | R-AUT | RA-Q02 / IO1.DO06 | LED pod najniższą półką płn. |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (0 pętli)
_Brak pętli CO._

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.13` | Wywiew | 20 | 1 szt. | 4400, -7250 | Nad AirFryerem (propozycja Z-6: 50 m³/h → wymaga 2 kanałów!) |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
