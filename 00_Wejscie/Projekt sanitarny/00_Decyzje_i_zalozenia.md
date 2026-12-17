# Projekt wykonawczy instalacji sanitarnych — Bagnówka (dz. 21/27)

Rejestr decyzji inwestora i założeń projektowych. Stan na 2026-12-09.

## Materiały wejściowe

| Dokument | Zawartość wykorzystana |
|---|---|
| `Bagnówka_IS_PT_2026-09-17-rysunki_144dpi_75_.pdf` | Rysunki IS PT: S-01 PZT, SO-01/02 CO, SO-03 technologia PC, SV-01..03 wentylacja, SW-01..03 wod-kan, SW-04 zbiornik szczelny |
| `D_PT_BAGNÓWKA_2026_08_01.pdf` | Opis IS PT (str. 36–45): θe = −22 °C, θi, CO 40/30 °C, bilans wody 750 l/d, kanalizacja, 3 sondy × 100 m, bilans wentylacji 480 m³/h; charakterystyka energetyczna (str. 77–81): Φ_HL = 9 189,8 W, U przegród |
| `PB_BAGNOWKA_26_08_2026.pdf` | Rzuty, przekroje, warstwy przegród (SZ1/SZ2, P1–P5, D1/D2), kominek z doprowadzeniem powietrza Ø120, czerpnia Ø250, wyrzut okapu |
| `PW konstrukcji.pdf` | Ławy i stopy h = 40 cm, strop żelbetowy 20 cm (spód +2,80), podciągi Poz-0.1…0.5, przepusty ≥ Ø10 cm w żelbecie tylko w stanie surowym, woda gruntowa 1,0–1,4 m p.p.t., grunty: piaski drobne/średnie, piaski gliniaste, gliny |
| `Projekt funkcjonalny\W01/W02` | Funkcje pomieszczeń, przybory, położenie rozdzielaczy CO i rekuperatora (2.07) |
| `Projekt wykonawczy rev2` (elektryka) | 1.14 wg E15 (kolektor sond SOL, przyłącze wody, W7, WM, DOL, ZA08), strefy CO LS01–LS03, TS01–TS16, PC/AHU Modbus + SG-Ready, AC-Z, DZ-P/DOL/NAW, szambo SZ |

## Decyzje inwestora (2026-12-09)

| # | Temat | Decyzja |
|---|---|---|
| D1 | Pompa ciepła | Gruntowa solanka–woda, modulowana, klasa 12 kW (B0/W35); 3 sondy × 100 m (do potwierdzenia obliczeniem wiertnika); kolektor sond w 1.14 (rev2 U1.1) |
| D2 | CWU | Zasobnik 400 l z wężownicą dla PC ≥ 4 m²; ograniczniki przepływu deszczownic 10–12 l/min; cyrkulacja CWU |
| D3 | Chłodzenie | Pasywne (free-cooling z sond) przez podłogówkę, z kontrolą punktu rosy; klimatyzacja AC-Z bez zmian |
| D4 | Wentylacja | Rekuperator w 2.07; system rozdzielaczowy z rur elastycznych Ø75/Ø90 (parter w warstwie styropianu stropu, piętro w posadzce i za ściankami kolankowymi) |
| D5 | Okap | Wyciągowy z silnikiem zewnętrznym (cichy), kanał Ø150 na dach z tłumikiem i klapą zwrotną, automatyczny nawiew kompensacyjny przy podłodze, blokada przy gorącym kominku (K-OK/TK01) |
| D6 | Deszczówka | Tylko ogród: zbiornik ok. 6 m³ zakotwiony (woda gruntowa), pompa DZ-P, nawadnianie, dolewka DOL z przerwą powietrzną, przelew do płytkich skrzynek rozsączających |
| D7 | Punkty wody | Zlew z CWU w garażu, zlew gospodarczy w pralni 1.03, zasilanie filtra RO w kuchni, **bez** przyłącza lodówki; 3 punkty poboru w ogrodzie na słupkach (nie na elewacji) — linia sezonowa z odwodnieniem w 1.14 |
| D8 | Garaż | Podłogówka temperowana 8–12 °C (ochrona BESS/falownika) |
| D9 | Ścieki | Zbiornik szczelny 10 m³ wg PB + rezerwa pod przyszłą sieć (odgałęzienie zaślepione w studzience) |
| D10 | Posadzki | Salon 1.09: deska warstwowa; pokoje (1.04, 1.06, 1.07, 2.02, 2.04, 2.05, 2.06): panele laminowane; pozostałe: gres |
| D11 | Drabinki | Bez grzejników drabinkowych; pozostaje elektryczny W14 w 2.03 (wg elektryki) |
| D12 | Przybory | WC podwieszane na stelażach, prysznice walk-in z odpływem liniowym, umywalki wiszące; sauna sucha w 2.03 |
| D13 | Jacuzzi | Zewnętrzne na tarasie; napełnianie z kranu ogrodowego, spust do ogrodu — bez stałych rur |
| D14 | Urządzenia | Projektant dobiera modele referencyjne („lub równoważne”) spełniające wymagania elektryki (Modbus, SG-Ready) |

## Niezgodności w projekcie IS PT (do usunięcia w projekcie wykonawczym)

1. SO-03 (technologia PC) — tabelka z innego obiektu (dz. 967, 968, ul. Gliniana, Bojary); schemat do przeprojektowania.
2. SV-01 — tabelka z innego obiektu (Porosły, dz. 283/10).
3. Opis 6: centrala „w pomieszczeniu technicznym”, kanały „pod stropem”; rysunki SV-02: centrala wisząca w 2.07, kanały parteru w warstwie podłogi piętra.
4. Opis 2.1: grzejniki drabinkowe elektryczne; elektryka rev2 (D7) usunęła je na parterze — decyzja D11.
5. Charakterystyka energetyczna: bufor 55/45 °C i PC woda/woda 20 % oraz CWU z PC powietrznej 30 % — niezgodne z opisem (40/30 °C, PC solanka–woda).
6. Studnia rozdzielaczowa sond w ogrodzie — zastąpiona kolektorem w 1.14 (rev2 U1.1); konsola wodomierzowa na ścianie zach. 1.14 — przeniesiona do narożnika płd.-wsch. (rev2 U1.2); drzwi zewnętrzne 1.14 zlikwidowane (rev2 U1.3).
7. Wpust podłogowy wp1 w garażu podłączony do kanalizacji sanitarnej (szambo) — ryzyko substancji ropopochodnych.
8. Brak uwzględnienia wody gruntowej 1,0–1,4 m p.p.t. (wypór zbiornika szczelnego i zbiornika deszczówki).
