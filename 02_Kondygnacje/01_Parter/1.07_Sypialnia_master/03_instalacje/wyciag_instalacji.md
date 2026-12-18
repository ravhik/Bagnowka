# Wyciąg instalacji — 1.07 Sypialnia rodziców

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (30 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `CAM04` | T | 17910, -17660, 2800 | SUFIT | RACK | — / SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | Kamera IP PoE, ogród południowy. |
| `GN10` | G | 17620, -14020, 750 | W | RPral | RPral-Q11 / — | Nocne: 2 × 2P+Z + USB-C PD (strona garderoby) |
| `GN11` | G | 17620, -16510, 750 | W | RPral | RPral-Q11 / — | Nocne: 2 × 2P+Z + USB-C PD (strona okna) |
| `GN12` | G | 13680, -15250, 1200 | E | RPral | RPral-Q12 / — | RTV: 3 × 2P+Z (ramka 3×) za ekranem |
| `GN57` | G | 13752, -13895, 300 | E | RPral | RPral-Q11 / — | Podwójne gniazdo, ściana zachodnia sypialni |
| `GN58` | G | 13740, -16841, 300 | E | RPral | RPral-Q11 / — | Podwójne gniazdo, ściana zachodnia sypialni (południe) |
| `HD01` | T | 13710, -15370, 1200 | E | lokalnie | — / przepust ekran ↔ szafka RTV | Przepust HDMI między ekranem a szafką RTV. |
| `KL6` | K | 17620, -13730, 700 | W | RPral | — (SELV 24 V z PS24) / k1→IO2.DI03; k2→IO2.DI04 + IO3.DI05 + PWM2.IN3 | Stacja 2-klaw. przy łóżku (garderoba): k1 SM2, k2 scena Dobranoc |
| `KL7` | K | 17620, -16870, 700 | W | RPral | — (SELV 24 V z PS24) / k1→IO2.DI05; k2→IO2.DI06 + IO3.DI06 + PWM2.IN4 | Stacja 2-klaw. przy łóżku (okno): k1 SM3, k2 scena Dobranoc |
| `KL8` | K | 15150, -10040, 1050 | S | RPral | — (SELV 24 V z PS24) / k1→IO2.DI07; k2→PWM2.IN2; k3→IO3.DI07; k4→IO3.DI08 | Stacja 4-klaw. przy wejściu: k1 SM1, k2 SM4, k3 N3+N4 otwórz, k4 N3+N4 zamknij |
| `KT07` | T | 15340, -17450, 1100 | N | SATEL | — (SATEL) / Z07 | Kontaktron, okno sypialni. |
| `LAN02` | T | 13680, -15000, 300 | E | RACK | — / SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | RTV, dwa niezależne porty. |
| `LN02` | L | 16450, -13480, 250 | S | RPral | RPral-Q03 / IO2.DO07 | nocna dopuszkowa • Ściana płn. strefy łóżka, h 0,25 — nocna droga do garderoby i łazienki |
| `N3` | K | 16180, -17260, 1100 | N | RPral | RPral-Q09 / IO3.DO05 ZAŁ / DO06 KIER | Żaluzja fasadowa okno sypialni, 230 V |
| `N4` | K | 14373, -17256, 1100 | N | RPral | RPral-Q09 / IO3.DO07 ZAŁ / DO08 KIER | Karnisz elektryczny sypialni, 230 V |
| `PIR08` | K | 14797, -12891, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO2.DI12 | PIR kierunkowy (nie-alarmowy) przejścia sypialni 24 V, NO → SM5 |
| `PN2` | G | 15450, -11090, 1450 | W | RPral | RPral-Q03 / — | Tablet PoE 8–10″ w puszce głębokiej (rezerwa 230 V) |
| `PNO02` | K | 15600, -16175, 200 | N | RPral | — (SELV 24 V z PS24) / IO2.DI13 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN02 |
| `SM1a` | L | 14860, -10850, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | downlight 60° • Wspólna oś przejścia i pasa przed łóżkiem x 14,86: środek przejścia front szafy (14,37) – ściana (15,46) = 14,92, środek pasa komoda (14,14) – łóżko (15,46) = 14,80; 0,85 m za drzwiami |
| `SM1b` | L | 14860, -12240, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | downlight 60° • Oś przejścia; y = oś drzwi do garderoby (−11,83…−12,64) |
| `SM1c` | L | 14860, -14280, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | downlight 60° • Pas między komodą TV (14,14) a nogami łóżka (15,46); y = oś łóżka + 1,00 — poza polem widzenia leżącego |
| `SM1d` | L | 14860, -16270, 2800 | SUFIT | RPral | RPral-Q03 / DIM1.O1 (SW1 ← IO2.DO09) | downlight 60° • y = oś łóżka − 1,00; para symetryczna względem osi łóżka i TV; nawiew między SM1c i SM1d |
| `SM2` | L | 17560, -13975, 750 | W | RPral | RPral-Q03 / IO2.DO04 | Kinkiet przy łóżku (strona garderoby) |
| `SM3` | L | 17560, -16490, 750 | W | RPral | RPral-Q03 / IO2.DO05 | Kinkiet przy łóżku (strona okna) |
| `SM4` | L | 13660, -17150, 2660 | SUFIT | RPral | RPral-Q02 / PWM2.CH3-4 | profil LED • LED w maskownicy karnisza nad przeszkleniem płd. (D1), od ściany do ściany — świecąca zasłona |
| `SM5` | L | 14238, -10127, 1100 | S | RPral | RPral-Q03 / IO2.DO06 | Taśma LED nocna w blendzie przypodłogowej, 2700 K, stały poziom; zasilacz 24 V 20 W w zabudowie 1.06 (rewizja) |
| `SM7` | L | 13740, -16090, 1500 | E | RPral | RPral-Q02 / RPral/PWM2.CH6-7 (KL8.k2 dwuklik) | profil LED • Zabudowa TV Ś8 jak w salonie (D2): LED góra + dół, tło do oglądania TV z łóżka |
| `TH02` | H | 14650, -13560, 1500 | W | RPral | — / GW-RPral (RS-485) | Czujnik CO₂/RH/T (NDIR) Modbus RTU 24 V |
| `TS06` | H | 15450, -11510, 1500 | W | LS02 | — (24 V z LS) / → LS02 strefa Z3 (sterujący) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS02.Z3 (1.07 + 1.06) [rev2] |
| `W2` | G | 14596, -10069, 2300 | S | RPral | z AC-Z / — | Jedn. wewn. klimatyzacji (przejście sypialni): puszka + peszel Ø32 do AC-Z (Cu + 4G1,5 + skropliny) |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (2 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.08` | CO02 | podlogowe | 150 mm | 84.7 m | 289 W | TAK | TS06 (LS02.Z3) |
| `CO02.09` | CO02 | podlogowe | 150 mm | 74.7 m | 289 W | TAK | TS06 (LS02.Z3) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `N-1.07` | Nawiew | 60 | 2 szt. | 14860, -15280 | Między SM1c i SM1d — strumień przed łóżkiem, nie na śpiących |

## 5. Połączenia z terenem i ogrodem — E6 rev. H, czeka na akceptację (1 punkt)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `EL1` | oświetlenie | kinkiet ogrodu, grupa EL | 13560, -17900 | 2150 | RG-Q42 | lamele między wyjściem z salonu i z sypialni | KT-10 UWAGA |
