# 2.03  /  Łazienka z sauną  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL18 na zewnątrz • 1 ogólne, 2 lustro i długie W13 z limitem 30 min, 3 pod szafką U3, dwuklik LED nad prysznicem, 4 wnęka nad wanną. MW7 tylko nocne przy AUTO. Panel PN5 i W16 na ścianie holu naprzeciw drzwi. W16 steruje piecem lokalnie.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RH06 | 11100 | -7690 | 2500 | — (24 V DC) | RP1/IO1 RS-485 | C499 | U/UTP Cat.6 | 9 | Czujnik wilgotności i temperatury Modbus RTU przy wywiewie, jak RH05 w 1.05 → wietrzenie po kąpieli |
| ŁP2.03.02 | 11400 | -7060 | 2500 | RP1-Q01 | IO1.DO06 → DM3.1 | C150 | YDYp 3×1,5 | 12 | Oprawa główna łazienki IP44 (1/3), home-run |
| ŁP2.03.03 | 10560 | -7060 | 2500 | RP1-Q01 | IO1.DO06 → DM3.1 | C362 | YDYp 3×1,5 | 3 | Oprawa ogólna łazienki IP44 (2/3) |
| ŁP2.03.01 | 10560 | -7690 | 2500 | RP1-Q01 | IO1.DO06 → DM3.1 | C363 | YDYp 3×1,5 | 5 | Oprawa ogólna łazienki IP44 (3/3) |
| ŁP2.03.04 | 7830 | -6440 | 1550 | RP1-Q01 | IO1.DO07 | C361 | YDYp 4×1,5 | 10 | Światło dookoła lustra A09; zasilacz 24 V 30 W w szafce U3 poniżej, 24 V do lustra w rurze; mata W13 na osobnym wyjściu IO1.DO10 (P-265) |
| ŁP2.03.05 | 8090 | -6300 | 298 | RP1-Q02 | PWM1.CH1-2 | C152 | YDYp 3×2,5 (24 V DC) | 11 | Taśma LED CCT nocna w zabudowie, ≈2 m, ≤30 W, IP65 |
| ŁP2.03.06 | 11245 | -4535 | 1055 | RP1-Q01 | IO1.DO08 | C364 | YDYp 3×1,5 | 11 | LED 24 V we wnęce nad wanną, IP65; zasilacz 30 W w szafce U3 poza strefami (P-265) |
| Sa1 | 8620 | -7650 | 817 | RP1-Q01 | IO1.DO09 | C153 | YDYp 3×1,5 | 7 | LED pod ławką sauny IP67, ≤90 °C; zasilacz 24 V 30 W w szafce U3; w kabinie przewód silikonowy. Jeśli sterownik sauny ma wyjście światła 24 V, użyć jego |
| KL18 | 11200 | -8574 | 1100 | — (SELV 24 V z PS24) | k1→IO1.DI05; k2→IO1.DI06; k3→PWM1.IN3; k4→IO1.DI07 | C160 | U/UTP Cat.6 | 10 | Stacja 4-klaw.: k1 ŁP-main, k2 lustro: krótko LED ŁP2.03.04, długo mata W13 (30 min), k3 krótko ŁP2.03.05, dwuklik LED nad prysznicem ŁP2.03.09, k4 wnęka nad wanną ŁP2.03.06 |
| MW7 | 10050 | -7480 | 2500 | — (SELV 24 V z PS24) | Z97 → INT-IORS → IO1.DI08 + PWM1.IN4 | C154 | U/UTP Cat.6 | 10 | Czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, Ø52,5 × 34 • widzi także osobę bez ruchu • styk NO do INT-IORS, zwarty przez cały czas obecności • w AUTO uruchamia tylko światło pod szafką U3, ręcznie wybranej sceny nie gasi |
| GN38 | 7815 | -5700 | 1070 | RP1-Q06 | — | C155 | YDYp 3×2,5 | 8 | Podwójne IP44 nad blatem, suszarka i prostownica |
| GN61 | 7815 | -5370 | 1070 | RP1-Q06 | — | C398 | YDYp 3×2,5 | 3 | Podwójne IP44, ściana zachodnia łazienki |
| W14 | 12165 | -6185 | 300 | RP1-Q13 | zezwolenie RP1/IO2.DO08 | C161 | YDYp 3×2,5 | 8 | Samo gniazdo IP44 pod ewentualny grzejnik elektryczny do 600 W, bez grzejnika (P-265) |
| W15 | 8040 | -6950 | 400 | RP1-Q21 | zrzut K-ZN1 (w RG-E na RG-Q02) ← RG/IO2.DO07 [rev2] | C162 | 5×4 do sterowania • odcinek pieca wg DTR | 7 | Rezerwa SW60E 6 kW. Zmiana Q21 do weryfikacji WE. |
| W16 | 10700 | -10797 | 1500 | RP1-Q21 | SA-FB → IO2.DI11 | C163 C336 | Peszel Ø32 + przewód producenta | 3 | Sterownik sauny; SA-FB styk pracy → RP1 IO2.DI11 |
| W13 | 7815 | -6440 | 1500 | RP1-Q01 | IO1.DO10 (osobne wyjście) [rev2] | C361 | — | — | Mata antyparowa za lustrem A09, z puszki lustra ŁP2.03.04 |
| TS13 | 12165 | -5540 | 1450 | — (24 V z LS) | → LS03 strefa Z2 (sterujący) | C159 | YTKSY 2×2×0,8 | 9 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z2 (2.03) [rev2] |
| TP06 | 10500 | -6400 | -12 | — | → TS13 wejście FS | PD6-NTC | — | — | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| OKD01 | 8750 | -5313 | 2009 | — (SATEL) | Z18 | C253 | YTKSY 2×2×0,5 | 21 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. |
| OKD02 | 10785 | -5313 | 2009 | — (SATEL) | Z19 | C254 | YTKSY 2×2×0,5 | 23 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. |
| ZA07 | 8150 | -6250 | 0 | — (SATEL) | Z40 | C276 | YTDY 6×0,5 | 18 | Czujnik zalania, szafka umywalkowa; sygnał do odcięcia wody. |
| AU06 | 10110 | -8040 | 2500 | — | wzmacniacz strefowy AUDIO-2.07 | C232 | OFC 2×1,5 | 11 | Głośnik, strefa 4, łazienka. |
| AU07 | 8460 | -7600 | 2020 | — | wzmacniacz strefowy AUDIO-2.07 | C233 | OFC 2×1,5 | 8 | Głośnik, strefa 4, sauna. |
| ŁP2.03.08 | 11640 | -7690 | 2500 | RP1-Q01 | IO1.DO06 → DM3.1 | PD2-ŁP2.03.08 | YDYp 3×1,5 | pomiar | downlight 60° |
| ŁP2.03.09 | 11640 | -8265 | 2450 | RP1-Q02 | PWM1.CH3 | C486 | YDYp 3×2,5 (24 V DC) | 11 | LED nad prysznicem, profil 0,9 m w tynku pod sufitem, 24 V SELV, IP65; zasilacz LZ3 w szafie RP1 (P-284) |
| PN5 | 11000 | -10797 | 1450 | PoE | rezerwa, kabel zakończony w puszce pod zaślepką | PD2-PN5 | U/UTP kat.6 | pomiar | Tylko kabel na przyszły panel, bez zakupu (P-290) |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| RH06 | nowy | [11100, -7690, 2500] | W połowie między lampami, 0,3 m od wywiewu (P-296). |
| KL18 | [11200, -8574, 1050] | [11200, -8574, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| MW7 | [10075, -7240, 2500] | [10050, -7480, 2500] | Nad dojściem, czujnik z maską korytarza. Nie kończyć kąpieli od braku ruchu. |
| GN38 | [7815, -6820, 975] | [7815, -5700, 1070] | Nad blatem, 180 od krawędzi lustra i 240 od misy (P-265). |
| GN61 | [7815, -5470, 1040] | [7815, -5370, 1070] | Nad końcem blatu, ładowanie szczoteczek i golarki (P-265). |
| W16 | [9840, -6950, 1600] | [10700, -10797, 1500] | Na SP09 po suchej stronie, naprzeciw łazienki. Pełna posadzka przed panelem, poza balustradą. Sterowanie piecem wyłącznie lokalnie po oględzinach kabiny. |
| TS13 | [10010, -8304, 1500] | [12165, -5540, 1450] | Ściana wschodnia nad wanną, z dala od sauny i lustra z matą (P-238, P-265). |
| ZA07 | [8150, -6250, 10] | [8150, -6250, 0] | Sonda na posadzce pod syfonem, dostęp po wysunięciu szuflady. |
| AU06 | [10155, -7980, 2500] | [10110, -8040, 2500] | Poza drzwiami sauny i osią głównego światła. |
| PN5 | [9940, -8574, 1450] | [11000, -10797, 1450] | Na SP09 po suchej stronie, naprzeciw łazienki. Pełna posadzka przed panelem, poza balustradą. Sterowanie piecem wyłącznie lokalnie po oględzinach kabiny. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| ŁP2.03.02 | 1200 | 15.0 | 3000 K | ≥ 90 | IP44 |
| ŁP2.03.03 | 1200 | 15.0 | 3000 K | ≥ 90 | IP44 |
| ŁP2.03.01 | 1200 | 15.0 | 3000 K | ≥ 90 | IP44 |
| ŁP2.03.04 | 1320 | 13.2 | 3000 K | ≥ 90 | IP44 |
| ŁP2.03.08 | 800 | 10.0 | 3000 K | ≥ 90 | IP65 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.03. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.04 | 125 | 79.1 | 1.13 | 4 | 4.9 | 356 |
| CO03.05 | 105 | 87.4 | 1.26 | 4 | 6.5 | 419 |

Moc całej posadzki z dojściami 778 W, straty pokoju 616 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Powietrze (P-237): N-SA 25 i W-SA 30 m³/h, łazienka 75 m³/h; tabela podaje wartości PW. Wpust WP3 przy kabinie X 9990, Y −6700, DN50 (P-236). W-SA X 9550, Y −8145, H315. TP06 na X 10480, Y −6660. Bez grzejnika, W14 to samo gniazdo (P-265).

Bez grzejnika, przy W14 zostaje gniazdo. Rewizja 300 × 300 pod gresem nad wanną, X 11900, do KS1. Osobny niski wyciąg kabiny pod ławą. Nie chłodzić posadzki. ZA07 do SATEL, odcięcie wody niezależne od sieci.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| W-2.03 | [10300.0, -6400.0] | [10950, -7410] | 50 | 2 × Ø90 okrągła w poddaszu |
| W-2.03S | [8700.0, -7300.0] | [9550, -8145] | 30 | 1 × Ø90 okrągła w poddaszu |

Wanna W1, WC3, U3 i N2 do KS1. U3, WC3 i podejście wody W1 za ścianką kolankową (P-253, P-265). Zsyp WK-01 Ø300 w osi 11920 / −6760 zgodnej z 1.03. Rozdzielić od rur i przepustów. Nie uruchamiać sauny z HA.
