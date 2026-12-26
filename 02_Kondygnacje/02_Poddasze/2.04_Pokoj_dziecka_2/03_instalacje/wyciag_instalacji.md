# 2.04  /  Pokój syna • LEGO i samochody  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL20 przy drzwiach: szyna i witryna. KL19 przy łóżku: szyna i kinkiet KC04, kinkiet ma też wyłącznik na oprawie. PNO04 załącza LN04 na 60 s. P4 z kontaktronem. Gniazda na H 300, nad blatami i łączniki na H 1050.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 14300 | -8600 | 2220 | RP1-Q03 | stałe (czujnik meblowy) | C165 | YDYp 3×1,5 | 13 | Szafa • kontaktron lokalny i zasilacz 30 W |
| P2.04.2 | 15865 | -7900 | 1300 | RP1-Q02 | PWM2.CH1 | C356 | YDYp 3×2,5 (24 V DC) | 16 | LED w witrynie C06, dwa pionowe profile 24 V |
| LN04 | 12315 | -6830 | 300 | RP1-Q03 | IO2.DO02 | C393 | YDYp 3×1,5 | 14 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2] |
| KL19 | 12315 | -6455 | 1050 | — (SELV 24 V z PS24) | k1→IO2.DI02; k2→IO2.DI12 | C168 | U/UTP Cat.6 | 13 | Stacja 2-klaw. przy łóżku: k1 szyna P3, k2 kinkiet KC04 |
| KL20 | 13550 | -8068 | 1050 | — (SELV 24 V z PS24) | k1→IO2.DI03; k2→PWM2.IN2 | C169 | U/UTP Cat.6 | 12 | Stacja 2-klaw. • szyna i akcent |
| PNO04 | 12315 | -7000 | 300 | — (SELV 24 V z PS24) | IO2.DI09 | C392 | U/UTP Cat.6 | 13 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN04 |
| GN39 | 17475 | -6500 | 1050 | RP1-Q07 | — | C166 | YDYp 3×2,5 | 19 | Biurko: 4 × 2P+Z |
| GN40 | 12315 | -6660 | 300 | RP1-Q07 | — | C167 | YDYp 3×2,5 | 13 | Przy łóżku: 2P+Z i 2P+Z z USB-C |
| GN70 | 16430 | -8070 | 300 | RP1-Q07 | — | C407 | YDYp 3×2,5 | 3 | Podwójne przy zabudowie (wschód) |
| GN72 | 16240 | -4619 | 1050 | RP1-Q07 | — | C409 | YDYp 3×2,5 | 6 | Podwójne, ściana północna |
| KC04 | 12315 | -6305 | 1050 | RP1-Q03 | IO2.DO09 | PD2-KC04 | YDYp 3×1,5 | pomiar | Kinkiet do czytania na giętkim ramieniu, 5 W, 2700 K, 350 lm, własny wyłącznik na oprawie |
| TS14 | 13550 | -8068 | 1500 | — (24 V z LS) | → LS03 strefa Z3 (sterujący) | C288 | YTKSY 2×2×0,8 | 12 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z3 (2.04) [rev2] |
| KT16 | 17610 | -7390 | 2130 | — (SATEL) | Z16 | C251 | YTKSY 2×2×0,5 | 28 | Kontaktron O8 • górny profil |
| LAN05 | 17475 | -6250 | 1050 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C213 C214 | U/UTP Cat.6 | 28 | Biurko, dwa niezależne porty. |
| P3a | 13335 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • a |
| P3b | 13881 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • b |
| P3c | 14427 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • c |
| P3d | 14973 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • d |
| P3e | 15519 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • e |
| P3f | 16065 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| P2.04.2 | [15700, -5065, 93] | [15865, -7900, 1300] | LED przeniesiony z cokołu C04 do witryny C06 (P-255). |
| LN04 | [12315, -6810, 250] | [12315, -6830, 300] | Jedna linia H 300 z GN40 i PNO04 (P-255). |
| KL19 | [12315, -6360, 700] | [12315, -6455, 1050] | Obok kinkietu, wspólna oś H 1050 (P-255). |
| PNO04 | [12315, -7030, 200] | [12315, -7000, 300] | Jedna linia H 300 z GN40 i LN04 (P-255). |
| GN39 | [17475, -6030, 920] | [17475, -6500, 1050] | Nad blatem obok ekranu, H 1050 (P-255). |
| GN40 | [12315, -6150, 915] | [12315, -6660, 300] | Tuż za szafką C07, H 300 (P-255). |
| GN70 | [15810, -8070, 300] | [16430, -8070, 300] | Za witryną C06, pod skrzydłem O8 (P-255). |
| GN72 | [16240, -4619, 945] | [16240, -4619, 1050] | Nad blatem C04, H 1050 (P-255). |
| LAN05 | [17475, -6360, 920] | [17475, -6250, 1050] | Obok GN39, H 1050, osobna ramka SELV (P-255). |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| P3a | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3b | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3c | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3d | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3e | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P3f | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.04. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.07 | 150 | 72.9 | 0.6 | 8 | 1.4 | 331 |
| CO03.08 | 150 | 88.8 | 0.6 | 8 | 1.7 | 384 |

Moc całej posadzki z dojściami 718 W, straty pokoju 526 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Nawiew przed C02 skierować wzdłuż sufitu ku wolnej podłodze. C06 i C02 kotwić do ściany, nie do podłogi. Wersja P-110 bez O10c i OKD03 wymaga uzgodnienia z PB. Pozostawienie okna wymaga przywrócenia kontaktronu.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.04 | [14800.0, -6400.0] | [15100, -7580] | 40 | 2 × Ø90 okrągła w poddaszu |
