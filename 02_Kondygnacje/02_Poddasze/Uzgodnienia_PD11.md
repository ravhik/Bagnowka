# Bagnówka · Sanitarne poddasza PD11

19.12.2026 · Wydanie koordynacyjne do decyzji inwestora i sprawdzenia branżowego. **Wstrzymać montaż do zamknięcia warunków z rozdziału 6.** Rewizja zastępuje sanitarną część PD10. Pozostałe rysunki wnętrz, elektryka i modele 3D nadal dokumentują wariant PD10. Nowe położenia RP1, T04, TP06, rozwiązanie kabiny i zmiana W-02 są propozycjami. Prace dotyczą siedmiu pomieszczeń poddasza. Audyt Smart Home odłożony do zakończenia projektu wnętrz.

[12 arkuszy A1](Instalacje_PD11.pdf) · [11 tabel i rejestr kontroli](Obliczenia_PD11.xlsx) · [Arkusze wspólne PDF i DWG](Detale_PD11/) · [Dane PD11](../../01_Baza_Domu/instalacje/poddasze_co_PD11.yaml)

## 1. RP1 i CO03 · rekomendacja do akceptacji

**Zachować SP10, pozostawić CO03 od strony strychu i wydzielić zamykaną szafę elektryczną wewnątrz siłowni, z dostępem od wschodu.** Wariant na [IS-08](Detale_PD11/IS-08.pdf) rozdziela obsługę wody i elektryki. Pozwala stanąć przy aparatach pod wyższą częścią połaci, bez otwierania przejścia od strony holu. Kosztem jest zajęcie ok. 0,28 m² na samą obudowę i konieczność pozostawienia wolnego przejścia po stronie drzwi.

| Wariant | Wysokość z modelu dachu | Ocena |
|---|---:|---|
| Obecna RP1 w 2.07 | 1574 mm na osi obsługi | Nie rekomenduję prefabrykacji. |
| Zamiana RP1 i CO03 na SP10 | 1476 mm w połowie długości obecnego CO03, 1158 mm przy końcu południowym | Dostęp do elektryki pozostałby pod skosem. CO od strony siłowni kolidowałby z ustawieniem T06 i T07. |
| SP10 o 1000 mm na zachód | Bez zysku wysokości przy tym samym Y | Zysk powierzchni ok. 2,1 m², głównie niski klin. Kolizja z G03 i potrzeba przebudowy połączenia działówek. Zostawić jako możliwość, gdyby brakowało miejsca na sprzęt. |
| Szafa w 2.06, front skierowany na wschód | 2120 mm przy froncie, od 2235 mm w polu próby | Najkorzystniejszy dostęp stojący. Zamykana obudowa, panele zdejmowane, osłona od uderzeń i doprowadzenie kabli górą. |

K-3/K-4 i [model dachu](../../01_Baza_Domu/budynek.yaml) dają pod główną połacią H = 3430 − 0,57735 × |Y + 8485|. W skrzydle stosuje się też wysokość H = 3130 − 0,57735 × |X − 13450|, z uwzględnieniem zasięgu połaci. Na zachód od kalenicy przesunięcie SP10 nie poprawia wysokości. Obliczenie obejmuje przyjętą grubość warstw dachu. Zweryfikować gotowe lico po montażu więźby.

Obrys RP1* X 11450–11700, Y −12850…−11750. Pole próby 700 × 1100 od X 11900, poza łukiem drzwi, z niewielką rezerwą wzdłużną. **To obrys sprawdzony geometrycznie.** WE ma jeszcze ocenić dostęp przy zdjętych panelach, warunki wyjścia, obudowę, ochronę przed uszkodzeniem, wentylację oraz podparcie bez kotwienia w pętlach. W razie niespełnienia tych warunków rozważyć większą szafę techniczną w innym miejscu o pełnej wysokości. Poprzednia decyzja P-93 pozostaje w mocy do akceptacji zmiany. Nie przewiduję kucia SP08 ani wnęki w ścianie nośnej.

CO03 pozostaje na SP10 z dostępem od 2.07. Kontrola przepływomierzy i odpowietrzanie wymagają tu schylenia. Przy południowym końcu szafki od góry obudowy do skosu zostaje ok. 108 mm. Przed zamówieniem sprawdzić dostęp do zaworów i nastaw z położenia klęczącego, rzeczywiste wymiary grupy przyłączeniowej, kierunek wyjścia oraz możliwość demontażu belek. W razie niedostatecznego dostępu preferować korektę szafki ku północy i ponownie rozprowadzić podejścia. Nie zakładać, że dowolny zestaw 14-obwodowy mieści się w 1100 × 700 × 110.

