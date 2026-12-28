# 2.02  /  Pokój córki • pracownia artystyczna  /  PD10

Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.

## Elektryka, automatyka i teletechnika

KL17 przy drzwiach i KL16 przy łóżku: szyna biała P02.1 i oprawa nocna LN03. PNO03 → LN03 nocne. Lampka stojąca na D07 zasilana z GN37 (bez wiercenia tapety). GN62 przy oknie i poduszce D12. Wszystkie gniazda H 300, włączniki H 1100.

| ID | X | Y | H | Obwód | Sterowanie | Kabel | Typ | Baza m | Funkcja |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DET11 | 3290 | -7590 | 2500 | — (SATEL) | Z57 | C492 | YTDY 6×0,5 | 14 | Czujka dymu SATEL TSD-1, tryb dym |
| P2 | 5600 | -8220 | 2120 | RP1-Q01 | stałe (czujnik meblowy) | C145 | YDYp 3×1,5 | 10 | Szafa • system szafkowy LED z kontaktronem; zasilacz 30 W na wieńcu szafy za zdejmowaną blendą górną |
| LN03 | 7665 | -6830 | 300 | RP1-Q01 | IO1.DO05 | C391 | YDYp 3×1,5 | 11 | Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2] |
| KL16 | 7665 | -6400 | 1100 | — (SELV 24 V z PS24) | k1→IO1.DI03; k2→IO1.DI12 | C148 | U/UTP Cat.6 | 9 | Stacja 2-klaw. przy łóżku: k1 P02.1, k2 nocna LN03 |
| KL17 | 5190 | -8304 | 1100 | — (SELV 24 V z PS24) | k1→IO1.DI04; k2→IO1.DI13 | C149 | U/UTP Cat.6 | 9 | Stacja 2-klaw. • szyna i nocna LN03 |
| PNO03 | 7665 | -7000 | 300 | — (SELV 24 V z PS24) | Z99 → INT-IORS → IO1.DI09 | C390 | U/UTP Cat.6 | 11 | Czujnik ruchu SATEL AQUA S 24 V nisko przy podłodze, soczewka kurtynowa → LN03. Styk NC do INT-IORS |
| GN36 | 2785 | -6280 | 300 | RP1-Q05 | — | C146 | YDYp 3×2,5 | 14 | Biurko: 4 × 2P+Z |
| GN37 | 7665 | -6660 | 300 | RP1-Q05 | — | C147 | YDYp 3×2,5 | 9 | Nocne: 2 × 2P+Z + USB-C PD |
| GN62 | 3790 | -8304 | 300 | RP1-Q05 | — | C399 | YDYp 3×2,5 | 5 | Podwójne przy kąciku chillout i wejściu |
| GN73 | 5335 | -4619 | 300 | RP1-Q05 | — | C410 | YDYp 3×2,5 | 7 | Podwójne, ściana północna między D04 i D11 |
| TS12 | 5261 | -8304 | 1100 | — (24 V z LS) | → LS03 strefa Z1 (sterujący) | C287 | YTKSY 2×2×0,8 | 12 | Czujnik temperatury w ramce włącznika za płaską zaślepką, bez lokalnej nastawy (P-281) — STERUJĄCY strefę LS03.Z1 (2.02) |
| KT15 | 2670 | -7410 | 2130 | — (SATEL) | Z15 | C250 | YTKSY 2×2×0,5 | 11 | Kontaktron O8 • górny profil |
| CAM10 | 2330 | -5600 | 1470 | — | SW-A PoE; VLAN 40 (bez internetu) | C504 | U/UTP Cat.6 PE żel | 18 | Kamera IP PoE na zewnątrz, ściana szczytowa zach.: okna 2.02 i 2.01 nad dachem garażu |
| LAN04 | 2785 | -6540 | 300 | — | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | C211 C212 | U/UTP Cat.6 | 12 | Biurko, dwa niezależne porty. |
| P02.1a | 4005 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • a |
| P02.1b | 4551 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • b |
| P02.1c | 5097 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • c |
| P02.1d | 5643 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • d |
| P02.1e | 6189 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • e |
| P02.1f | 6735 | -7050 | 2500 | RP1-Q01 | IO1.DO04 → DM1.2 | C144 | YDYp 3×1,5 | 11 | SLV PURI • GU10 TE 3000 K • f |

## Zmiany położenia wobec PD09

| ID | PD09 XYZ | PD10 XYZ | Powód |
| --- | --- | --- | --- |
| DET11 | nowy | [3290, -7590, 2500] | W osi nawiewu, 1 m od niego, poza szafą i szyną (P-291). |
| LN03 | [7665, -6810, 250] | [7665, -6830, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| KL16 | [7665, -6310, 700] | [7665, -6400, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| KL17 | [5220, -8304, 1050] | [5190, -8304, 1100] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| PNO03 | [7665, -7030, 200] | [7665, -7000, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN36 | [2785, -6040, 920] | [2785, -6280, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN37 | [7665, -6150, 915] | [7665, -6660, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| GN73 | [5210, -4619, 970] | [5335, -4619, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |
| CAM10 | nowy | [2330, -5600, 1470] | Każde okno w ścianie w polu kamery, decyzja inwestora 28.12.2026 (P-310). Przewiert w polu między oknem a skosem. |
| LAN04 | [2785, -6360, 920] | [2785, -6540, 300] | Gniazda H 300, włączniki H 1100, decyzja inwestora (P-256). |

## Oświetlenie podstawowe i lustro

| ID | lm | W | Barwa | Ra | IP |
| --- | --- | --- | --- | --- | --- |
| P02.1a | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1b | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1c | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1d | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1e | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |
| P02.1f | 620 | 7.0 | 3000 K | ≥ 90 | IP20 |

## Ogrzewanie podłogowe

Obowiązuje arkusz CO-2.02. Wartości z tego samego modelu.

| Pętla | T mm | Długość m | Przepływ l/min | ΔT K | Δp kPa | Moc pola W |
| --- | --- | --- | --- | --- | --- | --- |
| CO03.02 | 150 | 73.5 | 0.6 | 8 | 1.4 | 331 |
| CO03.03 | 150 | 75.4 | 0.6 | 8 | 1.4 | 338 |

Moc całej posadzki z dojściami 670 W, straty pokoju 526 W.

## Woda, kanalizacja i wentylacja PD11

[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.

Nawiew N-2.02 przesunięty 60 cm na zachód (P-238), poza TS12 i łóżkiem. Luźna wielka poducha D12 przy oknie O8 nie blokuje pętli CO03.02 ani dolnego pola O8 (H 900). D02 kotwić do ściany po pomiarze wnęki. GN36 i LAN04 pod blatem na H 300.

| Terminal | PW XY | PD10 XY | m³/h | Przewody |
| --- | --- | --- | --- | --- |
| N-2.02 | [5000.0, -6200.0] | [4360, -7590] | 40 | 2 × Ø90 okrągła w poddaszu |
