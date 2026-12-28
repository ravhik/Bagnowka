# Wyciąg instalacji — 1.02 Komunikacja

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (16 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AP02` | T | 13990, -9210, 2700 | SUFIT | RACK | — / SW-A PoE+; VLAN 10/20/30/50 (trunk) | Punkt dostępowy Wi-Fi PoE na suficie GK +2,70 m korytarza. |
| `DET07` | T | 11820, -9210, 2700 | SUFIT | SATEL | — (SATEL) / Z47 | Czujka dymu optyczna 4-przewodowa z pamięcią alarmu — sufit GK +2,70 m korytarza 1.02; uzasadnienie: droga ewakuacyjna strefy sypialnej parteru (dojście do 1.04, 1.05, 1.07) [rev2] • Czujka SATEL TSD-1, tryb dym |
| `GN2` | G | 12470, -8590, 300 | S | RPral | RPral-Q04 / — | Gniazdo 2P+Z przy drzwiach pralni, strona klamki (odkurzacz) |
| `GN60` | G | 13915, -7900, 300 | E | RPral | RPral-Q04 / — | Gniazdo 2P+Z we wnęce przy drzwiach gabinetu |
| `K4a` | L | 10680, -9210, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | tuba natynkowa 60°, wys. ok. 120 mm • Węzeł: oś wejścia (x 10,68) × oś korytarza (y −9,21 = środek pasa −8,56…−9,86) — wejście, korytarz, schody, jadalnia |
| `K4b` | L | 12490, -9210, 2700 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | oprawa podtynkowa dark-light 60° w suficie GK +2,70 m (gł. ≤75 mm) • Oś korytarza, środek pola między wejściem a strefą podciągu Poz-0.2 |
| `K4c` | L | 14550, -9210, 2700 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | oprawa podtynkowa dark-light 60° w suficie GK +2,70 m (gł. ≤75 mm) • Oś korytarza, środek pola między strefą podciągu Poz-0.2 a ścianą łazienki 1.05 |
| `K4d` | L | 14550, -8100, 2700 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | oprawa podtynkowa dark-light 60° w suficie GK +2,70 m (gł. ≤75 mm) • Wnęka przy drzwiach gabinetu, w linii z K4c |
| `KL27` | K | 11675, -8590, 1100 | S | RPral | — (SELV 24 V z PS24) / IO1.DI15 | Klawisz 1-klaw. przy wejściu od wiatrołapu (15 cm od narożnika E06): krótko K4 zał./wył., przytrzymanie = stałe świecenie do 4 h |
| `KN-P2` | L | 13900, -8219, 300 | E | RPral | RPral-Q01 / IO1.DO04 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2] |
| `MW2` | K | 12980, -9210, 2700 | SUFIT | RPral | — (SELV 24 V z PS24) / Z82 → INT-IORS → IO1.DI17 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34, widzi także osobę bez ruchu: światło korytarza K4 w dzień, KN-P2 w nocy; wpuszczany w sufit GK +2,70 m, otwór Ø45 |
| `PIR02` | T | 14550, -8655, 2700 | SUFIT | SATEL | — (SATEL) / Z23 → INT-IORS → RPral/IO1.DI09 | Czujka ruchu sufitowa SATEL AQUA Ring Ø97 × 29 na suficie GK +2,70 m. Alarm, a przez styk INT-IORS także światło wnęki przy gabinecie |
| `PR2` | T | 14240, -9870, 1100 | N | RPral | — / — (rezerwa) | Rezerwa pod klawisz: puszka z zaślepką i przewód, końce otwarte i opisane w RPral |
| `PR28` | T | 15095, -7640, 1100 | S | RPral | — / — (rezerwa) | Rezerwa pod klawisz przy D-1.04 (15,5 cm od ościeża / 10 cm od opaski): puszka z zaślepką i przewód, końce otwarte i opisane w RPral |
| `SY03` | T | 15150, -9210, 2700 | SUFIT | SATEL | — (SATEL) / OUT3 | Syrena wewnętrzna SATEL SPW-100 schowana nad sufitem GK, pod nią biała płytka perforowana 180 × 180 w licu sufitu na magnesach |
| `TS02` | H | 14240, -9870, 1500 | N | LS02 | — (24 V z LS) / kabel na zaciskach LS02, bez wejścia (P-283) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — POMIAROWY (1.02) [rev2] |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.06` | CO02 | podlogowe | 150 mm | 24.5 m | 17 W | NIE | nastawa ręczna (bez siłownika) |

## 4. Wentylacja / Rekuperacja (0 punktów)
_Brak punktów wentylacyjnych._

## 5. Połączenia z terenem i ogrodem — E6 rev. P (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
