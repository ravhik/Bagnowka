# Bagnówka · Sanitarne poddasza PD11

26.12.2026 · Wydanie koordynacyjne do sprawdzenia branżowego. **Wstrzymać montaż do zamknięcia warunków z rozdziału 6.** Obejmuje wodę, kanalizację, wentylację i saunę. Podłogówkę pokazują arkusze `CO-2.xx`. Szafa RP1 jest w strychu 2.07 (P-251). Położenia T04 i TP06, rozwiązanie kabiny i zmiana W-02 są propozycjami. Prace dotyczą siedmiu pomieszczeń poddasza. Audyt Smart Home odłożony do zakończenia projektu wnętrz.

[13 arkuszy A1](Instalacje_PD11.pdf) · [Tabele](Obliczenia_PD11.xlsx) · [Arkusze wspólne PDF i DWG](Detale_PD11/) · [Dane PD11](../../01_Baza_Domu/instalacje/poddasze_co_PD11.yaml)

## 1. Strych techniczny: RP1, centrala i CO03 · 26.12.2026

**RP1 wisi natynkowo na pełnej ścianie SP08 w strychu 2.07, od holu jest gładka ściana** (P-250, P-251, polecenia inwestora). Ściana ma 120 mm, szafa 165, więc wnęka była błędem. Całą rekuperację zamyka jedna ściana-szafa, magistrala CO leży tylko w podłodze (P-252): [IS-14](Detale_PD11/IS-14.pdf). Szczegóły na [IS-08](Detale_PD11/IS-08.pdf), centrala i skrzynki na [IS-12](Detale_PD11/IS-12.pdf), dane i kontrole w [strych_techniczny.yaml](../../01_Baza_Domu/instalacje/strych_techniczny.yaml).

| Miejsce szafy | Wysokość w miejscu obsługi | Ocena |
|---|---:|---|
| Ściana strychu, obsługa z holu | 2330 do 2500 mm | **Przyjęte.** |
| Wewnątrz strychu 2.07 | 1570 do 1980 mm | Brak miejsca na stojącą osobę. Odrzucone. |
| Siłownia 2.06 | 2235 mm | Szafa wolnostojąca obok sprzętu. Zastąpione. |

- **RP1:** gabaryt według Hager univers FWB74S, natynkowa, 1050 × 1100 × 165, 336 modułów, zajęte 202, wolne 40 %. X 6100–7150, H 430–1530. Otwarte skrzydło 525 ma 80 mm zapasu pod skosem. Przed szafą 1438 mm do regału, przy otwartych drzwiach 913 mm. Wysokość 400 mm przed szafą 1682, dłuższa praca na stołku. Bez wnęki i kucia. Kable wchodzą od góry za zdejmowaną płytą, nad szafą mur kończy się 60 mm niżej (P-253, [IS-15](Detale_PD11/IS-15.pdf)). WE sprawdza temperaturę w szafie, selektywność i układ aparatów.
- **Centrala:** ComfoAir Q600 ERV, orientacja L, na ramie podłogowej H 330 bez kotew (pod nią przechodzą trzy kanały), 1 m wolnego przed frontem. Wymiennik entalpiczny nie potrzebuje odpływu skroplin. Obwód RP1-Q10 zmieniony z B10 na B16, bo z nagrzewnicą wstępną centrala bierze 12,7 A (P-244).
- **Skrzynki:** cztery zestawy ComfoWell 520 z tłumikami. WP 210, NP 300, WG 190 i NG 205 m³/h, najwyżej 10 przyłączy na płytę. WS sprawdza spręż i hałas przy 505 m³/h.
- **CO03:** 13 obwodów, szafka 1000 × 500 × 150 na SP10, przepływomierze 0–2,5 l/min (P-245). Przed szafką 1 m wolnego, praca w klęku.
- **Kanały poddasza** nie leżą w skosie ani w wełnie (P-247, P-250, polecenia inwestora). Nawiew SUP-P Ø160, wywiew ETA-P Ø125, wyrzut Ø200 i okap Ø200 idą z 2.07 przy podłodze przez SP08, tunelem w siedzisku H03 (blat H 340, w linii parapetu O8), w górę pionem SP12a 908 × 326 i nad jętkami pod kalenicą. Wyrzut ma w tunelu spadek 1 % do odskraplacza pod pionem, skropliny Ø25 schodzą otworem S1 do 1.14 (oś 3060 / −8690). Wariant TR-114 z projektu T1 ma wlot pod wyrzutem; przed jego przyjęciem przesunąć wlot do wolnego pola X 3045–3275. Skrzynka NG stoi na podeście nad holem, dostęp klapą 600 × 600. Droga i przekroje: [IS-13](Detale_PD11/IS-13.pdf).
- **Wyrzutnie:** wyrzut centrali X 5430 / Y −9165 i okap X 6330 / Y −8890, co najmniej 3 m od krawędzi dachu, pod którą są okna (WT 2002 § 152 ust. 12). Miejsce z projektu budowlanego było ok. 0,7 m od krawędzi nad oknami O8, więc zmianę zatwierdza projektant PB. Projektant ocenia też, czy okap podlega ust. 14 (uciążliwe zapachy, większa odległość).
- **Warstwa podłogi 140 mm** mieści wszystkie 161 skrzyżowań kanałów, wody, odpływów i CO, najwięcej 128 mm (P-248). Magistrala CO w strychu idzie po ścianie, bo w podłodze zabrakłoby 8 mm.

