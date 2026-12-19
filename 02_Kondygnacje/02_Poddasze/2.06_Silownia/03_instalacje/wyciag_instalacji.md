# 2.06  /  Siłownia i gry  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL23 • Si1, Si2, PDLC. CZ-PD6 tylko odczyt. Wyłączenie światła ręczne, bez automatycznego wygaszenia w treningu. GN43 osobno dla T01. LAN07 i HD03 obok uchwytu, dostęp po odchyleniu TV.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Si1a | 12710 | -11920 | 2650 | RP1-Q03 | IO2.DO05 | C176 | YDYp 3×1,5 | 12 | SLV 1F • 2 × GU10 7 W |
| Si1b | 14050 | -15000 | 2650 | RP1-Q03 | IO2.DO05 | C177 | YDYp 3×1,5 | 5 | SLV 1F • 6 × GU10 7 W |
| Si2a | 10410 | -13760 | 98 | RP1-Q02 | PWM2.CH2 | C178 | YDYp 3×2,5 (24 V DC) | 13 | Akcent w meblu • długość wg PD09 |
| Si2b | 10570 | -15490 | 122 | RP1-Q02 | PWM2.CH2 | C357 | YDYp 2×2,5 (24 V, mostek) | 3 | Akcent w meblu • długość wg PD09 |
| Si2c | 10410 | -12930 | 98 | RP1-Q02 | PWM2.CH2 | C358 | YDYp 2×2,5 (24 V, mostek) | 10 | Akcent w meblu • długość wg PD09 |
| KL23 | 11700 | -10947 | 1050 | — (SELV 24 V z PS24) | k1→IO2.DI06; k2→PWM2.IN3; k3→IO2.DI07 | C182 | U/UTP Cat.6 | 7 | Stacja 3-klaw.: k1 Si1, k2 Si2, k3 PDLC W18 |
| GN44 | 13350 | -17155 | 1450 | RP1-Q09 | — | C180 | YDYp 3×2,5 | 15 | RTV: 2 × 2P+Z (pierwszy zestaw) |
| GN66 | 14440 | -17155 | 300 | RP1-Q09 | — | C403 | YDYp 3×2,5 | 4 | RTV: 2 × 2P+Z (drugi zestaw) |
| GN67 | 10125 | -13760 | 907 | RP1-Q09 | — | C404 | YDYp 3×2,5 | 7 | Podwójne naprzeciw RTV |
| GN68 | 10125 | -16280 | 800 | RP1-Q09 | — | C405 | YDYp 3×2,5 | 5 | Podwójne naprzeciw RTV (południe) |
| GN45 | 11220 | -10947 | 350 | RP1-Q09 | — | C181 | YDYp 3×2,5 | 6 | Baza robota (rezerwa), przy wejściu do siłowni |
| GN43 | 13780 | -17155 | 300 | RP1-Q14 | — | C179 | YDYp 3×2,5 | 15 | Bieżnia: gniazdo 2P+Z 16 A, obwód wydzielony B2 |
| W17 | 14085 | -12832 | 2240 | z AC-Z | — | C183 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | 8 | Split na SP07 nad lustrem. Kierownica wzdłuż przejścia, uzgodnić AC-Z i skropliny. |
| N9 | 12840 | -17200 | 2070 | RP1-Q03 | RP1/IO2.DO07 → W18 | C184 | — | — | Folia PDLC w glifie O9 (mleczna po wyłączeniu, przezierna po załączeniu) |
| TS16 | 11260 | -10947 | 1500 | — (24 V z LS) | → LS03 strefa Z5 (sterujący) | C411 | YTKSY 2×2×0,8 | 6 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z5 (2.06) [rev2] |
| TH04 | 11390 | -10947 | 1500 | — | GW-RP1 (RS-485) | C286 | U/UTP Cat.6 | 9 | Czujnik CO₂/RH/T (NDIR) Modbus RTU 24 V • identyfikować przez PD/TH04 |
| OKD04 | 16213 | -14579 | 1945 | — (SATEL) | Z20 | C256 | YTKSY 2×2×0,5 | 31 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. |
| LAN07 | 13530 | -17155 | 1450 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C217 C218 | U/UTP Cat.6 | 31 | RTV, dwa niezależne porty. |
| HD03 | 13950 | -17155 | 1450 | — | przepust ekran ↔ szafka RTV | C219 | Peszel Ø50 z pilotem | 3 | Przepust TV do wylotu serwisowego przy GN66 |
| AU08 | 13150 | -15850 | 2650 | — | wzmacniacz strefowy AUDIO-2.07 | C234 | OFC 2×1,5 | 11 | Głośnik, strefa 5, lewy. |
| AU09 | 13750 | -15850 | 2650 | — | wzmacniacz strefowy AUDIO-2.07 | C235 | OFC 2×1,5 | 17 | Głośnik, strefa 5, prawy. |
| Si1c | 12850 | -15500 | 2650 | RP1-Q03 | IO2.DO05 | PD2-Si1c | YDYp 3×1,5 | pomiar | SLV 1F • 4 × GU10 7 W |
| CZ-PD6 | 12835 | -13150 | 2650 | PS24 • rezerwa | IO2.DI16 | PD2-CZ-PD6 | 24 V do doboru | pomiar | Obecność trening |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| GN45 | [9425, -11930, 300] | [11220, -10947, 350] | Na prawo od złożonego stołu, przed wejściem w strefę ćwiczeń. |
| GN43 | [13900, -17155, 300] | [13780, -17155, 300] | Obok bieżni po stronie TV, przewód wzdłuż cokołu poza pasem zejścia. |
| TH04 | [11440, -10947, 1500] | [11390, -10947, 1500] | Pomiar przy wejściu, z dala od W17 i okna. Poza obrysem T06 i słupem. |
| AU08 | [13160, -15800, 2650] | [13150, -15850, 2650] | Para przy osi TV, po wewnętrznej stronie szyn. Sprawdzić średnicę i kierunkowość. |
| AU09 | [13740, -15800, 2650] | [13750, -15850, 2650] | Kanał wschodni symetryczny względem kalenicy, wewnątrz Si1b/c. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| Si1a | 1240 | 14.0 | 3000 K | ≥ 90 | IP20 |
| Si1b | 3720 | 42.0 | 3000 K | ≥ 90 | IP20 |
| Si1c | 2480 | 28.0 | 3000 K | ≥ 90 | IP20 |

