# 2.05  /  Pokój syna • zabawa  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL22 i KL21 • szyna. PNO05 do LN05, P6 lokalnie z drzwi szafy. Gniazda z przesłonami. GN41 nad szufladami i GN69 przy O8, LAN06 pomiędzy nimi. Bez przewodów na dywanie.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P6 | 15900 | -8420 | 2110 | RP1-Q03 | stałe (czujnik meblowy) | C171 | YDYp 3×1,5 | 15 | Szafa • kontaktron lokalny i zasilacz 30 W |
| LN05 | 13655 | -10320 | 250 | RP1-Q03 | IO2.DO04 | C395 | YDYp 3×1,5 | 11 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2] |
| KL21 | 13655 | -10940 | 700 | — (SELV 24 V z PS24) | k1→IO2.DI04 | C174 | U/UTP Cat.6 | 9 | Przycisk 1-klaw. przy łóżku: P5 |
| KL22 | 13655 | -10100 | 1050 | — (SELV 24 V z PS24) | k1→IO2.DI05 | C175 | U/UTP Cat.6 | 10 | Stacja 1-klaw. • szyna |
| PNO05 | 13655 | -10120 | 200 | — (SELV 24 V z PS24) | IO2.DI10 | C394 | U/UTP Cat.6 | 11 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN05 |
| GN41 | 17475 | -11620 | 920 | RP1-Q08 | — | C172 | YDYp 3×2,5 | 14 | Biurko: 4 × 2P+Z |
| GN42 | 13655 | -10940 | 930 | RP1-Q08 | — | C173 | YDYp 3×2,5 | 9 | Nocne: 2 × 2P+Z + USB-C PD |
| GN69 | 17475 | -10430 | 920 | RP1-Q08 | — | C406 | YDYp 3×2,5 | 6 | Rezerwa do ładowania przy północnym końcu blatu. |
| GN71 | 15200 | -8898 | 300 | RP1-Q08 | — | C408 | YDYp 3×2,5 | 7 | Podwójne, ściana północna |
| TS15 | 13655 | -10250 | 1500 | — (24 V z LS) | → LS03 strefa Z4 (sterujący) | C289 | YTKSY 2×2×0,8 | 10 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z4 (2.05) [rev2] |
| KT17 | 17610 | -9450 | 2130 | — (SATEL) | Z17 | C252 | YTKSY 2×2×0,5 | 28 | Kontaktron O8 • górny profil |
| LAN06 | 17475 | -11390 | 920 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C215 C216 | U/UTP Cat.6 | 28 | Biurko, dwa niezależne porty. |
| P5a | 14035 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • a |
| P5b | 14481 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • b |
| P5c | 14927 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • c |
| P5d | 15373 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • d |
| P5e | 15819 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • e |
| P5f | 16265 | -9700 | 2500 | RP1-Q03 | IO2.DO03 → DM2.2 | C170 | YDYp 3×1,5 | 14 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| KL21 | [13655, -11300, 745] | [13655, -10940, 700] | Nad szafką h450 od strony poduszki, 230 poniżej gniazd. Sterowanie z łóżka. |
| GN41 | [17475, -10890, 920] | [17475, -11620, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |
| GN42 | [13655, -11000, 895] | [13655, -10940, 930] | Oś przy szafce nocnej poza obrysem ramy i poduszek. Oddzielna puszka nad klawiszem. |
| GN69 | [17475, -11610, 920] | [17475, -10430, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |
| LAN06 | [17475, -11200, 920] | [17475, -11390, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| P5a | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5b | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5c | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5d | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5e | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P5f | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |

## Sanitarne PD11

[Arkusze PD11](../../Instalacje_PD11.pdf) · [Bilans i osie](../../Obliczenia_PD11.xlsx). W obszarze instalacji sanitarnych PD11 zastępuje PD10. Warianty urządzeń wymagają uzgodnienia.

| CO03 | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc otwarta W |
| --- | --- | --- | --- | --- | --- | --- |
| 09 | 140 | 60.1 | 0.562 | 7 | 1.06 | 254.2 |
| 10 | 155 | 42.66 | 0.525 | 5 | 0.7 | 169.5 |

### Dane odniesienia PD10 i PW IS sprzed korekty

Nawiew obok M02, na poziomym pasie po stronie O8. Kierunek do otwartej strefy, nie w stronę poduszki. Czujnik TS15 oddzielony wysokością od przycisku. SP06 jest nośna, bez bruzd pod zestawy.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.05 | [15800.0, -10400.0] | [15100, -9140] | 40 | 2 × Ø90 okrągła w poddaszu |

Parametry odniesienia CO-02. Po zmianie geometrii pól wymagane obliczenia cieplne i hydrauliczne.

| Pętla | Strefa PW | Rodzaj | Rozstaw mm | PW m | PW W | PW l/h | Chłodzenie |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CO03.09 | TS15 | podłoga | 150 | 63.2 | 205 | 23.8 | tak |
| CO03.10 | TS15 | podłoga | 150 | 59.9 | 205 | 23.8 | tak |
