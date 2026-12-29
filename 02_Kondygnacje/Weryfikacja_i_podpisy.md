# Weryfikacja projektu i miejsca do podpisu

29.12.2026 · Dom Bagnówka · Wydanie PT03 „do uzgodnień”

**Wynik.** Inwestor zaakceptował wszystkie 22 pomieszczenia i ogród. Projekt można przekazać projektantom branżowym. Otwory i pozostałe branże oceniono według projektu konstrukcji i obliczeń. Trzy kolizje pod posadzką usunięto. Nie wolno z niego jeszcze budować: brakuje podpisów osób z uprawnieniami. Ocena poniżej jest oceną projektową i podpisów nie zastępuje.

## 1. Co poprawiono przy weryfikacji

| Wpis | Problem | Rozwiązanie |
|---|---|---|
| P-267 | Rozdzielnica RG: jedno wyjście obsługiwało furtkę i dolewkę ogrodu, a nawadnianie miało adresy zlikwidowanego modułu | Każdy odbiornik ma własny adres. Furtka zostaje na RG/IO1.DO11 |
| P-268 | Jadalnia bez zwykłego gniazda | Podwójne gniazdo GN92 na ścianie WC, wysokość 30 cm |
| P-269 | Brak modeli kominka, furtki, czytnika i zamka | BeF Feel 7 CL, 2N IP Verso 2.0, ekey xLine, Winkhaus blueMatic EAV3 |
| P-270 | Klimatyzacja: bezpiecznik 16 A, producent wymaga 25 A | RCBO C25 30 mA typ A i kabel YKY 3×4 |
| P-271 | Jedno wyjście alarmu zamykało wodę i odcinało drukarkę 3D | Drukarka ma osobne wyjście OUT12 |
| P-272 | Kanalizacja pod posadzką przecinała trzpień T-0.2 i ścianę pod schodami | Nowa trasa omija oba elementy |
| P-273 | Rura powietrza do kominka przecinała trzpień w ścianie południowej | Przesunięta o 28 cm na wschód |
| P-274, P-275 | Otwory i rury w fundamentach bez oceny konstrukcyjnej | Policzone rzędne, tuleje i dozbrojenie, arkusze OT-1 i OT-3 |
| P-276 | Zasilanie pralni C25 nie współpracowało z C25 klimatyzacji | C32 i kabel YDY 5×10 |
| P-277 | RPral: 27 % wolnej szyny | Węższe aparaty, wolne 30 % |
| P-278 | Dwa kable alarmu miały wpisane po 2 m | Po 22 m, do RPral i RP1 |
| P-280…P-283 | Osobne bramki i listwy do czujników i podłogówki | Czujniki wprost do modułów boneIO, podłogówką steruje boneIO, miejsce na firmową listwę zostaje |
| P-284…P-287 | LED w cokołach i miejscach bez potrzeby | Usunięte. Spis LED z miejscami zasilaczy, podświetlona wnęka pod kominkiem |
| P-288…P-299 | Czujka salonu przy kominku nie widziała okna, światło gasło po czasie | Czujka na ścianie kominka patrzy na okno tarasowe. Czujniki obecności trzymają światło, dopóki ktoś jest. Dym w sypialniach i gabinecie, ukryte syreny, jeden manipulator |
| P-300…P-314 | Kamery, światło i woda w ogrodzie niedopięte | Kamery na wszystkie okna w ścianach. Zbiornik 5 m³ dopełniany ze studni, 6 sekcji, zraszacze poza nawierzchniami |
| P-331, P-332 | Klawisze strefy dziennej bez pełnej logiki | Układ zatwierdzony przez inwestora. KL24 z drugim przewodem Cat.6, KL26.2 włącza ogród, lista czterech prób przed zamknięciem R-AUT |

## 2. Zwykły dzień rodziny

Sprawdzono gniazda, włączniki i sceny dla pięciu osób na podstawie tabel punktów. Nie zastępuje to przejścia po gotowych ścianach przed tynkami.

| Pora | Co się dzieje | Wynik |
|---|---|---|
| Rano | Trójka dzieci w łazience 2.03, rodzice w 1.05: suszarka, szczoteczki, golenie | wystarcza |
| Śniadanie | Ekspres, czajnik, toster, zmywarka | wystarcza, gniazda na osobnych obwodach |
| Praca i lekcje | Gabinet 1.04, biurka w 2.02, 2.04 i 2.05, ładowanie laptopów | wystarcza |
| Pranie i sprzątanie | Pralka, suszarka, żelazko, odkurzacz w holu i jadalni | brakowało gniazda w jadalni, dodano GN92 |
| Powrót autem | Brama, światło, ładowarka, warsztat | wystarcza |
| Wieczór | Film, kolacja, taras, lampki świąteczne | wystarcza |
| Noc | Droga do łazienki przy świetle przy podłodze, wyjście z domu z uzbrojeniem alarmu | wystarcza |

## 3. Ocena branż

