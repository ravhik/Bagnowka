# 2.05  /  Pokój syna • zabawa i nauka  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL22 przy drzwiach i KL21 nad szafką nocną: biała szyna P5. PNO05 do LN05 nocne. Lampka nocna stojąca na M07 zasilana z GN42 (bez kinkietu w ścianie). P6 z kontaktronami 3 drzwi szafy. GN41, LAN06 i GN69 pod blatem M04 na H 300, wszystkie poza szufladami. Wszystkie gniazda H 300, włączniki H 1100.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DET13 | 14900 | -10250 | 2500 | — (SATEL) | Z59 | C494 | YTDY 6×0,5 | 24 | Czujka dymu SATEL TSD-1, tryb dym |
| P6 | 15900 | -8420 | 2110 | RP1-Q03 | stałe (czujnik meblowy) | C171 | YDYp 3×1,5 | 15 | Szafa • kontaktrony trzech drzwi i zasilacz 30 W |
| LN05 | 13655 | -10480 | 300 | RP1-Q03 | IO2.DO04 | C395 | YDYp 3×1,5 | 11 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2] |
| KL21 | 13655 | -10940 | 1100 | — (SELV 24 V z PS24) | k1→IO2.DI04 | C174 | U/UTP Cat.6 | 9 | Przycisk 1-klaw. przy łóżku: P5 |
| KL22 | 13655 | -10100 | 1100 | — (SELV 24 V z PS24) | k1→IO2.DI05 | C175 | U/UTP Cat.6 | 10 | Stacja 1-klaw. • szyna |
| PNO05 | 13655 | -10310 | 300 | — (SELV 24 V z PS24) | Z100 → INT-IORS → IO2.DI10 | C394 | U/UTP Cat.6 | 11 | Czujnik ruchu SATEL AQUA S 24 V nisko przy podłodze, soczewka kurtynowa → LN05. Styk NC do INT-IORS |
| GN41 | 17475 | -11200 | 300 | RP1-Q08 | — | C172 | YDYp 3×2,5 | 14 | Biurko: 4 × 2P+Z |
| GN42 | 13655 | -10650 | 300 | RP1-Q08 | — | C173 | YDYp 3×2,5 | 9 | Nocne: 2 × 2P+Z + USB-C PD |
| GN69 | 17475 | -10430 | 300 | RP1-Q08 | — | C406 | YDYp 3×2,5 | 6 | Rezerwa do ładowania przy północnym końcu blatu. |
| GN71 | 15200 | -8898 | 300 | RP1-Q08 | — | C408 | YDYp 3×2,5 | 7 | Podwójne, ściana północna |
| TS15 | 13655 | -10171 | 1100 | — (24 V z LS) | → LS03 strefa Z4 (sterujący) | C289 | YTKSY 2×2×0,8 | 10 | Czujnik temperatury w ramce włącznika za płaską zaślepką, bez lokalnej nastawy (P-281) — STERUJĄCY strefę LS03.Z4 (2.05) |
| KT17 | 17610 | -9450 | 2130 | — (SATEL) | Z17 | C252 | YTKSY 2×2×0,5 | 28 | Kontaktron O8 • górny profil |
| LAN06 | 17475 | -10960 | 300 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C215 C216 | U/UTP Cat.6 | 28 | Biurko, dwa niezależne porty. |
| P5a | 14035 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • a |
| P5b | 14481 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • b |
| P5c | 14927 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • c |
| P5d | 15373 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • d |
| P5e | 15819 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • e |
| P5f | 16265 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| DET13 | nowy | [14900, -10250, 2500] | Płaska część sufitu, 1,1 m od nawiewu, 0,55 m od szyny (P-291). |
| LN05 | [13655, -10320, 250] | [13655, -10480, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| KL21 | [13655, -11300, 745] | [13655, -10940, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| KL22 | [13655, -10100, 1050] | [13655, -10100, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| PNO05 | [13655, -10120, 200] | [13655, -10310, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN41 | [17475, -10890, 920] | [17475, -11200, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN42 | [13655, -11000, 895] | [13655, -10650, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN69 | [17475, -11610, 920] | [17475, -10430, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| LAN06 | [17475, -11200, 920] | [17475, -10960, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| P5a | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5b | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5c | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5d | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5e | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5f | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.05. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.09 | 150 | 65.9 | 0.6 | 8 | 1.2 | 310 |
| CO03.10 | 150 | 60.7 | 0.6 | 8 | 1.1 | 266 |

Moc całej posadzki z dojściami 579 W, straty pokoju 410 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Nawiew N-2.05 przed M02 skierować ku otwartej strefie, nie na poduszkę. Szafę M02 zamówić po pomiarze wnęki (czoło 15 mm za ościeżem O8); nie kotwić w podłodze. Rewizja słupa Sd-2 dostępna z wolnego boku M06 (luz 50 mm do blatu M04). SP06 jest nośna, bez bruzd pod zestawy.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.05 | [15800.0, -10400.0] | [15100, -9140] | 40 | 2 × Ø90 okrągła w poddaszu |
