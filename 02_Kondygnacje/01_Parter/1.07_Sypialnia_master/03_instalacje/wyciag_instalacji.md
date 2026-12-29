# Wyciąg instalacji — 1.07 Sypialnia rodziców

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (32 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM04` | T | 17450, -17830, 2600 | N | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, ogród południowy. |
| `DET10` | T | 14920, -13320, 2800 | SUFIT | SATEL | — (SATEL) / Z56 | Czujka dymu SATEL TSD-1, tryb dym, w osi lamp SM1, w połowie między SM1b i SM1c |
| `GN10` | G | 17585, -13737, 650 | W | RPral | RPral-Q11 / — | 2 × 2P+Z + USB-C nad szafką płn., w gładkim polu lameli |
| `GN11` | G | 17585, -17063, 650 | W | RPral | RPral-Q11 / — | 2 × 2P+Z + USB-C nad szafką płd., w gładkim polu lameli |
| `GN12` | G | 13655, -15700, 1250 | E | RPral | RPral-Q12 / — | RTV 3 × 2P+Z na ścianie w wycięciu zabudowy, obok uchwytu (TV, Ambilight DIY) |
| `GN57` | G | 13752, -13895, 300 | E | RPral | RPral-Q11 / — | Podwójne gniazdo, ściana zachodnia sypialni |
| `GN58` | G | 13655, -16500, 300 | E | RPral | RPral-Q11 / — | 2 × 2P+Z w przestrzeni kablowej konsoli (soundbar, ładowarki) |
| `HD01` | T | 13655, -15100, 1250 | E | lokalnie | — / przepust ekran ↔ szafka RTV | przepust w wycięciu zabudowy → przestrzeń za zabudową → konsola (HDMI, zasilanie) |
| `KL6` | K | 17585, -14077, 700 | W | RPral | — (SELV 24 V z PS24) / k1→IO2.DI14; k2→IO2.DI15 + IO3.DI05 + PWM3.IN2 | 2 klawisze nad szafką od strony łóżka: SM2, scena Dobranoc |
| `KL7` | K | 17585, -16723, 700 | W | RPral | — (SELV 24 V z PS24) / k1→IO2.DI16; k2→IO2.DI15 + IO3.DI05 + PWM3.IN2 (k2 równolegle z KL6.k2) | 2 klawisze nad szafką od strony łóżka: SM3, scena Dobranoc |
| `KL8` | K | 14255, -10084, 1100 | S | RPral | — (SELV 24 V z PS24) / k1→IO2.DI07; k2→PWM3.IN1; k3→IO3.DI07; k4→IO3.DI08 | 4 klawisze przy wejściu, w stałej blendzie szafy (strona klamki D-1.07) |
| `KT07` | T | 15340, -17450, 1100 | N | SATEL | — (SATEL) / Z07 | Kontaktron, okno sypialni. |
| `LAN02` | T | 13680, -15000, 300 | E | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | RTV, dwa niezależne porty. |
| `N3` | K | 16260, -17305, 2450 | N | RPral | RPral-Q09 / IO3.DO05 ZAŁ / DO06 KIER | zasilanie żaluzji fasadowej — puszka nad nadprożem przy ościeżu wsch. |
| `N4` | K | 13735, -17225, 2700 | SUFIT | RPral | RPral-Q09 / IO3.DO07 ZAŁ / DO08 KIER | zasilanie napędu karnisza w maskownicy (narożnik zach.) |
| `PIR08` | K | 14797, -12891, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / Z88 → INT-IORS → IO2.DI12 | Czujnik ruchu SATEL AQUA S 24 V na uchwycie, soczewka kurtynowa, pole zwrócone na podłogę: przejście sypialni → SM5. Linia SATEL bez funkcji alarmu |
| `SM10` | L | 13955, -12900, 2760 | SUFIT | RPral | RPral-Q03 / stałe (kontaktrony 24 V) | LED w drążkach szafy (4 profile po ok. 1,1 m) i profil górny, 3000 K; zasilacz 24 V 60 W w górnej blendzie za klapką, kontaktrony skrzydeł |
| `SM1a` | L | 14920, -10850, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | tuba natynkowa 60°, wys. ok. 120 mm • Oś przejścia x 14,92 między szafą (14,37) a ścianą (15,46); poza zasięgiem skrzydeł szafy (14,82); 0,85 m za drzwiami |
| `SM1b` | L | 14920, -12240, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | tuba natynkowa 60°, wys. ok. 120 mm • Oś przejścia; y = oś drzwi do garderoby (−11,83…−12,64) |
| `SM1c` | L | 14920, -14400, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | tuba natynkowa 60°, wys. ok. 120 mm |
| `SM1d` | L | 14920, -16400, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | tuba natynkowa 60°, wys. ok. 120 mm |
| `SM2` | L | 17585, -13907, 1150 | W | RPral | RPral-Q03 / IO2.DO04 | kinkiet przy łóżku płn.: ruchoma głowica do czytania + światło w górę, 2700 K, CRI ≥ 90 |
| `SM3` | L | 17585, -16893, 1150 | W | RPral | RPral-Q03 / IO2.DO05 | kinkiet przy łóżku płd. |
| `SM4` | L | 17605, -17150, 2645 | W | RPral | RPral-Q02 / RPral/PWM3.CH1-2 | LED w maskownicy karnisza od ściany do ściany (ściemniany) |
| `SM5` | L | 14238, -10127, 1100 | S | RPral | RPral-Q03 / IO2.DO06 | LED nocny: cokół szafy SM5a + cokół konsoli SM5c (jedna linia), jeden zasilacz, PIR08 |
| `SM7` | L | 13655, -14300, 700 | E | RPral | RPral-Q02 / RPral/PWM3.CH3 (KL8.k2 dwuklik) | LED halo na obwodzie zabudowy TV, 2700 K, ściemniany; wypust 24 V za zabudową |
| `SM8` | L | 17585, -13554, 1250 | W | RPral | RPral-Q02 / RPral/PWM3.CH4 | LED w wieńcu lameli za łóżkiem (ściana wschodnia), ściemniany |
| `SM9N` | L | 17585, -13907, 400 | W | RPral | RPral-Q03 / stałe 230 V, czujnik w oprawie | Gotowa oprawa pod szafką płn. z własnym czujnikiem ruchu i światła; stałe 230 V z puszki za szafką |
| `SM9S` | L | 17585, -16893, 400 | W | RPral | RPral-Q03 / stałe 230 V, czujnik w oprawie | Gotowa oprawa pod szafką płd. z własnym czujnikiem ruchu i światła; stałe 230 V, przelotowo z SM9N |
| `TH02` | H | 13715, -13620, 600 | E | RPral | — / RPral/IO1 RS-485 | czujnik CO₂/RH/T ukryty od spodu płyty TV PTV (skraj płn. przy szafie, 94 cm od TV, niewidoczny z pokoju) |
| `TS06` | H | 15465, -11050, 1480 | W | LS02 | — (24 V z LS) / → LS02 strefa Z3 (sterujący) | Czujnik temperatury w zlicowanej bezramkowej osłonie szczelinowej w kolorze tynku NCS S 1502-Y50R (dyskretny, w przejściu na murowanej SW15, poza skrzydłem D-1.07); strefa LS02.Z3 |
| `W2` | G | 14860, -10034, 2350 | S | RPral | z AC-W2 / — | Jedn. wewn. klimatyzacji nad D-1.07; rury, kabel 4G1,5 i skropliny według IS-K1 |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.08` | CO02 | podlogowe | 150 mm | 76.0 m | 290 W | TAK | TS06 (LS02.Z3) |
| `CO02.09` | CO02 | podlogowe | 150 mm | 91.7 m | 287 W | TAK | TS06 (LS02.Z3) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały Flat 51 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.07` | Nawiew | 60 | 2 szt. | 14920, -15280 | Między SM1c i SM1d — strumień przed łóżkiem, nie na śpiących |

## 5. Połączenia z terenem i ogrodem — E6 rev. P (3 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `AC-W2` | klimatyzacja | jednostka zewn. na płycie | 18442, -14134 | — | RPral-Q18 | sypialnia, MUZ-AY25VG; na płycie w opasce, bez styku z elewacją (P-322) | — |
| `AC-W3` | klimatyzacja | jednostka zewn. na płycie | 18442, -15360 | — | RPral-Q14 | strefa dzienna, MUZ-AY50VG; na płycie w opasce (P-322) | — |
| `AC-W17` | klimatyzacja | jednostka zewn. na płycie | 18442, -16584 | — | RPral-Q19 | siłownia, MUZ-AY35VG; na płycie w opasce (P-322) | — |
