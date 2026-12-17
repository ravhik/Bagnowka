# Bagnówka — zlecenie aktualizacji projektu: rev1 → rev2

Data: 2026-12-06 · Zleca: inwestor Rafał Dutkiewicz

## Kontekst

- Projekt bazowy do zmiany: **Bagnowka_PW_Elektryka_SmartHome_rev1** (DWG, PDF, CSV oraz źródła w folderze `_generator`).
- Punkty instalacji naniesione i sprawdzone przez inwestora: **Bagnowka_E01-E11_koordynacja**. Rev1 zachował te punkty, ale zmienił kilka ustaleń. Poniżej są decyzje inwestora, które rozstrzygają te zmiany.
- Jedno źródło danych: zestawienia CSV z rev1. Plik E09.xlsx z koordynacji jest nieaktualny i nie należy go używać jako źródła.
- Każdą zmianę oznacz w projekcie jako [rev2] i wpisz do rejestru zmian w rozdz. 8.
- Wydaj nową rewizję: rev2. Wymiana zestawień CSV, PDF i DWG.

## A. Decyzje inwestora — wprowadzić

### A1. Moc przyłączeniowa: 22 kW (32 A) + zrzuty
- Bilans (rozdz. 4) przeliczyć dla 32 A na fazę; zabezpieczenie przedlicznikowe zgodne z warunkami OSD dla 22 kW.
- Wprowadzić sprzętowe zrzuty odbiorów szyny N sterowane z licznika LM01 (RG/IO2):
  - sauna W15 (RG-Q02),
  - grzałka szczytowa W6 (RG-Q05),
  - jacuzzi JAC (RG-Q06).
- Ładowanie DLB wallboxa W8 ograniczyć do limitu 22 kW.
- WLZ C308 zostaje YKY 5×16. Usunąć zalecenie R1 (5×25).
- Zaktualizować D11, U1, E10.1, E10.2 i rozdz. 5.3.

### A2. Wallboxy — bez zmian względem rev1
- W8 zasilony; W9 tylko peszel Ø50 z pilotem + miejsce w RG.

### A3. Światła nocne: oprawy ścienne dopuszkowe 230 V
- Dotyczy LN01–LN05 oraz KN-P1, KN-P2, KN1a/b, KN2a/b.
- Wszystkie: oprawa 230 V w puszce Ø60, 1–3 W, 2700 K, zasilana z wyjścia DO modułu IO (adresy jak w rev1).
- Wysokości: KN h 30; LN h 25–30, przy łóżku.
- Usunąć zasilacze 24 V 20 W w szafkach nocnych. LN zmienić z grupy B na oprawę 230 V; zaktualizować opisy w tab. 7.4 i 7.6.

### A4. Lustro i mata — osobne wyjścia
- Łazienka 1.05: Ł2 (LED nad lustrem) i W1 (mata) na osobnych wyjściach DO.
- Łazienka 2.03: ŁP2.03.04 (LED nad lustrem) i W13 (mata) na osobnych wyjściach DO.
- Do puszki za lustrem prowadzić YDYp 4×1,5 (L-LED, L-mata, N, PE) albo dwa kable 3×1,5.
- Przypisać wolne wyjścia DO (RPral/IO2, RP1/IO1); zaktualizować E12, tab. 7.5 oraz klawisze KL5.k2 i KL18.k2.

### A5. Ogrzewanie — pomiar w każdym pokoju, sterowanie tylko w strefach
- W każdym pokoju, w którym rev1 ma termostat TS01–TS16: czujnik lub termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy.
- Rozdzielić funkcje:
  - **Sterujący:** tylko czujnik przypisany w listwie LS01–LS03 do strefy CO. Liczba stref wynika z projektu instalacji sanitarnej (U2).
  - **Pomiarowy:** pozostałe czujniki. Podłączyć je do listwy, jeśli obsługuje czujniki niesterujące; w przeciwnym razie do wejścia modułu IO lub bramki GW (Modbus / 1-Wire).
- Nastawy temperatury z panelu i HA. Logika strefy zostaje w listwie i działa bez HA.
- Czujniki w posadzce (NTC, w rurce Ø16) w pomieszczeniach z płytkami: 1.01, 1.03, 1.05, 1.08, 1.10, 1.11, 2.03.
- **Dodać TP07 w pralni 1.03 → TS03.** Rev1 go nie ma.
- Zaktualizować D7, rozdz. 2.6, tab. 7.6 (opisy TS) oraz rzuty E06 i E07.

### A6. Pokój 1.04 — bez karniszy, LED w karniszach
- Usunąć karnisz N10: kabel C421, wyjścia RPral/IO3.DO09–DO10, pozycję w tab. 7.3 poz. 14 oraz wpis w D6.
- Dodać punkt LED karniszowy (proponowany ID: G3) przy oknie północnym i wschodnim:
  - grupa A, 24 V z LZ1, kanał PWM z RPral,
  - kabel YDYp 3×2,5 „24 V DC” z RPral; mostek 24 V między oknami,
  - sprawdzić Δu ≤ 3 % dla mocy taśmy (rozdz. 5.4).
- Sterowanie: klawisze KL3.k4 i KL4.k2 (wcześniej przypisane do N10) → PWM dla G3.
- Żaluzje fasadowe N1 i N2 bez zmian.

## B. Rozdzielnice — rysunek przed decyzją

