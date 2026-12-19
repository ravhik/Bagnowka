# 1.03 · Pralnia W4

**20.12.2026 · Bramka 1 do akceptacji · Wersja funkcjonalna, nie do wykonania.**

[Rozwinięcia](01_funkcja/F-1.03_02_Rozwiniecia.pdf) · [Rzut i ergonomia](01_funkcja/F-1.03_01_Rzut.pdf) · [Przekroje i bilans RPral](01_funkcja/F-1.03_03_Przekroje_RPral.pdf) · [Wyciąg instalacji](03_instalacje/wyciag_instalacji.md)

| Bramka | Zakres |
|---|---|
| 1 · Funkcja | Trzy pary PDF i DWG, A2, 1:20, w mm. W4 zastępuje W3. Inwestor wybrał pełną deskę przy oknie i pozostawienie RPral na SW09 przy wejściu. Wielkość obudowy i detale zabudowy pozostają propozycją. |
| 2 · Wnętrze | Poprzednie wizualizacje są nieaktualne. Po akceptacji funkcji pokazać otwarte półki, odbiór zrzutu, oba położenia deski i suszarki oraz dostęp do instalacji. |
| 3 · Instalacje | Zaktualizowano bazę, osie GN3, GN4, ZA01 i oświetlenia półki, nakładkę oraz wyciąg. Starsze arkusze IE/IS i generatory W1/W2 pozostają nieaktualne. Wymagane uzgodnienia branżowe, projekt tras i aparatury. |

## Rejestr zmian 1.03-W4

Patrząc na SW09 od strony przeciwległej ściany, od wejścia ku oknu mamy 950 + 989 + 1270 + 180 = 3389 mm. Pozostają dwa gniazda na ścianie deski, okno FIX, brak zlewu i pełna wysokość pomieszczenia. Układ przejścia do sypialni pozostaje bez zmian.

