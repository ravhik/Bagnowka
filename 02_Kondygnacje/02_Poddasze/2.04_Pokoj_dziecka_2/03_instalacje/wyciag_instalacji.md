# 2.04  /  Pokój syna • konstrukcje  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL20 na czole ściany przy klamce i KL19 przy łóżku • szyna oraz akcent C04. PNO04 steruje LN04. P4 z kontaktronem. Lampa do modeli i komputer w GN39, dwa niezależne tory LAN05.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 14300 | -8600 | 2220 | RP1-Q03 | stałe (czujnik meblowy) | C165 | YDYp 3×1,5 | 13 | Szafa • kontaktron lokalny i zasilacz 30 W |
| P2.04.2 | 15700 | -5065 | 93 | RP1-Q02 | PWM2.CH1 | C356 | YDYp 3×2,5 (24 V DC) | 16 | Akcent w meblu • długość wg PD09 |
| LN04 | 12315 | -6810 | 250 | RP1-Q03 | IO2.DO02 | C393 | YDYp 3×1,5 | 14 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2] |
| KL19 | 12315 | -6400 | 700 | — (SELV 24 V z PS24) | k1→IO2.DI02; k2→PWM2.IN1 | C168 | U/UTP Cat.6 | 13 | Stacja 2-klaw. przy łóżku: k1 P3, k2 P2.04.2 |
| KL20 | 13550 | -8068 | 1050 | — (SELV 24 V z PS24) | k1→IO2.DI03; k2→PWM2.IN2 | C169 | U/UTP Cat.6 | 12 | Stacja 2-klaw. • szyna i akcent |
| PNO04 | 12315 | -7030 | 200 | — (SELV 24 V z PS24) | IO2.DI09 | C392 | U/UTP Cat.6 | 13 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN04 |
| GN39 | 17475 | -6500 | 920 | RP1-Q07 | — | C166 | YDYp 3×2,5 | 19 | Biurko: 4 × 2P+Z |
| GN40 | 12315 | -6400 | 930 | RP1-Q07 | — | C167 | YDYp 3×2,5 | 13 | Nocne: 2 × 2P+Z + USB-C PD |
| GN70 | 15810 | -8070 | 300 | RP1-Q07 | — | C407 | YDYp 3×2,5 | 3 | Podwójne przy zabudowie (wschód) |
| GN72 | 16240 | -4619 | 945 | RP1-Q07 | — | C409 | YDYp 3×2,5 | 6 | Podwójne, ściana północna |
| TS14 | 13550 | -8068 | 1500 | — (24 V z LS) | → LS03 strefa Z3 (sterujący) | C288 | YTKSY 2×2×0,8 | 12 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z3 (2.04) [rev2] |
| KT16 | 17610 | -7390 | 2130 | — (SATEL) | Z16 | C251 | YTKSY 2×2×0,5 | 28 | Kontaktron O8 • górny profil |
| LAN05 | 17475 | -5400 | 920 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C213 C214 | U/UTP Cat.6 | 28 | Biurko, dwa niezależne porty. |
| P3a | 13335 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • a |
| P3b | 13881 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • b |
| P3c | 14427 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • c |
| P3d | 14973 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • d |
| P3e | 15519 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • e |
| P3f | 16065 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| KL19 | [12315, -6360, 700] | [12315, -6400, 700] | Nad szafką h450 od strony poduszki, 230 poniżej gniazd. Sterowanie z łóżka. |
| GN39 | [17475, -6030, 920] | [17475, -6500, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |
| GN40 | [12315, -6150, 915] | [12315, -6400, 930] | Oś przy szafce nocnej poza obrysem ramy i poduszek. Oddzielna puszka nad klawiszem. |
| LAN05 | [17475, -6360, 920] | [17475, -5400, 920] | Obok ekranu 580 mm, dostęp od góry blatu. Osobne ramki SELV i sieciowe. Zachować wolną przestrzeń na wtyki. |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| P3a | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3b | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3c | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3d | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3e | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3f | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |

## Sanitarne PD11

[Arkusze PD11](../../Instalacje_PD11.pdf) · [Bilans i osie](../../Obliczenia_PD11.xlsx). W obszarze instalacji sanitarnych PD11 zastępuje PD10. Warianty urządzeń wymagają uzgodnienia.

| CO03 | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc otwarta W |
| --- | --- | --- | --- | --- | --- | --- |
| 07 | 150 | 70.46 | 0.716 | 7 | 1.58 | 323.7 |
| 08 | 155 | 62.81 | 0.538 | 7 | 1.06 | 243.2 |

### Dane odniesienia PD10 i PW IS sprzed korekty

Nawiew przed C02 skierować wzdłuż sufitu ku wolnej podłodze, poza twarzą przy C03. Wersja P-110 bez O10c i OKD03 wymaga uzgodnienia z PB. Pozostawienie okna wymaga przywrócenia kontaktronu.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.04 | [14800.0, -6400.0] | [15100, -7580] | 40 | 2 × Ø90 okrągła w poddaszu |

Parametry odniesienia CO-02. Po zmianie geometrii pól wymagane obliczenia cieplne i hydrauliczne.

| Pętla | Strefa PW | Rodzaj | Rozstaw mm | PW m | PW W | PW l/h | Chłodzenie |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CO03.07 | TS14 | podłoga | 150 | 81.2 | 263 | 30.6 | tak |
| CO03.08 | TS14 | podłoga | 150 | 77.0 | 263 | 30.6 | tak |
