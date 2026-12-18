# Wyciąg instalacji — 1.08 WC gościnne

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (10 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `GN13` | G | 13250, -11600, 1100 | N | RPral | RPral-Q13 / — | Gniazdo IP44 przy szafce WC (szczoteczka, golarka) |
| `GN91` | G | 11700, -10150, 500 | E | RPral | RPral-Q13 / stałe | Rezerwa przy WC IP44 (dawniej GN83) |
| `KL9` | K | 12360, -10040, 1050 | S | RPral | — (SELV 24 V z PS24) / k1→IO2.DI08; k2→PWM1.IN2 | Stacja 2-klaw.: k1 WC1, k2 WC2 |
| `MW4` | K | 12200, -10420, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO2.DI11 + PWM1.IN4 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → WC1/WC2 dzień-noc |
| `TP03` | H | 12300, -11030, 0 | N | TS07 | — / → TS07 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS07` | H | 12360, -9740, 1500 | S | LS02 | — (24 V z LS) / → LS02 strefa Z4 (sterujący) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS02.Z4 (1.08) [rev2] |
| `WC1` | L | 13010, -11050, 2800 | SUFIT | RPral | RPral-Q03 / IO2.DO08 | downlight 36° • Oś umywalki (12,58…13,44); 0,13 m przed krawędzią blatu — umywalka i twarz przy lustrze; nie nad głową na WC |
| `WC2` | L | 13270, -11460, 1100 | W | RPral | RPral-Q02 / PWM1.CH3-4 | Taśma LED CCT nocna w zabudowie, ≈1,5 m, ≤25 W |
| `WC3` | L | 12710, -11610, 1500 | N | RPral | RPral-Q03 / IO2.DO08 | LED lustra (pionowe pasy) • Lustro 0,60 m w osi umywalki (13,01): pionowe pasy LED po bokach (h 1,15–1,85) — światło twarzy z obu stron |
| `ZA03` | T | 13000, -11430, 0 | N | SATEL | — (SATEL) / Z36 | Czujnik zalania, umywalka; sygnał do odcięcia wody. |

## 2. Instalacje sanitarne WOD-KAN (2 przyborów)
| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |
|---|---|---|---|---|---|---|
| `U2` | Umywalka podblatowa V&B 51×35 w osi blatu 86 | DN40 | TAK / TAK / TAK | 550 | Kolektor K2 | E5-06 WS-E5-38 |
| `WC2` | Miska WC V&B na stelażu Geberit Duofix z AAV | DN110 | TAK / — / — | 1000 | Kolektor K2 | PW IS + E5-06 |

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.10` | CO02 | podlogowe | 100 mm | 26.6 m | 87 W | NIE | TS07 (LS02.Z4) |
| `CO02.11` | CO02 | scienne | 100 mm | 36.1 m | 159 W | NIE | TS07 (LS02.Z4) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.08` | Wywiew | 40 | 2 szt. | 12600, -10700 | Wywiew WC gościnnego |

## 5. Połączenia z terenem i ogrodem — E6 rev. I, czeka na akceptację (0 punktów)
_Brak przyłączy terenu w tym pomieszczeniu._
