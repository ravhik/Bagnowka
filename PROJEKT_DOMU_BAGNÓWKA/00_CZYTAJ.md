# Bagnówka • Dokumentacja parteru i poddasza

**D01  /  16 grudnia 2026  /  do uzgodnień branżowych. Wstrzymane do realizacji.**

Inwestor przyjął P4 F bez wnęki za lodówką oraz układ PD07B z siłownią PD09. W pokoju 2.05 położenie podpory pozostaje warunkowe. T04 w siłowni jest mechanicznym wyciągiem treningowym. Nie przewidziano dla niego zasilania QT. Bez ciągłego sufitu podwieszanego. Lokalne płaszczyzny pod skosami i obudowy wymagają koordynacji. Projekt nie zawiera zestawienia zakupowego ani wyceny.

## Jak odszukać punkt

Po rozpakowaniu otwórz [podgląd lokalny](00_Podglad_D01.html). Wpisz np. **KL25** przy schodach, **GN43** dla bieżni lub **C074** dla czujnika w salonie. Wybierz symbol na rzucie, aby odczytać najbliższy punkt wyświetlanej branży. Pozycje współdzielone wyszukuj po ID. Zakładki pokazują również klawisze, sceny, obwody, rezerwy i zmiany. Widok jest pomocą do czytania, bez dostępu do urządzeń. Rysunki i tabele źródłowe znajdziesz poniżej.

| Dokument | Zakres |
| --- | --- |
| [00 • Opis i Smart Home](00_Opis_techniczny_i_Smart_Home.pdf) | Str. 3–4 decyzje i GK, 5–13 zasilanie i obliczenia, 14–21 sterowanie oraz sceny, 22–23 CO, 24–27 zmiany, odbiory i ograniczenia |
| [01 • Rzuty A2](01_Rzuty_A2_1-50.pdf) | A meble i GK, L światło i klawisze, G gniazda i zasilanie, T teletechnika, H HVAC. Sufiks 01 oznacza parter, 02 poddasze. Druk 100%, 5 m na belce musi dać 100 mm |
| [02 • Karty pomieszczeń](02_Karty_22_pomieszczen.pdf) | 15 pomieszczeń na parterze i 7 na poddaszu. Współrzędne w mm od osi 1/A, X na wschód i Y na północ. H od gotowej posadzki danego piętra |
| [03 • Tabele techniczne](03_Tabele_techniczne_D01.xlsx) | 29 zakładek. 292 punkty parteru i 144 poddasza, 87 obwodów wraz z zasilaniami i stykami rev2, 492 odcinki, 465 powiązań punktów z torami, 186 pozycji wnętrz, 33 pętle CO, 26 stacji, 13 scen, 14 planowanych prób |
| [04 • Album](04_Album_wnetrz.pdf) | Dwie aksonometrie i pięć zbliżeń brył parteru z Blendera, dalej 22 podpisane kadry z P4 i rewizji poddasza. Brak nowych perspektyw fotorealistycznych każdego pokoju. Widoki poglądowe, bez symulacji fotometrycznej |
| [05 • Porównanie ze źródłami](05_Zalaczniki_zrodlowe_do_porownania.pdf) | Wybrane archiwalne schematy rev2 i arkusze wnętrz. Nie używać do tyczenia. Dawne GN81, GN82, GN83 w E4B/E5 odpowiadają GN89, GN90, GN91. Numery P4 zachowano |
| [CAD](05_CAD/DWG/) i [pojedyncze arkusze](05_CAD/PDF/) | DWG, PDF i roboczy DXF. Identyfikatory mebli i punktów rozpatrywać w ramach ich branży |
| [Raport](06_Kontrola/Raport_D01.txt) i [rejestr](07_Zrodla/projekt.yaml) | Kontrola spójności wydania i zmiany P-145–P-162. Status propozycji sprawdź w arkuszach Zmiany i Zgody P4 |

Długości odcinków są wartościami projektowymi lub założeniami. Arkusz Połączenia pokazuje następstwo elektryczne od lokalnego źródła. Nie sumować powtarzanych wspólnych odcinków. Trasy z PD07, grupy zacisków i encje mają charakter odniesienia do poprzedniego opracowania. Oznaczenie D- identyfikuje odcinki dodane do uzgodnienia. Wspólne punkty i szyny mogą mieć jeden numer toru. Kolumny odczytuj łącznie z uwagami przy punktach.

## Co trzeba uzgodnić

