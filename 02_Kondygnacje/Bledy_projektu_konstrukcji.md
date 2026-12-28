# Błędy projektu konstrukcji

28.12.2026 · Dom Bagnówka · Lista prowadzona na bieżąco, niewysłana do konstruktora.

Dotyczy projektu `00_Wejscie/PW konstrukcji.pdf` (WL-26-001, 1.08.2026, 32 strony, rysunki K-1…K-22). Pytania o nasze otwory i przepusty są osobno: [Pytania do konstruktora](Pytania_do_konstruktora.md).

**Jak czytać.** Część A to błędy widoczne wprost w dokumencie. Część B to rozbieżności z projektem budowlanym (PB), więc winny może być każdy z projektantów. Część C to wątpliwości, które rozstrzyga dopiero obliczenie konstruktora. Część D to sprawy sprawdzone, w których konstruktor nie zawinił.

Wymiary w mm, osie x i y od osi 1/A, y ujemne na południe, z od posadzki parteru.

## A. Błędy i braki w samym projekcie

| Nr | Gdzie | Co jest w projekcie | Na czym polega błąd | Czego żądać | Kiedy | Status |
|---|---|---|---|---|---|---|
| BK-01 | Ściany nośne wewnętrzne. Opis pkt 4.3.2, legenda K-2, K-3 i K-4 | Opis: pustak Porotherm 25 cm. Legenda: bloczek silikatowy. Na rzutach ściany mają 24 cm | Dwa różne materiały i dwie grubości tej samej ściany | Jednego materiału i jednej grubości, Decyzja inwestora z 28.12.2026: w domu stosujemy silikaty. Konstruktor ma usunąć z opisu Porotherm 25 cm i potwierdzić bloczek silikatowy 24 cm | przed murowaniem | materiał ustalony, czeka na poprawkę opisu |
| BK-02 | Zaprawa ścian nośnych. Opis pkt 4.3.1 i 4.3.2, legenda K-2, K-3 i K-4 | Opis: klasa 5 MPa. Legenda: klasa 10 MPa | Dwie różne klasy zaprawy, a od niej zależy nośność muru | Jednej klasy zaprawy | przed murowaniem | otwarte |
| BK-03 | Obliczenia statyczne, str. 9–10 | Sześć tablic obciążeń: dach, stropodach, dwa stropy, użytkowe, śnieg | Brakuje obciążenia wiatrem oraz wyników: sił, ugięć i nośności stropu, belek, dachu i fundamentów. Z dokumentu nie da się sprawdzić żadnego elementu | Pełnych obliczeń albo wyciągu z wynikami | przed budową | otwarte |
| BK-04 | Połączenia więźby, K-4 i spis rysunków | K-4 podaje przekroje i rozstaw. Przy osi G stoi uwaga „Podpora przesuwna” | Nie ma ani jednego detalu połączeń: murłaty z wieńcem, krokwi z płatwią, jętki z krokwią, krokwi koszowej, podpory przesuwnej. Wykonawca musiałby je wymyślić | Rysunku detali z łącznikami i kotwami | przed zamówieniem więźby | otwarte |

## B. Rozbieżności z projektem budowlanym

| Nr | Gdzie | Projekt konstrukcji | Projekt budowlany | Skutek | Co przyjęliśmy | Status |
|---|---|---|---|---|---|---|
| BK-05 | Kuchnia, naroże płn.-zach., trzpień T-0.2 (K-2, K-11) | Słup 24 × 60 cm | Ściana działowa 12 cm | Słup wystaje 14,8 cm w kuchnię | Zabudowa kuchni dopasowana do słupa (K-09, R-B09) | przyjęte |
| BK-06 | Piętro, ściana w osi 5 (K-3) | Ściana nośna 18 cm | Ściana działowa 12 cm | Pokój 2.05 węższy o 6 cm, inna ościeżnica | 18 cm (R-B01) | przyjęte |
| BK-07 | Parter, ściana między wiatrołapem a pralnią (K-2) | Linia przerywana, ściana nienośna | Ściana nośna 24 cm | Nie wiadomo, czy projektanci widzą tę samą ścianę | 12 cm, nienośna (K-11, R-B02) | do potwierdzenia |
| BK-08 | Belka Poz-0.1 pod siłownią (K-2, K-18) | Wierzch belki +3,20, czyli 20 cm nad płytą | Posadzka +3,23 | Na wszystkie warstwy podłogi zostaje 30 mm | Podłoga sucha 30 mm z dylatacją (K-17) | do potwierdzenia |

