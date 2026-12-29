# Pytania do konstruktora

27.12.2026 · Dom Bagnówka · Lista robocza, niewysłana. Podstawa: `00_Wejscie/PW konstrukcji.pdf` i arkusze projektu.

Wymiary w mm. Osie x i y liczone od osi 1/A, y ujemne na południe. Wysokość z od posadzki parteru ±0,00. Kolumna „Zgoda” podaje numer z `Srodowisko/dane/rejestr_zgod.yaml`.

Otwory oceniono według projektu konstrukcji (P-272…P-275). **Zgody wymaga tylko K-10**, bo zmienia trzpień. Pozostałe odpowiedzi konstruktor zatwierdza podpisem przed betonowaniem.

„Dozbrojenie B”: 2#12 dołem i górą przy każdej krawędzi, 60 cm poza otwór, i 1#12 ukośnie w narożach. Obliczenia: `Srodowisko/narzedzia/pt2/kontrola_konstrukcji.py`.

Błędy samego projektu konstrukcji spisujemy osobno: [Błędy projektu konstrukcji](Bledy_projektu_konstrukcji.md).

## A. Przed betonowaniem stropu nad parterem

| Nr | Czego dotyczy | Położenie | Arkusz | Pytanie | Zgoda | Ocena według PW K |
|---|---|---|---|---|---|---|
| K-01 | Otwór 475 × 150 w stropie nad 1.14: pion ogrzewania i wody oraz kable | x 2785–3260, y −8725…−8575 | IS-S1 | Czy otwór jest dopuszczalny i jak dozbroić krawędzie? Czy otwór 300 × 250 z projektu sanitarnego można pominąć? | Z-3 | Tak, z dozbrojeniem B. Pręty przy podporze zastąpić 2#12 z każdej strony. Belki Poz-0.5 nie nacinać. Otwór 300 × 250 pominąć. |
| K-02 | Przepust Ø220 na okap | oś 2910 / −12270 | IS-1.11, IS-2.07 | Czy położenie jest dopuszczalne względem belek i zbrojenia? | Z-7 | Tak, z dozbrojeniem B. |
| K-03 | Zsyp prania Ø300 z łazienki 2.03 do pralni 1.03 | oś 11920 / −6760 | F-1.03_01, F-2.03 | Czy otwór jest dopuszczalny? Jakie dozbrojenie? | Z-14 | Tak, z dozbrojeniem B. Moment w pasmie obok otworu to 69 % nośności dolnego zbrojenia. |
| K-04 | Dwie tuleje Ø100 na klimatyzację | osie 11585 / −11090 i 14508 / −9975 (zmiana P-323) | IS-K1, IS-K3 | Czy położenie jest dopuszczalne? Druga tuleja jest tuż przy ściance SW17, nad drzwiami D-1.07. Nadproże tych drzwi najwyżej 115 mm, góra do +2,195. | Z-12 | Tak, bez dozbrojenia. Oba otwory mieszczą się między prętami. |
| K-05 | Otwory pod 13 zaworów wentylacji Ø150 i około 80 tulei Ø32–Ø50 na kable | tabele na OT-1 (S8–S20) i OT-2 | OT-1, OT-2, IE-1.04 | Czy taka liczba otworów jest dopuszczalna i jaki minimalny odstęp między nimi? Średnica Ø150 poza gabinetem to założenie. Lampy będą natynkowe, bez puszek w betonie. Czy otwory na pojedyncze kable, do Ø20, można wywiercić po betonowaniu, po zlokalizowaniu zbrojenia? | — | Tak. Ø150 między prętami, rozstaw ponad 0,5 m. Otwory do Ø100 PW K pozwala wiercić (rozdz. 5), po zlokalizowaniu prętów. |
| K-20 | Pion kanalizacji KS1 w stropie oraz rury pod posadzką przecinające ławy | strop: 11900 / −5000; ławy: 18 miejsc w tabeli na OT-3 | OT-1, OT-3 | Na jakim poziomie jest wierzch ław i ścian fundamentowych? Gdzie zostawić tuleje? **Potrzebne najwcześniej, przed betonowaniem fundamentów.** | — | Rury leżą nad ławami, więc ław się nie przebija. Trzy tuleje w ścianach fundamentowych, rzędne na OT-3. KS1 między prętami. |
| K-21 | Komin kominka w stropie | oś 13260 / −12079 | OT-1 | Wkład ma spaliny Ø150 (BeF Feel 7 CL, P-269). Założenie: komin systemowy z wkładem ceramicznym, obrys 36 × 50 cm. Jaki otwór i jaki odstęp zbrojenia? | — | Otwór 36 × 50 cm jest już w PW K, razem ze zbrojeniem. Komin musi się w nim zmieścić. |
| K-23 | Dwa otwory 100 × 150 na kable z rozdzielnicy w pralni 1.03 | osie 11740 / −7165 i 11890 / −7165, odstęp 50 mm (S21, S22) | OT-1 | Czy dwa otwory obok siebie, ok. 180 mm od otworu zsypu, są dopuszczalne? Jakie dozbrojenie? Czy lepszy jest jeden wspólny otwór? | — | Tak, bez dozbrojenia. Pas 180 mm do zsypu mieści jego pręty 2#12. |

