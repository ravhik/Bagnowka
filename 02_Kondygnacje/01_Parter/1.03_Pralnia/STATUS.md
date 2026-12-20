# 1.03 · Pralnia W5

**20.12.2026 · Bramka 2 · Wnętrze W5 do akceptacji · Opracowanie koncepcyjne.**

[Album wnętrza W5](02_wnetrze/W5/1.03_Pralnia_W5.pdf) · [Rozwinięcia](01_funkcja/F-1.03_02_Rozwiniecia.pdf) · [Rzut i ergonomia](01_funkcja/F-1.03_01_Rzut.pdf) · [Przekroje i bilans RPral](01_funkcja/F-1.03_03_Przekroje_RPral.pdf) · [Szafka, kosze i dostęp do KS1](01_funkcja/F-1.03_04_Dostep_i_KS1.pdf) · [Wyciąg instalacji](03_instalacje/wyciag_instalacji.md)

| Bramka | Zakres |
|---|---|
| 1 · Funkcja | Cztery pary PDF i DWG, A2, 1:20, w mm. W5 zastępuje W4. Inwestor wybrał pełną deskę przy oknie i pozostawienie RPral na SW09 przy wejściu. Wielkość obudowy i detale zabudowy pozostają propozycją. |
| 2 · Wnętrze | Na prośbę inwestora układ W5 przyjęto do wizualizacji. Obowiązuje wyłącznie zestaw w katalogu `02_wnetrze/W5/`. Wcześniejsze kadry w katalogu nadrzędnym są nieaktualne. |
| 3 · Instalacje | Zaktualizowano bazę, osie CO02, LS02 i C430, nakładkę oraz wyciąg. Starsze arkusze IE/IS i generatory W1/W2 pozostają nieaktualne. Wymagane uzgodnienia branżowe, projekt tras i aparatury. |

## Bramka 2 · Wizualizacje z 20.12.2026

| Widok | Co ocenić |
|---|---|
| [Zabudowa na wprost](02_wnetrze/W5/W5_b_Zabudowa.png) | Proporcje szafki, blatu i AGD. Widok przekrojowy przez SW11, aby objąć całą ścianę. |
| [Od wejścia](02_wnetrze/W5/W5_a_Wejscie.png) | Przejście do okna przy podniesionej desce. |
| [Zsyp i suszarka](02_wnetrze/W5/W5_c_Blat_i_zsyp.png) | Klapa uniesiona, rozłożone pręty, cztery kosze na podłodze. |
| [AGD wieczorem](02_wnetrze/W5/W5_f_Pralka_i_suszarka.png) | Regulowane półki na trzech szynach i światło pod dolną półką. |
| [Prasowanie](02_wnetrze/W5/W5_e_Prasowanie.png) | Deska opuszczona, przewód od GN6 przy ścianie. |
| [Dostęp serwisowy](02_wnetrze/W5/W5_d_Serwis.png) | Otwarte pola środkowe i dolne. Zdjęta osłona CO02, odsunięte kosze 2–4. |

**Propozycja wykończenia.** Matowe fronty w odcieniu lnu, dąb na blacie, półkach i wykończeniu podestów, metalowe uchwyty w odcieniu brązu. Kosze z płótna z brązowymi uchwytami. Wkłady, dodatki i zieleń za oknem ilustrują skalę i kolorystykę. Przed zamówieniem sprawdzić próbkę frontu i drewna przy świetle dziennym i pod LED.

**Granice opracowania.** Wygląd paneli AGD, okucia deski i klapy, szczeliny wentylacyjne oraz wnętrza techniczne mają charakter poglądowy. Aparaty pokazano według wstępnej zajętości siedmiu rzędów. Rysunki branżowe ustalą osprzęt, mocowania i trasy. Wizualizacje nie zmieniają wymiarów W5 ani wymagań odbiorowych.

**Odtworzenie.** W `Srodowisko/narzedzia/pt2` uruchomić `pralnia_wiz.py` Pythonem projektu, następnie `render_pralnia_w5.py` w Blenderze 5.2 z argumentami `-- abcdef 1920 140`. Po oględzinach sześciu kadrów w buforze `Srodowisko/_build/W5/widoki/1920` uruchomić `pralnia_album.py --publikuj` Pythonem projektu. Kontrola zestawu w `Srodowisko/testy/test_pralnia_wiz.py`. Materiały dębu i modele roślin CC0 z lokalnej biblioteki Poly Haven.

## Rejestr zmian 1.03-W5

Na ścianie zachodniej od wejścia ku oknu mamy 640 + 1299 + 1270 + 180 = 3389 mm. Inwestor zaproponował kosze na podłodze, przeniesienie CO02 w stronę pralki i szafkę gospodarczą przy wejściu. Przyjmuję cztery kategorie jak w W4. RPral zostaje na SW09. Układ przejścia do sypialni i pozostałe ściany bez zmian.

