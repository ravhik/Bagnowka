# Sterowanie strefy dziennej 1.09–1.11 (P-331, P-332)

> Wygenerowano z `01_Baza_Domu/instalacje/sterowanie_dzienna.yaml` skryptem `sterowanie_dzienna.py`. Nie edytować ręcznie. Do sprawdzenia przez projektanta elektryka z uprawnieniami.

## 1. Osprzęt

Kontakt-Simon Simon 55, przyciski zwierne NO, SELV 24 V DC z PS24. Kolor kaszmir mat, kod /142.

| Punkt | Miejsce | Moduły (ramka pozioma: od lewej, pionowa: od góry) | Ramka | Układ |
|---|---|---|---|---|
| KL10 | 1.10, ściana WC przy wejściu z holu | TS09 (zaślepka ze szczelinami), TP4.01/142, TP4.01/142 | TR3/142 | pozioma |
| KL11 | 1.10, filarek przy oknie HS | TP4.01/142 | TR1/142 | pojedyncza |
| KL24 | 1.09, za sofą, 150 mm od narożnika | TH03 (zaślepka ze szczelinami), TS08 (zaślepka ze szczelinami), TP4.01/142, TP2.01/142 | TR4/142 | pozioma |
| KL25 | 1.11, panel KB-3 przy piekarniku | TP4.01/142, TP4.01/142 | TR2/142 | pionowa |
| KL26 | 1.11, przy drzwiach tarasowych O7 | TP2.01/142 | TR1/142 | pojedyncza |

Do zamówienia:

| Symbol | Sztuk |
|---|---|
| TP2.01/142 | 2 |
| TP4.01/142 | 6 |
| TR1/142 | 2 |
| TR2/142 | 1 |
| TR3/142 | 1 |
| TR4/142 | 1 |

- Pod panelem HA1 nie ma żadnych klawiszy.
- Niedozwolone: TEW4.01 (230 V), łączniki bistabilne.
- Puszka głęboka, min. 60 mm. Złącza: WAGO 221: 1 × 221-415 na przewód wspólny, 221-412 na każdy klawisz; do szybkozłącza odcinek drutu 1,5 mm², ok. 10 cm.
- Podświetlenie klawiszy: brak we wszystkich punktach; przycisk TP4.01 nie ma lampki. KL24 ma w zapasie 5 wolnych żył w C509 (P-332).
- Karta przycisku podaje 10 A i 250 V, a nie podaje najmniejszego prądu styku. Przy wejściach 24 V o prądzie kilku mA zapytać producenta albo zrobić próbę na jednej sztuce przed zakupem reszty.

## 2. Klawisze i adresy w R-AUT

Krótko: do 0,4 s. Długo: od 0,6 s. Dwuklik: dwa krótkie w 0,7 s; krótkie naciśnięcie działa dlatego ok. 0,3 s po puszczeniu.

