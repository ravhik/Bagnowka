# 2.07  /  Strych techniczny  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL14 i CZ6 do PG2. Ręczne włączenie ma priorytet na czas serwisu. GN46 dedykowane, nie wyłączać sceną piętra. DET08 do SATEL, HV02 ze sprzętowym STOP wg uzgodnień.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PS24-RP1 | 6900 | -11030 | 1300 | RP1-Q11 | — | PD6-PS | — | — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah |
| ZRZUT-RP1 | 6850 | -11030 | 1450 | — | RG/IO2.DO01 → K-B2 RP1 • także PMS 22 kW st. 7 (praca sieciowa) [rev2] | C190 | YTKSY 2×2×0,8 | 20 | Linia ZRZUT 24 V (fail-safe) RG → RP1: cewka K-B2 + wejście IO2.DI13 |
| UP-RP1 | 6300 | -11030 | 1300 | — | SW-DIN-RP1 → SW-A / SW-B (RSTP); VLAN 10/30 | C189 C437 | U/UTP Cat.6 | 18 | Uplinki switcha DIN RP1 |
| PG2b | 6625 | -11420 | 1735 | RP1-Q03 | IO2.DO06 | C185 | YDYp 3×1,5 | 6 | Oprawa natynkowa na skosie przed RP1 |
| PG2a | 4625 | -11420 | 1735 | RP1-Q03 | IO2.DO06 | C359 | YDYp 3×1,5 | 3 | Oprawa natynkowa przy wejściu, przed centralą |
| PG2c | 8625 | -11420 | 1735 | RP1-Q03 | IO2.DO06 | C360 | YDYp 3×1,5 | 3 | Oprawa natynkowa na skosie przed CO03 |
| KL14 | 5240 | -10797 | 1100 | — (SELV 24 V z PS24) | k1→IO2.DI01 | C141 | U/UTP Cat.6 | 6 | Przycisk 1-klaw.: PG2 |
| CZ6 | 5625 | -11420 | 1735 | — (SELV 24 V z PS24) | Z98 → INT-IORS → IO2.DI08 | C186 | U/UTP Cat.6 | 7 | SATEL AQUA Ring S 24 V • sufitowa Ø97 × 29 → PG2, styk NC do INT-IORS |
| GN47 | 5870 | -10947 | 1050 | RP1-Q04 | — | C192 | YDYp 3×2,5 | 5 | Ładowanie VAC i rezerwa obok bazy. Wspólna trasa C192. |
| GN49 | 7380 | -10947 | 1050 | RP1-Q04 | — | C197 | YDYp 3×2,5 | 5 | Gniazdo serwisowe przy AHU i CO03 |
| GN65 | 5941 | -10947 | 1050 | RP1-Q04 | — | C402 | YDYp 3×2,5 | 5 | Gniazdo serwisowe magazynku (zachód) |
| GN46 | 4050 | -10947 | 1120 | RP1-Q10 | — | C191 | YDYp 3×2,5 | 9 | Rekuperator AHU, gniazdo 2P+Z (B1). RCBO B16 A typ A, bo centrala z nagrzewnicą wstępną bierze 12,7 A (P-244) |
| W18 | 6500 | -11030 | 600 | RP1-Q03 | RP1/IO2.DO07; KL23.k2 | PD6-W18 | — | — | Zasilacz folii PDLC okna O9, w szafie RP1 |
| LS03 | 9180 | -11920 | 900 | RP1-Q12 | RP1/IO2 RS-485 (C431) | C299 | YDYp 3×1,5 | 5 | Zestaw strefowy LS03, moduł NTC tM-TH8, zasilacz 24 V i zaciski, miejsce na listwę 230 mm (P-283) |
| CO03 | 9180 | -11920 | 610 | — | siłowniki ← RP1/IO2.DO17-23 (C299-S) | PD6-CO | — | — | Rozdzielacz 13 obwodów, przepływomierze 0–2,5 l/min, siłowniki NO 24 V na każdej pętli strefy |
| C431 | 9180 | -12050 | 900 | — | RP1/IO2 RS-485 | C431 | U/UTP Cat.6 | 5 | Magistrala RS-485 LS03 ↔ RP1/IO2 |
| HV02 | 3900 | -10947 | 1120 | — | STOP ← SATEL OUT5 (C433); WIETRZENIE ← R-AUT/IO1.DO15 (C483) | C301 C433 C483 | U/UTP Cat.6 | 8 | Rekuperator AHU: wejście STOP (pożar/kominek) + puszka Option Box z wejściem przełącznika (styk bez napięcia, przewód do 30 m); C301 rezerwa pod ComfoConnect PRO (P-280) |
| DET08 | 7625 | -11420 | 1735 | — (SATEL) | Z48 | C439 | YTDY 6×0,5 | 14 | Czujka SATEL TSD-1, tryb ciepło, 4-przewodowa — magazynek / serwis 2.07; uzasadnienie: urządzenia AHU, transformator PDLC i wzmacniacz audio w pomieszczeniu bez stałego pobytu (czujka ciepła — mniej fałszywych alarmów od kurzu) [rev2] • identyfikować przez PD/DET08 |
| GN87 | 5799 | -10947 | 1050 | RP1-Q04 | stałe | C192 | YDYp 3×2,5 | pomiar | Ładowanie VAC i rezerwa obok bazy. Wspólna trasa C192. |
| TS18 | 5240 | -10947 | 1500 | — (24 V z LS) | → LS03 strefa Z7 (sterujący, tylko grzanie) | PD2-TS18 | YTKSY 2×2×0,8 | pomiar | Czujnik temperatury strychu, strefa LS03.Z7 (pętla CO03.14), nastawa 16 °C, chłodzenie zablokowane na stałe |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| PS24-RP1 | [7750, -10997, 1300] | [6900, -11030, 1300] | W szafie RP1, natynkowej w strychu (P-251). Długość kabla do ponownego pomiaru. |
| ZRZUT-RP1 | [8060, -10997, 1400] | [6850, -11030, 1450] | W szafie RP1, natynkowej w strychu (P-251). Długość kabla do ponownego pomiaru. |
| UP-RP1 | [7900, -10997, 1350] | [6300, -11030, 1300] | W szafie RP1, natynkowej w strychu (P-251). Długość kabla do ponownego pomiaru. |
| PG2a | [5210, -11420, 1735] | [4625, -11420, 1735] | W jednej linii na skosie, co 1000 z czujkami, środek na osi szafy RP1 (P-254). |
| PG2c | [8080, -11650, 1603] | [8625, -11420, 1735] | W jednej linii na skosie, co 1000 z czujkami, środek na osi szafy RP1 (P-254). |
| KL14 | [5240, -10947, 1050] | [5240, -10797, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| CZ6 | [5000, -11580, 1643] | [5625, -11420, 1735] | W jednej linii na skosie, co 1000 z czujkami, środek na osi szafy RP1 (P-254). |
| GN47 | [5780, -10947, 1200] | [5870, -10947, 1050] | Ramka potrójna z GN87, GN47 i GN65 między stacją VAC a szafą RP1, oś 5870, H 1050 (P-254). |
| GN49 | [6870, -10947, 850] | [7380, -10947, 1050] | Symetrycznie do ramki po drugiej stronie RP1, H 1050 (P-254). |
| GN65 | [4550, -13035, 782] | [5941, -10947, 1050] | Ramka potrójna z GN87, GN47 i GN65 między stacją VAC a szafą RP1, oś 5870, H 1050 (P-254). |
| W18 | [8850, -10947, 1160] | [6500, -11030, 600] | W szafie RP1, rząd L6, bez osobnej skrzynki na ścianie (P-254). Wersja na szynę DIN do potwierdzenia przy wyborze folii. |
| LS03 | [9180, -11790, 830] | [9180, -11920, 900] | Nad szafką CO03. |
| DET08 | [7000, -11800, 1516] | [7625, -11420, 1735] | W jednej linii na skosie, co 1000 z czujkami, środek na osi szafy RP1 (P-254). Miejsce do potwierdzenia z kartą czujki. |
| GN87 | [5640, -10947, 1050] | [5799, -10947, 1050] | Ramka potrójna z GN87, GN47 i GN65 między stacją VAC a szafą RP1, oś 5870, H 1050 (P-254). |
| TS18 | [5950, -10947, 1500] | [5240, -10947, 1500] | Przy drzwiach, na osi klawisza KL14, z dala od ciepła szafy RP1. Czujnik w puszce pod płaską zaślepką (P-254). |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| PG2b | 600 | 7.5 | 4000 K | ≥ 80 | IP20 |
| PG2a | 600 | 7.5 | 4000 K | ≥ 80 | IP20 |
| PG2c | 600 | 7.5 | 4000 K | ≥ 80 | IP20 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.07. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.14 | 200 | 32.0 | 0.6 | 8 | 0.6 | 306 |

Moc całej posadzki z dojściami 368 W, straty pokoju 205 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Szafa RP1 natynkowa na ścianie SP08 w strychu (P-251), kable wchodzą od góry, trasy IS-15 (P-253), IS-08.

CO03 obsługiwany od strony strychu, IS-08. Centrala, skrzynki i kanały IS-12, serwis i zabudowa IS-14.

Centrala Q600 ERV za drzwiami 800, przed nimi 1 m wolnego. Serwis na IS-14. CO03 w szafce na SP10, magistrala CO tylko w podłodze. Szafa RP1 natynkowa na SP08, kable wchodzą od góry, IS-15. Bez chłodzenia posadzki.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| W-2.07 | [6000.0, -12300.0] | [4136, -12300] | 30 | 1 × Ø90 okrągła w poddaszu |

TS11 steruje strefą Z6 holu (CO03.01), TS18 strefą Z7 strychu (CO03.14) bez chłodzenia (P-246). Strefami steruje RP1/IO2.DO17–23, wolne DO24 (P-283).
