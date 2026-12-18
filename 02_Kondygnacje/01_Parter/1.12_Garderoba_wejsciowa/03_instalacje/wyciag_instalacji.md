# Wyciąg instalacji — 1.12 Garderoba wejściowa (śluza)

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (6 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CZ3` | K | 8730, -6770, 2800 | SUFIT | R-AUT | — (SELV 24 V z PS24) / IO1.DI08 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Śl1 |
| `GN26` | G | 9310, -8280, 300 | N | R-AUT | RA-Q28 / — | Gniazdo gospodarcze w zabudowie śluzy |
| `KL12` | K | 7950, -6530, 1050 | S | RG | — (SELV 24 V z PS24) / k1→IO1.DI01 | Przycisk 1-klaw.: impuls bramy garażowej W11 |
| `KT14` | T | 7750, -5510, 1100 | S | SATEL | — (SATEL) / Z14 | Kontaktron, przejście garaż/dom. |
| `Śl1` | L | 8120, -6900, 2800 | SUFIT | R-AUT | RA-Q02 / IO1.DO03 | downlight 60° • Oś wolnego pola między szafami (fronty 7,34 / 8,88, środek 8,11); 0,42 m od wywiewu — bez przenoszenia wywiewu |
| `Śl2` | L | 6900, -8080, 1100 | N | R-AUT | RA-Q02 / stałe (kontaktron 24 V) | LED zabudowy śluzy; zasilacz 24 V 30 W w szafie, kontaktron |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.01` | CO02 | podlogowe | 200 mm | 66.5 m | 341 W | TAK | TS01 (LS02.Z5) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.12` | Wywiew | 20 | 1 szt. | 8000, -7300 | Wywiew śluzy garderobianej |

## 5. Połączenia z terenem i ogrodem — E6 rev. I, czeka na akceptację (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