## Sanitarne PD11

[Arkusze PD11](../../Instalacje_PD11.pdf) · [Bilans i osie](../../Obliczenia_PD11.xlsx). W obszarze instalacji sanitarnych PD11 zastępuje PD10. Warianty urządzeń wymagają uzgodnienia.

| CO03 | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc otwarta W |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | 135 | 75.79 | 0.721 | 7 | 1.71 | 326.2 |
| 12 | 145 | 91.31 | 0.974 | 7 | 2.78 | 440.6 |
| 13 | 100/135 | 37.57 | 0.534 | 4.5 | 0.63 | 155.3 |

IS-08 obejmuje wariant przeniesienia RP1 do sali i T04 o 120 na wschód. Poz-0.1 bez rur. CO03 obsługiwany z 2.07. Stare położenie RP1 w IE wymaga zmiany po zatwierdzeniu.

### Dane odniesienia PD10 i PW IS sprzed korekty

Nawiew na otwarte pole przed bieżnią, poza osią głowy biegacza. W17 nad lustrem, serwis od dołu, potwierdzić strugę i skropliny. Blokada chłodzenia podłogi od punktu rosy. Bez dodatkowego obwodu wyciągu.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.06 | [12500.0, -15200.0] | [13450, -13900] | 60 | 2 × Ø90 okrągła w poddaszu |

Parametry odniesienia CO-02. Po zmianie geometrii pól wymagane obliczenia cieplne i hydrauliczne.

| Pętla | Strefa PW | Rodzaj | Rozstaw mm | PW m | PW W | PW l/h | Chłodzenie |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CO03.11 | TS16 | podłoga | 150 | 81.3 | 301 | 34.9 | tak |
| CO03.12 | TS16 | podłoga | 150 | 77.7 | 301 | 34.9 | tak |
| CO03.13 | TS16 | podłoga | 150 | 72.4 | 301 | 34.9 | tak |