| Element | W4 | W5 |
|---|---|---|
| Przy wejściu | RPral nad blatem i CO02 | Szafka szer. 640 do sufitu z pełnym bokiem gł. 640 od prania. Lico cofnięte o 230. Osobne pary frontów do dolnego schowka, RPral i górnego pola technicznego. Dolne półki na +360 i +630 do suchych akcesoriów. |
| Blat | 1939 × 640 od wejścia | 1299 × 640 × 32 na +900 od szafki do pralki. W zamian za 640 mm blatu zyskujemy zamknięty schowek i bezpośredni dostęp do elektryki. Rezerwa 40 × 40 na usztywnienie przedniej krawędzi. Stolarz sprawdzi ugięcie i podpory. |
| Pod blatem | Cztery szuflady 2 × 2 | Wnęka 1281 w świetle po odjęciu prawego boku 18. Bez cokołu i przegród. Cztery [kosze referencyjne](https://appat.pl/produkt/kosz-na-pranie-skladany-60-l-z-uchwytami-do-lazienki-ap-19148602849) 300 × 400 × 500 krótkim bokiem do przejścia. Odstępy od lewej 16 / 16 / 16 / 16 / 17. Sprawdzić po napełnieniu. |
| CO02 | Przy wejściu, oś Y −7830 | Oś Y −6870, przesunięcie o 960 ku pralce i do ściany. Rezerwa 860 × 135 × 700 od +140 do +840 za trzema prawymi koszami, 75 do modułu pralki. Zostaje 28 pod blatem i 80 za koszami. Zdejmowana osłona, bez skrzydła w głębi wnęki. |
| KS1 | Wysoki pas techniczny gł. 730 | Wysoka osłona tylko w narożniku 340 × 180 za suszarką. Dalej niska obudowa 390 i dostęp przez panel 230 do +1350. Rozwiązanie rewizji wymaga uzgodnienia z IS. |

**KS1** to pion kanalizacyjny Ø110 z łazienki 2.03, z wywiewką ponad dach. [PW IS WK-01](../../../00_Wejscie/Projekt%20sanitarny/PDF/WK-01_Woda_i_kanalizacja_parter.pdf) podaje rewizję +300. Oś 11900, −5000 pozostaje bez zmian. Od ściany do osi 85, promień 55 i założone 40 na izolację i płytę dają pas 180. Za AGD dostęp do korka byłby utrudniony. Na arkuszu 04 pokazano propozycję doprowadzenia czyszczaka do panelu R07 przy oknie pod przyłączem PR1. Przed zamówieniem sprawdzić średnice kielichów, kierunek obsługi i przejście narzędzia. Samo zdjęcie panelu oddalonego od pionu nie gwarantuje dostępu.

## Kolejność pracy i przejścia

1. Odebrać odzież z klapy WK-01 na +1450. Rozdzielić ją do otwartych koszy od lewej na sportowe, białe, czarne i kolorowe. Od górnej krawędzi do wzmocnienia pozostaje 328. Kosze cofnięte o 25 względem blatu. Na co dzień przejście 1330, po przesunięciu jednego kosza o 450 pozostaje 905 mm. Do sortowania wystarcza dostęp z góry.
2. Pralka jest po lewej od suszarki. Przy zamkniętym AGD pozostaje 1160 mm. Ze złożoną deską otworzyć bębny na zewnątrz i stanąć pomiędzy skrzydłami. Przy 90° najmniejsze przejście ma 715 mm.
3. Drobne rzeczy rozwiesić nad blatem. Przed składaniem schować suszarkę ścienną i oczyścić blat. Do prasowania zamknąć oba bębny i rozłożyć deskę 1240 × 400 na +900 przy oknie, szerokim końcem przy GN6. Zostaje 780 mm. **Otwarta suszarka bębnowa i rozłożona deska zostawiają 335 mm. Tych czynności nie można łączyć.** Po ostudzeniu żelazka złożyć i zablokować deskę.
4. Do obsługi CO02 odstawić kosze 2–4 i wypiąć osłonę. Pierwszy kosz może zostać. Do obsługi RPral otworzyć środkowe fronty i stalowe drzwiczki, bez przestawiania koszy. Pozostawić dostęp do przycisku i czujników przy wejściu.

Pozostają deska przy oknie FIX, dwa gniazda na ścianie deski, pralka i suszarka na proponowanych podestach, otwarte półki na szynach +1600 / +1920 / +2240, LED pod pierwszą, obudowa zsypu z płyty 18 i [suszarka ścienna](https://www.rywalki.pl/suszarka-scienna-skladana-60-cm-id-2083) szer. 600 z wysięgiem 470 na +1620. Luzy boczne przy suszarce 34 i 45 mm. Rozwieszać tylko odwirowane drobiazgi bez kapania. Bez zlewu.

## RPral · warunki utrzymania lokalizacji

Pierwotna E14.4 rev2 przewidywała 11 × 24 M i gabaryt 900 × 2000 × 250. Opis W3 nie rozstrzygał faktycznego zapotrzebowania. W5 przyjmuje natynkową [Hager FWB72M2](https://hager.com/pl/katalog/produkt/fwb72m2-fwb-rozdz-kompl-7rz-182-m-ii-kl-n-t), szer. 550 × wys. 1100 × gł. 165, IP44, od +1000 do +2100. Stelaż 185 daje łączną głębokość 350 i odległość 60 do lica szafki. Oś obudowy przesunięta o 20 ku pralce w obrębie tego samego pola dla luzu przy zawiasie. Bez kucia ścian.

- Z E14.4 przyjęto orientacyjnie 117 M, w tym trzy moduły [boneIO](https://boneio.eu/pl/docs/esp/products/esp_32_10/overview) po 12 M w grupach IO. Uwzględniono dodatkowe 2 M na proponowany DIM2 gabinetu. Wstępny układ rzędów 24 / 20 / 16 / 12 / 12 / 17 / 18 daje 119 z 182 M. Wolne 63 M to 34,6%. Dodatkowe 8 M obniży rezerwę do 30,2%. Pierwszy rząd ma tylko 2 M luzu i wymaga przegrupowania względem zalecenia 20% na rząd w E14.4.
- Bilans nie uwzględnia wszystkich zacisków, przegród ani pola pomocniczego. Na LZ1 i baterie zarezerwowano osobno 550 × 350 × 450 od +2150 do +2600. Przed doborem potwierdzić dostęp do obsługi na wysokości, ciężar, chłodzenie, separację obwodów, promienie gięcia, przejścia kabli, rezerwy i autonomię. W razie braku miejsca zwiększyć obudowę i ponownie sprawdzić suszarkę ścienną.
- [PN-HD 60364-7-701](https://sklep.pkn.pl/pn-hd-60364-7-701-2025-02e.html) dotyczy lokalizacji z wanną lub prysznicem. W pralni brak obu. Projektant elektryczny z projektantem sanitarnym ocenią ryzyko wycieku, rozbryzgów i kondensacji oraz dobiorą ochronę z uwzględnieniem [wpływów zewnętrznych](https://download.se.com/files?p_Doc_Ref=Electrical_installation_guide#page=165). Wywiew W-1.03 50 m³/h, TH01, WP1, ZA01, przegroda i deklaracja IP44 obudowy nie potwierdzają bezpieczeństwa zabudowy. Brak pomiarów wilgotności. Sprawdzić otwarcie frontów przy sterowaniu na SW10, wentylację szafki, szczelność przepustów, kierunek otwierania i właściwe przepisy według Q-K1. **Do czasu weryfikacji przez uprawnionych projektantów nie zamawiać obudowy ani zabudowy.**

## Pozostałe warunki do potwierdzenia

- **IS** sprawdzi rzeczywiste wymiary CO02 z armaturą, łuki rur, dojście od frontu i długości 12 pętli w tym doprowadzeń do gabinetu po zmianie położenia rozdzielacza na podstawie [poradnika KAN-therm, s. 89](https://kan-therm.com/media/2025/05/www-KAN_poradnik-OP-2026-V2.pdf#page=89). Zweryfikuje KS1, rewizję PR1 na +1100, długości węży, skropliny, wpust i wyłączenia podłogówki.
- **Konstruktor i dostawcy** sprawdzą SW09 (R-B02), mocowania półek, deski i suszarki, otwór WK-01 Ø300 w osi 11920, −6760 wg P-105 oraz blokadę wrzutni przy odbiorze i dostęp do zatoru. Otwór wymaga zgody konstruktora.
- **Dostawca AGD** potwierdzi stałe podesty +450, drgania, mocowanie, wentylację, filtr, zawiasy, gniazda za wyjmowanymi szufladami i drogę demontażu. Wymiary referencyjne według [Bosch WGB2440EPL](https://media3.bosch-home.com/Documents/specsheet/pl-PL/WGB2440EPL.pdf) i [Bosch WQB245ASPL](https://media3.bosch-home.com/Documents/specsheet/pl-PL/WQB245ASPL.pdf). Zakup otwarty.
- **Inwestor i stolarz** sprawdzą w próbie 1:1 zasięg do klapy, prętów i półek oraz wygodę blatu i deski na +900. Rekomendowana próba z własnym koszem, pościelą i żelazkiem.

## Podstawa i kontrola

PW K K-2, W01, PB O3 i D2, baza budynku i architektury z tynkiem 15 mm. W świetle 1970 × 3389 × 2800 mm, ok. 6,68 m². Bez obniżenia sufitu. Pozostałe wymiary bez wskazanej karty są założeniami W5. Model przyjmuje osobę Ø600 i odsunięcie osi zawiasu bębna 220 mm. Nie przeprowadzono pomiarów na budowie ani prób fizycznych.

Źródła w `pokoj.yaml`, bazie domu, `pt2/pralnia_funkcja.py` i `pt2/cad_pralnia_funkcja.py`. Kontrola obejmuje 128 wymiarów, oględziny czterech PDF i 23 testy `test_pralnia_funkcja.py`. Synchronizacja `scal_dom.py --model` wykonana z uwagami ogrodu KT-15 i KT-16. Zbiorcza kontrola ergonomii 23/24 z warunkiem dla spiżarni. Spadki przyborów 15/15, napięcia 17/17 na dotychczasowych długościach. Przeliczenie 18 pętli nie obejmuje nowego trasowania. Bez pełnej przebudowy BIM i publikacji całego domu.
