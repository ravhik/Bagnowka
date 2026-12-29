# Wyciąg instalacji — 1.12 Garderoba wejściowa (śluza)

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (6 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CZ3` | K | 8010, -6650, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / Z90 → INT-IORS → IO1.DI08 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło garderoby wejściowej Śl1 |
| `GN26` | G | 9100, -7250, 300 | W | R-AUT | RA-Q28 / — | Gniazdo gospodarcze 230 V 16 A w dolnej szafce pod siedziskiem E12c (suszarka butów / ładowarka odkurzacza) |
| `KL12` | K | 7875, -6120, 1100 | S | RG | — (SELV 24 V z PS24) / k1→IO1.DI01 | Przycisk 1-klawiszowy na ścianie SW02 obok drzwi garażowych D-1.15a (h +1100, poza światłem E13): impuls bramy W11 |
| `KT14` | T | 7750, -5510, 1100 | S | SATEL | — (SATEL) / Z14 | Kontaktron, przejście garaż/dom. |
| `Śl1` | L | 8010, -7090, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO03 | tuba natynkowa 60°, wys. ok. 120 mm • Geometryczny środek pola manewrowego garderoby 1.12 (oś x 8,01; 440 mm od CZ3, 410 mm od wywiewu W-1.12) |
| `Śl2` | L | 7160, -7724, 2100 | N | R-AUT | RA-Q02 / stałe (kontaktron 24 V) | LED 24 V zabudowy garderoby 1.12 (E10a/b, E11, wnęka siedziska E12c); zasilacz 24 V 30 W w górnej blendzie + kontaktrony |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.06` | CO01 | podlogowe | 200 mm | 99.8 m | 341 W | TAK | TS01 (LS01.Z5) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.12` | Wywiew | 20 | 1 szt. | 8010, -7500 | Wywiew śluzy garderobianej — na osi pola manewrowego x=8010 (odstęp 410 mm od Śl1) |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