## 2. Siłownia · urządzenie T04 i nadciąg Poz-0.1

T04 to [Gorilla Sports 2974, wyciąg górny i dolny z siedziskiem](https://www.gorillasports.pl/wyciag-atlas-treningowy-do-sciany%2C3%2C4590%2C2974), mechaniczny przyrząd na obciążenia według P-144. Wymiary z karty 1200 × 560 × 1950. Wcześniejsze 52 mm to zapas **nad uproszczonym modelem górnej rolki**. Na całym prostopadłościanie o wysokości 1950 ten zapas nie występuje. Przesunięcie o 120 mm w stronę środka dachu daje ok. 69 mm więcej i pozostawia 1000 mm do T01. Sprawdzić położenie najwyższych elementów na rzeczywistym przyrządzie, ruch drążka, wniesienie, obciążenie i mocowanie. Oba obrysy T04 są wyłączone z rur. Nie przesunąć urządzenia na wolny pas 1730 × 2000 za bieżnią.

**Korekta błędu PD10.** Wcześniejszy ślimak .13 i dojścia .11 oraz .12 wchodziły na rzut belki. Obecny układ stosuje zakaz z PW IS §5.3 także do wszystkich dojść. Źródła geometrii to [PW konstrukcji, K-2 i K-18](../../00_Wejscie/PW%20konstrukcji.pdf#page=28), architektura.yaml i CO-02. Belka 240 × 400 na osi G ma wierzch +3,20, strop +3,00, gotowa posadzka +3,23. W pasie nad belką pozostaje tylko 30 mm na wszystkie warstwy. Po odjęciu 20 mm wykończenia pozostaje 10 mm. Zaprojektować lokalny detal podłoża z WK i dostawcą posadzki. Bez rur, bruzd, wierceń i zakładania standardowej wylewki nad belką.

- Obrys bazowy X 9140–13780 i Y −13440…−13200. Ponieważ K-18 podaje długość całkowitą 4820, do testu przyjęto poszerzoną obwiednię X 8880–13960. Przed robotami wyznaczyć rzeczywiste końce z geodetą.
- Po stronie północnej cztery rury omijają belkę w pasie pomiędzy SP07 i Poz-0.1. Osie Y −12930, −12980, −13030, −13080. Przy obrysie izolacji Ø32 mm zajmują 182 mm z ok. 368 mm. Po bokach zostaje ok. 82 i 104 mm.
- Oś G przecinają wyłącznie podejścia na wschód od końca belki. X 14150 i 14200 dla .11 oraz 16620 i 16670 dla .12. Najmniejsza odległość osi od obwiedni chronionej to 120 mm. Południowe pola pracują osobno od .13a i .13b po północnej stronie.
- Szczeliny przy obu krawędziach pasa, dylatacje progowe oraz podział holu w X 8160 skoordynować z dostawcą jastrychu. Założenie PD11 dla przejścia przez szczelinę to elastyczna tuleja długości co najmniej 300 mm z osią w szczelinie. Na dwóch bliskich krawędziach wykonać jedną dłuższą osłonę z zapasem 150 mm z każdej strony. Sprawdzić przekrój i średnicę po wyborze systemu. Nie prowadzić odcinków grzejnych przez szczeliny.

## 3. Podłogówka · wynik obliczeń

[IS-00](Detale_PD11/IS-00.pdf) pokazuje obie nitki w izolacji, a arkusze pokojowe pokazują pola w jastrychu i dojścia przypisane do danego pomieszczenia. Ślimaki w holu oraz dwa pola północne sali są połączone szeregowo. W każdym z tych obiegów gorąca woda ogrzewa najpierw pole a. W polu b kierunek montażu jest odwrócony. Barwy rozróżniają obie części ciągłej rury. Unikać złącz w podłodze.

| Pokój | Pętle CO03 | Pow. czynna m² | OZC PW W | Moc otwarta W | Przepływ l/h | Długość m |
|---|---|---:|---:|---:|---:|---:|
| 2.01 | .01 | 9,11 | 319,5 | 371,2 | 43,1 | 82,59 |
| 2.02 | .02 i .03 | 13,15 | 526,0 | 546,1 | 72,5 | 132,26 |
| 2.03 | .04 i .05 | 3,47 | 616,4 | 199,3 | 61,7 | 63,64 |
| 2.04 | .07 i .08 | 14,04 | 526,5 | 567,0 | 75,2 | 133,27 |
| 2.05 | .09 i .10 | 10,00 | 409,7 | 423,7 | 65,2 | 102,76 |
| 2.06 | .11, .12 i .13 | 20,19 | 902,9 | 922,1 | 133,8 | 204,67 |
| 2.07 | .14 | 5,23 | 204,6 | 305,5 | 35,5 | 41,23 |
| **Suma** | **13 aktywnych** | **75,19** | **3505,6** | **3334,8** | **486,9** | **760,42** |

Pętla .06 ścienna pozostaje rezerwą bez podłączenia. W łazience brakuje 417 W. Decyzja D11 w „00_Decyzje_i_zalozenia.md” zachowuje elektryczny W14 o mocy 600 W. Proponuję oprzeć na nim uzupełnienie mocy i wyeliminować ryzykowne pole ścienne za osprzętem oraz natryskiem. Nie zwalniać obecnego położenia W14 obok wanny do montażu bez sprawdzenia stref i dopuszczenia konkretnego urządzenia. Jeśli W14 odpadnie, zastępcze źródło minimum 417 W lub nowy projekt ścienny są konieczne przed zatwierdzeniem. Moc sauny nie wchodzi do bilansu.

**Warstwy i gięcie.** Przyjąłem PE-Xa 16 × 2, łuki osi R82 i poszerzone nawroty. Dla referencyjnej [Uponor Comfort Pipe PLUS 16 × 2](https://www.uponor.com/getmedia/46f14c5d-7bea-49d5-b7e7-634ee6b95bca/ST1801ICUponor-Comfort-Pipe-PLUS16x20?disposition=attachment&sitename=Italy) karta podaje minimum 80 mm. Sprawdzić z DTR rzeczywiście zamawianej rury i temperaturą montażu. Przykładowy przekrój do weryfikacji to strop +3,000, podejścia w dolnym pasie EPS na osi +3,030, magistrale i woda lokalnie w wyższym pasie w okolicy +3,095, góra EPS +3,140, rura grzejna na osi +3,148, góra jastrychu +3,210 i posadzka +3,230. Na przejściu z EPS do pola wykonać łagodną zmianę poziomu poza krawędzią ściany. Nie ściskać izolacji. Sprawdzić obciążenie i podparcie jastrychu nad wiązkami. Rysunki są trasowaniem w rzucie, bez ostatecznego rozwinięcia pionów, gięć przestrzennych i króćców szafki.

[Obliczenia PD11](Obliczenia_PD11.xlsx) korzystają z funkcji oryginalnego projektu sanitarnego i obciążeń ozc.json. Powierzchnia czynna to suma pasów po pół rozstawu od geometrycznej osi pola. Ta metoda ostrożnie pomija dojścia i łączniki między polami. Przyjęto 36°C na zasilaniu i ΔT od 3 do 8 K. Dla krótkich pętli łazienki ΔT 3 K poprawia nastawialność. Odcinek .12 ma 91,31 m z przyjętym dodatkiem na wyprowadzenia. Pomiar powykonawczy i długości z oznaczeń na rurach mają pierwszeństwo. Tabele zawierają parametry w stanie otwartym. Kolumna czasu otwarcia to iloraz zapotrzebowania i mocy, ograniczony do 100%. Nie programować według niej automatyki.

**Warunek mocy w siłowni.** Dla łącznego oporu okładziny i podkładu R = 0,08 m²K/W moc wynosi 922 W, przy 0,10 spada do ok. 850 W, przy 0,15 do ok. 710 W. Polecam cienką posadzkę sportową z deklarowanym R całego zestawu do 0,08 i miejscowe zabezpieczenia stref odkładania ciężarów. Ponowić obliczenia dla faktycznego pokrycia matami, dywanów i łóżek z zamkniętym spodem. Wartości dla holu, strychu i pokojów są w tabeli „Obiegi”. Wymagane sprawdzenie aktualnego OZC po zmianach okien, materiałów i wentylacji.

**Przewody główne.** Dwie osie 26 × 3 z pionu S1 we wnęce SP12a przez D-2.07, łącznie ok. 18,1 m w rzucie. Pion S1 wychodzi z kotłowni 1.14 (P-192): para CO, ZW, CWU i CYR, układ rur na [IS-S1](2.01_Komunikacja/03_instalacje/IS-S1_Pion_S1.pdf). Otwór w stropie 320 × 250 wymaga zgody WK. Spadki ciśnienia w następnych zdaniach liczono dla poprzedniej trasy 15,18 m; po zmianie sprawdzić ponownie. Wstępny wymagany spadek na pętlach z regulacją ok. 5,78 kPa, a z prostym odcinkiem od S1 ok. 7,96 kPa. Po dodaniu przepływów parteru z PW 799,7 l/h otrzymujemy 1,287 m³/h, bardzo blisko projektowego punktu P1 1,3 m³/h. Wymaga sprawdzenia aktualnego parteru, oporów pionu, armatury, bufora, kształtek, korpusu rozdzielacza i całej charakterystyki. Przepływomierze muszą umożliwić odczyt i regulację także przy 0,50 l/min. Przy doborze porównać np. [typoszereg Uponor Vario S](https://brandportal.uponor.com/m/659ec092a8afbdbe/original/Uponor-SF-Vario-S-rozdzielacze-2024-PL-1160691.pdf), weryfikując gabaryt i zakres roboczy.

Chłodzenie wyłącznie w 2.01, 2.02, 2.04, 2.05 i 2.06. Moc jawna około 1,11 kW przy 18/21°C i powietrzu 26°C. To punkt obliczeniowy. Minimalną temperaturę podnieść do najwyższego punktu rosy aktywnych stref z rezerwą 2 K, jeśli wymaga tego wilgotność. Przy braku wiarygodnego pomiaru chłodzenie zablokować. Zapewnić niezależne odłączenie .14 od chłodzenia pomimo wspólnego TS11 w PW.

## 4. Sauna · zalecany wariant

[IS-09](Detale_PD11/IS-09.pdf) pokazuje piec, osłonę, otwieranie drzwi, ławę, dwa poziomy stopni, czujnik i kierunkowy dopływ. Wybrałbym **suchą saunę z izolowaną kabiną i piecem Harvia The Wall SW60E 6 kW**. Przy świetle 1900 × 1100 × 2020 kubatura to 4,22 m³. Po doliczeniu drzwi szklanych 690 × 1880 wychodzi 5,78 m³ według [metody Harvia](https://support.harvia.com/hc/en-gb/articles/27237366690460-How-do-I-select-the-correct-heater-power), w [zakresie SW60E 5–8 m³](https://www.harvia.com/en/products/HSWE600400/the-wall-sw60e-60-kw-steel). Nie zwiększać przeszklenia bez ponownego doboru. Kabina ma zmieścić skuteczną izolację, szczelną warstwę paroszczelną, szczelinę i okładzinę. Sprawdzić zachowanie wymiaru wewnętrznego po wykonaniu.

- Wysoka ława 900, podnóżek 440, pierwszy stopień 220. Dwa zdejmowane elementy niwelują zbyt duży pojedynczy stopień. Przy drzwiach przymierzyć wchodzenie i wychodzenie boso. Drzwi otwierane na zewnątrz bez blokady. Należy sprawdzić poręcz i bezpieczną odległość od rozgrzanego pieca w ruchu.
- Czujnik na osi pieca, 100 mm poniżej sufitu, zgodnie z [instrukcją The Wall §3.4.2, rys. 6](https://www.piscine-center.net/pdf/telechargement/74749/harvia-wall-installation-74749.pdf#page=65). Na tej samej ścianie kierunkowy nawiew wysoko, z odległością poziomą 660 mm i strugą od czujnika. [Harvia wymaga](https://support.harvia.com/hc/en-gb/articles/22159468429212-Temperature-sensor-installation) 500 mm dla wskazanego typu kierunkowego, a 1000 mm dla nawiewu dookoła. Ta lokalizacja wyklucza zwykły nawiewnik 360°.
- Zamiast otworu nisko pod piecem z W-02 przewidzieć niezależną gałąź nawiewu 25 m³/h i 30 m³/h wyciągu nisko, w przeciwległym końcu pod ławą. Różnica 5 m³/h z łazienki. Odniesienie do [wentylacji według Harvia](https://support.harvia.com/hc/lt/articles/21953036825628-Ventilation-in-the-sauna) to około sześciu wymian na godzinę rzeczywistej kubatury. Wentylacja pracuje podczas nagrzewania, kąpieli i osuszania. Wlot nie może chłodzić czujnika. Przewód gorący stalowy, izolowany i dostępny do czyszczenia.
- Propozycja zwiększa wyciąg z łazienki z 50 do 75 m³/h. Łączny pobór z holu pozostaje 80. Wymaga zgodności akustycznej i przepływowej przy zamkniętych drzwiach. Bilans całego domu rośnie z 480/480 do 505/505 m³/h. Potwierdzić liczbę wyjść i spręż [Q600](https://www.zehnder.pl/pl/wentylacja/produkty/zehnder-comfoair-q600-st). Nazwa urządzenia nie potwierdza wydajności w punkcie pracy. Obowiązuje niższy z limitów PW i DTR całego toru. Bez potwierdzenia dopuszczenia wyciągu sauny przez dostawcę zastosować odrębny wyciąg odporny na temperaturę i ponowić bilans.
- W16 i zasilacze poza kabiną. Sterownik i zabezpieczenia producenta działają samodzielnie. Nie przewiduję uruchamiania pieca z HA. Ocenić przewody, Sa1 i AU07 w temperaturach roboczych. Dostawca potwierdzi wszystkie prześwity i czujnik dla dostarczonego kompletu pieca oraz sterownika.

## 5. Woda, kanalizacja i skropliny

[IS-10](Detale_PD11/IS-10.pdf) prowadzi wodę przez zachodnią część D-2.02, poza stopą Sd-1, do przepustu w działowej SP02, następnie po północnej stronie sauny. Odejścia zaizolować. Przeciwległe kierunki ZW i ciepłych rurociągów rozsunąć z uwzględnieniem ich otulin. Przy pionie S1 zweryfikować rozstaw osi na żywo. W obrębie 2.02 sprawdzić przekrój nad doprowadzeniami CO oraz separację termiczną zimnej wody. Na zmianach kierunku uwzględnić wydłużenia i punkty stałe. Po korekcie długości ponowić obliczenia cyrkulacji. Zestawione 40,9 l/h pochodzi z PW.

Dla U3 trasa 5085 mm i spadek 101,7 mm przy 2% wymagają oceny napowietrzenia i przejścia na DN50. U3 i WC3 prowadzić powyżej podłogi w dostępnej zabudowie. Dla N2 zajętość w pionie pozostawia przy KS1 teoretyczne 34 mm nad stropem do spodu przewodu. Koniecznie sprawdzić kielich, syfon i rzeczywisty trójnik. W1 i N2 wymagają uzgodnienia kolejności wpięć i kształtek wielowlotowych. Osi z arkusza nie traktować jako ostatecznych rzędnych trójników. Zsyp WK-01 zachowuje oś X 11920 / Y −6760 z pralni 1.03. Nie naruszać stropu bez zgody WK.

[IS-11](Detale_PD11/IS-11.pdf) zawiera gałęzie powietrzne oraz dojścia skroplin. Osie kanałów to przebiegi wiązek do potwierdzenia w przekrojach. Sprawdzić rozstaw krokwi, wysokość skrzynek i przepusty bez przecinania elementów nośnych i bez dodawania sufitów podwieszanych. Dla W17 i AHU pokazano odcinki do punktów koordynacji. Odbiorniki skroplin, rzędne grawitacyjne, syfony, rewizje i przerwy powietrzne pozostają do rozwiązania. Nie prowadzić skroplin do kanału dymowego.

## 6. Warunki zwolnienia do realizacji i odbiór

| Odpowiedzialny | Przed wykonaniem | Dokument odbioru |
|---|---|---|
| Inwestor i architekt | Zmiana P-93, ustawienie T04, wykończenie podłogi, ławy i przeszklenie | Akceptacja wariantu |
| WK i wykonawca podłoży | Pomiar belki i stropu. Zaprojektować podparcie SP08 i SP10 nad grupami rur, przejście SP02, szczeliny, otwór pionu S1 i WK-01 | Uzgodnione przekroje, szablon i obmiar |
| WS | OZC po zamrożeniu wnętrz, R okładzin, rozdzielacz, pompa, cyrkulacja, wpięcia KS1, skropliny, spręż i temperatura wentylacji | Obliczenia końcowe i dobór z DTR |
| WE | Lokalizacja i zasilanie RP1, strefy mokre i W14, ochrona i sterownik sauny | Projekt branżowy i protokół pomiarów |
| Instalator i WS | Osobno wypłukać i odpowietrzyć pętle, wykonać próbę szczelności wg systemu przed wylewką, zapisać długości i fotografie. Wygrzewać wg receptury jastrychu. Sprawdzić każdy zawór, chłodzenie, wilgoć i odprowadzenie wody | Protokoły, nastawy końcowe i dokumentacja powykonawcza |

Kontrole automatyczne obejmują 1106 warunków geometrii oraz obliczeń. Osobno przetestowano błędne przejście przez nadciąg, rozdział warstw w rzucie, przeszkody, bilanse i położenie drzwi. Model nie wykazuje pełnej bezkolizyjności trójwymiarowej. Nie przeprowadzono odbioru na budowie ani testów urządzeń. Podpisy projektantów i sprawdzających pozostają puste.