| Punkt | Klawisz | Położenie | Krótko | Długo | Dwuklik | Wejście | Wyjście |
|---|---|---|---|---|---|---|---|
| KL10 | k1 | lewa góra | J4 komunikacja zał./wył. | WSZYSTKO WYŁ. w 1.09–1.11 | J2 LED stopni zał./wył. (PWM1.CH1–2) | IO1.DI02 + PWM1.IN1 + PWM2.IN3 | DIM3.O1 przez IO1.DO12 |
| KL10 | k2 | lewa dół | J1 lampa nad stołem zał./wył. | ściemnianie J1 | scena Kolacja | IO1.DI01 | DIM2.O1 przez IO1.DO09 |
| KL10 | k3 | prawa góra | S1 stolik zał./wył. | ściemnianie S1 | scena Relaks | IO1.DI03 | DIM1.O1 przez IO1.DO07 |
| KL10 | k4 | prawa dół | S2 przejście zał./wył. | ściemnianie S2 | scena Film; bez HA gasi lampy S1, S2, J1, J4, Ku1, Ku4 | IO1.DI04 | DIM2.O2 przez IO1.DO08 |
| KL10 | k5 | lewa góra | N5 + N6 otwórz, w ruchu stop | N5–N8 otwórz | — | IO1.DI18 | IO1.DO17–20 |
| KL10 | k6 | lewa dół | N5 + N6 zamknij, w ruchu stop | N5–N8 zamknij | — | IO1.DI19 | IO1.DO17–20 |
| KL10 | k7 | prawa góra | N7 + N8 otwórz, w ruchu stop | N5–N8 otwórz | — | IO1.DI16 | IO1.DO21–24 |
| KL10 | k8 | prawa dół | N7 + N8 zamknij, w ruchu stop | N5–N8 zamknij | — | IO1.DI17 | IO1.DO21–24 |
| KL11 | k1 | lewa góra | J1 lampa nad stołem zał./wył. | ściemnianie J1 | scena Kolacja | IO1.DI01 | DIM2.O1 przez IO1.DO09 |
| KL11 | k2 | lewa dół | J3 LED zasłony zał./wył. | ściemnianie J3 | — | PWM1.IN2 | PWM1.CH3 |
| KL11 | k3 | prawa góra | N7 + N8 otwórz, w ruchu stop | N5–N8 otwórz | — | IO1.DI16 | IO1.DO21–24 |
| KL11 | k4 | prawa dół | N7 + N8 zamknij, w ruchu stop | N5–N8 zamknij | — | IO1.DI17 | IO1.DO21–24 |
| KL24 | k1 | lewa góra | S1 stolik zał./wył. | ściemnianie S1 | scena Relaks | IO1.DI03 | DIM1.O1 przez IO1.DO07 |
| KL24 | k2 | lewa dół | S2 przejście zał./wył. | ściemnianie S2 | scena Film; bez HA gasi lampy S1, S2, J1, J4, Ku1, Ku4 | IO1.DI04 | DIM2.O2 przez IO1.DO08 |
| KL24 | k3 | prawa góra | S3 karnisz i S5 kominek zał./wył. | ściemnianie S3 | — | PWM2.IN1 | PWM2.CH1–2, CH5 |
| KL24 | k4 | prawa dół | S4 panel TV zał./wył. | ściemnianie S4 | — | PWM2.IN2 | PWM2.CH3–4 |
| KL24 | k5 | lewy | N5 + N6 otwórz, w ruchu stop | N5–N8 otwórz | — | IO1.DI18 | IO1.DO17–20 |
| KL24 | k6 | prawy | N5 + N6 zamknij, w ruchu stop | N5–N8 zamknij | — | IO1.DI19 | IO1.DO17–20 |
| KL25 | k1 | lewa góra | Gotowanie: Ku1, Ku4, Ku2 zał./wył. | kuchnia wył. (Ku1–Ku6) | — | IO1.DI05 + PWM1.IN3 | IO1.DO01, DO13; PWM1.CH6 |
| KL25 | k2 | lewa dół | Nastrój: Ku6 i Ku3 30 %; J1 60 % przez HA | ściemnianie Ku2 | — | PWM1.IN5 | PWM1.CH4, CH7, CH6 |
| KL25 | k3 | prawa góra | J4 komunikacja zał./wył. | WSZYSTKO WYŁ. w 1.09–1.11 | J2 LED stopni zał./wył. (PWM1.CH1–2) | IO1.DI02 + PWM1.IN1 + PWM2.IN3 | DIM3.O1 przez IO1.DO12 |
| KL25 | k4 | prawa dół | J1 lampa nad stołem zał./wył. | ściemnianie J1 | scena Kolacja | IO1.DI01 | DIM2.O1 przez IO1.DO09 |
| KL25 | k5 | lewa góra | Wietrzenie 30 min | jak krótko | — | IO1.DI14 | IO1.DO15 |
| KL25 | k6 | lewa dół | koniec wietrzenia | jak krótko | — | IO1.DI15 | IO1.DO15 |
| KL25 | k7 | prawa góra | N7 + N8 otwórz, w ruchu stop | N5–N8 otwórz | — | IO1.DI16 | IO1.DO21–24 |
| KL25 | k8 | prawa dół | N7 + N8 zamknij, w ruchu stop | N5–N8 zamknij | — | IO1.DI17 | IO1.DO21–24 |
| KL26 | k1 | lewy | Gotowanie: Ku1, Ku4, Ku2 zał./wył. | kuchnia wył. (Ku1–Ku6) | — | IO1.DI05 + PWM1.IN3 | IO1.DO01, DO13; PWM1.CH6 |
| KL26 | k2 | prawy | kuchnia wył. | taras i ogród: Kolacja albo wył., kuchnia bez zmian | — | IO1.DI06 + PWM1.IN6 | IO1.DO01, DO13; PWM1.CH4, 6, 7 |

