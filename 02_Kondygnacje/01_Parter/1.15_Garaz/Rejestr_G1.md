# Garaż 1.15 — rejestr G1, 20.12.2026

Wszystkie zmiany aranżacji i koordynacji czekają na akceptację. Wymiary w mm, współrzędne domu, północ ku bramie, wysokości od posadzki. Dokumenty wejściowe pozostały bez zmian.

## Podstawa i wyposażenie

| Pozycja | Wymiary lub warunek | Źródło i pewność |
|---|---|---|
| Obrys i podciąg | 7470 między głównymi licami, głębokość 6525 na zachodzie. Poz-0.4 od Y −3920 do −3680, spód +2400 | Model PW K w `01_Baza_Domu/budynek.yaml`, obrys PT02. Powierzchnia 49,02 m² wg PB |
| Otwory | DG1 5500 × 2300, O2 od +1500 do +2300, D-1.15a i D-1.15b otwierane poza garaż. O11 od +910 do +2010 | PB, PW K i `Srodowisko/dane/architektura.yaml`. Sprawdzić ostateczną stolarkę i poziom progu |
| A, zachód | Touran I GP 4397 × 1794 × 1674 z relingami, osie 2678 | [Volkswagen, Dimensions, s. 24–25](https://www.volkswagen.co.uk/idhub/content/dam/onehub_pkw/importers/gb/downloads/brochures/used-cars/touran/touran-gp/vw-touran-gp-brochure-aug-2010.pdf#page=13). Generacja, srebrny lakier i 2040 z lusterkami to założenia |
| B, wschód | Kia Rio III sedan 2013, 4365 × 1720 × 1455, osie 2570 | [Kia Heritage](https://worldwide.kia.com/en/brand/our-brand/heritage/vehicles/all-new-pride) i [polskie dane sedana](https://www.autocentrum.pl/dane-techniczne/kia/rio/iii/sedan/). Granat i 1960 z lusterkami to założenia |
| R01–R04 | 4 × 870 głębokości, 600 szerokości z kierownicą, 1830 wysokości z podstawą. Rozstaw osi stanowisk 640 | Założenia G1. Oddzielne podstawy jezdne z blokowaniem, podparciem tylnej opony i ustaleniem przedniego koła. Przed zakupem sprawdzić udźwig, stateczność, hamulce, próg i możliwość prowadzenia bez podnoszenia |
| Warsztat | Blat dębowy 1400 × 620 × 40, góra +900. Szuflady i panel narzędziowy, półka z lampą, imadło | Projekt G1. Wymiary, nośność blatu i mocowanie do sprawdzenia przed zamówieniem |
| Kosiarka | Ze złożonym pałąkiem 490 × 850, wysokość zestawu do 580. Podstawa 508 × 860 | Referencyjny model akumulatorowy G1. Sprawdzić egzemplarz, szerokość wnęki i promień obrotu z koszem |
| Dwa EV | Długość 4550, szerokość z lusterkami 2000, wysokość 1750, czoła na Y −870 | Test obrysów G1. Bez deklaracji dopasowania dowolnego EV i bez odtwarzania konkretnej marki |

## Zmiany do uzgodnienia

| Nr | Poprzednio | G1 i uzasadnienie | Odpowiedzialny |
|---|---|---|---|
| G1-01 | Umowne SUV i kombi, stałe 1060 między autami | A i B według samochodów inwestora. Osie X 1840 i 4760. Kontrola liczy odstępy z danych | Inwestor, wnętrza |
| G1-02 | Regał wschodni 1800 × 480 | Cztery podstawy i warsztat z kosiarką. Osobny dostęp do każdego roweru, bez przesuwania pozostałych | Inwestor, dostawca |
| G1-03 | W8 w II etapie, brak modelu rezerwy | Jeden W8 na zachodzie w I etapie. W9 na wschodzie jako puszka i przepusty w I etapie. Przyszłe urządzenie po doborze EV | WE |
| G1-04 | W8, W12, GN33, KT13 i CAM01 miały część współrzędnych pomnożoną przez 1000 | Przywrócono jednostki wg rev2, tabela Punkty. KT13 w glifie O2 na +1540 jako założenie, pierwotnie wpisane +1100 poniżej okna | WE, SATEL |
| G1-05 | W9 na uskoku Y −4172, GN34 za rowerami. W12 i GN33 w sąsiedztwie zlewu | W9 za rowerami w kierunku południowym na Y −4450, GN34 nad stołem. GN33 i W12 w kierunku bramy poza polem drzwi kierowcy | WE |
| G1-06 | Magazyn przy wejściu do domu. Próbne ustawienie przy powrocie ściany SW02 zawężało drogę za autem | Proponowany BESS X 235…533, Y −1220…−635. Od osi toru wjazdu A do lica BESS 1307, od obrysu A tylko 287. Potrzebne zabezpieczenie i weryfikacja producenta. Serwis po wyjeździe A | WE, PV, konstrukcja |
| G1-07 | Gres P4, brak koncepcji ścian i detalu stołu | Gres 600 × 600 R11, fuga 3 i cokół 120 wg pokoju. Dąb, grafit i lamperia w odcieniu szałwii do +1150 wg G1. Potwierdzić próbkę, odporność i zmywalność | Inwestor, wnętrza |

### Punkty elektryczne

| ID | X / Y / Z | Obwód i przewody z rev2 | Do sprawdzenia w bramce 3 |
|---|---|---|---|
| W8 | 145 / −4460 / 1200 | RG-Q03, C127 i C302. Założenie 11 kW z DLB. Referencyjna obudowa wg EL-WALLBOX | Karta ładowarki, praca lokalna, współpraca z LM01, przewód do auta, trasa i zabezpieczenia. C127 ma 6 m wg rev2 i 9 m w kalkulacji PT02. Rozstrzygnąć po wytyczeniu |
| W9 | 7500 / −4450 / 1200 | Rezerwa RG-Q04 bez aparatu. C128 jako peszel Ø50 z pilotem i C303 Cat.6 w oddzielnym Ø25 | Zaślepienie, dojście i miejsce po instalacji drugiej ładowarki. Sprawdzić wspólny limit obu urządzeń |
| GN33 | 140 / −2040 / 1100 | RG-Q16, C135 | Wysunięcie obudowy, przewody i otwarcie drzwi |
| GN34 | 7600 / −1330 / 1100 | RG-Q16, C136 | Dostęp nad imadłem. Proponowana lampa wtyczkowa na spodzie półki |
| W12 | 141 / −1720 / 1100 | RG-Q15, C134 | Położenie CEE względem stanowiska A i BESS |

Źródło identyfikatorów i funkcji to `00_Wejscie/Projekt wykonawczy rev2/Zestawienia/Punkty.csv` oraz `Kable.csv`. Poprzednie długości tras po zmianie punktów nie służą do zamówienia. Konieczna weryfikacja doboru, bilansu, ochrony i pomiarów przez projektanta WE. Scena pokazuje obudowy i orientacyjne prowadzenie przy urządzeniach.

## Kontrola i odtworzenie

- Funkcja korzysta z nominalnych prostokątów w `pokoj.yaml`. Ozdobne detale modeli, tablice, lampy i uchwyty są poglądowe. Podstawą wymiarowania jest arkusz, nie pomiar siatki renderu.
- SC-24 i SC-24E sprawdzają dojście osoby Ø600, obrysy statyczne, przesuw wózka z każdym rowerem do DG1 oraz wyjęcie i obrót platformy kosiarki. Dla obecnych aut sprawdzono odrębne otwieranie lewych drzwi na 750. Nie zasymulowano pełnych trajektorii samochodów, otwartych klap, wszystkich drzwi naraz ani dłoni przy manewrze podstawą. Najmniejszy luz boczny wózka na prostym odcinku to 55 mm przy Kii i 50 mm przy EV. Wymaga próby na miejscu.
- Oświetlenie ogólne wg założeń punktów PT02 wynosi 16 800 lm × 0,60 × 0,80 / 49,02 m² ≈ 165 lx. Katalogowy opis opraw liniowych w PT02 podaje 3000 lm zamiast założonych 4000 lm, a Gr3 jest opisany jako downlight w tabeli punktów. Przy 4 × 3000 lm i Gr3 800 lm wynik spada do około 125 lx. Dobór opraw oraz fotometria wymagają rozstrzygnięcia. Render nie jest pomiarem natężenia.
- Wykonać kolejno `scal_dom.py --model`, `garaz_g1.py`, `cad_garaz.py` z katalogu `Srodowisko/narzedzia/pt2`. DXF w `Srodowisko/_build/G1` drukować w CADCraft z layoutu F-1.15 na A1 poziomo, 1:1, fit=false. Kontrola obejmuje 65 wymiarów i 212 napisów. Testy regresji w `Srodowisko/testy/test_garaz_g1.py`.
- Blender 5.2.5 LTS w trybie tła z `-P render_garaz.py -- 1920 140`, potem `album_garaz.py`. Cycles CUDA z próbkowaniem adaptacyjnym i limitem czasu na kadr, 140 jest górną granicą. Materiały dębu i zieleni z lokalnej biblioteki Poly Haven. Plik zawiera siedem kamer i 16 spakowanych zasobów graficznych. Zewnętrzna miniatura systemowa nie zapisała się w piaskownicy, ponowne otwarcie sceny przeszło poprawnie.