- Lokalizacja rozdzielnic **nie jest zatwierdzona**. Do czasu decyzji nie zmieniać architektury i nie zamawiać obudów.
- Nowy arkusz: **„Pom. 1.14 i ściana garażu — rzut 1:20 + elewacje ścian”**, w dwóch wariantach:
  1. **Wariant rev1:** RG-E i RG-A w garażu, R-AUT w 1.14.
  2. **Wariant z koordynacji:** jedna RG w 1.14; w garażu tylko falownik W10 i BESS.
- Każdy wariant pokazuje w rzeczywistych wymiarach:
  - obudowy (szer. × wys. × gł.) i wysokość montażu,
  - strefy dostępu: 70 cm; przed RG 100 cm,
  - skrzydło drzwi garaż ↔ 1.14,
  - falownik i BESS z odstępami wg DTR,
  - korytko T01, przepusty EI 60, pion, GSU i LEP,
  - hydraulikę PC, CO01, LS01, zmiękczacz, zawór W7, RACK, SATEL.
- Usunąć kolizję na rzutach E02, E04 i E06: RG-E i GSU stoją na skrzydle drzwi, a opis RG-E jest zakryty.
- Sprawdzić współrzędną W10 (Y = −6630 wypada na ścianie) i rozsunąć LS01 i CO01, które mają identyczne współrzędne.

## C. Widoki rozdzielnic E14 — przerysować

1. Jeden arkusz na każdą rozdzielnicę: RG-E, RG-A, R-AUT, RPral, RP1.
2. Zasada „1 rząd = 1 grupa” w kolejności schematu E10/E11:
   - rząd 1: wejście (rozłącznik, SPD, pomiar),
   - następne rzędy: B1, potem B2 za K-B2, potem N,
   - na dole automatyka SELV za przegrodą.
3. Tytuł rzędu po lewej (np. „Rząd 3 · RA2 · gniazda salonu”). Na końcu każdego rzędu 20–30 % wolnych modułów.
4. Aparaty numerowane pozycją, opis poziomy. Pod widokiem tabela: poz. · aparat · parametry · obwód · odbiór.
5. Szyna DIN rysowana pod aparatami, a nie przez tekst. Kolor ramki wg szyny (B1, B2, N, SELV), spójny z E10/E11.

## D. Rzuty E02–E07 — czytelność

1. Na rzucie tylko ID punktu (+ h, gdy niestandardowa). Obwód najwyżej jako krótki znacznik („Q01”). Typ i ID kabla tylko na mostkach.
2. Usunąć z rzutów adresy modułów (IO1.DO02, PWM2.CH1-2, k1→IO1.DI01); zostają w E12 i tab. 7.5.
3. Do każdego arkusza dodać drugą stronę z wykazem punktów po pomieszczeniach: ID · opis · h · obwód · kabel. Wzór: arkusze E02–E07 z koordynacji.
4. Wydruk monochromatyczny (pióra czarne i szare wg warstw). Kolor tylko dla [rev2]. Tekst ≥ 2,5 mm na wydruku A2.
5. Strzałki zbiorcze opisywać „→ RPral · 6 kabli”.
6. Do E08 dołączyć karty pomieszczeń (punkt → kabel → zakończenie → obwód) w nowej numeracji.
7. Nie ucinać tekstów w tabelach (tab. 7.6, E01, E04) — zawijać wiersze.

## E. Błędy rev1 do poprawienia

| # | Miejsce | Poprawka |
| --- | --- | --- |
| 1 | RG-Q02 (sauna, YDY 5×4) | C25 → C20 3P; zamknąć R4 |
| 2 | RG-Q21 (agregat, YKY 5×6) | C32 → C25 3P albo kabel 5×10; zamknąć R5 |
| 3 | DET07, DET08 | Uzupełnić pomieszczenie, typ czujki i uzasadnienie; do potwierdzenia przez inwestora |
| 4 | SAT01 / C306 | Jeden wariant integracji SATEL (ETHM-1 Plus albo INT-RS Plus); opis zgodny z kablami |
| 5 | Rozdz. 6.4, E04 | „YDYp 4×1,5 (L↑, L↓, N, PE)” |
| 6 | Rozdz. 5.3 vs E10.2 | Ujednolicić Δu WLZ |
| 7 | Tab. 7.2 | C257 jako jeden wiersz „BR01 + BR02” |
| 8 | E03, E06, E12.1 | Usunąć nałożone teksty („CC336623”, „CLSO”, „IO2.DI12FR5Pre1z…”) |

## F. Wstrzymane — nie usuwać, oznaczyć „do potwierdzenia przez inwestora”

- Gniazdo agregatu AGR + QS-B2 (bypass serwisowy zostaje).
- Czujki DET07 i DET08.
- Repeatery LZ-S (szafka RTV 1.09) i LZ-J (pod schodami): wymagają wentylacji i rewizji.
- Wysokości: GN22 h 200 oraz punkty przy meblach (U11).
- Zostają bez zmian: KL24 (salon) i KL25 (kuchnia).

## G. Kryteria odbioru rev2

- Tab. 5.3: wszystkie obwody „In ≤ k·Iz = tak”; brak otwartych R1, R4, R5.
- Zestawienia CSV, tabele 7.x, rzuty i schematy mają te same ID, obwody i adresy.
- Żaden tekst na rysunkach nie nachodzi na inny tekst ani symbol.
- Rejestr zmian rev2 wymienia każdy punkt z sekcji A–E.
