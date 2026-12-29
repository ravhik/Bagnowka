# 1.03 · Pralnia W7

**21.12.2026 · W7 zatwierdzona przez inwestora · Bramka 1 i 2 zamknięte · Bramka 3 do uzgodnień branżowych.**

[Raport W7](RAPORT_W7.md) · [Rzut](01_funkcja/F-1.03_01_W7_Rzut.pdf) · [Rozwinięcia](01_funkcja/F-1.03_02_W7_Rozwiniecia.pdf) · [Przekroje](01_funkcja/F-1.03_03_W7_Przekroje.pdf) · [Dostępy serwisowe i KS1](01_funkcja/F-1.03_04_W7_Dostepy_serwisowe_i_KS1.pdf) · [Mechanizm słupka](01_funkcja/F-1.03_05_W7_Mechanizm_slupka.pdf) · [Suszenie i prasowanie](01_funkcja/F-1.03_06_W7_Suszenie_i_prasowanie.pdf) · [Punkty instalacyjne](01_funkcja/F-1.03_07_W7_Punkty_instalacyjne.pdf) · [Wyciąg instalacji](03_instalacje/wyciag_instalacji.md)

| Bramka | Stan |
|---|---|
| 1 · Funkcja | Siedem par PDF i DWG `F-1.03_0x_W7_*` w `01_funkcja/`, A2, 1:20, z 20.12.2026. Zatwierdzone. |
| 2 · Wnętrze | Dziesięć kadrów `W7_a`…`W7_j` w `02_wnetrze/`. Zatwierdzone. |
| 3 · Instalacje | Arkusze `CO-1.03`, `IE-1.03_K1` i `IS-1.03_K1` z 25.12.2026, do uzgodnień branżowych. |

## Co wpisano do modelu domu (21.12.2026)

- `pokoj.yaml`: meble W7 (blat do słupka, słupek AGD, strefa suszarek R09, półki KS1 R07, deska wolnostojąca R06; usunięta osłona R08) i `funkcja_pralni.w7` (dawny `W7/w7.yaml`).
- `01_Baza_Domu/instalacje/punkty_parter_baza.json`: GN3, GN4 i GN5 pod i nad blatem przy koszu 4, GN6 przy stacji parowej, CO02, LS02 i C430 na osi Y −7220, bez taśm LED (P-284: Pr-LED i Pr-LED2 usunięte).
- `wod_kan.yaml`: PR1 pod blatem za koszem 4 (11 715, −6 685, +600), odpływ DN50 do kolektora KA.
- `ogrzewanie_co.yaml`: uwaga o przesunięciu CO02 i przeliczeniu 12 pętli.
- `katalog_produktow.yaml`: łącznik Bosch WTZ27500, suszarka Foxydry Fold 80, deska Brabantia C.
- `model_pt2.py`: formatki słupka, blatu W7, półki nad suszarkami i półek KS1 (370 formatek w modelu, kontrola OK).

## Otwarte

- Zsyp WK-01 potwierdzony przez inwestora 25.12.2026 (P-204). Zgoda konstruktora na otwór przed betonowaniem stropu.
- Rama serwisowa RS-1 to tylko koncepcja i wymaga zgody Bosch. Bez niej obowiązuje wariant bez ramy (RAPORT_W7.md).
- Przed zamówieniem stolarki zmierzyć ramę suszarki Foxydry, bo luz wynosi 7 mm na stronę.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.03](03_instalacje/CO-1.03_Podlogowka.pdf), pętle CO02.02, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.03 K1](03_instalacje/IS-1.03_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.03 K1](03_instalacje/IE-1.03_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Wyjście kabli z rozdzielnicy · 26.12.2026

- Kable z RPral idą górą szafki do dwóch otworów w stropie przy ścianie z wiatrołapem, osie 11740 i 11890 / −7165 (P-227, OT-1). Stolarz musi zostawić na nie miejsce za plecami najwyższej półki szafki otwartej i przepust w przegrodzie szafy.
- W podłodze pralni pod styropianem leżą kable gniazd holu GN2 i GN60.
- Szyna DIN w RPral: wolne 30 % dzięki pięciu węższym aparatom (P-277). Zasilanie szafy: C32, kabel YDY 5×10 (P-276).

## Decyzje inwestora · 26.12.2026

- W RPral dwa łączniki RĘKA: hol i łazienka 1.05. Zapalają światło, gdy zawiedzie sterownik (P-235).

## Zmiana · 28.12.2026 (P-281)

- Czujniki `TS03` i `TH01` w ramce włącznika `KL-1.03` na H 1100. Włącznik 30 mm bliżej drzwi (x 12 490). Zmienione arkusze: `F-1.03_07`, `IE-1.03_K1`.

## Zmiana · 28.12.2026 (P-283)

- Zestaw strefowy `LS02` przy `CO02`: moduł NTC, zasilacz 24 V i zaciski. Strefami podłogówki steruje `RPral/IO3.DO17–22`, kabel `C298-S`. Zmieniony arkusz: `IE-1.03_K1`.

## Alarm i czujniki · 28.12.2026

- Okno stałe: zamiast kontaktronu KT02 czujka zbicia szkła (P-289).
- Czujnik obecności mikrofalowy CZ1 przez SATEL; moduł INT-IORS nad RPral obok LZ1 (P-298).

## Okno · 28.12.2026 (P-321)

- Dolna część okna O3-1.03 jest mleczna, decyzja inwestora. Wysokość do +1,60 to założenie, tak samo jak w łazience 1.05. Naniesione na rozwinięciu ścian F-1.03-02 i w wizualizacjach (29.12.2026).
- Z rozwinięcia i przekrojów usunięte pozostałości LED (P-284); komplet F-1.03 wydrukowany ponownie.
