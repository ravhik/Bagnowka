# Wyciąg instalacji — 1.02 Komunikacja

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (11 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `AP02` | T | 14230, -8960, 2800 | SUFIT | RACK | — / SW-A PoE+; VLAN 10/20/30/50 (trunk) | Punkt dostępowy Wi-Fi PoE, korytarz. |
| `DET07` | T | 11820, -9210, 2800 | SUFIT | SATEL | — (SATEL) / Z47 | Czujka dymu optyczna 4-przewodowa z pamięcią alarmu — korytarz 1.02; uzasadnienie: droga ewakuacyjna strefy sypialnej parteru (dojście do 1.04, 1.05, 1.07) [rev2] |
| `GN2` | G | 11880, -8590, 300 | S | RPral | RPral-Q04 / — | Gniazdo 2P+Z, korytarz (odkurzacz) |
| `GN60` | G | 14019, -8135, 300 | E | RPral | RPral-Q04 / — | Gniazdo 2P+Z przy wyjściu z 1.04 |
| `K4a` | L | 10680, -9210, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | downlight 60° • Węzeł: oś wejścia (x 10,68) × oś korytarza (y −9,21 = środek pasa −8,56…−9,86) — wejście, korytarz, schody, jadalnia |
| `K4b` | L | 13000, -9210, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | downlight 60° • Oś korytarza; x = środek między osiami drzwi WC (12,90) i pralni (13,08) — próg i klamka w świetle |
| `K4c` | L | 15170, -9210, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO02 | downlight 60° • Oś korytarza; x = środek między drzwiami gabinetu (14,48) i sypialni (14,82); 0,9 m od drzwi łazienki 1.05 |
| `KL2` | K | 15080, -9870, 1050 | N | RPral | — (SELV 24 V z PS24) / k1→IO1.DI02; k2→IO1.DI03 | Stacja 2-klaw.: k1 K4, k2 KN-P2 ręcznie |
| `KN-P2` | L | 13900, -8219, 300 | E | RPral | RPral-Q01 / IO1.DO04 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2] |
| `PIR02` | T | 14614, -8922, 2800 | SUFIT | SATEL | — (SATEL) / Z23 | Mini PIR alarmowy wpuszczany w sufit. Pole ruchu w poprzek wyjścia z 1.04. |
| `TS02` | H | 15080, -9570, 1500 | N | LS02 | — (24 V z LS) / → LS02 wejście czujnika niesterującego; jeśli listwa nie obsługuje — GW-RPral (Modbus / 1-Wire) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — POMIAROWY (1.02) [rev2] |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.06` | CO02 | podlogowe | 150 mm | 24.5 m | 17 W | NIE | nastawa ręczna (bez siłownika) |

## 4. Wentylacja / Rekuperacja (0 punktów)
_Brak punktów wentylacyjnych._

## 5. Połączenia z terenem i ogrodem — E6 rev. J, czeka na akceptację (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
