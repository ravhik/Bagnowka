# 2.07  /  Strych techniczny  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL14 i CZ6 do PG2. Ręczne włączenie ma priorytet na czas serwisu. GN46 dedykowane, nie wyłączać sceną piętra. DET08 do SATEL, HV02 ze sprzętowym STOP wg uzgodnień.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PG2b | 6670 | -11420 | 1735 | RP1-Q03 | IO2.DO06 | C185 | YDYp 3×1,5 | 6 | Oprawa magazynku pod skosem (1/3), home-run |
| PG2a | 5250 | -11420 | 1735 | RP1-Q03 | IO2.DO06 | C359 | YDYp 3×1,5 | 3 | Oprawa magazynku (2/3) |
| PG2c | 8020 | -11420 | 1735 | RP1-Q03 | IO2.DO06 | C360 | YDYp 3×1,5 | 3 | Oprawa magazynku (3/3) |
| KL14 | 5240 | -10797 | 1050 | — (SELV 24 V z PS24) | k1→IO2.DI01 | C141 | U/UTP Cat.6 | 6 | Przycisk 1-klaw.: PG2 |
| CZ6 | 4650 | -11580 | 1643 | — (SELV 24 V z PS24) | IO2.DI08 | C186 | U/UTP Cat.6 | 7 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → PG2 |
| GN47 | 5780 | -10947 | 1200 | RP1-Q04 | — | C192 | YDYp 3×2,5 | 5 | Ładowanie VAC i rezerwa obok bazy. Wspólna trasa C192. |
| GN49 | 6870 | -10947 | 850 | RP1-Q04 | — | C197 | YDYp 3×2,5 | 5 | Gniazdo serwisowe przy RP1 / AHU |
| GN65 | 6100 | -10947 | 850 | RP1-Q04 | — | C402 | YDYp 3×2,5 | 5 | Gniazdo serwisowe magazynku (zachód) |
| GN46 | 4050 | -10947 | 1120 | RP1-Q10 | — | C191 | YDYp 3×2,5 | 9 | Rekuperator AHU, gniazdo 2P+Z (B1) |
| W18 | 8850 | -10947 | 1160 | RP1-Q03 | RP1/IO2.DO07; KL23.k3 | C193 | YDYp 3×1,5 | 5 | PDLC • serwis na ścianie północnej |
| PS24-RP1 | 7500 | -11010 | 1050 | RP1-Q11 | — | PD6-PS | — | — | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah |
| ZRZUT-RP1 | 7750 | -11010 | 1100 | — | RG/IO2.DO01 → K-B2 RP1 • także PMS 22 kW st. 7 (praca sieciowa) [rev2] | C190 | YTKSY 2×2×0,8 | 20 | Linia ZRZUT 24 V (fail-safe) RG → RP1: cewka K-B2 + wejście IO2.DI13 |
| LS03 | 9180 | -11790 | 830 | RP1-Q12 | Modbus → GW-RP1 (C431) | C299 | YDYp 3×1,5 | 5 | Listwa strefowa 230/24 V (8 stref, siłowniki NO 24 V) przy rozdzielaczu CO03 |
| CO03 | 9180 | -12090 | 610 | — | siłowniki ← LS03 | PD6-CO | — | — | Rozdzielacz CO podłogówki, siłowniki NO 24 V na każdej pętli strefy |
| C431 | 9180 | -12230 | 560 | — | GW-RP1 | C431 | U/UTP Cat.6 | 5 | Magistrala RS-485 LS03 ↔ GW-RP1 |
| HV02 | 3770 | -11170 | 925 | — | GW-RP1 (RS-485); STOP ← SATEL OUT5 (C433) | C301 C433 | U/UTP Cat.6 | 8 | Rekuperator AHU: Modbus RTU + wejście STOP (pożar/kominek) |
| DET08 | 7300 | -11800 | 1516 | — (SATEL) | Z48 | C439 | YTDY 6×0,5 | 14 | Czujka ciepła klasy A2 4-przewodowa — magazynek / serwis 2.07; uzasadnienie: urządzenia AHU, RP1, transformator PDLC i wzmacniacz audio w pomieszczeniu bez stałego pobytu (czujka ciepła — mniej fałszywych alarmów od kurzu) [rev2] • identyfikować przez PD/DET08 |
| UP-RP1 | 8300 | -11010 | 1050 | — | SW-DIN-RP1 → SW-A / SW-B (RSTP); VLAN 10/30 | C189 C437 | U/UTP Cat.6 | 18 | Uplinki switcha DIN RP1 |
| GN87 | 5640 | -10947 | 1050 | RP1-Q04 | stałe | C192 | YDYp 3×2,5 | pomiar | Ładowanie VAC i rezerwa obok bazy. Wspólna trasa C192. |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| PG2a | [5210, -11420, 1735] | [5250, -11420, 1735] | Korytarz obsługi VAC, odsunięcie od CZ6 i wywiewu. Niski profil na skosie. |
| PG2c | [8080, -11650, 1603] | [8020, -11420, 1735] | Przed RP1, od strony obsługi. Bez cienia od głowy na dole obudowy. |
| KL14 | [5240, -10947, 1050] | [5240, -10797, 1050] | Po stronie klamki od holu. Strefa niska, światło przed wejściem na strych. |
| GN65 | [4550, -13035, 782] | [6100, -10947, 850] | Przeniesione zza regału na dostępne lico między VAC a RP1. |
| DET08 | [7000, -11800, 1516] | [7300, -11800, 1516] | Na skosie poza oświetleniem i wyciągiem, miejsce do potwierdzenia po wyborze czujki. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| PG2b | 600 | 7.5 | 4000 K | ≥ 80 | IP20 |
| PG2a | 600 | 7.5 | 4000 K | ≥ 80 | IP20 |
| PG2c | 600 | 7.5 | 4000 K | ≥ 80 | IP20 |

## Sanitarne PD11

[Arkusze PD11](../../Instalacje_PD11.pdf) · [Bilans i osie](../../Obliczenia_PD11.xlsx). W obszarze instalacji sanitarnych PD11 zastępuje PD10. Warianty urządzeń wymagają uzgodnienia.

| CO03 | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc otwarta W |
| --- | --- | --- | --- | --- | --- | --- |
| 14 | 135 | 41.23 | 0.591 | 8 | 0.76 | 305.5 |

IS-08 obejmuje wariant przeniesienia RP1 do sali i T04 o 120 na wschód. Poz-0.1 bez rur. CO03 obsługiwany z 2.07. Stare położenie RP1 w IE wymaga zmiany po zatwierdzeniu.

### Dane odniesienia PD10 i PW IS sprzed korekty

Wywiew przy wejściu na polu technicznym. Filtry od wschodu. Syfon i spadek kondensatu wymagają uzgodnienia. Dodać nadzór wycieku pod centralą po rezerwacji wejścia. Bez chłodzenia posadzki.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| W-2.07 | [6000.0, -12300.0] | [5700, -11110] | 30 | 1 × Ø90 okrągła w poddaszu |

Parametry odniesienia CO-02. Po zmianie geometrii pól wymagane obliczenia cieplne i hydrauliczne.

| Pętla | Strefa PW | Rodzaj | Rozstaw mm | PW m | PW W | PW l/h | Chłodzenie |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CO03.14 | TS11 | podłoga | 200 | 61.2 | 205 | 23.7 | nie |

TS11 w rev2 jest pomiarowy. Podział CO03.01 i .14 oraz sterowanie LS03 wymagają uzgodnienia, szczególnie wykluczenie .14 z chłodzenia.