| Branża | Wynik | Co zostaje otwarte |
|---|---|---|
| Konstrukcja | Przeprojektowania nie wymaga. Otwory S1, S2 i S3 dostają dozbrojenie, pozostałe mieszczą się między prętami. Rury leżą nad ławami. Siłownia wykorzystuje ok. 42 % nośności stropu, jętki pod kanałami ok. 35 % | Okno kuchni O1 przesunięte o 10 cm skraca trzpień T-0.8. To zmiana projektu konstrukcji (K-10) |
| Elektryka | Bilans 22 kW obejmuje klimatyzację. Po zrzutach zostaje 28,8 / 28,9 / 29,3 A na fazę przy limicie 32 A. Pompa ciepła: 8 A bez grzałki, C16 wystarcza | Grzałka pompy zostaje odłączona. Dobór aparatów i pętle zwarcia sprawdza elektryk |
| Smart Home | Rezerwa wyjść modułów co najmniej 20 %, miejsca w szafach 30 % (P-285). Alarm mieści się w akumulatorze 17 Ah i zasilaczu 2 A. Czujnik wiatru WS02: osobny styk NC dla każdej szafy | Programy strefy dziennej, holu 1.02, gabinetu i światła ogrodu są napisane i sprawdzone tylko kompilacją albo walidacją. Pozostałych programów jeszcze nie ma. Próba czujnika obecności przed zakupem kompletu |
| Ogrzewanie i chłodzenie | Moc podłogi pokrywa straty poza 1.05 i 1.08, co inwestor przyjął | Obliczenia końcowe po wyborze posadzek |
| Woda i kanalizacja | Wszystkie rury mają spadek i mieszczą się między ławą a wieńcem. Dno wylotu −1,30 | Poziom wlotu zbiornika szczelnego i kołnierze przeciw wodzie gruntowej |
| Wentylacja | Bilans 505/505 m³/h. Szacowany opór najdłuższej drogi: nawiew ok. 90 Pa, wywiew ok. 130 Pa, bez tłumików | Dostawca potwierdza punkt pracy Q600, hałas i nastawy |
| Ochrona przeciwpożarowa | Czujki dymu w technicznym, holach, salonie, gabinecie i wszystkich sypialniach, ciepła w garażu, kuchni i spiżarni. W garażu czujka ciepła jest właściwa, bo spaliny dawałyby fałszywe alarmy | Okno O11 EI 30, przycisk wyłącznika prądu i miejsce magazynu energii |
| Kominek | Wkład mieści się w zabudowie, okap jest pochłaniaczem i nie wyciąga powietrza z domu (P-324). Czujka czadu DET14 w salonie. Dopływ powietrza reguluje dźwignia wkładu | Bez pisemnego atestu szczelności wkładu nie zamawiać. Zamiennik: wkład narożny z dopuszczeniem do pracy niezależnej od powietrza w pomieszczeniu |

### Rury w ścianach fundamentowych

| Rura | Oś x / y | Dno | Przejście |
|---|---|---|---|
| Kolektor wschodni Ø110 | 11800 / −8439 | −1,23 | tuleja DN150 w ścianie z bloczków |
| Kolektor zachodni Ø110 | 420 / −6880 | −0,93 | tuleja DN150 w ścianie z bloczków |
| Wylot do zbiornika Ø160 | 11900 / −4780 | −1,30 | tuleja DN200 w ścianie z bloczków |
| Powietrze do kominka Ø120 | 13280 / −17440 | −0,21 | otwór Ø160 nad wieńcem fundamentowym |

Obliczenia są sprawdzające i uproszczone. Założono strop wolnopodparty i siłę 650 kg ze współczynnikiem dynamicznym 1,5.

## 4. Miejsca do podpisu

| Kto | Co potwierdza | Arkusze | Kiedy |
|---|---|---|---|
| Konstruktor | Tuleje w ścianach fundamentowych i pion KS1 (K-20) | OT-3 | przed fundamentami |
| Konstruktor | Otwory w stropie i ścianach, trzpień T-0.2, komin, otwór pod O11 | OT-1, OT-2, IS-S1 | przed stropem i murowaniem |
| Konstruktor | Obciążenie stropu siłowni, nadciąg, jętki, przejścia przez dach | F-2.06, IS-13 | przed wylewką poddasza |
| Architekt PB | Okna O1, O8, O9, O11, rezygnacja z O10c i doświetlenie pokoju 2.04, wyrzutnie na dachu | F-1.11, F-2.01, F-2.04, F-2.06 | przed zamówieniem okien |
| Projektant sanitarny | Ogrzewanie, woda, kanalizacja, wentylacja, klimatyzacja | CO, IS, IS-K1…K6 | przed rurami i wylewką |
| Projektant elektryk | Rozdzielnice, obwody, ochrona, strefy mokre, sauna | IE, IE-1.14, tabele T1 i PD10 | przed układaniem kabli |
| Prefabrykator R-AUT | Cztery próby: Shelly, polaryzacja wejść, wspólne styki, prąd styku (P-332) | P4-13, Sterowanie strefy dziennej rozdz. 5 | przed wysyłką szafy |
| Rzeczoznawca ppoż. | O11, wyłącznik prądu, PV i magazyn energii | F-1.15, F-1.13 | przed zamówieniem okien i PV |
| Kominiarz | Wkład, komin Ø150, powietrze do spalania | F-1.09_02, OT-1 | przed zamówieniem wkładu |

## 5. Czego nie sprawdzono

- Nie ma pomiarów z natury. Wymiary zabudów są założeniem „do pomiaru”.
- Wydajność i jakość wody ze studni oraz chłonność gruntu poznamy dopiero po wierceniu i próbie.
- Nie ma wyniku badania radonu. Dołączyć go do dokumentacji.
- Lodówka jest narysowana według wymiarów Haier HTW7720DNGB. Symbol z tabliczki trzeba porównać przed zamówieniem zabudowy.
- Kosztorys obejmuje tylko pozycje, które mają cenę. Nie jest budżetem budowy.
- Zagłębienia zbiornika szczelnego nie podaje żaden projekt. Trzeba je dopasować do wylotu −1,30.