## B. Przed murowaniem i zbrojeniem ścian

| Nr | Czego dotyczy | Położenie | Arkusz | Pytanie | Zgoda | Ocena według PW K |
|---|---|---|---|---|---|---|
| K-06 | Otwór 700 × 250 w murze pod oknem O11 (garaż i spiżarnia) | pod oknem x 4680–5600, dokładne wymiary na arkuszu | CO-1.13, CO-1.15, F-1.15 | Czy otwór można zostawić przy murowaniu bez nadproża? Po ułożeniu rur zostanie uszczelniony w klasie ogniowej ściany. | Z-13 | Tak. Otwór stoi na wieńcu, pod oknem nie ma obciążenia ze stropu. Nad otworem jedna belka L19. |
| K-07 | Otwór drzwi spiżarni D4: **80 × 222 cm (powrót do szerokości z PB w v7b)** | x 4900–5700, ścianka 12 cm | F-1.13 | Zamknięte: wariant v7b wraca do bazowej szerokości 80 cm z PB (bez poszerzania do 95 cm). Standardowe nadproże L19 w ściance 12 cm. | Z-1 |  |
| K-08 | Wnęka na lodówkę 90 × 222 w ściance SW05a, obok drzwi D4 | x 3780–4680, słupek 22 cm między otworami (po powrocie D4 na x 4900–5700) | F-1.13, F-1.11 | Czy przy słupku 22 cm wystarczą osobne nadproża L19, czy lepsze jest jedno wspólne? (Domyślnie lodówka stoi bez ingerencji w ścianę). | Z-2 | Bezprzedmiotowe. Wnęki nie robimy. |
| K-09 | Trzpień T-0.2 (24 × 60 cm) w narożu kuchni | wystaje 14,8 cm w głąb kuchni | PW K: K-2, K-11 | Czy można cofnąć go w ścianę? | Z-8 | Zostaje według PW K. Zabudowa kuchni jest do niego dopasowana. |
| K-10 | Okno O1 przesunięte o 10 cm na północ | krótsze ramię trzpienia T-0.8 | F-1.11 | Czy można przesunąć okno i nadproże? | Z-9 | **Wymaga zgody.** Zmienia trzpień z PW K. Bez zgody okno zostaje według projektu, zlew będzie 10 cm poza osią. |
| K-11 | Ściana SW09 między wiatrołapem a pralnią | projekt budowlany: 24 cm; PW K, K-2: linia przerywana, bez W-1; nasz model: 12 cm | F-1.03_01 | Jaka jest grubość i czy ściana jest nośna? Mają na niej wisieć szafki i suszarka ścienna. | — | Według K-2 ściana nie jest nośna. Przyjęte 12 cm. |
| K-12 | Otwór Ø180 w ścianie zachodniej na nawiew przy okapie | kuchnia 1.11, położenie na arkuszu | IS-1.11 | Czy otwór nie koliduje z trzpieniami i wieńcem? | Z-7 | Tak. Otwór z=+2,36…+2,54 leży pod wieńcem, 2,6 m od trzpienia i 0,9 m od okna. |
| K-13 | Klimatyzacja: 2 × Ø90 i Ø140 w ścianie zewnętrznej poddasza PZ6, Ø100 w ścianie SP06 (P-322) | PZ6: 17610 / −13735 i 17610 / −14960, z +3,06; 17610 / −16165, z +3,075; SP06: 13550 / −11090, z +3,06 | IS-K2, IS-K5 | Czy otwory tuż nad stropem nie kolidują z wieńcem i trzpieniami? | Z-12 | Tak. Otwory są nad stropem, w ścianie siłowni, najbliższy trzpień 64 mm od krawędzi otworu. |
| K-14 | Bruzdy pionowe w ścianach zewnętrznych gabinetu 1.04 | według IE-1.04 | IE-1.04 | Jaka jest dopuszczalna głębokość bruzdy? | — | PN-EN 1996-1-1: w ścianie 24 cm bruzda do 30 mm głębokości i 175 mm szerokości. Głębsze wymagają obliczeń. |
| K-22 | Czerpnia rekuperacji w ścianie zachodniej poddasza | Ø300, y −12000, oś +4,15 | OT-1 | Czy otwór nie koliduje z trzpieniami i wieńcem? | — | Tak. Pas 4–7 cm między otworem a skośnym wieńcem zabetonować razem z wieńcem. |

