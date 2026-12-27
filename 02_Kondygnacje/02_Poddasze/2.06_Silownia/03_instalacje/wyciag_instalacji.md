# 2.06  /  Siłownia i gry  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL23 • Si1a+Si1b, Si2, PDLC. Ciąg Si1a biegnie bez przerw od drzwi przez całą salę; Si1b doświetla strefę ciężarów przy lustrze (razem 12 × GU10, bez Si1c). CZ-PD6 w osi kalenicy. GN43 za bieżnią, GN66 obok ATX.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Si1a | 12830 | -13950 | 2650 | RP1-Q03 | IO2.DO05 | C176 | YDYp 3×1,5 | 12 | SLV 1F • 7 × GU10 7 W • jeden ciąg od drzwi przez całą długość sali (5,40 m) |
| Si1b | 14050 | -14925 | 2650 | RP1-Q03 | IO2.DO05 | C177 | YDYp 3×1,5 | 5 | SLV 1F • 5 × GU10 7 W • równoległy ciąg nad strefą ciężarów przy lustrze (3,45 m) |
| Si2a | 10410 | -13760 | 98 | RP1-Q02 | PWM2.CH2 | C178 | YDYp 3×2,5 (24 V DC) | 13 | Akcent w meblu • długość wg PD09 |
| Si2b | 10570 | -15490 | 122 | RP1-Q02 | PWM2.CH2 | C357 | YDYp 2×2,5 (24 V, mostek) | 3 | Akcent w meblu • długość wg PD09 |
| Si2c | 10410 | -12930 | 98 | RP1-Q02 | PWM2.CH2 | C358 | YDYp 2×2,5 (24 V, mostek) | 10 | Akcent w meblu • długość wg PD09 |
| KL23 | 11700 | -10947 | 1100 | — (SELV 24 V z PS24) | k1→IO2.DI06; k2→PWM2.IN3; k3→IO2.DI07 | C182 | U/UTP Cat.6 | 7 | Stacja 3-klaw.: k1 Si1, k2 Si2, k3 PDLC W18 |
| GN44 | 13350 | -17155 | 1450 | RP1-Q09 | — | C180 | YDYp 3×2,5 | 15 | RTV: 2 × 2P+Z (pierwszy zestaw) |
| GN66 | 15550 | -17155 | 300 | RP1-Q09 | — | C403 | YDYp 3×2,5 | 4 | Siłownia (wschód): 2 × 2P+Z obok ATX T04 |
| GN67 | 10125 | -14085 | 300 | RP1-Q09 | — | C404 | YDYp 3×2,5 | 7 | Podwójne naprzeciw RTV |
| GN68 | 10125 | -15975 | 300 | RP1-Q09 | — | C405 | YDYp 3×2,5 | 5 | Podwójne naprzeciw RTV (południe) |
| GN45 | 11220 | -10947 | 300 | RP1-Q09 | — | C181 | YDYp 3×2,5 | 6 | Baza robota (rezerwa), przy wejściu do siłowni |
| GN43 | 13300 | -17155 | 300 | RP1-Q14 | — | C179 | YDYp 3×2,5 | 15 | Bieżnia: gniazdo 2P+Z 16 A, obwód wydzielony B2 |
| W17 | 14085 | -12832 | 2240 | z AC-Z | — | C183 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | 8 | Split na SP07 nad lustrem. Kierownica wzdłuż przejścia. Rury i skropliny według IS-K2. |
| N9 | 12840 | -17200 | 2070 | RP1-Q03 | RP1/IO2.DO07 → W18 | C184 | — | — | Folia PDLC w glifie O9 (mleczna po wyłączeniu, przezierna po załączeniu) |
| TS16 | 11260 | -10947 | 1500 | — (24 V z LS) | → LS03 strefa Z5 (sterujący) | C411 | YTKSY 2×2×0,8 | 6 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z5 (2.06) [rev2] |
| TH04 | 11390 | -10947 | 1500 | — | GW-RP1 (RS-485) | C286 | U/UTP Cat.6 | 9 | Czujnik CO₂/RH/T (NDIR) Modbus RTU 24 V • identyfikować przez PD/TH04 |
| OKD04 | 16213 | -14579 | 1945 | — (SATEL) | Z20 | C256 | YTKSY 2×2×0,5 | 31 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. |
| LAN07 | 13530 | -17155 | 1450 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C217 C218 | U/UTP Cat.6 | 31 | RTV, dwa niezależne porty. |
| HD03 | 13650 | -17155 | 1450 | — | przepust ekran ↔ wylot pod TV | C219 | Peszel Ø50 z pilotem | 3 | Przepust TV za ekranem T15 |
| AU08 | 13150 | -15850 | 2650 | — | wzmacniacz strefowy AUDIO-2.07 | C234 | OFC 2×1,5 | 11 | Głośnik, strefa 5, lewy. |
| AU09 | 13750 | -15850 | 2650 | — | wzmacniacz strefowy AUDIO-2.07 | C235 | OFC 2×1,5 | 17 | Głośnik, strefa 5, prawy. |
| CZ-PD6 | 13450 | -13150 | 2650 | PS24 • rezerwa | IO2.DI16 | PD2-CZ-PD6 | 24 V do doboru | pomiar | Obecność trening |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| Si1a | [12710, -11920, 2650] | [12830, -13950, 2650] | Jeden ciąg szynowy od drzwi do strefy TV/piłkarzyków (zastępuje Si1a i Si1c). |
| Si1b | [14050, -15000, 2650] | [14050, -14925, 2650] | Doświetlenie wschodniej strefy ciężarów przy lustrze T16; wyrównany końcem z Si1a. |
| KL23 | [11700, -10947, 1050] | [11700, -10947, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN66 | [14440, -17155, 300] | [15550, -17155, 300] | Przesunięte zza korpusu ATX-SRX-650 na wolną ścianę wschodnią obok talerzy T20. |
| GN67 | [10125, -13760, 907] | [10125, -14085, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN68 | [10125, -16280, 800] | [10125, -15975, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN45 | [9425, -11930, 300] | [11220, -10947, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN43 | [13900, -17155, 300] | [13300, -17155, 300] | Za bieżnią T01 pod TV, poza korpusem ATX-SRX-650. |
| TH04 | [11440, -10947, 1500] | [11390, -10947, 1500] | Pomiar przy wejściu, z dala od W17 i okna. Poza obrysem T06 i słupem. |
| HD03 | [13950, -17155, 1450] | [13650, -17155, 1450] | Dopasowane do nowej pozycji TV T15 obok okna O9. |
| AU08 | [13160, -15800, 2650] | [13150, -15850, 2650] | Para przy osi TV, po wewnętrznej stronie szyn. Sprawdzić średnicę i kierunkowość. |
| AU09 | [13740, -15800, 2650] | [13750, -15850, 2650] | Kanał wschodni symetryczny względem kalenicy, wewnątrz Si1b/c. |
| CZ-PD6 | [12835, -13150, 2650] | [13450, -13150, 2650] | Przesunięta na oś kalenicy (600 mm od obu szyn Si1a/Si1b, 750 mm od N-2.06), aby ciąg Si1a biegł nieprzerwanie od drzwi. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| Si1a | 4340 | 49.0 | 3000 K | ≥ 90 | IP20 |
| Si1b | 3100 | 35.0 | 3000 K | ≥ 90 | IP20 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.06. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.11 | 200 | 74.7 | 0.75 | 8 | 1.8 | 479 |
| CO03.12 | 200 | 90.3 | 1.34 | 8 | 7.5 | 467 |
| CO03.13 | 200 | 90.3 | 1.34 | 8 | 7.5 | 163 |

Moc całej posadzki z dojściami 1158 W, straty pokoju 903 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Bez rur, kotew i zwykłej wylewki nad Poz-0.1.

KRYTYCZNE: masa ATX-SRX-650 wynosi 380 kg (z obciążeniem i użytkownikiem ~550–650 kg) — wymaga potwierdzenia nośności stropu i płyty rozdzielczej przez konstruktora przed zakupem! Sprzęt wolnostojący na macie T21 bez kotwienia w podłodze z rurami CO-2.06. W17 nad lustrem T16, serwis od dołu.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.06 | [12500.0, -15200.0] | [13450, -13900] | 60 | 2 × Ø90 okrągła w poddaszu |