- Ten sam klawisz w różnych miejscach działa identycznie, bo jego styki są połączone równolegle na zaciskach w R-AUT.
- Bez Home Assistant i sieci LAN nie działają tylko: sceny Kolacja i Relaks, dołączenie J1 do Nastroju, pełna scena Film oraz długie naciśnięcie KL26.2 (ogród). Wtedy ogród włącza klawisz KL-T na tarasie.
- KL26.2 długo: moduł IO1 wysyła zdarzenie do Home Assistant, a ten naciska przycisk w module RG/IO1. Gdy świeci taras (kinkiety, stół albo pergola), gaśnie taras i ogród. W przeciwnym razie włącza się Kolacja. Drzewa świecące same od zmierzchu nie blokują Kolacji. Program: `rg-io1_ogrod.yaml`.
- KL25, górny moduł, lewa kołyska: Wietrzenie 30 min / koniec (decyzja inwestora 29.12.2026).
- „Wszystko wył.” gasi lampy ściemniane dwoma impulsami na wejściu ściemniacza Shelly. Wymaga to małego skryptu w Shelly (`shelly_wylacz.js`), który działa bez sieci. Sprawdzenie: rozdział 5, punkt 1.
- Linie J4, Gotowanie i KL26.2 wchodzą do kilku modułów. Sprawdzenie: rozdział 5, punkty 2 i 3.

### Blokady osłon

| Działanie | Kiedy | Droga | Poziom |
|---|---|---|---|
| N5 nie zjeżdża | KT08 otwarty albo brak sygnału | Z08 → INT-IORS (kaseta 1.14) → IO1.DI21 | L1 |
| N7 nie zjeżdża | KT09 otwarty albo brak sygnału | Z09 → INT-IORS (kaseta 1.14) → IO1.DI22 | L1 |
| N5 / N7 w trakcie zjazdu: stop | otwarcie skrzydła | jak wyżej | L1 |
| N5 i N7 w górę, zjazd zablokowany | wiatr WS02, 15 min po ustaniu | IO1.DI20 | L1 |
| N7 podnosi się sama | otwarcie HS jadalni przy opuszczonej żaluzji | KT09 → HA → N7 | L2 |
| KT11 (drzwi kuchni O7) | — | Z11, sam alarm. Przy O7 nie ma napędu osłony, więc nie ma czego blokować | — |

Styk kontaktronu nie jest wpięty szeregowo w przekaźnik kierunku: przy otwarciu drzwi w czasie zjazdu odwróciłby napęd bez przerwy 0,3 s. Blokadę robi moduł R-AUT, a brak sygnału traktuje jak otwarte drzwi.

## 3. Położenie i korekty na rzutach

