# Wyciąg instalacji — 1.13 Spiżarnia

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (10 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CZ4` | K | 4945, -8300, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / IO1.DI09 | Czujnik obecności PIR/HF 24 V DC w osi przejścia x=4945 (tuż za drzwiami pivotowymi KB-2) → Sp1, Sp2 |
| `DET03` | T | 4945, -7320, 2800 | SUFIT | SATEL | — (SATEL) / Z30 | Czujka ciepła SATEL Z30 w osi sufitu x=4945 w głębi przy strefie AGD |
| `GN27` | G | 6305, -8100, 460 | W | R-AUT | RA-Q08 / — | Chłodziarka podblatowa PE-1: gniazdo 2P+Z 16 A w sąsiednim module PE-2 (dostęp po wyjęciu szuflady) |
| `GN28` | G | 6305, -7320, 1100 | W | R-AUT | RA-Q26 / — | Ściana wsch. PE-3 nad blatem (2×2P+Z 16 A): AirFryer + rezerwa (dedykowany obwód RA-Q26) |
| `GN29` | G | 3735, -7920, 1180 | E | R-AUT | RA-Q27 / — | Ściana zach. PW-2 za wnęką mikrofalówki (2×2P+Z 16 A, h +1180): mikrofalówka + rezerwa (obwód RA-Q27) |
| `GN83` | G | 6305, -8220, 1100 | W | R-AUT | RA-Q26 / — | Ściana wsch. PE-1/PE-2 nad blatem (2×2P+Z 16 A): robot planetarny + opiekacz/blender (przeniesione spod okna O11!) |
| `KL-Sp` | K | 4640, -8825, 1100 | N | R-AUT | — (SELV 24 V z PS24) / k1→IO1.DI09 (równolegle z CZ4) | Przycisk 1-klawiszowy 24 V przy wejściu (lewa strona otworu, poza strefą skrzydła pivotowego): ręczne zał./wył. Sp1+Sp2 |
| `Sp1` | L | 4945, -7820, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO04 (Sp1) | Oprawa sufitowa liniowa LED 4000 K w osi przejścia x=4945 — równomiernie oświetla oba ciągi PW i PE |
| `Sp2a` | L | 6020, -7920, 1545 | W | R-AUT | RA-Q02 / IO1.DO06 | Profil LED 24 V pod dolną półką wschodnią PE (cała długość blatu 180 cm, 3000–4000 K) |
| `Sp2b` | L | 4150, -7920, 1405 | E | R-AUT | RA-Q02 / IO1.DO06 | Profil LED 24 V w górnej ściance wnęki mikrofalówki PW-2 (ściana zachodnia) |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (0 pętli)
_Brak pętli CO._

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.13` | Wywiew | 50 | 2 szt. | 5700, -7320 | Bezpośrednio nad AirFryerem przy ścianie wsch. PE-3 (propozycja Z-6: 50 m³/h, 2 kanały 51×132 w stropie; okno O11 wolne!) |

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