## C. Wątpliwości do przeliczenia przez konstruktora

| Nr | Gdzie | Wątpliwość | Pytanie | Status |
|---|---|---|---|---|
| BK-09 | Ściany działowe na stropie, tablica 5 | Projekt liczy 1,20 kN/m² jak dla ścianek o ciężarze do 3 kN/m. Ściana z silikatu 12 cm z tynkiem, wysoka na 2,5 m, waży ok. 6 kN/m (nasz szacunek, 18 kN/m³) | Czy ściany piętra policzono osobno jako obciążenie liniowe? Jeśli nie, strop trzeba przeliczyć albo dać lekkie ścianki | otwarte |
| BK-10 | Śnieg, tablica 6 | Jest tylko układ równomierny 1,28 kN/m². Nie ma worków śnieżnych w koszach dachu ani na niskim dachu garażu przy wyższej ścianie | Czy sprawdzono układy z zaspami według PN-EN 1991-1-3? | otwarte |
| BK-11 | Słupek Sd-1 przy x 4749 (K-3, K-4) | Słupek płatwi stoi nad otworem drzwi, na nadprożu Nw/92/24 | Czy nadproże policzono na siłę skupioną z dachu? | otwarte |
| BK-12 | Dwa przewody przy osiach 2 i E (K-3, K-4) | Są na rzucie piętra i dachu, na K-2 ich nie ma. Stoją w linii płatwi Pł-1 | Co to za przewody i czy są potrzebne? Nasz projekt ich nie używa | otwarte |
| BK-13 | Skrajne krokwie i jętki przy szczytach (K-4) | Drewno leży w warstwie ocieplenia. Do lica tynku zostaje ok. 32–38 mm. Jętka zewnętrzna, krokiew i jętka wewnętrzna wypełniają prawie całą grubość styropianu | Jak ocieplić ten pas i na czym oprzeć tynk? Czy skrajną parę można wykonać bez jętki zewnętrznej? | otwarte |

## D. Sprawdzone, to nie są błędy konstruktora

| Co wyglądało źle | Wynik sprawdzenia | Co z tym robimy |
|---|---|---|
| Skrajne jętki wystają 5 cm przed elewację | **Błąd naszego modelu.** Na K-4 jętki mieszczą się w ociepleniu. W naszych danych skrajna krokiew zachodnia ma oś x 2350, a na K-4 x 2434 | Poprawione 28.12.2026 (P-318): osie krokwi i długości jętek według K-4 |
| Rozstaw krokwi w modelu domu | **Błąd naszego modelu.** Na K-4 krokwi K-1 jest 19, w modelu 18. Osie różnią się zwykle o 8–9 cm, w jednym miejscu o 21 cm, brakuje krokwi w środku okna O10b. Krokwie K-2 skrzydła też się różnią, brakuje dwóch | Poprawione 28.12.2026 (P-318): 19 krokwi K-1 i 13 krokwi K-2 według K-4. Kanały, kable i klapa w suficie holu przesunięte tak, że żadna jętka nie jest cięta (IS-13, IS-15) |
| Rura wystająca 2 m ponad dach | **Błąd naszego projektu instalacji (P-265).** Projekt konstrukcji nie pokazuje tej rury, a w PB była krótka i stała przy kalenicy | Poprawione 28.12.2026 (P-317): 0,5 m nad połacią, przy kalenicy |
| Okno kuchni O1 a trzpień T-0.8 | Nasza zmiana, nie błąd projektu | Wymaga zgody konstruktora (K-10) |
| Wysokość okna siłowni 260 cm | Rozbieżność w samym PB | Wyjaśnia autor PB (R-B04) |

## Jak dopisywać

Kolejny numer BK, miejsce z osiami i numerem rysunku, dokładny zapis z projektu i skutek. Wpis trafia do części A dopiero po sprawdzeniu na rysunku źródłowym. Gdy konstruktor odpowie, w kolumnie „Status” podać datę i numer rewizji.

Osie krokwi K-1 według K-4, odczytane z wektorów rysunku: 2434, 3266, 4168, 5070, 5967, 6868, 7766, 8668, 9570, 10467, 11115, 11760, 12664, 13566, 14463, 15365, 16262, 17164, 17820. Osie krokwi K-2: −9815, −10615, −11415, −11917, −12420, −12925, −13725, −14203, −14684, −15484, −16284, −17084, −17480.
