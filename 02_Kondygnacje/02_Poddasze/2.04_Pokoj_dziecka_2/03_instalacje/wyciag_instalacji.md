# 2.04  /  Pokój syna • LEGO i samochody  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL20 przy drzwiach i KL19 przy łóżku: szyna i witryna. Lampka nocna stoi na szafce, włącznik na przewodzie, zasilanie z GN40. P4 z kontaktronem w szafie. Wszystkie gniazda H 300, włączniki H 1100.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 14300 | -8600 | 2220 | RP1-Q03 | stałe (czujnik meblowy) | C165 | YDYp 3×1,5 | 13 | Szafa • kontaktron lokalny i zasilacz 30 W |
| P2.04.2 | 15025 | -5060 | 1100 | RP1-Q02 | PWM2.CH1 | C356 | YDYp 3×2,5 (24 V DC) | 16 | Listwa LED pod wieńcem witryny C06, 24 V, przewód za witryną |
| KL19 | 12315 | -6380 | 1100 | — (SELV 24 V z PS24) | k1→IO2.DI02; k2→PWM2.IN1 | C168 | U/UTP Cat.6 | 13 | Stacja 2-klaw. przy łóżku: k1 szyna P3, k2 witryna |
| KL20 | 13550 | -8068 | 1100 | — (SELV 24 V z PS24) | k1→IO2.DI03; k2→PWM2.IN2 | C169 | U/UTP Cat.6 | 12 | Stacja 2-klaw. • szyna i witryna |
| GN39 | 17475 | -6500 | 300 | RP1-Q07 | — | C166 | YDYp 3×2,5 | 19 | Biurko: 4 × 2P+Z pod blatem, listwa z USB-C na blacie przez przepust Ø80 |
| GN40 | 12315 | -6660 | 300 | RP1-Q07 | — | C167 | YDYp 3×2,5 | 13 | Przy łóżku: 2P+Z i 2P+Z z USB-C |
| GN70 | 16000 | -8070 | 300 | RP1-Q07 | — | C407 | YDYp 3×2,5 | 3 | Podwójne przy zabudowie (wschód) |
| TS14 | 13550 | -8068 | 1500 | — (24 V z LS) | → LS03 strefa Z3 (sterujący) | C288 | YTKSY 2×2×0,8 | 12 | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS03.Z3 (2.04) [rev2] |
| KT16 | 17610 | -7390 | 2130 | — (SATEL) | Z16 | C251 | YTKSY 2×2×0,5 | 28 | Kontaktron O8 • górny profil |
| LAN05 | 17475 | -6250 | 300 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C213 C214 | U/UTP Cat.6 | 28 | Biurko, dwa niezależne porty. |
| P3a | 13335 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • a |
| P3b | 13881 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • b |
| P3c | 14427 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • c |
| P3d | 14973 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • d |
| P3e | 15519 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • e |
| P3f | 16065 | -7090 | 2500 | RP1-Q03 | IO2.DO01 → DM2.1 | C164 | YDYp 3×1,5 | 15 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| P2.04.2 | [15700, -5065, 93] | [15025, -5060, 1100] | LED w witrynie C06 między łóżkiem a biurkiem (P-256). |
| KL19 | [12315, -6360, 700] | [12315, -6380, 1100] | Nad szafką nocną obok oparcia, H 1100 (P-256). |
| KL20 | [13550, -8068, 1050] | [13550, -8068, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN39 | [17475, -6030, 920] | [17475, -6500, 300] | Pod blatem biurka, H 300 (P-256). |
| GN40 | [12315, -6150, 915] | [12315, -6660, 300] | Tuż za szafką C07, H 300, lampka stojąca i ładowarka (P-256). |
| GN70 | [15810, -8070, 300] | [16000, -8070, 300] | Wolna ściana przy oknie, H 300 (P-256). |
| LAN05 | [17475, -6360, 920] | [17475, -6250, 300] | Obok GN39, H 300, osobna ramka SELV (P-256). |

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

O8 nad kącikiem tylko uchylne, pełne otwarcie kluczem do mycia. C02, C06 i C12 kotwić do ściany, nie do podłogi, cokół C12 ze szczelinami dla ciepła z podłogi. Nawiew przed C02 wzdłuż sufitu. Wersja P-110 bez O10c i OKD03 wymaga uzgodnienia z PB.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.04 | [14800.0, -6400.0] | [15100, -7580] | 40 | 2 × Ø90 okrągła w poddaszu |
