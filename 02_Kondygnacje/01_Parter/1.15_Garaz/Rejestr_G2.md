# 1.15 • Rejestr G2 • 20.12.2026

Podstawą rewizji są uwagi inwestora o ustawieniu czterech rowerów na kołach, kosiarce luzem przy bramie, warsztacie z półkami we wnęce oraz sprawdzeniu przeprowadzki RG-E i RG-A. Północ jest po stronie DG1. Wszystkie wymiary w mm. Propozycje instalacyjne oczekują na uzgodnienie.

## Rozdzielnice i pomieszczenie 1.14

[Strona 10 albumu](02_wnetrze/G2/Garaz_G2.pdf#page=10) pokazuje rzut maszynowni. Podstawa to budynek.yaml (ściany, D3 i urządzenia stałe), architektura.yaml (SW01a, SW03, SW05a), pokoj.yaml pomieszczeń 1.14 i 1.15. Przyjęto 15 mm tynku. Obrys RACK obejmuje oba zapisy modelu, do X = 740. Zarezerwowano rzuty urządzeń w pełnej wysokości, aby nie stawiać szaf nad innym sprzętem. W badanym pasie 200 mm od ścian odjęto rzuty urządzeń, bez zwiększania ich o luzy serwisowe. To ocena zachowania obecnego układu maszynowni.

| Odcinek od strony 1.14 | Największa luka | Ograniczenia |
|---|---:|---|
| SZ9 zachód | 170 | R-AUT, SATEL i RACK |
| SW01c przy D3 | 385 | R-AUT i otwór wejściowy |
| SW01a przy D3 | 285 | Zmiękczacz, CO01, pompa ciepła |
| SW03 od spiżarni | 68 | Pompa ciepła, bufor, zasobnik CWU |
| SW05a od kuchni | 440 | Zasobnik i uskok |
| Uskok | 25 | Zestaw wodomierzowy |
| SZ19/SZ8 południe | 640 | Między RACK a kolektorem sond SOL |

**Wniosek do Q-K3.** W układzie E15.1 zachować szafy w garażu. Obudowa RG-A 750 × 1100 × 200 jest o 110 szersza od największej luki, RG-E 1000 × 1650 × 250 o 360. Próba ustawienia w jednej linii wymaga minimum 1750 plus odstępy. E15.2 z jedną nową szafą w 1.14 wymagałby przeprojektowania maszynowni, doboru aparatury z rezerwą i tras WLZ. Nie sprawdzono wariantu wymiany urządzeń ani nakładania ich w pionie. R-AUT, SATEL i RACK pozostają w 1.14. Na etapie projektu 1.14 zweryfikować jednostki współrzędnych GN32, MAN02, K-OK i CAM06 oraz sąsiedztwo bufora i pompy z modelu bazowego.

## G2 względem G1

| Pozycja | Rozwiązanie | Weryfikacja |
|---|---|---|
| G2-01 | Rowery na własnych podpórkach, bez wieszaków i platform. Oś tylnego koła X = 6620, Y = −1190, −1960, −2730 i −3500. Kierunek przodu (0,6, −0,8). | Założono długość 1764, koła Ø700, rozstaw 1064, kierownicę 640 i obrys ukośny 1100 × 1440. |
| G2-02 | Kosiarka na kołach przy bramie od wschodu. | Założenie 850 × 490 × 520 po złożeniu pałąka. Przesunięcie przed maskę i przez bramę z boczną korektą położenia. Sprawdzić faktyczne piasty i uchwyt. |
| G2-03 | Wnęka SW01a od X = 1690 do 4680. RG-E i RG-A bez zmiany osi. Blat X = 3630…4630 gł. 490. Po 50 do RG-A i O11. | Dwie półki o szerokości blatu nad tablicą, spody +1859 i +2159. Dolne poziomy na pojemniki. Przed zamówieniem sprawdzić otwarcie drzwi RG-A, mocowanie półek, ciężar imadła i dostęp do gniazda. |
| G2-04 | Osie pojazdów X = 1810 i 4720. Touran I GP i Rio III sedan wg [źródeł G1](Rejestr_G1.md). | Generacja VW i rozpiętość lusterek do pomiaru. Za Kią 980 do blatu, 1150 do O11. Za VW 1206 do uchwytu RG-E. |
| G2-05 | EV testowe 4500 × 2000, przód Y = −750. | Przy długości 4550 ze starego wariantu do blatu zostaje 855, poniżej projektowych 900. Przesunięcie auta do przodu ogranicza manewr kosiarki. Sprawdzić porty i drzwi po wyborze samochodów. |
| G2-06 | Falownik przeniesiony ze strefy stołu na zachód obok BESS. | Od obudowy do BESS 300, do krawędzi otworu O2 tylko 12 w osi Y. Nad BESS wariant próbny zostawiał 19 w osi X przy prowadnicy. Od BESS do obrysu Tourana jest 257. Wymagana ocena producenta i projektanta WE, w tym zabezpieczenie przed uderzeniem. Do serwisu zwolnić stanowisko A. |

### Koordynacja punktów z WE

| Punkt | X / Y / Z | Obwód i odniesienia do rev2 | Do ustalenia |
|---|---|---|---|
| W8 | 145 / −4460 / 1200 | RG-Q03, C127 i C302 | Bez zmiany, jedna ładowarka 11 kW z DLB jako założenie |
| W9 | 7500 / −4780 / 1200 | Rezerwa RG-Q04, C128 i C303 | Za rowerami. Puszka, Ø50 z pilotem i Cat.6 w Ø25. Przed drugim etapem sprawdzić obudowę, kabel i drzwi domu |
| W10 | 257 / −1784 / 1450 | RG-Q19 i RG-Q22, C129–132, C342, C304 | Zmiana tras PV, EPS, komunikacji i połączenia z BESS względem rev2 |
| GN33 | 140 / −3690 / 1100 | RG-Q16, C135 | Próba z tylnymi drzwiami i wtyczką |
| GN34 | 4335 / −6645 / 1100 | RG-Q16, C136 | Nad stołem. Przeliczyć pętlę od GN33 |
| W12 | 141 / −3960 / 1100 | RG-Q15, C134 | CEE pod O2, sprawdzić przewody i tylne drzwi |
| UP-RG | 3140 / −6545 / 1100 | C440 i C441 | Końcówka wewnątrz RG-A zgodnie z opisem. Pozycja bazowa wypadała w otworze D3 |

Długości z rev2 wymagają przeliczenia po wyborze tras. Nie są podstawą zamówienia. Pozostaje rozbieżność strumieni opraw 3000/4000 lm z G1, szacunek 125/165 lx. Nie wykonano fotometrii ani projektu zabezpieczeń. Modele aut i osprzętu są poglądowe. Widoki b, c, d, e i h pokazują wyposażenie bez samochodów.

## Kontrola

Scenariusze SC-24 i SC-24E sprawdzają geometrię. Osobę Ø600 sprawdzono osobno na dojściach i przy stole, drzwi kierowców obecnych aut pojedynczo na 750. Przy otwartych szufladach i podczas pracy w przejściu nie zakładać jednoczesnego mijania się. Obwiednie rowerów są podzielone na dolną i górną część. Obrót sprawdzany co najwyżej co 2° z buforem 0,4. Minimum 11,6 przy mijaniu sąsiedniej kierownicy to wyłącznie wynik modelu. Ruch wymaga bocznego przestawienia. Nie zasymulowano przyczepności opon, rąk prowadzącego, toru skrętu przedniego koła, wjazdu aut, klap i jednoczesnego otwierania wszystkich drzwi. **Zalecana próba 1:1 przed akceptacją.**

Odtworzenie w pt2 przez scal_dom.py --model, garaz_g2.py, cad_garaz.py, CADCraft z layoutu F-1.15 na A1 1:1 z fit=false, Blender 5.2.5 LTS w trybie --factory-startup z render_garaz.py -- 1920 140 i album_garaz.py. Osiem ujęć Cycles CUDA z próbkowaniem adaptacyjnym i limitem czasu. Otworzono ponownie scenę z 8 kamerami i 16 spakowanymi zasobami. Miniatura systemowa poza projektem nie zapisała się. Kontrola rysunku obejmuje 218 napisów i 71 wymiarów. Testy są w Srodowisko/testy/test_garaz_g2.py.
