# Weryfikacja projektu i miejsca do podpisu

27.12.2026 · Dom Bagnówka · Wydanie PT03 „do uzgodnień”

**Wynik.** Inwestor zaakceptował wszystkie 22 pomieszczenia i ogród. Projekt można przekazać projektantom branżowym. Nie wolno z niego jeszcze budować: brakuje odpowiedzi konstruktora i podpisów osób z uprawnieniami. Ocena poniżej jest oceną projektową i podpisów nie zastępuje.

## 1. Co poprawiono przy weryfikacji

| Wpis | Problem | Rozwiązanie |
|---|---|---|
| P-267 | Rozdzielnica RG: jedno wyjście obsługiwało furtkę i dolewkę ogrodu, a nawadnianie miało adresy zlikwidowanego modułu | Każdy odbiornik ma własny adres. Furtka zostaje na RG/IO1.DO11 |
| P-268 | Jadalnia bez zwykłego gniazda | Podwójne gniazdo GN92 na ścianie WC, wysokość 30 cm |
| P-269 | Brak modeli kominka, furtki, czytnika i zamka | BeF Feel 7 CL, 2N IP Verso 2.0, ekey xLine, Winkhaus blueMatic EAV3 |
| P-270 | Klimatyzacja: bezpiecznik 16 A, producent wymaga 25 A | RCBO C25 30 mA typ A i kabel YKY 3×4 |
| P-271 | Jedno wyjście alarmu zamykało wodę i odcinało drukarkę 3D | Drukarka ma osobne wyjście OUT12 |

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

| Branża | Ocena | Co zostaje otwarte |
|---|---|---|
| Konstrukcja | Otwory są zebrane na OT-1, OT-2 i OT-3, wzmocnienia na WZ-1. Budowa się nie zaczęła, więc wszystko da się jeszcze zostawić w betonie | Odpowiedzi na [pytania do konstruktora](Pytania_do_konstruktora.md). Najpilniejsze K-20: tuleje w ławach |
| Elektryka | Obwody, adresy i rezerwy sprawdzone testami. Kabel sauny 5×4 wystarcza dla pieca 6 kW, bezpiecznik według karty pieca | Moc przyłącza 22 kW, pompa ciepła C16 według NIBE, bilans akumulatora alarmu, długości kabli C396 i C397. RPral ma 27 % wolnego miejsca zamiast 30 % |
| Smart Home | Światła, żaluzje i zamknięcie wody działają bez internetu i bez Home Assistant | LED kuchni: ostateczny podział PWM1, PWM2 i PWM3. Osobne styki czujnika wiatru do dwóch szaf |
| Ogrzewanie i chłodzenie | Moc pętli pokrywa straty poza 1.05 i 1.08, co inwestor przyjął | Obliczenia końcowe po wyborze posadzek, dobór pompy i nastaw |
| Woda i kanalizacja | Spadki i podejścia sprawdzone, pion S1 omija wieniec | Rzędne odpływu przy saunie, wierzch ław |
| Wentylacja | Bilans 505/505 m³/h | Opory, hałas i nastawy. Praca razem z kominkiem i okapem |
| Ochrona przeciwpożarowa | Szafy nie wymagają kucia ścian nośnych ani przegrody REI 60 | Okno O11 EI 30, wyłącznik prądu, magazyn energii w garażu. Zalecane czujki dymu i tlenku węgla w garażu |
| Kominek | Wkład mieści się w zabudowie, powietrze z zewnątrz Ø120 pasuje do rury pod posadzką | Sprzedawcy nie podają atestu szczelności do pracy z rekuperacją. Bez niego wybrać inny wkład |

## 4. Miejsca do podpisu

| Kto | Co potwierdza | Arkusze | Kiedy |
|---|---|---|---|
| Konstruktor | Tuleje w ławach i pion KS1 (K-20) | OT-3 | przed fundamentami |
| Konstruktor | Otwory w stropie i ścianach, trzpień T-0.2, komin, otwór pod O11 | OT-1, OT-2, IS-S1 | przed stropem i murowaniem |
| Konstruktor | Obciążenie stropu siłowni, nadciąg, jętki, przejścia przez dach | F-2.06, IS-13 | przed wylewką poddasza |
| Architekt PB | Okna O1, O8, O9, O11, rezygnacja z O10c i doświetlenie pokoju 2.04, wyrzutnie na dachu | F-1.11, F-2.01, F-2.04, F-2.06 | przed zamówieniem okien |
| Projektant sanitarny | Ogrzewanie, woda, kanalizacja, wentylacja, klimatyzacja | CO, IS, IS-K1…K3 | przed rurami i wylewką |
| Projektant elektryk | Rozdzielnice, obwody, ochrona, strefy mokre, sauna | IE, IE-1.14, tabele T1 i PD10 | przed układaniem kabli |
| Rzeczoznawca ppoż. | O11, wyłącznik prądu, PV i magazyn energii | F-1.15, F-1.13 | przed zamówieniem okien i PV |
| Kominiarz | Wkład, komin Ø150, powietrze do spalania | F-1.09_02, OT-1 | przed zamówieniem wkładu |

## 5. Czego nie sprawdzono

- Nie ma pomiarów z natury. Wymiary zabudów są założeniem „do pomiaru”.
- Nie ma wyniku badania radonu. Dołączyć go do dokumentacji.
- Lodówka jest narysowana według wymiarów Haier HTW7720DNGB. Symbol z tabliczki trzeba porównać przed zamówieniem zabudowy.
- Kosztorys obejmuje tylko pozycje, które mają cenę. Nie jest budżetem budowy.
- Grubość ściany SW09 (12 czy 24 cm) rozstrzyga konstruktor (K-11).