## C. Przed wylewką poddasza i zamówieniem sprzętu

| Nr | Czego dotyczy | Położenie | Arkusz | Pytanie | Zgoda | Ocena według PW K |
|---|---|---|---|---|---|---|
| K-15 | Siłownia 2.06: obciążenie stropu | bieżnia oraz ATX-SRX-650: 380 kg, z ćwiczącym i sztangą ok. 550–650 kg, wolnostojący na macie 310 × 420 cm przy ścianie płd. | F-2.06 | Czy strop przenosi to obciążenie skupione i dynamiczne? Czy potrzebna jest płyta rozkładająca? | Z-15 | Tak, około 42 % nośności przy 650 kg ze współczynnikiem dynamicznym 1,5. Mata na całym polu, płyta rozkładająca zbędna. |
| K-16 | Kotwy wyciągu | — | F-2.06 | Zamknięte 27.12.2026: przyrząd stoi bez kotew (P-264). | Z-15 | Zamknięte |
| K-17 | Nadciąg Poz-0.1: nad belką zostaje 30 mm na wszystkie warstwy podłogi | wierzch belki +3,20, posadzka +3,23 | CO-2.06; PW K: K-2, K-18 | Jaki detal podłogi nad belką jest dopuszczalny i czy długość 4820 to rzeczywiste końce belki? | — | Nad belką podłoga sucha 30 mm, bez jastrychu, z dylatacją po obu stronach. Długość belki sprawdzić na budowie. |
| K-18 | Trzy jednostki zewnętrzne klimatyzacji, razem 96 kg, na płycie betonowej 390 × 3420 × 150 mm (P-322) | opaska wschodnia, y −17070…−13650, 100 mm od lica | IS-K1, IS-K3 | Czy płyta na 40 cm zagęszczonego kruszywa może leżeć nad odsadzką ławy, bez połączenia z domem? | — | Tak. Płyta nie obciąża ściany, elewacja bez konsol i kotew. |
| K-19 | Bufor powrotny UKV 60 l w 1.14 (zamiast 100 l nad zmiękczaczem) | ściana wschodnia x 3200–3580, y −8040…−7640, z +1,70…+2,65 | IS-1.14_T1 | Zamknięte w wariancie T5 (26.12.2026): ścienny bufor powrotny UKV 60 l (~85 kg z wodą) montowany na ścianie nośnej eliminuje stalową ramę podłogową; ściana płd. bez drzwi Dz2 (Opcja A). | — | Zamknięte (T5) |
| K-24 | Kanały rekuperacji i skrzynka 807 × 233 × 536 na jętkach nad holem i pokojami 2.02–2.04 | podest z płyty OSB x 9700–10720, y −9000…−8000, h 2690 nad posadzką poddasza; razem ok. 60 kg | IS-13 | Czy jętki 2 × 50 × 180 przeniosą skrzynkę, kanały i osobę sięgającą z drabiny? Trasy prowadzimy według osi z K-4. Czy położenie jętek i słupków Sd-1 jest ostateczne? | — | Tak dla 60 kg i jednej osoby. Podest oprzeć na co najmniej dwóch parach jętek. |
| K-25 | Dwa przejścia przez dach: wyrzut Ø250 i okap Ø210 | osie 5430 / −9165 i 6330 / −8890, między krokwiami | IS-13 | Czy oba otwory mieszczą się między krokwiami i czy potrzebne są wymiany? | — | Tak. Wyrzut ma 197 mm, okap 218 mm do krokwi. Wymiany zbędne. |

## Co dołączyć do wysyłki

Zbiorcze rzuty otworów w PDF i DWG: [OT-1, strop i ściany](Otwory/OT-1_Otwory_strop_i_sciany.pdf), [OT-2, tuleje kabli](Otwory/OT-2_Tuleje_kabli.pdf), [OT-3, fundamenty](Otwory/OT-3_Rury_i_fundamenty.pdf). Do tego arkusze z kolumny „Arkusz”.

Uwagi konstruktora wpisujemy do tej tabeli i do rejestru zgód. Projektant konstrukcji potwierdza je podpisem we własnej dokumentacji.
