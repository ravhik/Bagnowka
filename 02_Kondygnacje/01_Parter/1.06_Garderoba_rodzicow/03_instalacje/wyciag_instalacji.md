# Wyciąg instalacji — 1.06 Garderoba rodziców

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (8 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CZ2` | K | 16000, -12284, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / Z86 → INT-IORS → IO2.DI09 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło garderoby |
| `GN55` | G | 16450, -11134, 1200 | S | RPral | RPral-Q13 / — | gniazdo w zabudowie G02 (otwarta, nad szufladami) |
| `GN56` | G | 16450, -13434, 1200 | N | RPral | RPral-Q13 / — | gniazdo (żelazko parowe) na ścianie meblowej w G01 |
| `Ga1` | L | 15910, -11134, 1200 | S | RPral | RPral-Q03 / IO2.DO03 (razem z Ga3a/b, CZ2) | LED pod półkami G02, 3000 K; zasilacz 24 V 100 W na górnej półce G02 zasila G02 i G01; załączany razem z Ga3 czujnikiem CZ2 |
| `Ga2` | L | 15910, -13434, 1200 | N | RPral | RPral-Q03 / 24 V z zasilacza Ga1 (IO2.DO03) | LED pod półkami G01, 24 V z zasilacza Ga1 |
| `Ga3a` | L | 16140, -12230, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO03 | tuba natynkowa 60°, wys. ok. 120 mm • Oś przejścia garderoby (fronty −11,80 / −12,68) = oś drzwi z sypialni; 0,44 m od frontów — światło na fronty i półki; wywiew między oprawami |
| `Ga3b` | L | 17120, -12230, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO03 | tuba natynkowa 60°, wys. ok. 120 mm • Oś przejścia, symetrycznie do wywiewu (0,52 m); przy oknie wsch. |
| `KT06` | T | 17760, -12240, 1100 | W | SATEL | — (SATEL) / Z06 | O8-1.06 jest oknem stałym: akustyczna czujka zbicia szkła SATEL INDIGO na przewodzie kontaktronu |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.07` | CO02 | podlogowe | 150 mm | 52.4 m | 140 W | NIE | TS06 (LS02.Z5) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.06` | Wywiew | 20 | 1 szt. | 16600, -12300 | Wywiew garderoby master |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