| Punkt | Moduł | X | Y | H |
|---|---|---|---|---|
| KL10 | TS09 (zaślepka ze szczelinami) | 11525 | -10029 | 1100 |
| KL10 | TP4.01/142 | 11525 | -10100 | 1100 |
| KL10 | TP4.01/142 | 11525 | -10171 | 1100 |
| KL11 | TP4.01/142 | 9150 | -13185 | 1100 |
| KL24 | TH03 (zaślepka ze szczelinami) | 9275 | -13513 | 1100 |
| KL24 | TS08 (zaślepka ze szczelinami) | 9275 | -13442 | 1100 |
| KL24 | TP4.01/142 | 9275 | -13371 | 1100 |
| KL24 | TP2.01/142 | 9275 | -13300 | 1100 |
| KL25 | TP4.01/142 | 5790 | -9615 | 1171 |
| KL25 | TP4.01/142 | 5790 | -9615 | 1100 |
| KL26 | TP2.01/142 | 3200 | -13185 | 1100 |

- **IE-1.10, KL10:** ramka 3-krotna, Y od -10216 do -9984. TS09 zostaje na miejscu. Do naroża przy holu (Y −9884) 100 mm, do krawędzi HA1 184 mm w bok.
- **IE-1.10, KL11:** zostaje. Zasłona K-O6 kończy się na X 8960, ramka zaczyna się na X 9105, więc jest 145 mm odstępu. Zmienia się tylko mechanizm.
- **IE-1.09, KL24:** zostaje. Światło bliżej sofy, osłony bliżej jadalni.
- **IE-1.11, KL25:** zostaje na osi X 5790, dochodzi drugi moduł na +1171.
- **IE-1.11, KL26:** miejsce bez zmian, długie naciśnięcie k2 steruje tarasem i ogrodem.

### Wytyczne dla stolarza, panel KB-3

- Panel stały KB-3 180 × 2100, X 5700–5880, zdejmowany od frontu. Oś ramki X 5790, po 45 mm od krawędzi ramki do krawędzi panelu.
- Ramka pionowa TR2/142, 90 × 161: środki puszek +1100 (światło) i +1171 (osłony, wietrzenie). Góra ramki +1216, dół +1055.
- Podwójna puszka meblowa do płyt, rozstaw 71, głębokość 60. Otwory Ø68, mostek 3 mm: wyfrezować jeden otwór podłużny 68 × 139, chyba że karta puszki mówi inaczej.
- Za frontem kanał 87 mm do tylnej ścianki półek P (Y −9615 do −9528). Puszka zajmuje 60, na przewody zostaje 27 minus grubość ścianki.
- Kable C417 i C508 w kanale KB-3 po stronie drzwi spiżarni, X 5710–5780, od stropu do puszki. Zapas 1 m zwinięty nad puszką. Co najmniej 100 mm od korpusu piekarnika KB-4 (X 5880).
- Nie prowadzić kabli przez korpus piekarnika ani za nim. W kanale KB-3 żadnych przewodów 230 V.
- Temperatura w kanale przy pracy piekarnika do 60 °C (typowa granica kabla PVC). Sprawdzić z kartą montażu piekarnika, w razie potrzeby przegroda z wełny mineralnej po stronie KB-4.
- Panel jest stały, bez zawiasów i szuflad. Skrzydło spiżarni kończy się na X 5700 i otwiera do środka. Do otworu puszki zostaje 56 mm.
- Przed frezowaniem próbka panelu z ramką /142 obok frontu F4: odcień kaszmiru frontu i osprzętu może się różnić.

## 4. Bilans wejść i żył

| Punkt | Kabel U/UTP Cat.6 | Klawisze | Styki | Żyły ze wspólną | Wolne żyły |
|---|---|---|---|---|---|
| KL10 | C082 | k1–k4 | 4 | 5 | 3 |
| KL10 | C507 | k5–k8 | 4 | 5 | 3 |
| KL11 | C083 | k1–k4 | 4 | 5 | 3 |
| KL24 | C416 | k1–k4 | 4 | 5 | 3 |
| KL24 | C509 | k5–k6 | 2 | 3 | 5 |
| KL25 | C417 | k1–k4 | 4 | 5 | 3 |
| KL25 | C508 | k5–k8 | 4 | 5 | 3 |
| KL26 | C465 | k1–k2 | 2 | 3 | 5 |

