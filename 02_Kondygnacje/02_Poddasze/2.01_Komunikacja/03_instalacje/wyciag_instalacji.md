# 2.01  /  Hol i schody  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL15.1 K6 • KL15.2 krótko KN1+KN2, długo kinkiety KC1 i cokół H03.1. PIR06 i PIR07 wieczorem włączają K6 na 40 % na 3 min, w nocy tylko KN1 i KN2, dlatego wschodni koniec holu nie potrzebuje drugiego klawisza. Ręcznie włączone K6 zostaje. Przy awarii PIR pozostaje klawisz.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K6a | 4000 | -9980 | 2500 | RP1-Q01 | IO1.DO01 → DM1.1 | C137 | YDYp 3×1,5 | 9 | Hol • oś K6, punkt 1 z 6 |
| K6b | 5800 | -9980 | 2500 | RP1-Q01 | IO1.DO01 → DM1.1 | C365 | YDYp 3×1,5 | 8 | Hol • oś K6, punkt 2 z 6 |
| K6c | 7600 | -9980 | 2500 | RP1-Q01 | IO1.DO01 → DM1.1 | C138 | YDYp 3×1,5 | 3 | Hol • oś K6, punkt 3 z 6 |
| KN1a | 5193 | -8574 | 300 | RP1-Q01 | IO1.DO02 | C366 | YDYp 3×1,5 | 9 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2] |
| KN1b | 7350 | -10797 | 300 | RP1-Q01 | IO1.DO02 | C368 | YDYp 3×1,5 | 5 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2] |
| KN2a | 11689 | -8574 | 300 | RP1-Q01 | IO1.DO03 | C367 | YDYp 3×1,5 | 10 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2] |
| KN2b | 10090 | -10797 | 300 | RP1-Q01 | IO1.DO03 | C369 | YDYp 3×1,5 | 6 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2] |
| KL15 | 3930 | -8574 | 1050 | — (SELV 24 V z PS24) | k1→IO1.DI01; k2→IO1.DI02 (krótko KN1+KN2, długo KC1) | C142 | U/UTP Cat.6 | 10 | Stacja 2-klaw.: k1 K6, k2 krótko KN1+KN2, długo kinkiety KC1 |
| GN35 | 10250 | -10797 | 300 | RP1-Q04 | — | C143 | YDYp 3×2,5 | 7 | Rezerwa w holu poza siedziskiem • bez robota |
| GN63 | 3850 | -10797 | 300 | RP1-Q04 | — | C400 | YDYp 3×2,5 | 10 | Podwójne gniazdo holu (strona 2.07) |
| GN64 | 3800 | -8574 | 300 | RP1-Q04 | — | C401 | YDYp 3×2,5 | 3 | Podwójne gniazdo holu (strona 2.02) |
| TS11 | 5560 | -10797 | 1500 | — (24 V z LS) | → LS03 strefa Z6 (sterujący) | C429 | YTKSY 2×2×0,8 | 7 | Czujnik temperatury ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z6 (2.01, pętla CO03.01) |
| PIR06 | 5400 | -9310 | 2500 | — (SATEL) | Z27 → INT-ORS • IO1.DI10 | C263 | YTDY 6×0,5 | 13 | Mini PIR alarmowy wpuszczany w sufit. Zachodni odcinek holu. |
| PIR07 | 12000 | -9260 | 2500 | — (SATEL) | Z45 → INT-ORS • IO1.DI11 | C384 | YTDY 6×0,5 | 20 | Mini PIR alarmowy wpuszczany, wschodni odcinek holu. Niezależne wejście SATEL. |
| DET05 | 8500 | -9950 | 2500 | — (SATEL) | Z32 | C268 | YTDY 6×0,5 | 17 | Czujka dymu optyczna, hol piętra, sufit |
| SY02 | 5820 | -10780 | 2105 | — (SATEL) | OUT3 | C295 | YTDY 6×0,5 | 15 | Sygnalizator wewnętrzny. Lokalizacja do uzgodnienia. |
| AP03 | 10300 | -10000 | 2500 | — | SW-A PoE+; VLAN 10/20/30/50 (trunk) | C200 | U/UTP Cat.6 | 18 | Punkt dostępowy Wi-Fi PoE, hol piętra. |
| K6d | 9400 | -9980 | 2500 | RP1-Q01 | IO1.DO01 → DM1.1 | PD2-K6d | YDYp 3×1,5 | pomiar | Hol • oś K6, punkt 4 z 6 |
| K6e | 11200 | -9980 | 2500 | RP1-Q01 | IO1.DO01 → DM1.1 | PD2-K6e | YDYp 3×1,5 | pomiar | Hol • oś K6, punkt 5 z 6 |
| K6f | 13000 | -9980 | 2500 | RP1-Q01 | IO1.DO01 → DM1.1 | PD2-K6f | YDYp 3×1,5 | pomiar | Hol • oś K6, punkt 6 z 6 |
| GN88 | 3800 | -10797 | 600 | RP1-Q04 | stałe | PD2-GN88 | YDYp 3×2,5 | pomiar | 2P+Z z USB-C PD 30 W przy siedzisku |
| KC1a | 3160 | -8900 | 1250 | RP1-Q01 | IO1.DO12 | PD2-KC1a | YDYp 3×1,5 | pomiar | Kinkiet do czytania z ruchomą głowicą 5 W, 2700 K, 350 lm, własny wyłącznik na oprawie, na obudowie pionu, między kanałami |
| KC1b | 3160 | -10797 | 1250 | RP1-Q01 | IO1.DO12 | PD2-KC1b | YDYp 3×1,5 | pomiar | Kinkiet do czytania z ruchomą głowicą 5 W, 2700 K, 350 lm, własny wyłącznik na oprawie, południowy koniec siedziska |
| H03.1 | 3653 | -9848 | 60 | RP1-Q01 | IO1.DO12 | PD2-H031 | YDYp 3×1,5 | pomiar | LED w cokole siedziska 1,9 m, 24 V 4,8 W/m, 2700 K, zasilacz 15 W za rewizją pionu na H 400, świeci razem z KC1 |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| K6a | [4000, -9800, 2500] | [4000, -9980, 2500] | Rytm 1800, nad przejściem, 116 mm przed skosem od SP08. Dostęp z posadzki. |
| K6b | [5800, -9800, 2500] | [5800, -9980, 2500] | Rytm 1800, nad przejściem, 116 mm przed skosem od SP08. Dostęp z posadzki. |
| K6c | [7600, -9800, 2500] | [7600, -9980, 2500] | Rytm 1800, nad przejściem, 116 mm przed skosem od SP08. Dostęp z posadzki. |
| KN1a | [5193, -8593, 300] | [5193, -8574, 300] | Na licu ściany, poza biegiem i balustradą. |
| KN1b | [6704, -10812, 300] | [7350, -10797, 300] | Na wschód od szafy RP1. |
| KN2a | [11689, -8579, 300] | [11689, -8574, 300] | Na licu ściany, poza biegiem i balustradą. |
| GN35 | [10000, -10797, 150] | [10250, -10797, 300] | Sprzątanie przy wschodnim końcu schodów, bez kolizji z cokołem. |
| GN63 | [4080, -10797, 300] | [3850, -10797, 300] | Przed zawiasem D-2.07, poniżej GN88. |
| GN64 | [3600, -8574, 300] | [3800, -8574, 300] | Obok siedziska H03, wtyczka dostępna. |
| TS11 | [6350, -10797, 1500] | [5560, -10797, 1500] | Przy drzwiach strychu, na pełnej ścianie, z dala od wnęki RP1. |
| PIR06 | [5370, -9310, 2500] | [5400, -9310, 2500] | Podejście do schodów od 2.02. Maskować O8 i ruch na niższej kondygnacji. |
| PIR07 | [11600, -9130, 2500] | [12000, -9260, 2500] | Przecina ruch 2.04/05 do schodów. Maskować drzwi łazienki i nie kierować na okna. |
| DET05 | [8140, -9850, 2500] | [8500, -9950, 2500] | Od strony pełnej posadzki, przy górnym holu, między oprawami. Sprawdzić kartę i dym testowy. |
| AP03 | [8680, -9910, 2500] | [10300, -10000, 2500] | Na wschód od pustki schodów, między K6d/e. Dostęp z holu, poza pionem i RP1. Pomiar po zamknięciu drzwi. |
| K6d | [9400, -9800, 2500] | [9400, -9980, 2500] | Rytm 1800, nad przejściem, 116 mm przed skosem od SP08. Dostęp z posadzki. |
| K6e | [11200, -9800, 2500] | [11200, -9980, 2500] | Rytm 1800, nad przejściem, 116 mm przed skosem od SP08. Dostęp z posadzki. |
| K6f | [13000, -9800, 2500] | [13000, -9980, 2500] | Rytm 1800, nad przejściem, 116 mm przed skosem od SP08. Dostęp z posadzki. |
| GN88 | [3830, -10797, 770] | [3800, -10797, 600] | Ładowanie przy siedzisku H03, w zasięgu ręki. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| K6a | 1100 | 13.8 | 3000 K | ≥ 90 | IP20 |
| K6b | 1100 | 13.8 | 3000 K | ≥ 90 | IP20 |
| K6c | 1100 | 13.8 | 3000 K | ≥ 90 | IP20 |
| K6d | 1100 | 13.8 | 3000 K | ≥ 90 | IP20 |
| K6e | 1100 | 13.8 | 3000 K | ≥ 90 | IP20 |
| K6f | 1100 | 13.8 | 3000 K | ≥ 90 | IP20 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.01. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.01 | 150 | 30.2 | 0.6 | 8 | 0.6 | 106 |
| CO03.06 | 150 | 62.9 | 0.6 | 8 | 1.2 | 333 |

Moc całej posadzki z dojściami 505 W, straty pokoju 320 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Szafa RP1 otwiera się w strychu 2.07. W siedzisku H03 i pionie SP12a biegną kanały (IS-13), zabudowa jest stała. AP03 dostępny z pełnej posadzki. Sprawdzić pokrycie przy biurkach i TV przy zamkniętych drzwiach. Bez drugiego AP przed pomiarem. Transfer do 2.03 i 2.07, bez nawiewnika w holu.


TS11 steruje strefą Z6 holu (CO03.01), TS18 strefą Z7 strychu (CO03.14) bez chłodzenia (P-246). Osiem wyjść LS03: zajęte Z1–Z7, wolne Z8.