## 2. Siłownia · urządzenie T04 i nadciąg Poz-0.1

T04 to [Gorilla Sports 2974, wyciąg górny i dolny z siedziskiem](https://www.gorillasports.pl/wyciag-atlas-treningowy-do-sciany%2C3%2C4590%2C2974), mechaniczny przyrząd na obciążenia według P-144. Wymiary z karty 1200 × 560 × 1950. Wcześniejsze 52 mm to zapas **nad uproszczonym modelem górnej rolki**. Na całym prostopadłościanie o wysokości 1950 ten zapas nie występuje. Przesunięcie o 120 mm w stronę środka dachu daje ok. 69 mm więcej i pozostawia 1000 mm do T01. Sprawdzić położenie najwyższych elementów na rzeczywistym przyrządzie, ruch drążka, wniesienie, obciążenie i mocowanie. Oba obrysy T04 są wyłączone z rur. Nie przesunąć urządzenia na wolny pas 1730 × 2000 za bieżnią.

**Nadciąg.** Belka 240 × 400 na osi G ma wierzch +3,20, strop +3,00, gotowa posadzka +3,23 ([PW konstrukcji, K-2 i K-18](../../00_Wejscie/PW%20konstrukcji.pdf#page=28)). Nad belką zostaje 30 mm na wszystkie warstwy, po odjęciu 20 mm wykończenia tylko 10 mm. Zaprojektować lokalny detal podłoża z WK i dostawcą posadzki. Bez rur, bruzd, wierceń i zwykłej wylewki nad belką.

- Obrys bazowy X 9140–13780 i Y −13440…−13200. Ponieważ K-18 podaje długość całkowitą 4820, do testu przyjęto poszerzoną obwiednię X 8880–13960. Przed robotami wyznaczyć rzeczywiste końce z geodetą.
- Przejścia rur obok belki pokazuje arkusz [CO-2.06](2.06_Silownia/03_instalacje/CO-2.06_Podlogowka.pdf).
- Szczeliny przy obu krawędziach pasa, dylatacje progowe oraz podział holu w X 8160 skoordynować z dostawcą jastrychu. Założenie PD11 dla przejścia przez szczelinę to elastyczna tuleja długości co najmniej 300 mm z osią w szczelinie. Na dwóch bliskich krawędziach wykonać jedną dłuższą osłonę z zapasem 150 mm z każdej strony. Sprawdzić przekrój i średnicę po wyborze systemu. Nie prowadzić odcinków grzejnych przez szczeliny.

## 3. Podłogówka i przewody główne

Obowiązują arkusze `CO-2.xx` w pokojach. Do holu i 2.02 rury idą drzwiami D-2.07, do 2.03, 2.04 i 2.05 przez siłownię i drzwi D-2.06, na południe siłowni w tunelu za ścianką SP11b (P-249). Rury leżą w jednej warstwie jastrychu, żadne się nie krzyżują. Moc dla zasilania 36 °C. Moc skuteczna pomija pole pod stałą zabudową, a w 2.03 zawiera grzejnik W14.

| Pokój | Pętle CO03 | Straty W | Długość pętli m | Moc całej posadzki W | Moc skuteczna W |
|---|---|---:|---:|---:|---:|
| 2.01 | .01, .06 | 320 | 28 / 63 | 491 | 491 |
| 2.02 | .02, .03 | 526 | 74 / 75 | 670 | 636 |
| 2.03 | .04, .05 | 616 | 80 / 87 | 778 | 1130 |
| 2.04 | .07, .08 | 526 | 73 / 89 | 718 | 686 |
| 2.05 | .09, .10 | 410 | 66 / 61 | 579 | 555 |
| 2.06 | .11, .12 + .13 w szeregu | 903 | 75 / 90 | 1158 | 1158 |
| 2.07 | .14 | 205 | 41 | 450 | 450 |

W łazience 2.03 W14 jest potrzebny. Nie zwalniać jego położenia obok wanny do montażu bez sprawdzenia stref ochronnych i dopuszczenia konkretnego urządzenia. Moc sauny nie wchodzi do bilansu.

W siłowni wybrać cienką posadzkę sportową o oporze całego zestawu do 0,08 m²K/W i miejscowo zabezpieczyć strefy odkładania ciężarów. Ponowić obliczenia dla rzeczywistych mat, dywanów i łóżek z zamkniętym spodem.

**Przewody główne.** Dwie osie 26 × 3 z pionu S1 we wnęce SP12a w izolacji podłogi holem, tuleją pod SP08 przy X 7600 i pod szafkę CO03 (P-252), łącznie ok. 18,4 m w rzucie. Pion S1 wychodzi z kotłowni 1.14 (P-192): para CO, ZW, CWU i CYR, układ rur na [IS-S1](2.01_Komunikacja/03_instalacje/IS-S1_Pion_S1.pdf). Otwór w stropie 475 × 150 wymaga zgody WK. Spadek ciśnienia pionu i pompę P1 przeliczyć przy scaleniu. Wymaga sprawdzenia aktualnego parteru, oporów pionu, armatury, bufora, kształtek, korpusu rozdzielacza i całej charakterystyki. Przepływomierze muszą umożliwić odczyt i regulację także przy 0,60 l/min. Przy doborze porównać np. [typoszereg Uponor Vario S](https://brandportal.uponor.com/m/659ec092a8afbdbe/original/Uponor-SF-Vario-S-rozdzielacze-2024-PL-1160691.pdf), weryfikując gabaryt i zakres roboczy.

Chłodzenie wyłącznie w 2.01, 2.02, 2.04, 2.05 i 2.06. Moc jawna około 1,11 kW przy 18/21°C i powietrzu 26°C. To punkt obliczeniowy. Minimalną temperaturę podnieść do najwyższego punktu rosy aktywnych stref z rezerwą 2 K, jeśli wymaga tego wilgotność. Przy braku wiarygodnego pomiaru chłodzenie zablokować. Hol ma własną strefę LS03.Z6 z czujnikiem TS11, strych strefę Z7 z czujnikiem TS18 i stałą blokadą chłodzenia (P-246).

## 4. Sauna · zalecany wariant

[IS-09](Detale_PD11/IS-09.pdf) pokazuje piec, osłonę, otwieranie drzwi, ławę, dwa poziomy stopni, czujnik i kierunkowy dopływ. Wybrałbym **suchą saunę z izolowaną kabiną i piecem Harvia The Wall SW60E 6 kW**. Przy świetle 1900 × 1100 × 2020 kubatura to 4,22 m³. Po doliczeniu drzwi szklanych 690 × 1880 wychodzi 5,78 m³ według [metody Harvia](https://support.harvia.com/hc/en-gb/articles/27237366690460-How-do-I-select-the-correct-heater-power), w [zakresie SW60E 5–8 m³](https://www.harvia.com/en/products/HSWE600400/the-wall-sw60e-60-kw-steel). Nie zwiększać przeszklenia bez ponownego doboru. Kabina ma zmieścić skuteczną izolację, szczelną warstwę paroszczelną, szczelinę i okładzinę. Sprawdzić zachowanie wymiaru wewnętrznego po wykonaniu.

- Wysoka ława 900, podnóżek 440, pierwszy stopień 220. Dwa zdejmowane elementy niwelują zbyt duży pojedynczy stopień. Przy drzwiach przymierzyć wchodzenie i wychodzenie boso. Drzwi otwierane na zewnątrz bez blokady. Należy sprawdzić poręcz i bezpieczną odległość od rozgrzanego pieca w ruchu.
- Czujnik na osi pieca, 100 mm poniżej sufitu, zgodnie z [instrukcją The Wall §3.4.2, rys. 6](https://www.piscine-center.net/pdf/telechargement/74749/harvia-wall-installation-74749.pdf#page=65). Na tej samej ścianie kierunkowy nawiew wysoko, z odległością poziomą 660 mm i strugą od czujnika. [Harvia wymaga](https://support.harvia.com/hc/en-gb/articles/22159468429212-Temperature-sensor-installation) 500 mm dla wskazanego typu kierunkowego, a 1000 mm dla nawiewu dookoła. Ta lokalizacja wyklucza zwykły nawiewnik 360°.
- Zamiast otworu nisko pod piecem z W-02 przewidzieć niezależną gałąź nawiewu 25 m³/h i 30 m³/h wyciągu nisko, w przeciwległym końcu pod ławą. Różnica 5 m³/h z łazienki. Odniesienie do [wentylacji według Harvia](https://support.harvia.com/hc/lt/articles/21953036825628-Ventilation-in-the-sauna) to około sześciu wymian na godzinę rzeczywistej kubatury. Wentylacja pracuje podczas nagrzewania, kąpieli i osuszania. Wlot nie może chłodzić czujnika. Przewód gorący stalowy, izolowany i dostępny do czyszczenia.
- Wyciąg z łazienki 75 m³/h zamiast 50 (P-237). Łączny pobór z holu pozostaje 80. Wymaga zgodności akustycznej i przepływowej przy zamkniętych drzwiach. Bilans całego domu 505/505 m³/h: spiżarnia 50, kuchnia 80. Bez kabiny 480/480. Potwierdzić liczbę wyjść i spręż [Q600](https://www.zehnder.pl/pl/wentylacja/produkty/zehnder-comfoair-q600-st). Nazwa urządzenia nie potwierdza wydajności w punkcie pracy. Obowiązuje niższy z limitów PW i DTR całego toru. Bez potwierdzenia dopuszczenia wyciągu sauny przez dostawcę zastosować odrębny wyciąg odporny na temperaturę i ponowić bilans.
- W16 i zasilacze poza kabiną. Sterownik i zabezpieczenia producenta działają samodzielnie. Nie przewiduję uruchamiania pieca z HA. Ocenić przewody, Sa1 i AU07 w temperaturach roboczych. Dostawca potwierdzi wszystkie prześwity i czujnik dla dostarczonego kompletu pieca oraz sterownika.

## 5. Woda, kanalizacja i skropliny

[IS-10](Detale_PD11/IS-10.pdf) prowadzi wodę przez zachodnią część D-2.02, poza stopą Sd-1, do przepustu w działowej SP02, następnie po północnej stronie sauny. Odejścia zaizolować. Przeciwległe kierunki ZW i ciepłych rurociągów rozsunąć z uwzględnieniem ich otulin. Przy pionie S1 zweryfikować rozstaw osi na żywo. W obrębie 2.02 sprawdzić przekrój nad doprowadzeniami CO oraz separację termiczną zimnej wody. Na zmianach kierunku uwzględnić wydłużenia i punkty stałe. Po korekcie długości ponowić obliczenia cyrkulacji. Zestawione 40,9 l/h pochodzi z PW.

Najciaśniejsze miejsce w podłodze: X 3331, Y −8792 przy pionie S1. Krzyżują się tam kanały W-1.01 i W-1.14 oraz cyrkulacja CYR, razem 138 mm z 140, więc na tym skrzyżowaniu dać na CYR otulinę 6 mm. U3 i WC3 idą nad podłogą za ścianką kolankową SP11a, w osi Y −4450 (P-253). Poprzednia trasa biegła 2 cm przed stelażem WC, więc byłaby widoczna. U3 ma 6,2 m, dlatego DN75 i zawór napowietrzający w szafce. Pion KS1 na poddaszu przechodzi w przedściance A12 za ściankę kolankową i dalej na dach. Przedścianka A12 sięga do SP03. Odpływ wanny W1 obniżony na oś −115, bo leżał w jastrychu. Wpust WP3 przy kabinie sauny (X 9990, Y −6700, DN50, zamknięcie mechaniczne) łączy się z rurą N2 przy X 11500 (P-236). Osie startowe N2 −119 i WP3 −117, żeby rury leżały w izolacji pod ogrzewaniem. Przy KS1 zostaje teoretyczne 20 mm nad stropem do spodu przewodu. Koniecznie sprawdzić kielich, syfon i rzeczywisty trójnik. W1 i N2 wymagają uzgodnienia kolejności wpięć i kształtek wielowlotowych. Osi z arkusza nie traktować jako ostatecznych rzędnych trójników. Zsyp WK-01 zachowuje oś X 11920 / Y −6760 z pralni 1.03. Nie naruszać stropu bez zgody WK.

[IS-11](Detale_PD11/IS-11.pdf) zawiera gałęzie powietrzne oraz skropliny W17. Kanały sprawdzono w 3D z jętkami, słupkami, płatwią, kominem i skosem. Wymiary więźby potwierdzić na budowie. Skropliny W17 biegną w podłodze 2.05 do elewacji wschodniej, [IS-K2](../Klimatyzacja/IS-K2_Klimatyzacja_poddasze.pdf). Centrala z wymiennikiem ERV nie ma odpływu.

## 6. Warunki zwolnienia do realizacji i odbiór

| Odpowiedzialny | Przed wykonaniem | Dokument odbioru |
|---|---|---|
| Inwestor i architekt | Ustawienie T04, wykończenie podłogi, ławy i przeszklenie | Akceptacja wariantu |
| WK i wykonawca podłoży | Pomiar belki i stropu. Zaprojektować podparcie SP08 i SP10 nad grupami rur, przejście SP02, szczeliny, otwór pionu S1 i WK-01 | Uzgodnione przekroje, szablon i obmiar |
| WS | OZC po zamrożeniu wnętrz, R okładzin, rozdzielacz, pompa, cyrkulacja, wpięcia KS1, skropliny, spręż i temperatura wentylacji | Obliczenia końcowe i dobór z DTR |
| WE | Obudowa i zasilanie RP1, strefy mokre i W14, ochrona i sterownik sauny | Projekt branżowy i protokół pomiarów |
| Instalator i WS | Osobno wypłukać i odpowietrzyć pętle, wykonać próbę szczelności wg systemu przed wylewką, zapisać długości i fotografie. Wygrzewać wg receptury jastrychu. Sprawdzić każdy zawór, chłodzenie, wilgoć i odprowadzenie wody | Protokoły, nastawy końcowe i dokumentacja powykonawcza |

Testy: `Srodowisko/testy/test_pd11.py` i `test_podlogowka_dom.py`. Kontrola obejmuje kanały w 3D, warstwę podłogi z kablami parteru, podłogówkę, spadki odpływów oraz główne trasy kabli. Nie obejmuje ostatniego odcinka kabla od wiązki do gniazda lub lampy. Nie przeprowadzono odbioru na budowie ani testów urządzeń. Podpisy projektantów i sprawdzających pozostają puste.