| Element | W3 z 19.12 | W4 z 20.12 |
|---|---|---|
| Blat | 950 × 640 | Jeden odcinek 1939 × 640 × 32 na +900 nad CO02 i sortownikiem, aż do pralki. Przy dostępie do rozdzielnicy utrzymać blat pusty. |
| Rozdzielnica | Wysoka szafa techniczna szer. 950 | RPral nad blatem na tej samej ścianie. Obudowa szer. 550, osobne pole pomocnicze nad nią. Pełny bok gł. 540 od strony suszenia. |
| CO02 | Wspólna zabudowa techniczna | Własny wypinany panel pod blatem. Na rozdzielacz 12 pętli z LS02 przyjęto 860 × 135 × 700, od +140 do +840. Pod spodem blatu na +868 zostaje 28 mm. |
| Sortowanie | Moduł 950 | Moduł 989. Cztery niezależne wkłady 380 × 420 × 290, ok. 40 l użytkowo każdy. U góry kolorowe i czarne, niżej białe i sportowe. |
| Pion i AGD | 219 przy oknie | 180 na KS1. Pralka i suszarka przesunięte o 39 ku oknu. Od osi DN110 do ściany 85, promień 55 i założone 40 na osłonę z izolacją. Panel PR1 szer. 230 od strony okna. |
| Nad AGD | Półka i szafki | Trzy otwarte półki szer. 1250 na trzech pionowych szynach. Poziomy +1600, +1920 i +2240. LED pod dolną. Najwyższa na lekkie zapasy. |
| Zsyp WK-01 | Odbiornik z klapą | Niezależna obudowa z płyty 18 mm o rzucie 450 × 490. Spód +1450, dostęp z przodu do +1880, 550 nad blatem. |
| Suszenie ręczne | Pręty | [Gimi Brio 60 Super](https://www.rywalki.pl/suszarka-scienna-skladana-60-cm-id-2083) pomiędzy przegrodą i zsypem, szer. 600, wysięg 470, oś +1620. Luzy boczne 52 i 45. Do krawędzi blatu 170. Tylko odwirowane drobiazgi bez kapania. |

## Kolejność pracy i przejścia

1. Odebrać odzież z klapy do wkładu, podzielić pranie. Przy blacie zostaje 1330 mm, po wysunięciu jednego kosza o 450 pozostaje 880. Wyjąć wkład i zamknąć wysuw.
2. Pralka jest po lewej od suszarki. Przy zamkniętym AGD pozostaje 1160 mm. Ze złożoną deską otworzyć bębny na zewnątrz i stanąć pomiędzy skrzydłami. Przy 90° najmniejsze przejście ma 715 mm.
3. Drobne rzeczy rozwiesić nad blatem. Przed składaniem schować suszarkę ścienną i oczyścić blat. Do prasowania zamknąć oba bębny i rozłożyć deskę 1240 × 400 na +900 przy oknie, szerokim końcem przy GN6. Zostaje 780 mm. **Otwarta suszarka bębnowa i rozłożona deska zostawiają 335 mm. Tych czynności nie można łączyć.** Po ostudzeniu żelazka złożyć i zablokować deskę.
4. Przed serwisem usunąć odzież i kosze z blatu. Dostęp do RPral od przodu z zawiasem od SW10. Dostęp do CO02 pod blatem po zdjęciu oddzielnego panelu.

## RPral · warunki utrzymania lokalizacji

Pierwotna E14.4 rev2 przewidywała 11 × 24 M i gabaryt 900 × 2000 × 250. Opis W3 nie rozstrzygał faktycznego zapotrzebowania. W4 przyjmuje natynkową [Hager FWB72M2](https://hager.com/pl/katalog/produkt/fwb72m2-fwb-rozdz-kompl-7rz-182-m-ii-kl-n-t), szer. 550 × wys. 1100 × gł. 165, IP44, od +1000 do +2100. Stelaż 185 daje łączną głębokość 350 i cofnięcie frontu o 290 względem blatu. Bez kucia ścian.

- Z E14.4 przyjęto orientacyjnie 117 M, w tym trzy moduły [boneIO](https://boneio.eu/pl/docs/esp/products/esp_32_10/overview) po 12 M w grupach IO. Uwzględniono dodatkowe 2 M na proponowany DIM2 gabinetu. Wstępny układ rzędów 24 / 20 / 16 / 12 / 12 / 17 / 18 daje 119 z 182 M. Wolne 63 M to 34,6%. Dodatkowe 8 M obniży rezerwę do 30,2%. Pierwszy rząd ma tylko 2 M luzu i wymaga przegrupowania względem zalecenia 20% na rząd w E14.4.
- Bilans nie uwzględnia wszystkich zacisków, przegród ani pola pomocniczego. Na LZ1 i baterie zarezerwowano osobno 550 × 350 × 450 od +2150 do +2600. Przed doborem potwierdzić dostęp do obsługi na wysokości, ciężar, chłodzenie, separację obwodów, promienie gięcia, przejścia kabli, rezerwy i autonomię. W razie braku miejsca zwiększyć obudowę i ponownie sprawdzić suszarkę ścienną.
- [PN-HD 60364-7-701](https://sklep.pkn.pl/pn-hd-60364-7-701-2025-02e.html) dotyczy lokalizacji z wanną lub prysznicem. W pralni brak obu. Projektant elektryczny z projektantem sanitarnym ocenią ryzyko wycieku, rozbryzgów i kondensacji oraz dobiorą ochronę z uwzględnieniem [wpływów zewnętrznych](https://download.se.com/files?p_Doc_Ref=Electrical_installation_guide#page=165). Wywiew W-1.03 50 m³/h, TH01, WP1, ZA01, przegroda i deklaracja IP44 obudowy nie potwierdzają bezpieczeństwa zabudowy. Brak pomiarów wilgotności. Sprawdzić dostęp nad blatem, szczelność przepustów, kierunek otwierania i właściwe przepisy według Q-K1. **Do czasu weryfikacji przez uprawnionych projektantów nie zamawiać obudowy ani zabudowy.**

## Pozostałe warunki do potwierdzenia

- **IS** sprawdzi rzeczywiste wymiary CO02 z armaturą, łuki rur i dojście od frontu na podstawie [poradnika KAN-therm, s. 89](https://kan-therm.com/media/2025/05/www-KAN_poradnik-OP-2026-V2.pdf#page=89). Zweryfikuje KS1, rewizję PR1 na +1100, długości węży, skropliny, wpust i wyłączenia podłogówki.
- **Konstruktor i dostawcy** sprawdzą SW09 (R-B02), mocowania półek, deski i suszarki, otwór WK-01 Ø300 w osi 11920, −6760 wg P-105 oraz blokadę wrzutni przy odbiorze i dostęp do zatoru. Otwór wymaga zgody konstruktora.
- **Dostawca AGD** potwierdzi stałe podesty +450, drgania, mocowanie, wentylację, filtr, zawiasy, gniazda za wyjmowanymi szufladami i drogę demontażu. Wymiary referencyjne według [Bosch WGB2440EPL](https://media3.bosch-home.com/Documents/specsheet/pl-PL/WGB2440EPL.pdf) i [Bosch WQB245ASPL](https://media3.bosch-home.com/Documents/specsheet/pl-PL/WQB245ASPL.pdf). Zakup otwarty.
- **Inwestor i stolarz** sprawdzą w próbie 1:1 zasięg do klapy, prętów i półek oraz wygodę blatu i deski na +900. Rekomendowana próba z własnym koszem, pościelą i żelazkiem.

## Podstawa i kontrola

PW K K-2, W01, PB O3 i D2, baza budynku i architektury z tynkiem 15 mm. W świetle 1970 × 3389 × 2800 mm, ok. 6,68 m². Bez obniżenia sufitu. Pozostałe wymiary bez wskazanej karty są założeniami W4. Model przyjmuje osobę Ø600 i odsunięcie osi zawiasu bębna 220 mm. Nie przeprowadzono pomiarów na budowie ani prób fizycznych.

Źródła w `pokoj.yaml`, bazie domu, `pt2/pralnia_funkcja.py` i `pt2/cad_pralnia_funkcja.py`. Kontrola obejmuje 102 wymiary, oględziny trzech PDF i 15 testów `test_pralnia_funkcja.py`. Synchronizacja `scal_dom.py --model` wykonana z uwagami ogrodu KT-15 i KT-16. Zbiorcza kontrola ergonomii 23/24 z warunkiem dla spiżarni. Bez pełnej przebudowy BIM i publikacji całego domu.