1. **Architekt, konstruktor i instalacje sanitarne.** W próbie P4 F droga do spiżarni z zakupami ma 699 mm wobec celu 750 mm. Sprawdzić możliwość poszerzenia otworu D4 do 950 mm i nadproże Z-1 oraz zmianę S1 według Z-3. Warunkiem PD07B jest pisemna decyzja o podporze. Potwierdzić mocowanie W17 do konstrukcji, skropliny i dostęp. Uzgodnić okap, napływ powietrza, przypisania TS08, TS11, TS17 i stronę CO02.
2. **Projektant elektryczny z uprawnieniami.** Dostarczyć warunki OSD, układ zasilania, dane zwarciowe, karty urządzeń i falownika, parametry EPS oraz agregatu i pomiary tras. W obliczeniu skrajnym wybranych obwodów L3 osiąga 32,4 A dla kuchni oraz 41,1 A z sauną przy założeniu 3 × 32 A z rev2. Przeliczyć pełny bilans faz, zrzuty, pracę wyspową, ochronę, selektywność, obciążalność, spadki i zwarcia. Wstępny filtr Zs sygnalizuje RG-Q01, RG-Q11, RG-Q22 i RG-Q34. Przeanalizować zatrzymanie bieżni GN43 przy utracie B2. Wyznaczyć strefy mokre i sprawdzić saunę. Opracować fizyczne trasy i przepusty, schematy wykonawcze, zaciski i żyły oraz bilans cieplny szaf.
3. **Integrator.** Przyjąłem ocenę rezerwy osobno dla każdego rodzaju kanału na każdym module. Poniżej 30% wypadają RPral/PWM2, R-AUT/PWM1, R-AUT/DIM1 i, przy założeniu dwóch wyjść, RP1/DM1 i DM2. Zweryfikować wersje urządzeń, rozbudować lub uzgodnić odstępstwo. Sprawdzić lokalne gesty J4, G4 i SM7 na stole, następnie 14 prób z zakładki Odbiory. Nie wykonywano uruchomienia ani walidacji ESPHome. Katalog 06_Kontrola/P4 zawiera wyniki testu starego pilotażu, których nie należy wgrywać do urządzeń.
4. **Przed podpisaniem.** Uzupełnić inwentaryzację, przekroje, geometrię pod skosami, kolizje 3D i testy przejść z ludźmi poza P4. Zlecić projektantowi i sprawdzającemu weryfikację oraz podpisanie uzgodnionego wydania. Puste pola podpisów i prób pozostają do wypełnienia przez właściwe osoby.

## Zalecane narzędzia

Do przeglądania wystarczą przeglądarka, czytnik PDF i arkusz kalkulacyjny. Dla projektu wykonawczego warto zlecić projektantowi obliczenia np. w Caneco BT lub SIMARIS design z oddzielną analizą źródeł rezerwowych, a oświetlenie w DIALux evo na plikach IES/LDT konkretnych opraw. Wymagać modelu koordynacyjnego IFC z raportem kolizji i przekrojami poddasza. Dla końcowych wizualizacji uzupełnić model Blender o rzeczywiste wysokości, wykończenia, stolarkę i fotometrię. Nie ma potrzeby kupowania programów do samego odbioru dokumentów.

## Źródła i kontrola

Podstawą są lokalne modele i dane Srodowisko, P4 F, PD01–09 z PD07B, Projekt wykonawczy rev2, Projekt wnetrz, Projekt sanitarny i Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md. [Wykaz kontrolny plików wejściowych](06_Kontrola/Wejscia_SHA256.txt) obejmuje też sąsiednie warianty YAML dla kontroli wersji. Pliki źródłowe pozostały bez zmian. Generator D01 w 07_Zrodla wymaga oryginalnego drzewa projektu. Dane i reguły zmieniaj w generatorze lub w uzgodnionym źródle YAML. Nie edytuj wtórnych DWG, CSV ani YAML ESPHome.

Katalog PKN wykorzystano do sprawdzenia zakresu [ochrony przeciwporażeniowej](https://sklep.pkn.pl/normy/pn-hd-60364-4-41-2017-09p.html), [sprawdzania instalacji](https://sklep.pkn.pl/pn-hd-60364-6-2016-07p.html) oraz [pomieszczeń z wanną lub prysznicem](https://sklep.pkn.pl/pn-hd-60364-7-701-2025-02e.html) z [A11](https://sklep.pkn.pl/normy/pn-hd-60364-7-701-2025-02-a11-2025-05e.html). Korzystano z opisów katalogowych. Pełne teksty, właściwe wydania i przepisy dla daty inwestycji ustali projektant.

Kontrola D01 porównuje zawartość skoroszytu, ID w DXF, PDF i kartach, współrzędne symboli PDF oraz format i belkę skali. DWG sprawdzono po nagłówkach. Z historycznego buduj.py wykonano cztery kroki dla P4. Pełnego potoku i historycznego komplet.py nie zaliczono dla całego domu. D01 ma własny test komplet.py i 12 testów kontrolnych. Sprawdzono logikę HTML w Node.js na symulowanym interfejsie. W środowisku roboczym Edge i Chromium nie wygenerowały obrazu strony, więc układ HTML wymaga kontroli na urządzeniu użytkownika.

Dokumentacja zawiera dane o zabezpieczeniach i układzie domu. Przechowuj ją lokalnie i udostępniaj jedynie uzgodnionym odbiorcom.
