# 2.02  /  Pokój córki • rysunek  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL17 i KL16 • pierwszy szyna, drugi cokół D04. PNO03 do LN03, bez załączania głównego światła. Lampka przy łóżku niezależna w GN37, lampka kreślarska po stronie przeciwnej do ręki piszącej.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P2 | 5600 | -8220 | 2120 | RP1-Q01 | stałe (czujnik meblowy) | C145 | YDYp 3×1,5 | 10 | Szafa • kontaktron lokalny i zasilacz 30 W |
| P2.02.2 | 4330 | -5135 | 93 | RP1-Q02 | PWM1.CH3 | C355 | YDYp 3×2,5 (24 V DC) | 16 | Akcent w meblu • długość wg PD09 |
| LN03 | 7665 | -6810 | 250 | RP1-Q01 | IO1.DO05 | C391 | YDYp 3×1,5 | 11 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2] |
| KL16 | 7665 | -6400 | 700 | — (SELV 24 V z PS24) | k1→IO1.DI03; k2→PWM1.IN1 | C148 | U/UTP Cat.6 | 9 | Stacja 2-klaw. przy łóżku: k1 P02.1, k2 P2.02.2 |
| KL17 | 5220 | -8304 | 1050 | — (SELV 24 V z PS24) | k1→IO1.DI04; k2→PWM1.IN2 | C149 | U/UTP Cat.6 | 9 | Stacja 2-klaw. • szyna i akcent |
| PNO03 | 7665 | -7030 | 200 | — (SELV 24 V z PS24) | IO1.DI09 | C390 | U/UTP Cat.6 | 11 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN03 |
| GN36 | 2785 | -5380 | 920 | RP1-Q05 | — | C146 | YDYp 3×2,5 | 14 | Biurko: 4 × 2P+Z |
| GN37 | 7665 | -6400 | 930 | RP1-Q05 | — | C147 | YDYp 3×2,5 | 9 | Nocne: 2 × 2P+Z + USB-C PD |
| GN62 | 3790 | -8304 | 300 | RP1-Q05 | — | C399 | YDYp 3×2,5 | 5 | Podwójne przy wejściu |
| GN73 | 5210 | -4619 | 970 | RP1-Q05 | — | C410 | YDYp 3×2,5 | 7 | Podwójne, ściana północna |
| TS12 | 5200 | -8304 | 1500 | — (24 V z LS) | → LS03 strefa Z1 (sterujący) | C287 | YTKSY 2×2×0,8 | 12 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z1 (2.02) [rev2] |
| KT15 | 2670 | -7410 | 2130 | — (SATEL) | Z15 | C250 | YTKSY 2×2×0,5 | 11 | Kontaktron O8 • górny profil |
| LAN04 | 2785 | -6500 | 920 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C211 C212 | U/UTP Cat.6 | 12 | Biurko, dwa niezależne porty. |
| P02.1a | 4005 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • a |
| P02.1b | 4551 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • b |
| P02.1c | 5097 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • c |
| P02.1d | 5643 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • d |
| P02.1e | 6189 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • e |
| P02.1f | 6735 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| KL16 | [7665, -6310, 700] | [7665, -6400, 700] | Nad szafką h450 od strony poduszki, 230 poniżej gniazd. Sterowanie z łóżka. |
| GN36 | [2785, -6040, 920] | [2785, -5380, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |
| GN37 | [7665, -6150, 915] | [7665, -6400, 930] | Oś przy szafce nocnej poza obrysem ramy i poduszek. Oddzielna puszka nad klawiszem. |
| TS12 | [5300, -8304, 1500] | [5200, -8304, 1500] | Obok klamki, 160 przed bokiem szafy. Sprawdzić wpływ otwartych drzwi. |
| LAN04 | [2785, -6360, 920] | [2785, -6500, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| P02.1a | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1b | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1c | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1d | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1e | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1f | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |

## Sanitarne PD11

[Arkusze PD11](../../Instalacje_PD11.pdf) · [Bilans i osie](../../Obliczenia_PD11.xlsx). W obszarze instalacji sanitarnych PD11 zastępuje PD10. Warianty urządzeń wymagają uzgodnienia.

| CO03 | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc otwarta W |
| --- | --- | --- | --- | --- | --- | --- |
| 02 | 130 | 66.08 | 0.588 | 7 | 1.22 | 265.9 |
| 03 | 145 | 66.18 | 0.62 | 7 | 1.28 | 280.3 |

### Dane odniesienia PD10 i PW IS sprzed korekty

Nawiew obok wejścia odsunięty od szafy. Rozdzielić strugę ku O8 i w środek pokoju, poza poduszką i fotelem. GN36 oraz dwa porty LAN04 na dostępnym pasie nad blatem. Zasilacz szafy za rewizją górnego pola.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.02 | [5000.0, -6200.0] | [4900, -7590] | 40 | 2 × Ø90 okrągła w poddaszu |

Parametry odniesienia CO-02. Po zmianie geometrii pól wymagane obliczenia cieplne i hydrauliczne.

| Pętla | Strefa PW | Rodzaj | Rozstaw mm | PW m | PW W | PW l/h | Chłodzenie |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CO03.02 | TS12 | podłoga | 150 | 74.3 | 263 | 30.5 | tak |
| CO03.03 | TS12 | podłoga | 150 | 69.1 | 263 | 30.5 | tak |