- Klawiszy razem 28, zajętych wejść 20: IO1 12, PWM1 5, PWM2 3.
- Cały moduł IO1: 20 z 32 wejść i 24 z 32 wyjść, tyle samo co przed zmianą. PWM1: 6 z 8 wejść. PWM2: 3 z 8 wejść.
- Nowe kable: C507 (KL10, ok. 18 m), C508 (KL25, ok. 12 m) i C509 (KL24, ok. 24 m). YTKSY nie jest potrzebny.
- TS09, TS08 i TH03 mają własne kable (C428, C074, C285) i nie zajmują żył klawiszy.
- Każdy kabel ma własną żyłę wspólną. Biegunowość ustala się na dostarczonej płytce: rozdział 5, punkt 2. Liczba żył się nie zmienia.
- KT08 zajmuje ósmy, ostatni przekaźnik modułu INT-IORS w kasecie 1.14.

## 5. Lista weryfikacyjna prefabrykacji R-AUT

Uwagi wykonawcze (P-332). Wszystkie cztery punkty muszą mieć wynik, zanim rozdzielnica opuści warsztat. Wpisuje i podpisuje wykonawca.

| Nr | Co sprawdzić | Jak | Wynik prawidłowy | Gdy jest inaczej |
|---|---|---|---|---|
| 1 | Wszystko WYŁ.: wejścia SW w Shelly (DIM1, DIM2, DIM3) | Na stole: tryb wejść „dim”, wgrany shelly_wylacz.js z uruchomieniem przy starcie, wbudowany dwuklik wyłączony. Sprawdzić, które wejście SW steruje którą lampą. Przytrzymać KL10.1 przy S1, S2, J1, J4 zapalonych, zgaszonych i mieszanych, potem powtórzyć po restarcie Shelly i bez sieci LAN. | po każdej próbie cztery lampy zgaszone, żadna się nie zapala | nie montować; poprawić tryb wejścia albo skrypt i powtórzyć próbę |
| 2 | Polaryzacja wspólnego przewodu wejść DI / IN | Z karty i nadruku dostarczonej płytki boneIO 32×10A oraz Dimmer LED odczytać, czy wejście zwiera się do GND, czy do +24 V. Zmierzyć napięcie na otwartym wejściu. Sprawdzić osobno IO1, PWM1 i PWM2. | ta sama biegunowość w trzech modułach; na niej podłączone wszystkie żyły wspólne C082, C083, C416, C417, C465, C507, C508, C509 i opisane na zaciskach | różna biegunowość: linie J4, GOT i KWY przez przekaźnik sprzęgający z punktu 3 |
| 3 | Jeden styk na kilku modułach | Linia J4: IO1.DI02 + PWM1.IN1 + PWM2.IN3. GOT: IO1.DI05 + PWM1.IN3. KWY: IO1.DI06 + PWM1.IN6. Wspólny minus PS24. Naciskać klawisz przy jednym module bez zasilania i patrzeć na stan wejść pozostałych. | każdy moduł widzi naciśnięcie, brak napięcia wstecznego i fałszywych stanów | przekaźnik sprzęgający 24 V z osobnym stykiem na każdy moduł (J4: 3 styki, GOT i KWY po 2) |
| 4 | Najmniejszy prąd styku TP4.01 i TP2.01 | Zapytać Kontakt-Simon o najmniejszy prąd i napięcie styku. Zmierzyć prąd wejścia boneIO przy 24 V. Próba jednej sztuki: 200 naciśnięć z odczytem stanu wejścia. | prąd wejścia nie mniejszy niż podany przez producenta, 200 z 200 naciśnięć odczytane | rezystor dociążający na zacisku wejścia albo inny mechanizm; decyzja przed zakupem reszty |

| Nr | Wynik | Data | Podpis |
|---|---|---|---|
| 1 |  |  |  |
| 2 |  |  |  |
| 3 |  |  |  |
| 4 |  |  |  |
