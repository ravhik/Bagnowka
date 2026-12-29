# Instalacja elektryczna, Smart Home, alarm, monitoring, sieć i ogród

**Opis dla elektryka** · dom jednorodzinny „Bagnówka”, parter i poddasze, dz. 21/27, Białystok · stan na 29.12.2026

> **Status: opis założeń, nie projekt wykonawczy.** Dokumentacja jest do uzgodnień i nie ma podpisu projektanta z uprawnieniami. Zabezpieczenia, przekroje i układ zasilania rezerwowego musi sprawdzić uprawniony projektant lub elektryk przed zamówieniem szaf. Sprawy nierozstrzygnięte są w rozdziale 15.

## 1. Najważniejsze w skrócie

1. **Dom działa bez internetu i bez centralnego komputera.** Światło, żaluzje, ogrzewanie, alarm i odcięcie wody działają lokalnie. Home Assistant dodaje sceny, harmonogramy i podgląd w telefonie.
2. **Sterowanie jest na 24 V.** Przyciski są dzwonkowe (chwilowe), każdy punkt ma własną skrętkę do swojej rozdzielnicy. **Do włączników nie prowadzimy 230 V.**
3. **Każda lampa i każdy napęd mają przewód do rozdzielnicy** (gwiazda). Przełączają je moduły boneIO na szynie DIN. Nie ma KNX ani włączników Wi-Fi. **Czym jest boneIO i dlaczego je wybraliśmy, wyjaśnia rozdział 6.**
4. **Są trzy miejsca z rozdzielnicami:** RG z sekcją R-AUT w pom. technicznym 1.14, RPral w pralni 1.03, RP1 na strychu 2.07.
5. **Zasilanie ma trzy szyny:** N (tylko sieć), B1 (podtrzymywana z magazynu energii), B2 (podtrzymywana, ale odłączana przy braku mocy).
6. **Moc przyłącza to 22 kW (3 × 32 A).** Automatyka w RG pilnuje limitu i sama odłącza kolejne odbiorniki.
7. **Alarm SATEL jest niezależny** od reszty. Sam wykrywa włamanie, pożar i zalanie, i sam zamyka wodę.
8. **Kamery nagrywają lokalnie**, bez chmury i bez dostępu do internetu.

### Słownik oznaczeń

| Skrót | Znaczenie |
|---|---|
| RG, R-AUT, RPral, RP1 | rozdzielnice: główna, automatyki parteru (sekcja w RG), pralni, poddasza |
| IO, PWM, DIM/DM | moduły: boneIO 32×10 A (wejścia i przekaźniki), boneIO Dimmer LED 24 V, Shelly Pro Dimmer 2PM (230 V) |
| DI, DO, CH, IN | wejście, wyjście przekaźnikowe, kanał LED, wejście modułu LED |
| KL, MW/CZ/PNO, TS | klawisze, czujniki obecności i ruchu, czujniki temperatury |
| N1…N8 | napędy żaluzji i karniszy; w opisach zasilania sama litera N to szyna sieciowa |
| Cxxx | numer kabla w projekcie, ma być na obu końcach przewodu |
| P-xxx | numer decyzji inwestora w rejestrze projektu |

## 2. Zasilanie

![Schemat zasilania](schemat_zasilania.svg)

### 2.1 Przyłącze i ochrona

| Element | Założenie |
|---|---|
| Przyłącze | 22 kW, 3 × 32 A gG, WLZ YKY 5×16 w rurze Ø110 |
| Układ sieci | TN-C-S. PEN dzielony w RG, dalej TN-S. **Jeden punkt N-PE na głównej szynie uziemiającej**, trwały w każdym trybie: sieć, wyspa, agregat |
| Wyłącznik główny | QS-G 4P 63 A z cewką wybijakową do przycisku PWP. PWP zatrzymuje też falownik i odłącza tor podtrzymania |
| Ochrona przepięciowa | SPD T1+T2 za QS-G, osobne ochronniki na kablach LAN wychodzących na zewnątrz |
| Uziom | fundamentowy, do 10 Ω, wspólny z instalacją odgromową |
| Ochrona różnicowoprądowa | 30 mA na wszystkich obwodach odbiorczych. Typ A, dla ładowarki auta typ B, dla sprężarki pompy ciepła według DTR, dla pralki i klimatyzacji zalecany typ F |
| Pomiar | licznik LM01 z przekładnikami na WLZ, RS-485 wprost do RG/IO2 |

### 2.2 Szyny i priorytety

| Szyna | Skąd | Co zasila |
|---|---|---|
| **N** | tylko sieć | płyta, piekarnik, zmywarka, okap, blaty spiżarni i część blatów kuchni, sauna, ładowarka auta, jacuzzi, gniazda garażu, większość ogrodu |
| **B1** | wyjście EPS falownika, stale | światło, gniazda ogólne, lodówka, zamrażarka, pompa ciepła, rekuperator, szafa IT, SATEL, bramy, automatyka |
| **B2** | jak B1, przez styczniki K-B2 w RPral i RP1 | pralka, suszarka, klimatyzacja, bieżnia, gniazdo W14 w łazience 2.03 |

Przy zaniku sieci falownik przechodzi na baterię w czasie do 20 ms, a B2 się odłącza. Przy małym zapasie energii dostaje blokadę także sprężarka pompy ciepła.

### 2.3 Fotowoltaika, magazyn i agregat

- PV: 15–16 paneli, 7,2–8,0 kWp, z możliwością dołożenia 3,6–4,0 kWp.
- Falownik Fronius Symo GEN24 12.0 Plus SC i magazyn BYD HVM 13,8 kWh w garażu, miejsce na 16,6 kWh.
- **QS-B1** wybiera źródło szyny B: I falownik (praca normalna), II tor rezerwowy.
- **QS-B2** wybiera tor rezerwowy: I sieć z pominięciem falownika (serwis), II agregat. Blokada mechaniczna.
- Gniazdo agregatu AGR: CEE 32 A 5P, IP67, na elewacji zachodniej za RG. Agregat trójfazowy z izolowanym N. Projekt obejmuje gniazdo i przewód, bez agregatu.
- **Prąd zwarcia w pracy wyspowej jest ograniczony.** Pętlę zwarcia i RCD trzeba zmierzyć na zasilaniu z sieci i z falownika.

### 2.4 Ograniczanie mocy do 22 kW

Działa lokalnie w RG, bez Home Assistant. Startuje, gdy prąd którejś fazy przekroczy **30 A przez 5 s** albo **32 A przez 2 s**. Odłączanie po kolei:

1. ładowanie magazynu z sieci,
2. ładowarka auta, płynnie do zera,
3. odbiorniki w ogrodzie,
4. jacuzzi (stycznik K-ZN3),
5. grzałka pompy ciepła (K-ZN2), obecnie tylko rezerwa,
6. sauna (K-ZN1),
7. szyna B2 (K-B2),
8. sprężarka pompy ciepła (sygnał EVU),
9. wsparcie z magazynu energii.

Powrót w odwrotnej kolejności po 60 s. Styczniki są bezpieczne przy awarii: brak 24 V oznacza odłączenie. W obliczeniach szczyt bez ograniczania wynosi 77 A na fazę, po stopniach 1–8 najwyżej 29,3 A. **Bez tej funkcji nie wolno uruchamiać domu z pełnym obciążeniem.**

## 3. Rozdzielnice

| | RG + R-AUT | RPral | RP1 |
|---|---|---|---|
| Miejsce | 1.14, ściana zachodnia | 1.03 pralnia | 2.07 strych |
| Obsługuje | źródła, garaż, ogród, kuchnię, jadalnię, salon, spiżarnię, 1.12, 1.14 | 1.01–1.08, czyli wiatrołap, hol, pralnię i strefę prywatną | całe poddasze |
| Obudowa | jedna szafa 1100 × 280 × 1950 mm, 2 pola po 12 rzędów, 576 M | według arkusza IE-1.03 | natynkowa Hager FWB74S, 1050 × 1100 × 165 mm, 336 M |
| Wolne miejsce | 39,9 % | 30 % | ok. 41 % |
| Moduły | RG: IO1, IO2. R-AUT: IO1, PWM1–2, DIM1–3 | IO1–3, PWM1–3, DIM1–2 | IO1–2, PWM1, DM1–4 |

Zasady dla wszystkich szaf:

- RG i RP1 natynkowo, RPral według arkusza IE-1.03. **Bez wnęk w ścianach nośnych i REI 60.** Dostęp od frontu wolny, przy RP1 1 m;
- część 230 V oddzielona od części 24 V, bez mieszania 24 V i 230 V na jednej parze styków;
- w każdej szafie zasilacz 24 V z podtrzymaniem (DC-UPS) i przełącznik sieciowy na szynę DIN;
- co najmniej 30 % wolnego miejsca i 20 % wolnych wyjść;
- wyjścia boneIO mają wspólny zacisk COM w parach, zabezpieczenie do 10 A (rozdział 6.4);
- większe odbiorniki i gniazda sterowane przez stycznik albo przekaźnik 16 A. Sprawdzić prąd załączenia zasilaczy LED;
- na drzwiach aktualny schemat i lista obwodów, każdy kabel z numerem.

W 1.14 obok RG są obudowa SATEL z kontrolą dostępu (400 × 850 × 160 mm) i szafa sieciowa 22U. Do tej ściany schodzi ok. 215 kabli w dwóch korytach: energia 180 × 60, sygnał 140 × 60 mm.

## 4. Okablowanie

| Zastosowanie | Przewód |
|---|---|
| Światło 230 V | YDYp 3×1,5 |
| Gniazda | YDYp 3×2,5 |
| Napęd żaluzji lub karnisza | YDYp 4×1,5 |
| Płyta indukcyjna, sauna | 5×4, w kabinie sauny przewód silikonowy według DTR |
| LED 24 V z rozdzielnicy | YDYp 3×2,5, opisany „24 V DC” na obu końcach |
| Klawisze, czujniki obecności, LAN | U/UTP Cat.6 |
| LAN i sygnały na zewnątrz | U/UTP Cat.6 PE żelowany |
| Kontaktrony | YTKSY 2×2×0,5 |
| Czujki ruchu, pożarowe i zalania | YTDY 6×0,5 |
| Manipulator SATEL, czujniki temperatury | YTKSY 2×2×0,8 |
| Głośniki | OFC 2×1,5 |
| W ziemi | YKY w rurze osłonowej, 0,7–0,8 m, pod podjazdem 1,0 m, taśma ostrzegawcza |

**Prowadzenie**

- Energię i sygnały prowadzić osobno: co najmniej 5 cm odstępu albo przegroda, a gdzie się da więcej (producent boneIO zaleca 50 cm), krzyżowanie pod kątem 90°.
- **Nie kuć ścian nośnych.** W wylewce nad pętlami ogrzewania nie układać kabli.
- Na poddaszu kable idą górą, nic w podłodze.
- Lampy są natynkowe. W stropie tylko otwory na kable, **żadnych puszek w betonie**. Wyjątek to sufity z płyt GK: hol 1.02, łazienka 1.05 i WC 1.08.
- Przejścia między garażem a domem i przez stropy uszczelnić w klasie EI 60.
- Przed zakryciem zrobić zdjęcia tras z przyłożoną miarką i numerami kabli.

**Wysokości od gotowej podłogi**

| Osprzęt | Wysokość |
|---|---|
| Gniazda ogólne | **30 cm** |
| Włączniki | **110 cm** |
| Czujniki temperatury | 110 cm w ramce włącznika w 1.03, 1.04, 1.08, 1.09, 1.10, 2.02, 2.04 i 2.05 (P-281); w pozostałych pokojach osobno, 145–150 cm |
| Panel HA1 | 145 cm |
| Garaż | 120 cm, IP44 lub IP54 |
| Nad blatami, przy łóżkach, TV i w zabudowie | według arkusza pokoju |

Seria osprzętu: Simon 55 Line. Punkty w jednym pasie mają być na jednej osi, a ramki wielokrotne poziomo.

## 5. Jak działa sterowanie

![Warstwy sterowania](schemat_sterowania.svg)

### 5.1 Cztery poziomy

| Poziom | Co robi | Działa bez |
|---|---|---|
| **L0** sprzęt | zabezpieczenia, styczniki, SATEL, zawór wody, termostaty ogrzewania | wszystkiego poza własnym zasilaniem |
| **L1** moduł w rozdzielnicy | klawisz włącza lampę, czujnik ruchu włącza światło, żaluzje, ściemnianie, wiatr, ograniczanie mocy | Home Assistant, sieci, internetu |
| **L2** Home Assistant | sceny łączące pokoje, harmonogramy, nastawy, powiadomienia, podgląd | internetu |
| **L3** internet | zdalny dostęp przez VPN, prognoza pogody | nie jest wymagany |

### 5.2 Klawisze

- Klawisz zwiera wejście modułu do masy obwodu 24 V swojej szafy (szczegóły w rozdziale 6.4).
- W skrętce para 1 to +24 V i GND, pary 2–4 to klawisze. Sam klawisz potrzebuje GND, czujnik także +24 V. Niewykorzystane żyły zostają jako zapas.
- Klawisz i lampa, którą włącza, są w **tej samej rozdzielnicy**. Dzięki temu działają bez sieci.
- Krótkie naciśnięcie włącza lub wyłącza, przytrzymanie ściemnia albo uruchamia drugą funkcję.

| Rodzaj światła | Droga sygnału |
|---|---|
| Zwykłe 230 V | klawisz → wejście IO → przekaźnik IO → lampa |
| Ściemniane 230 V | klawisz → wejście IO → przekaźnik IO → wejście SW ściemniacza Shelly → lampa |
| Taśma LED 24 V | klawisz → wejście modułu PWM → kanał tego samego modułu → taśma |

### 5.3 Zasilanie LED

| Sposób | Kiedy | Wykonanie |
|---|---|---|
| **A** | blisko rozdzielnicy | zasilacz i moduł PWM w szafie, przewód do 3×2,5 mm², spadek napięcia do 3 % |
| **B** | tylko włącz/wyłącz | 230 V z przekaźnika albo stałe z czujnikiem w meblu; mały zasilacz w meblu, w miejscu dostępnym |
| **C** | daleko albo duża moc | sygnał PWM skrętką do wzmacniacza i zasilacz na miejscu |

Sposób C jest w szafce RTV salonu (LZ-S) i pod schodami (LZ-J). Grubszych przewodów niż 2,5 mm² do taśm nie stosujemy. W domu nie ma taśm adresowalnych.

Każdy zasilacz ma stałe miejsce. **Nie zabudowywać go bez klapki i dopływu powietrza.** Obciążenie najwyżej 80 %, moce sprawdzić z kartą kupionej taśmy.

| Zasilacz | Pomieszczenie i miejsce | Dostęp | Zasila | Obciążenie |
|---|---|---|---|---|
| LZ1a, 150 W, RPral-Q02 | 1.03, pole nad szafą RPral, za własnym frontem | drzwiczki szafy | K2, Ł2d, Ł2g, Ł3, Ł6-LED, WC3 | 98 W |
| LZ1b, 150 W, RPral-Q02 | 1.03, pole nad szafą RPral, obok LZ1a | drzwiczki szafy | WC2, G5, SM4, SM7, SM8 | 91 W |
| LZ2, 150 W, RA-Q03 | 1.14, szafa w 1.14, rząd B03 | drzwi szafy | J3, Ku2, Ku3, Ku6 | 84 W |
| LZ3, 60 W, RP1-Q02 | 2.07, szafa RP1 na strychu, płyta pola P4 | drzwi szafy | ŁP2.03.05, ŁP2.03.09 | 38 W |
| LZ-S, 150 W, RA-Q01 | 1.09, szafka RTV, za tylną krawędzią, otwarty tył | po wysunięciu szuflady szafki RTV | S3, S4, S5 | 95 W |
| LZ-J, 100 W, RA-Q01 | 1.10, kanał ZS-0 pod schodami, kratka w cokole | zdejmowany panel dębowy | J2 | 55 W |
| Z-G6, 30 W, RPral-Q01 | 1.04, komoda M3 pod telewizorem | rewizja w komodzie | G6 | 20 W |
| Z-Ga, 100 W, RPral-Q03 | 1.06, górna półka zabudowy G02 | półka otwarta, z drabinki | Ga1, Ga2 | 75 W |
| Z-SM5, 30 W, RPral-Q03 | 1.07, górna blenda szafy w przejściu | klapka w blendzie, z drabinki | SM5 | 18 W |
| Z-SM10, 60 W, RPral-Q03 | 1.07, górna blenda szafy w przejściu, obok Z-SM5 | klapka w blendzie, z drabinki | SM10 | 40 W |
| Z-Śl2, 30 W, RA-Q02 | 1.12, górna blenda zabudowy garderoby | zdejmowana blenda | Śl2 | 20 W |
| Z-Sp2, 60 W, RA-Q02 | 1.13, górna półka nad oknem spiżarni, w osłonie z otworami | półka otwarta, z drabinki | Sp2a, Sp2b, Sp2c | 33 W |
| Z-P2, 30 W, RP1-Q01 | 2.02, wieniec szafy | zdejmowana blenda górna | P2 | 15 W |
| Z-P4, 30 W, RP1-Q03 | 2.04, wieniec szafy | zdejmowana blenda górna | P4 | 15 W |
| Z-P6, 30 W, RP1-Q03 | 2.05, wieniec szafy | zdejmowana blenda górna | P6 | 15 W |
| Z-lustro, 30 W, RP1-Q01 | 2.03, szafka U3 pod umywalką, przegroda sucha z tyłu | po wyjęciu szuflady U3 | ŁP2.03.04 | 14 W |
| Z-wanna, 30 W, RP1-Q01 | 2.03, szafka U3, obok Z-lustro | po wyjęciu szuflady U3 | ŁP2.03.06 | 15 W |
| Z-sauna, 30 W, RP1-Q01 | 2.03, szafka U3, obok Z-wanna; albo wyjście światła sterownika sauny | po wyjęciu szuflady U3 | Sa1 | 12 W |

- Pod szafkami nocnymi w sypialni są gotowe oprawy 230 V z własnym czujnikiem ruchu i światła (SM9N, SM9S), bez boneIO.
- W szafach pokoi dzieci jest gotowy system szafkowy z kontaktronami, na stałym 230 V.
- LED kominka (S5) świeci we wnęce przy podłodze, ściemniany razem ze scenami salonu. Temperaturę we wnęce sprawdzić w karcie wkładu przed zakupem profilu.

### 5.4 Żaluzje i karnisze

| Napęd | Miejsce | Szafa |
|---|---|---|
| N1, N2 | żaluzje gabinetu 1.04 | RPral |
| N3, N4 | żaluzja i karnisz sypialni 1.07 | RPral |
| N5, N6 | żaluzja i karnisz salonu 1.09 | R-AUT |
| N7, N8 | żaluzja i karnisz jadalni 1.10 | R-AUT |

- Dwa przekaźniki na napęd: załączenie i kierunek. Jednoczesny ruch w obie strony jest niemożliwy sprzętowo.
- Silny wiatr (czujnik WS02, przewodowo do RPral i R-AUT) podnosi żaluzje i blokuje klawisze do 10 minut po ustaniu.
- Przy otwartych drzwiach tarasowych żaluzja N7 nie zjeżdża.

### 5.5 Ogrzewanie, chłodzenie, wentylacja

- Podłogówką steruje boneIO, bez firmowych listew i bez Home Assistant: czujnik w pokoju → zestaw strefowy przy rozdzielaczu → boneIO → siłownik. Opis w 5.6.
- Czujniki CO₂, wilgotności i zestawy strefowe łączy się przez RS-485 **wprost z modułami boneIO**, bez bramek. Kabel idzie od urządzenia do urządzenia, bez rozgałęzień: tam parą 2, z powrotem parą 3 tej samej skrętki. Razem **najwyżej 30 m na moduł**, tyle dopuszcza producent.

| Moduł | Urządzenia RS-485, w kolejności | Kable | Razem |
|---|---|---|---|
| RG/IO2 | licznik LM01, zestaw LS01 | w szafie, C297-M | 11 m |
| RG/IO1 | czujnik TH03 w salonie | C285 | 23 m |
| RPral/IO1 | TH02 w sypialni | C284 | 12 m |
| RPral/IO2 | TH08 w gabinecie | C475 | 11 m |
| RPral/IO3 | zestaw LS02, TH01 w pralni, RH05 w łazience 1.05 | C430, C283, C038 | 27 m |
| RP1/IO2 | zestaw LS03, TH04 w siłowni | C431, C286 | 19 m |

Długości są z projektu, a C038 i C297-M to szacunek. Zmierzyć przed zakryciem.

- Czujniki są ukryte w puszkach za zaślepką ze szczelinami, w ośmiu pokojach w skrajnym polu ramki włącznika (klawisze mają tylko 24 V). **W tej puszce nie może być 230 V**, a peszel trzeba uszczelnić, żeby nie wiało na czujnik.
- Salon, jadalnia i kuchnia mają jedną nastawę ze średniej czujników TS08 i TS09.
- Pompa ciepła NIBE S1156-13 ma własną automatykę. Dom przekazuje jej SG-Ready i blokadę EVU stykami, odczyt idzie przez sieć.
- Rekuperator Zehnder ComfoAir Q600 na strychu: wejście STOP z alarmu pożarowego, wejście „Wietrzenie” ze styku R-AUT/IO1.DO15 (kabel C483, potrzebna puszka Option Box).
- Klimatyzacja: trzy jednostki zewnętrzne na płycie w opasce przy sypialni, od wschodu (AC-W2, AC-W3, AC-W17), wewnętrzne w sypialni, jadalni i siłowni.
- Kominek ma ręczną regulację powietrza i nie potrzebuje zasilania. Przy nim są tylko LED we wnęce (S5) i termostat TK01.
- Okap jest pochłaniaczem bez kanału na dach, zasilanie z gniazda GN22, bez stycznika. Termostat TK01 tylko informuje, że w kominku się pali (P-324).
- Sauna ma własny sterownik. **Nie wolno jej włączać zdalnie** ani wznawiać po powrocie zasilania. Sterownik daje tylko sygnał pracy.

### 5.6 Podłogówka: zestawy strefowe LS01–LS03

Przy każdym rozdzielaczu jest jednakowy zestaw na szynie DIN: zasilacz 24 V 60 W, moduł czujników ICP DAS tM-TH8 i opisane zaciski.

| Zestaw | Miejsce | 230 V | RS-485 | Do boneIO | Wyjścia | Siłowniki |
|---|---|---|---|---|---|---|
| LS01 | szafka CO01, garaż | C297 | C297-M | C297-S, ok. 11 m | RG/IO2.DO17–21 | 8 |
| LS02 | komora CO02, pralnia | C298 | C430 | C298-S, ok. 3 m | RPral/IO3.DO17–22 | 8 |
| LS03 | nad szafką CO03, strych | C299 | C431 | C299-S, ok. 5 m | RP1/IO2.DO17–23 | 13 |

- Kable C297-S, C298-S i C299-S: YKSLY 14×0,75. Niosą 24 V z zasilacza LS do wspólnych zacisków przekaźników, powrót każdej strefy oraz styk czujnika kondensacji.
- Na wspólne zaciski DO17–DO24 podać **tylko 24 V z zasilacza LS**. Nie łączyć z PS24 szafy ani z 230 V.
- Siłowniki są otwarte bez prądu (NO). Po awarii dom dalej grzeje, tylko bez regulacji w pokojach.
- Płytki mają trzymać co najmniej 24 °C, w łazienkach 26–27 °C, gdy dom grzeje. Pilnują tego czujniki podłogowe TP01–TP07 (P-297).
- Wszystkie czujniki NTC 10 kΩ i siłowniki kończą się na opisanych zaciskach w zestawie. Zostawić 230 mm wolnej szyny. Dzięki temu można później wstawić gotową listwę bez nowych kabli.
- Na zestaw potrzeba 800 × 200 × 100 mm nad belkami rozdzielacza. Potwierdzić z wybraną szafką.
- Czujnik zasilania DS18B20 mocuje się na belce i łączy z wejściem 1-Wire tego samego modułu boneIO, parą 1 kabla RS-485.
- Kabel C424 (czujnik TS02 w holu) zostaje na zaciskach LS02 jako zapas, a C432 do pompy jako rezerwa.

## 6. boneIO: co to jest i dlaczego je wybraliśmy

### 6.1 Czym jest boneIO

boneIO to sterownik na szynę DIN polskiej firmy z Łodzi. Z punktu widzenia elektryka to **listwa przekaźników z wejściami na przyciski 24 V**. Pełni rolę wielu przekaźników bistabilnych, automatów schodowych i czasowych, tylko zamiast okablowania w szafie o tym, który przycisk włącza którą lampę, decyduje program.

- Do **wejść** wchodzą przewody z przycisków, czujników ruchu i styków. Jest na nich tylko 24 V.
- Z **wyjść** wychodzi faza do lampy, stycznika albo napędu.
- **Program jest w samym sterowniku.** Naciśnięcie przycisku nie idzie przez internet, serwer ani sieć.
- **Zabezpieczenia zostają klasyczne.** boneIO nie zastępuje wyłączników nadprądowych, RCD ani ochronników.

### 6.2 Dlaczego boneIO

| Czego potrzebujemy | Co daje boneIO |
|---|---|
| Dom działa bez internetu i serwera | logika jest w sterowniku, bez chmury i abonamentu |
| Zmiana funkcji przycisku bez kucia | zmienia się program, przewody zostają |
| Ruch, pora dnia, przytrzymanie, sceny | jeden przycisk może mieć kilka funkcji, a czujnik działać inaczej w dzień i w nocy |
| Bezpieczne włączniki, także w łazience | w puszce włącznika jest tylko 24 V |
| Porządek i łatwy serwis | cała automatyka w rozdzielnicach, nic nie jest ukryte w puszkach pod tynkiem |
| Brak uzależnienia od jednej firmy | otwarte oprogramowanie ESPHome; pliki programów należą do inwestora |
| Współpraca z resztą domu | gotowe połączenie z Home Assistant przez kabel sieciowy |

**Porównanie z innymi rozwiązaniami**

| Rozwiązanie | Zalety | Dlaczego nie tutaj |
|---|---|---|
| Zwykła instalacja, przekaźniki bistabilne | prosta, znana każdemu | sceny, czujniki dzień/noc, żaluzje i ograniczanie mocy wymagałyby bardzo rozbudowanej szafy |
| Moduły Wi-Fi w puszkach | tanie na start, bez zmiany kabli | elektronika pod tynkiem w dziesiątkach miejsc, zależność od Wi-Fi |
| KNX | dojrzały standard, wielu producentów i instalatorów | inwestor zdecydował: bez KNX. Wymaga osobnego oprogramowania i osprzętu magistralnego |
| **boneIO** | jak wyżej | wybrane, z ograniczeniami poniżej |

**Ograniczenia, o których trzeba wiedzieć**

- To rozwiązanie mniejszego producenta, mniej znane w branży niż KNX. Dlatego w szafie leży moduł zapasowy, a kopie programów ma inwestor.
- Potrzebny jest ktoś, kto przygotuje program. To osobne zadanie, nie należy do elektryka.
- Awaria jednego modułu wyłącza jego grupę obwodów. Stąd podział na kilka modułów i łączniki RĘKA (rozdział 13).
- Więcej kabli i większe szafy niż w zwykłej instalacji.
- Gdyby boneIO zniknęło z rynku, **okablowanie w gwiazdę zostaje** i można podłączyć je do sterownika innej firmy.

### 6.3 Jakich modułów używamy

| | boneIO ESP 32×10A („IO”) | boneIO ESP Dimmer LED gen2 („PWM”) |
|---|---|---|
| Do czego | światło 230 V, żaluzje, styczniki, sygnały | ściemnianie taśm LED 24 V |
| Wejścia | 35, w naszych programach używamy 32 | 8 |
| Wyjścia | 32 przekaźniki do 10 A | 8 kanałów w dwóch sekcjach, do 10 A **na całą sekcję** |
| Zasilanie | 24 V DC, 3–15 W, nie przez PoE | 12–24 V DC, u nas 24 V, do 7 W bez taśm |
| Szerokość | 12 modułów | 7 modułów |
| Sieć | gniazdo RJ45 | gniazdo RJ45 |

| Szafa | IO | PWM | Co obsługują |
|---|---|---|---|
| RG | 2 | — | garaż, bramy, ograniczanie mocy, pompa ciepła, nawadnianie; światło ogrodu |
| R-AUT | 1 | 2 | kuchnia, jadalnia, salon, spiżarnia; LED i schody |
| RPral | 3 | 3 | strefa prywatna: światło, żaluzje; LED |
| RP1 | 2 | 1 | poddasze |
| **Razem** | **8** | **6** | do tego jeden IO zapasowy |

Światło 230 V ściemniają osobne moduły **Shelly Pro Dimmer 2PM**. boneIO podaje im tylko sygnał na wejście SW.

### 6.4 Jak to podłączyć

![Podłączenie boneIO](schemat_boneio.svg)

**Wyjścia 230 V (moduł IO)**

1. Kolejność: RCD → wyłącznik nadprądowy → zacisk **COM** → zacisk **OUT** → lampa.
2. Przewody N i PE idą do lampy z listew, z pominięciem boneIO.
3. **Dwa sąsiednie wyjścia mają wspólny COM**: 1 i 2, 3 i 4 i tak dalej. Oba są więc na tym samym obwodzie.
4. Zabezpieczenie przed COM najwyżej **10 A**. Suma prądów pary też do 10 A.
5. Jeśli jedno wyjście pary przełącza 230 V, drugiego nie wolno użyć jako styku bezpotencjałowego: pojawi się na nim faza.
6. Obwody 24 V i 230 V zawsze na osobnych parach. Różne fazy w jednym module dopiero po potwierdzeniu izolacji u producenta.
7. Gniazda 16 A, sauna, grzanie rynien i podobne odbiorniki zawsze **przez stycznik**. boneIO zasila tylko cewkę 24 V.

**Wejścia (przyciski i czujniki)**

1. Przycisk zwiera wejście do wspólnego potencjału. Fabrycznie jest to **masa (GND)**, można przełączyć na plus.
2. Przełącznik INPUTS działa na wszystkie wejścia modułu naraz. Przestawiać go tylko przy wyłączonym zasilaniu.
3. **Przyjąć jeden sposób w całym domu.** Proponujemy ustawienie fabryczne, czyli masę. Pasuje do przygotowanych programów.
4. Jeśli klawisz lub czujnik wchodzi do dwóch modułów, oba muszą mieć ten sam zasilacz i to samo ustawienie.
5. Na wejścia **nigdy nie podawać 230 V**. Styki z SATEL i innych urządzeń podłączać jako bezpotencjałowe.

**Taśmy LED (moduł PWM)**

1. Plus taśmy do wspólnego plusa sekcji, minus do kanału CH. Moduł steruje minusem.
2. Nie mieszać zasilania ani kanałów lewej i prawej sekcji.
3. Taśma o zmiennej barwie zajmuje dwa kanały.
4. **Kabla USB-C nie podłączać przy włączonym zasilaniu**, grozi to uszkodzeniem modułu.

### 6.5 Przykład: hol 1.02

| Element | Kabel | Zacisk w RPral/IO1 |
|---|---|---|
| Klawisz KL27 przy wejściu | C478, skrętka | wejście 15 |
| Czujka PIR02 we wnęce, styk z SATEL | C396, osobna para | wejście 9 |
| Czujnik MW2 w korytarzu | C479 do INT-IORS w RPral, stąd styk | wejście 17 |
| Lampy sufitowe K4 | YDYp 3×1,5 | wyjście 2, obwód RPral-Q01 |
| Lampka nocna KN-P2 | YDYp 3×1,5 | wyjście 4, obwód RPral-Q01 |

Program robi z tego:

- ktoś wchodzi w dzień: zapalają się lampy sufitowe,
- ktoś wchodzi między 22 a 6: zapala się tylko lampka nocna,
- nikogo nie ma: światło gaśnie po minucie,
- krótkie naciśnięcie: włącz albo wyłącz,
- przytrzymanie: lampy świecą na stałe, najwyżej 4 godziny.

Godziny i czas świecenia inwestor zmienia na panelu, bez programisty. Po restarcie moduł pobiera godzinę z Home Assistant. Jeśli jej nie ma, zapala pełne światło, więc nikt nie zostaje po ciemku.

Równolegle do styku wyjścia 2 jest łącznik RĘKA. Gdy moduł padnie, hol nadal da się oświetlić.

### 6.6 Co robi elektryk, a co programista

| Elektryk | Programista |
|---|---|
| prowadzi kable i opisuje oba końce | przygotowuje i wgrywa programy |
| montuje moduły, zasilanie 24 V i zabezpieczenia | przypisuje funkcje klawiszom i czujnikom |
| podłącza według tabeli „kabel → zacisk” | łączy moduły z Home Assistant |
| sprawdza, że właściwy przycisk zwiera właściwe wejście | ustawia czasy, sceny i hasła |

**Elektryk nie musi umieć programować.** Potrzebuje tabeli przyłączeń i zgodnych numerów kabli.

Sprawdzenie bez komputera: producent podaje, że w nowym module przycisk na wejściu IN01 przełącza wyjście OUT01. Można tak sprawdzić zasilanie i moduł na stole, jeszcze bez sieci.

### 6.7 Pytania, które zwykle padają

| Pytanie | Odpowiedź |
|---|---|
| Czy bez internetu zapalę światło? | Tak. Bez serwera i bez sieci domowej też. |
| Co po zaniku prądu? | Moduły mają zasilanie 24 V z podtrzymaniem i są na szynie B1. Jeśli się zrestartują, wracają do stanu ustawionego w programie; lampy zwykle są zgaszone. |
| Co, gdy moduł się zepsuje? | Reszta działa. Wkłada się zapasowy, wgrywa program i przekłada opisane przewody. |
| Czy można użyć zwykłych włączników? | Tak, ale chwilowych (dzwonkowych). Zwykły łącznik klawiszowy się nie nadaje. |
| Czy boneIO pilnuje bezpieczeństwa? | Nie. Od tego są zabezpieczenia, SATEL i układy sprzętowe z rozdziału 5.1. |
| Kto może później zmienić ustawienia? | Każdy, kto zna ESPHome. Pliki i hasła ma inwestor. |

Dokumentacja producenta po polsku: [ESP 32×10A, montaż](https://boneio.eu/pl/docs/esp/products/esp_32_10/hardware-installation), [Dimmer LED gen2, montaż](https://boneio.eu/pl/docs/esp/products/dimmer/gen2/hardware_installation), [planowanie okablowania](https://boneio.eu/pl/docs/smart-home-guide/wiring). Dane sprawdzone 27.12.2026.

## 7. Co czym się włącza

### 7.1 Parter

| Pomieszczenie | Obsługa | Szafa |
|---|---|---|
| 1.01 Wiatrołap | czujnik MW1; KL1: lampy, LED luster; przytrzymanie pierwszego klawisza: scena „Wyjście” | RPral |
| 1.02 Hol | czujnik MW2 i czujka PIR02: w dzień lampy, w nocy lampka; KL27: przytrzymanie daje stałe światło do 4 h; dwie puszki zapasowe PR2 i PR28 | RPral |
| 1.03 Pralnia | czujnik CZ1; KL-1.03: światło, mocniejsza wentylacja | RPral |
| 1.04 Gabinet | KL3: lampa ściemniana, scena „Wieczór”; KL3-ROL: dwie żaluzje osobno; KL4 przy łóżku: lampa, lampka, „Dobranoc”; czujnik CZ11 | RPral |
| 1.05 Łazienka | czujnik MW3; KL5: dzień, relaks, noc, audio i wentylacja; KL5-ROL: osłona okna | RPral |
| 1.06 Garderoba | czujnik CZ2: lampy i LED półek razem | RPral |
| 1.07 Sypialnia | KL8 przy wejściu: światło, LED, osłony; KL6 i KL7 przy łóżku: kinkiet i „Dobranoc” | RPral |
| 1.08 WC | czujnik MW4; KL9: dzień, wieczór/noc | RPral |
| 1.09 Salon | KL24, 6 klawiszy, przewody C416 i C509: S1, S2, S3, S4, osłony góra/dół; żaluzja N5 nie zjeżdża przy otwartych drzwiach (KT08) | R-AUT |
| 1.10 Jadalnia i schody | KL10 przy wejściu z holu, 8 klawiszy: światło jadalni i salonu, wszystko wyłącz (przytrzymanie), osłony całej strefy; KL11 przy tarasie: stół, LED karnisza, osłony; czujnik MW5 dla schodów | R-AUT |
| 1.11 Kuchnia | KL25, 8 klawiszy, ramka pionowa w panelu KB-3: Gotowanie, Nastrój, J4, J1, Wietrzenie, osłony jadalni; KL26 przy tarasie: Gotowanie, wyłącz kuchnię, długo taras i ogród | R-AUT |
| 1.12 Garderoba wejściowa | czujnik CZ3; KL12: brama garażowa | R-AUT, brama RG |
| 1.13 Spiżarnia | czujnik CZ4; KL-Sp | R-AUT |
| 1.14 Pom. techniczne | czujnik CZ5 dla PG1; **PG2 ma zwykły łącznik ręczny**, działa bez automatyki | R-AUT |
| 1.15 Garaż | KL13: dwie grupy lamp; lampa warsztatu z łącznikiem miejscowym | RG |

### 7.2 Poddasze (wszystko z RP1)

| Pomieszczenie | Obsługa |
|---|---|
| 2.01 Hol | KL15: lampy, kinkiety; w nocy światło na ruch z czujek PIR06 i PIR07 |
| 2.02 Pokój 1 | KL17 przy drzwiach, KL16 przy łóżku: lampy i lampka nocna; lampka także na ruch (PNO03) |
| 2.03 Łazienka z sauną | KL18: światło, lustro, LED pod szafką (dwuklik: LED nad prysznicem), LED wnęki; czujnik MW7, czujnik wilgotności RH06; sterownik sauny w holu, obok kabel PN5 na przyszły panel |
| 2.04 Pokój 2 | KL20 przy drzwiach, KL19 przy łóżku: lampy |
| 2.05 Pokój 3 | KL22 przy drzwiach, KL21 przy łóżku; lampka nocna na ruch (PNO05) |
| 2.06 Siłownia | KL23: lampy, folia zaciemniająca okno |
| 2.07 Strych | czujnik CZ6; KL14 |

**Panel HA1** (ok. 8″, zasilany z sieci PoE) wisi na ścianie WC od strony jadalni. Służy do sterowania, podglądu i jako domofon. Dokładne funkcje klawiszy, lampy i adresy są na arkuszach `IE` pokoi.

## 8. Wejście, furtka i bramy

| Miejsce | Działanie |
|---|---|
| Furtka | domofon IP z klawiaturą kodową, zasilany PoE. Otwarcie kodem, telefonem, z panelu HA1; zapas: klucz |
| Drzwi Dz1 | czytnik linii papilarnych KD01 po stronie klamki; zapas: kod, telefon, klucz. Zamek motoryczny KD02 rygluje się sam |
| Brama wjazdowa | impuls z RG, krańcówka stanu, fotokomórki |
| Brama garażowa | klawisz KL12, piloty; dwie krańcówki do alarmu |

- **Od środka drzwi zawsze otwiera klamka, także bez prądu.**
- Przekaźnik otwierający drzwi jest w 1.14, nigdy w czytniku na zewnątrz.
- Zdalne otwarcie drzwi domu wymaga podania kodu.
- Domofon dzwoni na panel i telefony także bez Home Assistant. Gong w głośnikach kuchni i tarasu uruchamia Home Assistant, w nocy (22–7, założenie) jest wyciszony.
- Zamek, przepust kablowy i miejsce na czytnik trzeba zamówić razem z drzwiami.

## 9. System alarmowy

Centrala **SATEL INTEGRA 128 Plus** w pom. 1.14. Wykonuje i programuje ją instalator SATEL, elektryk przygotowuje kable i zasilanie.

| Element | Założenie |
|---|---|
| Rozszerzenia | 8 × INT-E (wejścia), 3 × INT-IORS (wejścia i przekaźniki: kaseta w 1.14, pole nad RPral, RP1), ETHM-1 Plus (sieć), INT-GSM LTE (druga droga powiadomień) |
| Obsługa | na co dzień panel HA1 w jadalni, z kodem; jeden manipulator MAN01 w szafie wiatrołapu jako zapas |
| Syrena zewnętrzna | SY01, SP-4006 R z własnym akumulatorem, H 2700 na ścianie garażu przy wejściu |
| Syreny wewnętrzne | SY02 w holu poddasza, SY03 w holu parteru: SPW-100 schowane nad sufitem, widać tylko białą płytkę perforowaną 180 × 180 |
| Zasilanie | obwód RG-Q36 z szyny B1, zasilacz 75 VA, akumulator 17 Ah do sprawdzenia bilansem |
| Podtrzymanie | co najmniej 12 h czuwania i 15 min alarmu |
| Wykorzystanie | 72 ze 104 linii |

### 9.1 Czujki

| Rodzaj | Gdzie | Linie |
|---|---|---|
| Kontaktrony drzwi i okien | Dz1, okna parteru, taras, przejście do garażu, okna 2.01, 2.02, 2.04, 2.05, 2.06 | Z01, Z03–Z05, Z07–Z09, Z11, Z13–Z17, Z61, Z62 |
| Zbicie szkła (INDIGO) | okna stałe: 1.03, 1.06, kuchnia od zachodu | Z02, Z06, Z10 |
| Okna dachowe | dwa w 2.03, jedno w 2.06 | Z18–Z20 |
| Brama garażowa | zamknięta | Z21 |
| Ruch | 1.01 SLIM-PIR; 1.09, 1.10, 1.15 GREY Plus; 1.02 i hol poddasza (dwie) AQUA Ring na suficie | Z22–Z27, Z45 |
| Dym (TSD-1) | 1.14, hole 1.02 i 2.01, gabinet, sypialnia, trzy pokoje dzieci, salon | Z29, Z47, Z32, Z42, Z56–Z59, Z33 |
| Czad (DG-1 CO) | salon, nad klawiszami KL24, H 1500 | Z60 |
| Ciepło (TSD-1) | garaż, spiżarnia, kuchnia, strych | Z28, Z30, Z31, Z48 |
| Zalanie | 1.03, 1.05, 1.08, pod schodami, zlew, 1.14 (dwa), 2.03 | Z34–Z41 |
| Pozostałe | zawór wody, sabotaże, awaria zasilania | Z49, Z52–Z55 |

PIR03 wisi na ścianie przy kominku, 300 mm od obudowy, i patrzy ukośnie na okno tarasowe O5. Linie Z12, Z46 i Z51 są wolne. Oprócz systemu w holu 1.02 wisi jedna autonomiczna czujka dymu na baterię (SDA-250), której wymagają przepisy.

### 9.2 Co robi alarm

| Zdarzenie | Reakcja bez sieci i Home Assistant |
|---|---|
| Włamanie | sygnalizatory, powiadomienie |
| Pożar | sygnalizatory, **stop rekuperatora**; w gabinecie także odcięcie gniazda drukarki 3D |
| Czad | syreny i powiadomienie; **rekuperator pracuje dalej** |
| Zalanie | **zamknięcie głównego zaworu wody W7 w czasie do 15 s**, także z akumulatora |
| Ruch w nocy | wybrane czujki PIR włączają światło nocne przez osobne styki |

Zawór W7 otwiera się tylko po świadomym skasowaniu alarmu, nigdy sam po powrocie prądu. Ma też obejście ręczne.

Home Assistant łączy się z alarmem przez moduł ETHM-1 Plus. Panel HA1 pokazuje stan i pozwala uzbroić lub rozbroić dom, zawsze z kodem, który sprawdza centrala. Gdy panel nie działa, zostaje MAN01 i aplikacja INTEGRA CONTROL. Strefy, opóźnienia, tryb nocny i wejście przy uzbrojonym alarmie ustala inwestor z instalatorem. Czujki w holach muszą pozwalać na chodzenie w nocy.

### 9.3 Jak boneIO dostaje sygnał z czujek SATEL

Wszystkie czujki, także czujniki obecności i ruchu dla świateł, podłącza się **tylko do SATEL**. boneIO dostaje kopię sygnału ze styku przekaźnika:

**czujnik → wejście SATEL → przekaźnik INT-IORS → wejście boneIO → światło**

Kable czujników biegną do najbliższej szafy, jak dotąd. Moduł INT-IORS stoi w tej samej szafie i ma 8 wejść oraz 8 przekaźników.

| Moduł INT-IORS | Magistrala | Czujniki i linie | Dodatkowe styki |
|---|---|---|---|
| pole nad RPral, obok LZ1 | C396, dwie pary | MW1–MW4, CZ1, CZ2, CZ11, PIR08 (Z81–Z88) | PIR02 na osobnej parze C396 z kasety, RPral/IO1 wejście 9 |
| kaseta w 1.14 | w kasecie | MW5, CZ3, CZ4, CZ5 (Z89–Z92) | PIR02, stop rekuperatora, KT08 (drzwi salonu) → R-AUT/IO1 wejście 21, KT09 (drzwi jadalni) → wejście 22; zajęte 8 z 8 przekaźników |
| RP1 | C397, dwie pary | MW7, CZ6, PNO03, PNO05 (Z97–Z100) | PIR06 → RP1/IO1 wejście 10, PIR07 → wejście 11 |

Styk 2 (OUT5) zatrzymuje rekuperator przy pożarze. Idzie prosto do rekuperatora kablem C433, z pominięciem boneIO.

- **Styk jest bezpotencjałowy.** Jedna żyła idzie do wejścia boneIO, druga do masy (GND) tego samego modułu.
- **Nie łączyć 12 V z SATEL z obwodem 24 V boneIO** ani nie podłączać czujki równolegle do obu systemów. Zakłóciłoby to linię alarmową.
- Instalator SATEL ustawia te wyjścia tak, żeby powtarzały stan czujki **także przy wyłączonym alarmie**.
- Drzwi tarasowe: styk zwarty oznacza zamknięte. Przerwany przewód działa jak otwarte drzwi, więc żaluzja nie zjedzie.
- Droga jest w całości przewodowa. Działa bez sieci, internetu i Home Assistant.
- Pozostałe czujki (okna, dym, zalanie) widzi Home Assistant przez moduł ETHM-1 Plus. Służy to do podglądu i powiadomień, nie do ochrony.
- Linie Z81–Z100 służą tylko światłu i nie wywołują alarmu.
- W C396 i C397 żyły CLK i DTA magistrali prowadzić w osobnych parach, każdą z masą.
- INT-IORS w RPral i RP1 zasila PS24 przez **izolowaną** przetwornicę 24/12 V, minimum 0,5 A. Masę wyjścia 12 V łączy się tylko z masą magistrali SATEL.
- Gdy SATEL nie działa, światło włącza się klawiszem.
- **MW1–MW5, MW7, CZ1–CZ4:** czujnik obecności mikrofalowy 24 GHz Merrytek MSA200D RC, zasilanie 24 V. Widzi także osobę siedzącą bez ruchu. Styk jest zwarty przez cały czas obecności, światło gaśnie ok. 30 s po wyjściu. Najpierw kupić i sprawdzić jedną sztukę.
- **CZ5, CZ6:** SATEL AQUA Ring S 24 V. W tych pomieszczeniach pracują maszyny, które mogłyby mylić radar.
- **CZ11, PIR08, PNO03, PNO05:** SATEL AQUA S 24 V z soczewką kurtynową. Reagują na wstanie z łóżka; radar widziałby też śpiącego.
- **PS24 zasila czujniki 24 V, SATEL zasila tylko czujki alarmowe 12 V.** Do INT-IORS dochodzi sam styk.

## 10. Monitoring

| Kamera | Miejsce | Widok |
|---|---|---|
| CAM01 | naroże garażu, 2,60 m | podjazd, brama garażowa i wjazdowa |
| CAM02 | wnęka wejściowa, ściana boczna, 2,15 m | drzwi, podest, dojście, furtka |
| CAM03 | ściana wschodnia przy gabinecie, 2,60 m | wzdłuż ściany: okna gabinetu, łazienki i garderoby |
| CAM04 | ściana południowa przy sypialni, 2,60 m | salon, sypialnia, trawnik |
| CAM05 | ściana salonu pod pergolą, 2,35 m | taras, drzwi jadalni i kuchni |
| CAM06 | ściana zachodnia, 2,60 m | chodnik i drewutnia |
| CAM07 | garaż | wnętrze garażu |
| CAM08 | ściana frontowa gabinetu, 2,60 m | okno gabinetu, trawnik, dojście |
| CAM09 | ściana południowa pom. 1.14, 2,60 m | okno kuchni, grill, kąt za pomieszczeniem technicznym |
| CAM10 | piętro, ściana zachodnia, 1,47 m nad podłogą | okna 2.01 i 2.02 nad dachem garażu |

- Kamery stoją na licu ściany, przewiert **pod wieńcem** (wieniec zaczyna się na +2,75). Wykonać przed ociepleniem. Kable C220–C225 i C502–C504 żelowane, ochronnik przepięciowy przy szafie.
- Dobór: kopułka lub turret z PoE, 4 MP lub więcej, obiektyw 2,8 mm (ok. 100°), IP66, IK10 przy wejściu i na tarasie, ONVIF Profile T, wykrywanie osób w kamerze. Model do wyboru.
- Rejestrator w szafie IT, 16-kanałowy, 2 × 8 TB w RAID 1. Dziesięć kamer i domofon przez **14 dni** potrzebują z zapasem ok. 8 TB.
- CAM05 nagrywa tylko przy uzbrojonym alarmie. Gdy domownicy są na tarasie, nic się nie zapisuje.
- Kamery są w osobnej sieci bez internetu. Podgląd z zewnątrz tylko przez VPN.
- Każde okno parteru jest w polu kamery, tak samo okna 2.01 i 2.02 nad dachem garażu. Przy oknach piętra od wschodu i południa kamera widzi miejsce pod oknem. Czterech okien dachowych kamery nie widzą.
- Przy odbiorze: obraz w nocy, maski prywatności na ulicę i działki sąsiadów, eksport nagrania, zgodność czasu.

## 11. Sieć domowa i audio

### 11.1 Szafa sieciowa 22U w 1.14

Od góry: router, serwer Home Assistant i światłowód, panele krosowe (72 porty), dwa przełączniki (SW-A 24 porty z PoE, SW-B 48 portów), ochronniki LAN, 7U wolne, wzmacniacze audio, dysk NAS, rejestrator, UPS 2 kVA.

Internet: światłowód w rurze Ø40 od granicy działki, rezerwa LTE/5G na dachu. Wszystkie kable schodzą gwiazdą do szafy, 100 % torów z pomiarem i protokołem.

### 11.2 Punkty

| Co | Gdzie |
|---|---|
| Wi-Fi, 4 punkty dostępowe | jadalnia, hol 1.02, hol 2.01, taras |
| Gniazda sieciowe, po 2 tory | gabinet (dwa miejsca), sypialnia, salon, 2.02, 2.04, 2.05, siłownia |
| Rozdzielnice | po dwa kable do SW-A i SW-B |
| Inne | falownik, ładowarka, SATEL, panel HA1, domofon; bez zakupu urządzeń, tylko kabel: PN5 i ZB01 |

Przed uruchomieniem drugiego kabla do każdej rozdzielnicy trzeba włączyć i sprawdzić ochronę przed pętlą (RSTP). Do tego czasu drugi kabel zostaje rozłączony.

### 11.3 Podział sieci

| VLAN | Dla kogo | Internet |
|---|---|---|
| 20 | domownicy | tak |
| 10 | zarządzanie urządzeniami | według reguł |
| 30 | automatyka, dostęp z serwera Home Assistant | nie |
| 40 | kamery i domofon | nie |
| 50 | goście | tylko internet |
| 60 | serwery i serwis | według reguł |

### 11.4 Audio

Kuchnia, łazienka 1.05 i taras grają ze wzmacniaczy w szafie 1.14 (na tarasie jeden głośnik w belce pergoli, kabel C230), łazienka 2.03 z sauną i siłownia ze wzmacniaczy na strychu. Głośnik w saunie musi wytrzymać co najmniej 120 °C. Wzmacniacze na parterze są na szynie N, więc przy braku sieci milkną.

## 12. Ogród i teren

Projekt ogrodu E6 rev. K jest zaakceptowany przez inwestora (27.12.2026), instalacje według rev. P (28.12.2026). **Położenia punktów i trasy potwierdzić przed wykopami.** Wszystko z ogrodu wraca do RG.

### 12.1 Zasilanie i gniazda

| Punkt | Co | Obwód |
|---|---|---|
| GN-W1, GN-W2 | wnęka wejściowa, po dwa gniazda: jedno stałe, drugie sterowane na lampki | RG-Q14, RG-Q13 |
| GN-K1, GN-K2, GN-T | gniazda przy tarasach, IP44 | RG-Q08 |
| W19 pergola | trzy fazy: dach, rolety, promiennik 2 kW | RG-Q07 |
| SL1 przy drewutni | 2 gniazda, robot koszący | RG-Q09 |
| SL2 przy placu zabaw | 2 gniazda, zasilacz LED 20 W dla drzew | RG-Q14, Q12 |
| SL3 przy grillu | 2 gniazda, zasilacz LED, **osobne gniazdo jacuzzi 16 A** z własnym wyłącznikiem 16 A i RCD, kabel YKY 5×4 | RG-Q14, Q12, Q06 |
| SL4 przy szklarni | 2 gniazda, szklarnia z oprawą 230 V, kabel 5×4, ok. 42 m | RG-Q14, Q12 |
| Brama, furtka | napęd, zamek, domofon | RG-Q40, Q41 |
| Pompa deszczówki | w zbiorniku, 3×4 mm², ok. 46 m | RG-Q10 |
| Pompa w studni | YKY 3×4 mm² (C501), ok. 53 m, stycznik z RG/IO1.DO12 | RG-Q43, nowy |
| Nawadnianie | transformator 24 V AC | RG-Q18 |
| Rezerwa pompowni ścieków | kabel w skrzynce IP65 | RG-Q11 |

### 12.2 Oświetlenie

Światło w ogrodzie tylko **włącza się i wyłącza**. boneIO podaje 230 V na obwód, a oprawy mają własne zasilacze albo zasilacz 24 V obok taśmy (P-286). Z rozdzielnicy nie wychodzi 24 V.

| Obwód | Wyjścia RG/IO1 | Grupy |
|---|---|---|
| RG-Q42 | DO15, DO16, DO17, DO18 | LED nad bramą garażu, wnęka wejściowa, dojście, drzewa od frontu |
| RG-Q12 | DO05, DO06, DO13, DO14, DO19, DO20 | drzewa w ogrodzie, reflektory stołu, belki pergoli PG1 i PG3, kinkiety od ogrodu i wschodnie |

- Sześć zasilaczy 24 V: LZ-LB i LZ-LW w garażu, LZ-SL2 i LZ-SL3 w słupkach, LZ-PG1 i LZ-PG3 w puszce IP65 przy pergoli.
- Szklarnia ma zwykłą oprawę 230 V. Rury do rabat zostają puste, na później.
- Przed zakupem sprawdzić prąd załączenia zasilaczy na jednym wyjściu. Gdy jest za duży, dodać przekaźnik 16 A.

**Czym włącza się które światło (P-302):**

| Światło | Samo od zmierzchu do 22:30 | Po 22:30 na ruch lub bramę | Klawisz na tarasie |
|---|---|---|---|
| wejście (LW), dojście i chodnik (DOJ) | tak | tak | Kolacja (LW), Przyjęcie |
| nad bramą garażu (LB) | tak | tylko brama | – |
| drzewa od ulicy (DRF), kinkiety wschodnie (ELW) | tak | – | Przyjęcie |
| drzewa w ogrodzie i szklarnia (DRO) | tak | – | Ogród, Kolacja, Przyjęcie |
| kinkiety od ogrodu (EL), stół (PG2), belka od domu (PG1) | – | – | Kolacja, Przyjęcie |
| belka pergoli od ogrodu (PG3) | – | – | Przyjęcie |

- Tablet HA1 i telefon włączają każdą grupę i każdą scenę.
- Klawisz KL-T na tarasie (4 pola, IP44): Kolacja, Ogród, Przyjęcie, wyłącz. Działa bez sieci. „Wyłącz” gasi taras i ogród, wejście zostaje.
- W domu: długie przytrzymanie KL26.2 przy drzwiach z kuchni na taras. Gdy taras świeci, gaśnie taras i ogród, w przeciwnym razie włącza się Kolacja. Droga: R-AUT/IO1 → Home Assistant → RG/IO1. Bez sieci używać KL-T. Program: `rg-io1_ogrod.yaml` (P-332).
- PIR09 to czujka zewnętrzna OPAL Plus na ścianie gabinetu, H 2,40, kabel C500 (YTDY 8×0,5) do SATEL, linia Z93. Boczny przekaźnik kasety podaje sygnał na RG/IO1.DI15. Nie wywołuje alarmu. Zasięg ustawić do ogrodzenia, żeby nie łapała ulicy.
- Każdy ruch podtrzymuje światło. Gaśnie 3 min po ostatnim ruchu albo po zamknięciu bramy.
- Taras i drzewa gasną najpóźniej o 1:00 i przy uzbrojeniu alarmu. Włamanie włącza wszystko.
- Pergola: dach, rolety i promiennik mają sterownik oraz pilota producenta, z własnym czujnikiem wiatru i deszczu. boneIO ich nie obsługuje.

### 12.3 Woda i nawadnianie

Ogród ma własną wodę: deszczówkę i studnię. Z domu, za podlicznikiem ogrodowym, idą tylko dwa krany: przy grillu (ZO2) i w garażu (ZG-BR).

| Urządzenie | Zadanie | Sterowanie |
|---|---|---|
| ST-P, pompa w studni | uzupełnia zbiornik i zasila kran przy szklarni | zezwolenie RG/IO1.DO12; start i stop ze sterownika ciśnieniowego w komorze NAW |
| ZN, zawór 24 V AC | wpuszcza wodę ze studni do zbiornika | RG/IO1.DO03 przez przekaźnik, żyła w C318 |
| DZ-P, pompa w zbiorniku 5 m³ | zasila całe nawadnianie | zezwolenie RG/IO1.DO04, własna elektronika |
| DZ-L, sonda poziomu 0–10 V | włącza uzupełnianie, pokazuje poziom na tablecie | RG/IO1, drugie wejście analogowe, C317 |
| DZ-S, pływak | zatrzymuje uzupełnianie niezależnie od sondy | RG/IO1.DI07, C317 |

- Uzupełnianie działa tylko w sezonie (15.04–15.10) i gdy podlewanie nie jest wstrzymane. Napełnia do 2,8 m³, żeby zostało miejsce na deszcz. Progi do nastawienia.
- Komora NAW 80 × 120 cm przy szklarni: 6 zaworów, ZN, filtry, dwa naczynia 24 l, sterownik pompy, spusty i przyłącza sprężarki. Kabel C318 12 żył, ok. 45 m. Osprzęt co najmniej IP67, połączenia żelowane.
- Sześć sekcji: trzy trawnika w zamkniętych pętlach (S1, S2, S5) i trzy kroplujące (S3, S4, S6). Trasy na arkuszach E6-05 i E6-13. Pod podjazdem nie ma rur nawadniania. Rury osłonowe Ø 50 pod dojściem do drzwi (dwie) i chodnikiem przy garażu (jedna) ułożyć przed nawierzchnią.
- Pompa w zbiorniku: co najmniej **4,5 bar przy 1,8 m³/h**, z elektroniczną kontrolą przepływu i naczyniem 24 l. Zwykłe pompy do deszczówki (ok. 45 m podnoszenia) są za słabe. Pływak w pompie chroni przed pracą na sucho.
- Przelew zbiornika idzie do skrzynek rozsączających 7,2 m³ pod trawnikiem.
- Czujnik wilgotności gruntu blokuje podlewanie lokalnie, bez Home Assistant. Szklarnia i skrzynie (S6) pracują niezależnie od niego.
- Zimą obie pompy są odłączone bezpiecznikami, a rury i komora opróżnione. W zbiorniku zostaje 1/3 wody, żeby nie wypłynął.
- Sonda szamba zgłasza napełnienie 80 %.

### 12.4 Kable w ziemi i na dachu

- Główny przepust z RG jest w ścianie zachodniej garażu. Stamtąd trasa wzdłuż rabaty do słupków, tarasu i szklarni.
- Osobne przepusty: front przy wejściu, pergola, gniazda i kinkiety na elewacji. Wykonać przed ociepleniem.
- Kable ułożyć po odwiertach pompy ciepła, a przed nawierzchniami i nasadzeniami.
- W ziemi rury osobno dla energii i sygnału, po ułożeniu pomiar geodezyjny i zdjęcia.
- Na dachu: czujnik wiatru WS02, kabel C329 na przyszłą stację pogodową, router LTE, grzanie rynien garażu (RG-Q17), przewody PV i odgromówka.

## 13. Gdy coś przestanie działać

| Awaria | Co działa dalej | Co robić |
|---|---|---|
| Brak internetu | wszystko w domu | nic |
| Home Assistant wyłączony | klawisze, czujniki ruchu, żaluzje, ogrzewanie, alarm, domofon | nie ma scen między pokojami, harmonogramów i gongu w głośnikach. Uruchomić serwer lub wgrać kopię |
| Przełącznik sieciowy | klawisze i czujniki w każdej szafie, ogrzewanie, alarm | wymienić, wgrać kopię ustawień |
| Moduł boneIO | pozostałe moduły | użyć łączników RĘKA, włożyć moduł zapasowy |
| Brak prądu z sieci | szyna B1 z magazynu | ograniczyć zużycie; przy długiej przerwie agregat |
| Falownik | tylko odbiorniki N, do czasu przełączenia | **QS-B2 na I, potem QS-B1 na II**: szyna B z sieci |
| Całkowity brak zasilania | SATEL i zawór wody z akumulatora, szafa IT krótko z UPS | agregat: QS-B2 na II, QS-B1 na II |

**Łączniki RĘKA** w rozdzielnicach zapalają światło z pominięciem sterownika. Normalnie są wyłączone.

| Światło | Szafa |
|---|---|
| Hol 1.02 (K4), łazienka 1.05 (Ł1) | RPral |
| Kuchnia (Ku4) | R-AUT |
| Przejście i schody (J4), przycisk; wymaga sprawnego ściemniacza DIM3 | R-AUT |

W szafie IT leży **zapasowy moduł boneIO 32×10 A**. Kopie programów wszystkich modułów są na dysku NAS i na nośniku w szafie. Wymiana: wgrać program uszkodzonego modułu i przełożyć opisane złącza.

## 14. Utrzymanie, podział prac i odbiór

### 14.1 Zarządzanie na co dzień

- Domownicy używają klawiszy, panelu HA1 i telefonu. Zwykła obsługa nie wymaga wchodzenia do rozdzielnicy.
- Programy modułów są w plikach ESPHome z historią zmian. Aktualizacje wgrywa się tylko z serwera domowego, po kopii.
- Home Assistant robi co noc kopię na NAS.
- Hasła nie są w dokumentacji. Wykonawca przekazuje je inwestorowi osobno, w zamkniętej kopercie. Konta serwisowe po odbiorze usunąć.
- Każda zmiana w instalacji wymaga aktualizacji schematu, listy obwodów i pliku konfiguracji.

### 14.2 Przeglądy (propozycja, terminy nadrzędne podają DTR)

| Kiedy | Co |
|---|---|
| Co miesiąc | stan zasilaczy, UPS, magazynu i kopii w Home Assistant |
| Co pół roku | przycisk TEST wszystkich RCD, czujniki zalania z zamknięciem W7, próba łączników RĘKA |
| Co rok | przegląd SATEL i czujek, próba pracy z magazynu, SPD, filtry w szafach, dokręcenie według DTR |
| Co 5 lat | okresowe pomiary instalacji z protokołem |
| Według stanu | akumulatory SATEL, UPS i DC-UPS |

### 14.3 Kto za co odpowiada (propozycja do umowy)

| Wykonawca | Zakres |
|---|---|
| Elektryk | trasy, kable, osprzęt, rozdzielnice, uziemienie, ochrona, pomiary, opis i zdjęcia |
| Instalator SATEL | centrala, czujki, kontrola dostępu, programowanie i próby alarmu |
| Instalator sieci i CCTV | krosowanie, pomiary torów, przełączniki, Wi-Fi, kamery |
| Instalator PV | panele, falownik, magazyn, zgłoszenie do OSD, tryb wyspowy |
| Instalator sanitarny | pompa ciepła, rekuperacja, listwy i siłowniki; granicą są opisane zaciski |
| Programista automatyki | programy boneIO i Home Assistant; osobę wskazać przed prefabrykacją szaf |

### 14.4 Kolejność prac

1. **Przed betonem i murami:** uziom, przepusty w ścianach i stropach, rury do ogrodu.
2. **Przed tynkami:** wszystkie kable, puszki, peszle. Odbiór tras, zdjęcia, pomiar izolacji i ciągłości.
3. **Przed szafami:** zatwierdzony schemat, bilans i przydział adresów.
4. **Przed wylewką:** kontrola, że w polu pętli grzewczych nie ma kabli.
5. **Przed ociepleniem:** punkty na elewacji, kamery, pergola.
6. **Uruchomienie:** szafa po szafie, najpierw klawisze bez sieci, potem sieć i sceny.

### 14.5 Próby odbiorowe

| Próba | Wynik poprawny |
|---|---|
| Ciągłość PE | do 0,2 Ω |
| Izolacja | co najmniej 1 MΩ, obwody 24 V co najmniej 0,5 MΩ, przed podłączeniem elektroniki |
| Pętla zwarcia i RCD | na sieci **i w pracy wyspowej**, 100 % aparatów |
| Okablowanie Cat.6 | protokół dla 100 % torów |
| Wyłączony Home Assistant | wszystkie klawisze, czujniki, żaluzje i ogrzewanie działają |
| Wyłączone przełączniki sieciowe | jak wyżej; nie działa tylko to, co wymaga sieci |
| Zanik sieci | przejście do 20 ms, sterowniki i szafa IT bez restartu, B2 i sauna bez napięcia |
| Obejście falownika i agregat | szyna B zasilona, RCD działają, jeden punkt N-PE |
| PWP | brak napięcia AC na wszystkich szynach |
| Pożar, zalanie | stop rekuperatora; woda zamknięta do 15 s |
| Wiatr | żaluzje w górze do 90 s, klawisze zablokowane |
| Odcięcie sygnału ZRZUT | szyna B2 odłącza się |
| Przekroczenie mocy | odłączanie w kolejności z rozdziału 2.4 |

**Do przekazania inwestorowi:** schematy powykonawcze, zdjęcia tras, lista obwodów i kabli, tabela portów, pliki konfiguracji, protokoły pomiarów, DTR i gwarancje.

### 14.6 Lista weryfikacyjna prefabrykacji R-AUT (P-332)

Obowiązkowa, zanim szafa opuści warsztat. Sposób każdej próby i miejsce na wynik, datę i podpis są w dokumencie „Sterowanie strefy dziennej”, rozdział 5.

| Nr | Co sprawdzić | Wynik prawidłowy | Gdy jest inaczej |
|---|---|---|---|
| 1 | „Wszystko WYŁ.”: wejścia SW w Shelly w trybie „dim”, skrypt `shelly_wylacz.js`, wbudowany dwuklik wyłączony | lampy S1, S2, J1, J4 zawsze gasną, żadna się nie zapala | nie montować, poprawić tryb wejścia albo skrypt |
| 2 | Polaryzacja wspólnego przewodu wejść DI i IN według dostarczonych płytek | ta sama w IO1, PWM1 i PWM2, żyły wspólne na niej podłączone i opisane | przekaźnik sprzęgający |
| 3 | Jeden styk na kilku modułach: linie J4, Gotowanie i KL26.2 | każdy moduł widzi naciśnięcie, brak fałszywych stanów | przekaźnik 24 V z osobnym stykiem na moduł |
| 4 | Najmniejszy prąd styku TP4.01 i TP2.01 | prąd wejścia nie mniejszy niż podaje producent | rezystor dociążający albo inny mechanizm, przed zakupem reszty |

## 15. Do rozstrzygnięcia przed realizacją

| Nr | Sprawa | Kto |
|---|---|---|
| 1 | Moc przyłącza: obowiązuje 22 kW, starsza specyfikacja zakłada 40 kW. Potwierdzić warunki OSD i stopniowanie zabezpieczeń | projektant, OSD |
| 2 | Pompa ciepła: aparat C16, typ RCD, prąd rozruchu i praca z falownika według DTR NIBE. Grzałki W6 nie podłączać | projektant, instalator pompy |
| 3 | Rozstrzygnięte (P-276, P-322): klimatyzacja ma trzy obwody RPral-Q14 C16, Q18 C10 i Q19 C10, kable YKY 3×2,5. Rezerwa szyny RPral spada do 29 %. Zasilanie RPral RG-Q33 ma C32 i YDY 5×10 | projektant sprawdza |
| 4 | Sauna: nowa moc 6 kW, starsze zestawienie ma 9 kW. Dobrać według wybranego pieca | projektant |
| 5 | Rozstrzygnięte (P-267): furtka zostaje na RG/IO1.DO11, zawór studnia → zbiornik ma RG/IO1.DO03, pompa deszczówki RG/IO1.DO04, nawadnianie RG/IO2.DO11–16 | elektryk sprawdza |
| 6 | Rozstrzygnięte (P-279): LED kuchni Ku2, Ku3 i Ku6 na R-AUT/PWM1. Lampa S2 na drugim wyjściu DIM2, bez DIM4 (P-285) | elektryk sprawdza |
| 7 | Rozstrzygnięte (P-313): UPS szafy IT na ok. 37 min przy 300 W wystarcza, dalej magazyn energii | elektryk sprawdza |
| 8 | Rozstrzygnięte (P-277): pięć RCBO jednomodułowych w RPral, zajęte 127 ze 182 modułów, wolne 30 % | prefabrykator potwierdza model |
| 9 | Bilans SATEL policzony z kart (Zestawienia_T1, arkusz 29); potwierdzić prąd ładowania SY01, strefy i tryb nocny | instalator SATEL |
| 10 | PWP, oznakowanie PV i magazyn w garażu; projekt odgromowy | rzeczoznawca ppoż., projektant |
| 11 | Otwory i przepusty w konstrukcji, w tym otwór S1 w stropie nad 1.14 | konstruktor |
| 12 | Modele: domofon, czytnik, zamek, kamery, router, przełączniki, czujki | inwestor, instalatorzy |
| 13 | Ogród: model klawisza IP44 i zasilaczy. Rozstrzygnięte (P-311): jeden głośnik w belce pergoli | inwestor, projektant |
| 14 | Gniazdo W14 w łazience 2.03 jest bez grzejnika; potwierdzić, czy zostaje na szynie B2 | inwestor |
| 15 | boneIO Dimmer: producent każe zasilać wszystkie zaciski modułu z jednego zasilacza. Sprawdzić podział między zasilacz z podtrzymaniem i zasilacze LED | projektant, producent |
| 16 | Czujnik wiatru WS02 podaje sygnał do dwóch szaf. Zapewnić osobne styki, żeby nie łączyć ich obwodów 24 V | projektant |
| 17 | RP1: szafa przeliczona dla modułów 32×10 A, zajęte 206 z 336 miejsc na szynie. Zostaje sprawdzenie temperatury w szafie | projektant, prefabrykator |
| 18 | Odstęp kabli 230 V od sygnałowych: w projekcie co najmniej 5 cm, producent boneIO zaleca 50 cm na trasach równoległych. Zwiększyć, gdzie jest miejsce, a na długich ciasnych odcinkach ustalić ekranowanie | projektant |
| 19 | Rozstrzygnięte (P-278): kable C396 i C397 z SATEL do RPral i RP1 mają po ok. 22 m, zamówić po 25 m. Zmierzyć na budowie | elektryk |
| 20 | Rozstrzygnięte (P-271): OUT7 tylko zamyka zawór wody W7, drukarka 3D ma osobne wyjście OUT12 przez przekaźnik ze stykiem NC | instalator SATEL |
| 21 | Rozstrzygnięte (P-283): podłogówką steruje boneIO, rozdz. 5.6. Zostaje typ siłownika NO 24 V do wybranego rozdzielacza | projektant IS |
| 22 | Czujniki kondensacji SK1–SK3 (Danfoss CF-DS, 24 V): styki szeregowo do RG. Sprawdzić, czy C190 i C447 mają wolną parę, oraz stan styku po zaniku zasilania | projektant IS, elektryk |
| 23 | Pergola: sterownik z czujnikiem wiatru i deszczu oraz sterowanie promiennika 2 kW | dostawca pergoli |
| 24 | Pompa deszczówki 4,5 bar przy 1,8 m³/h i próba chłonności gruntu dla skrzynek | projektant IS |
| 26 | Studnia: miejsce, głębokość, wydajność, badanie wody (żelazo, mangan, twardość), dobór pompy i filtra; zakres wejścia analogowego boneIO dla sondy poziomu | hydrogeolog, projektant IS, elektryk |
| 25 | Sondy pompy ciepła: projekt robót geologicznych, próba TRT, obliczenie EED, wielkość naczynia solanki | projektant IS, wiertnik |

## 16. Gdzie szukać szczegółów

| Temat | Dokument w projekcie |
|---|---|
| Punkty, lampy, klawisze w pokoju | arkusze `IE-1.xx` i `IE-2.xx` w `02_Kondygnacje/…/03_instalacje/` |
| Rozdzielnica RG, SATEL, szafa IT, porty | `1.14_Pomieszczenie_techniczne`: arkusze `IE-1.14_T1`, `IE2-1.14_T1`, `Zestawienia_T1.xlsx` |
| Trasy kabli na poddaszu | `02_Poddasze/Detale_PD11/IS-15.pdf` |
| Rozdzielnica RP1 | `02_Poddasze/Detale_PD11/IS-08.pdf`, `Zestawienia_PD10.xlsx` |
| Ogród | `03_Zewnetrze/03_instalacje/`: `E6-03`, `E6-05`, `E6-06` |
| Schematy bazowe E10–E14, lista kabli | `00_Wejscie/Projekt wykonawczy rev2/` |

Przy rozbieżności obowiązuje nowszy arkusz pokoju, potem baza `01_Baza_Domu`, na końcu rev2.

## Załącznik A. Lista obwodów

Podstawa: `Obwody.csv` rev2 z naniesionymi późniejszymi zmianami. **Wartości są do sprawdzenia przez projektanta.** Mocy zasilających inne rozdzielnice nie sumować z ich obwodami. Oznaczenia RA1–RA3, RA-N1, RA-N2, P1–P3 i R1–R3 to wspólne RCD 30 mA chroniące kilka obwodów.

### RG: źródła, garaż, teren

| Obwód | Szyna | Faza | Odbiór | Aparat | RCD | Kabel | kW |
|---|---|---|---|---|---|---|---|
| RG-Q01 | N | L1–L3 | Zasilanie sekcji N rozdzielnicy R-AUT | C40 3P | — (RCD w R-AUT) | YDY 5×10 | 18,0 |
| RG-Q02 | N | L1–L3 | Zasilanie sekcji N RP1 (sauna), przez K-ZN1 | C20 3P | — (RCD w RP1) | YDY 5×4 | 6,0 |
| RG-Q03 | N | L1–L3 | Wallbox W8 11 kW | C20 3P | RCD 4P 40 A typ B 30 mA | YDY 5×6 | 11,0 |
| RG-Q04 | N | L1–L3 | Rezerwa wallbox W9 — tylko miejsce 8 modułów + szyna; peszel Ø50 | — (miejsce) | — (miejsce RCD typ B) | Peszel Ø50 | 0,0 |
| RG-Q05 | N | L1–L3 | Grzałka PC W6: tylko rezerwa, bez napięcia | B16 3P | RCD 4P 25 A typ A 30 mA | YDY 5×2,5 | 6,0 |
| RG-Q06 | N | L1–L3 | Jacuzzi, gniazdo w słupku SL3, przez K-ZN3 | C20 3P | RCD 4P 40 A typ A 30 mA | YKY 5×4 | 7,0 |
| RG-Q07 | N | L1–L3 | Pergola W19 | B16 3P | RCD 4P 25 A typ A 30 mA | YKY 5×2,5 | 3,0 |
| RG-Q08 | N | L1 | Gniazda tarasów GN-K1, GN-K2, GN-T | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 2,0 |
| RG-Q09 | N | L2 | Słupek SL1, robot koszący | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 0,2 |
| RG-Q10 | N | L1 | Pompa deszczówki DZ-P | RCBO C16 | RCBO 30 mA A | YKY 3×4 | 1,1 |
| RG-Q11 | N | L2 | Rezerwa pompowni SZ-R | RCBO C16 | RCBO 30 mA A | YKY 3×2,5 | 1,1 |
| RG-Q12 | N | L3 | Światło ogrodu: drzewa, pergola, kinkiety | RCBO B10 | RCBO 30 mA A | YKY 3×2,5 | 0,4 |
| RG-Q13 | N | L3 | Gniazda sterowane GN-W1, GN-W2 (lampki) | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 1,0 |
| RG-Q14 | N | L1 | Gniazda GN-W1, GN-W2, słupki SL2–SL4, szklarnia | RCBO B16 | RCBO 30 mA A | YKY 3×2,5; do SL2, SL3 5×2,5; do SL4 5×4 | 2,0 |
| RG-Q15 | N | L1–L3 | Gniazdo 3F CEE 16 A W12 | B16 3P | RCD 4P 25 A typ A 30 mA | YDYp 5×2,5 | 3,0 |
| RG-Q16 | N | L2 | Gniazda garażu GN33, GN34 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 2,0 |
| RG-Q17 | N | L2 | Grzanie rynien RS-D2 | RCBO B10 | RCBO 30 mA A | YDYp 3×1,5 | 0,6 |
| RG-Q18 | N | L2 | Transformator TR-NAW 24 V AC: 6 zaworów i ZN | RCBO B6 | RCBO 30 mA A | YDYp 3×1,5 | 0,1 |
| RG-Q19 | N | L1–L3 | Falownik W10 — wejście GRID | C32 3P | wg DTR falownika (RCD 4P A 300 mA, jeśli wymagany) | YDY 5×10 | 15,0 |
| RG-Q20 | N | L1–L3 | Bypass serwisowy → QS-B2 poz. I | C40 3P | — | H07V-K 10 mm² (wewn.) | 0,0 |
| RG-Q21 | AGR | L1–L3 | Wejście agregatu AGR → QS-B2 poz. II | C25 3P | — | YKY 5×6 | 0,0 |
| RG-Q22 | EPS | L1–L3 | Wyjście EPS falownika → QS-B1 poz. I | C40 3P | — | YDY 5×10 | 0,0 |
| RG-Q31 | B1 | L1–L3 | Pompa ciepła — sprężarka W5 | C16 3P | RCD 4P 25 A typ B 30 mA (wg DTR PC) | YDY 5×4 | 6,0 |
| RG-Q32 | B1 | L1–L3 | Zasilanie sekcji B1 R-AUT | C32 3P | — (RCD w R-AUT) | YDY 5×10 | 9,0 |
| RG-Q33 | B1 | L1–L3 | Zasilanie RPral (B1 + B2 przez K-B2 w RPral) | C32 3P | — (RCD w RPral) | YDY 5×10 | 10,0 |
| RG-Q34 | B1 | L1–L3 | Zasilanie RP1 (B1 + B2 przez K-B2 w RP1) | C32 3P | — (RCD w RP1) | YDY 5×10 | 10,0 |
| RG-Q35 | B1 | L2 | RACK — UPS W20 | RCBO B16 | RCBO 30 mA A (osobny) | YDYp 3×2,5 | 1,2 |
| RG-Q36 | B1 | L1 | SATEL SAT-AC | RCBO B6 | RCBO 30 mA A (osobny) | YDYp 3×1,5 | 0,05 |
| RG-Q37 | B1 | L3 | PS24-RG + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,3 |
| RG-Q38 | B1 | L3 | Oświetlenie garażu Gr1, Gr2 | RCBO B10 | RCBO 30 mA A | YDYp 3×1,5 | 0,2 |
| RG-Q39 | B1 | L2 | Napęd bramy garażowej W11 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 0,5 |
| RG-Q40 | B1 | L2 | Brama wjazdowa BW | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 0,5 |
| RG-Q41 | B1 | L2 | Furtka / zasilacz FT-Z | RCBO B6 | RCBO 30 mA A | YKY 3×1,5 | 0,05 |
| RG-Q42 | B1 | L3 | Światło frontu: brama, wnęka, dojście, drzewa | RCBO B10 | RCBO 30 mA A | YKY 3×1,5 wg E6 | 0,3 |
| RG-Q43 | N | L3 | Pompa studni ST-P, przez stycznik (P-308) | RCBO C16 | RCBO 30 mA A | YKY 3×4 (C501) | 1,1 |

### R-AUT: kuchnia, jadalnia, salon, 1.12–1.14

| Obwód | Szyna | Faza | Odbiór | Aparat | RCD | Kabel | kW |
|---|---|---|---|---|---|---|---|
| RA-Q01 | B1 | L1 | Oświetlenie 1.09, 1.10 i Ku4: S1, S2, J1, J4, LZ-S, LZ-J | B10 | RA1 (RCD 4P 40 A A 30 mA) | YDYp 3×1,5 | 0,6 |
| RA-Q02 | B1 | L2 | Oświetlenie 1.11–1.14: Ku1, Śl, Sp, PG1, PG2 | B10 | RA2 | YDYp 3×1,5 | 0,4 |
| RA-Q03 | B1 | L3 | Zasilacze LED 24 V w R-AUT (J3, Ku2, Ku3, Ku6) | B6 | RA3 | H07V-K (wewn.) | 0,15 |
| RA-Q04 | B1 | L3 | Gniazda RTV salonu GN14, GN15 | B16 | RA2 | YDYp 3×2,5 | 1,0 |
| RA-Q05 | B1 | L1 | Gniazda salonu GN16, GN59, robot GN17, GN82, lampki GN84, GN85 | B16 | RA2 | YDYp 3×2,5 | 1,0 |
| RA-Q06 | B1 | L2 | Napędy N5–N8 | B10 | RA3 | YDYp 4×1,5 | 0,6 |
| RA-Q07 | B1 | L1 | Lodówka GN18 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 0,2 |
| RA-Q08 | B1 | L2 | Zamrażarka GN27 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 0,2 |
| RA-Q09 | B1 | L3 | Blat kuchni GN23, GN80 | B16 | RA1 | YDYp 3×2,5 | 2,0 |
| RA-Q10 | B1 | L2 | Automatyka PC-AUT + listwa LS01 | RCBO B10 | RCBO 30 mA A | YDYp 3×2,5 | 0,5 |
| RA-Q11 | B1 | L2 | Pompka CWU GN30 + zmiękczacz GN31 | B16 | RA3 | YDYp 3×2,5 | 0,2 |
| RA-Q12 | B1 | L3 | Gniazdo serwisowe GN32 | B16 | RA1 | YDYp 3×2,5 | 1,0 |
| RA-Q13 | B1 | L3 | PS24-RA + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,3 |
| RA-Q21 | N | L1–L3 | Płyta indukcyjna W4 | B16 3P | RCD 4P 25 A A 30 mA (własny) | YDYp 5×4 | 7,4 |
| RA-Q22 | N | L1 | Piekarnik GN21 | B16 | RA-N1 (RCD 4P 40 A A 30 mA) | YDYp 3×2,5 | 3,5 |
| RA-Q23 | N | L2 | Zmywarka GN19 | B16 | RA-N1 | YDYp 3×2,5 | 2,2 |
| RA-Q24 | N | L3 | Blat kuchni GN24 | B16 | RA-N1 | YDYp 3×2,5 | 2,0 |
| RA-Q25 | N | L2 | Okap GN22 (pochłaniacz) i filtr GN20 | B10 | RA-N2 (RCD 4P 40 A A 30 mA) | YDYp 3×2,5 | 0,4 |
| RA-Q26 | N | L1 | Spiżarnia blat A GN28, GN83 | B16 | RA-N2 | YDYp 3×2,5 | 2,0 |
| RA-Q27 | N | L3 | Spiżarnia blat B GN29 | B16 | RA-N2 | YDYp 3×2,5 | 2,0 |
| RA-Q28 | N | L2 | Gniazdo śluzy GN26 | B16 | RA-N2 | YDYp 3×2,5 | 1,0 |
| RA-Q29 | N | do ustalenia | Półwysep GN25, GN81 | B16 | RCBO do doboru | YDYp 3×2,5 | 2,8 |

### RPral: strefa prywatna 1.01–1.08

| Obwód | Szyna | Faza | Odbiór | Aparat | RCD | Kabel | kW |
|---|---|---|---|---|---|---|---|
| RPral-Q01 | B1 | L1 | Oświetlenie 1.01–1.04 | RCBO B10 | własny, 30 mA A | YDYp 3×1,5 | 0,3 |
| RPral-Q02 | B1 | L2 | Zasilacze LED 24 V w RPral | RCBO B6 | własny, 30 mA A | H07V-K (wewn.) | 0,2 |
| RPral-Q03 | B1 | L3 | Oświetlenie 1.05–1.08 | RCBO B10 | własny, 30 mA A | YDYp 3×1,5 | 0,4 |
| RPral-Q04 | B1 | L2 | Gniazda GN1, GN2, GN60 | B16 | P2 | YDYp 3×2,5 | 1,0 |
| RPral-Q05 | B2 | L2 | Pralka GN3 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 2,2 |
| RPral-Q06 | B2 | L3 | Suszarka GN4 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 1,0 |
| RPral-Q07 | B1 | L3 | Pralnia GN5, GN6, GN54 | B16 | P3 | YDYp 3×2,5 | 1,0 |
| RPral-Q08 | B1 | L1 | Gabinet 1.04 GN7, GN8, GN51–53 | B16 | P2 | YDYp 3×2,5 | 1,0 |
| RPral-Q09 | B1 | L1 | Napędy N1–N4 | B10 | P3 | YDYp 4×1,5 | 0,6 |
| RPral-Q10 | B1 | L1 | Łazienka 1.05 GN9, GN50 | B16 | P1 | YDYp 3×2,5 | 1,5 |
| RPral-Q11 | B1 | L2 | Sypialnia GN10, GN11, GN57, GN58 | B16 | P1 | YDYp 3×2,5 | 1,0 |
| RPral-Q12 | B1 | L3 | RTV sypialni GN12 | B16 | P2 | YDYp 3×2,5 | 0,5 |
| RPral-Q13 | B1 | L3 | Garderoba GN55, GN56 + WC GN13 | B16 | P1 | YDYp 3×2,5 | 1,5 |
| RPral-Q14 | B2 | L1 | Klimatyzacja AC-W3, strefa dzienna | RCBO C16 | własny, 30 mA A | YKY 3×2,5 | 1,6 |
| RPral-Q15 | B1 | L3 | Listwa CO LS02 | RCBO B6 | RCBO 30 mA A | YDYp 3×1,5 | 0,1 |
| RPral-Q16 | B1 | L2 | PS24-RPral + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,3 |
| RPral-Q18 | B2 | L2 | Klimatyzacja AC-W2, sypialnia | RCBO C10 | własny, 30 mA A | YKY 3×2,5 | 0,6 |
| RPral-Q19 | B2 | L3 | Klimatyzacja AC-W17, siłownia | RCBO C10 | własny, 30 mA A | YKY 3×2,5 | 1,0 |

### RP1: poddasze

| Obwód | Szyna | Faza | Odbiór | Aparat | RCD | Kabel | kW |
|---|---|---|---|---|---|---|---|
| RP1-Q01 | B1 | L1 | Oświetlenie 2.01–2.03 (K6, KN, P02.1, P2, LN03, ŁP, Sa1) | B10 | R1 (RCD 4P 40 A A 30 mA) | YDYp 3×1,5 | 0,4 |
| RP1-Q02 | B1 | L2 | LZ3 — zasilacze LED grupy A (ŁP2.03.05, P2.02.2, P2.04.2, Si2) | B6 | R2 | H07V-K (wewn.) | 0,2 |
| RP1-Q03 | B1 | L3 | Oświetlenie 2.04–2.07 + PDLC W18 | B10 | R3 | YDYp 3×1,5 | 0,3 |
| RP1-Q04 | B1 | L2 | Hol i magazynek GN35, GN63, GN64, GN47, GN49, GN65 | B16 | R2 | YDYp 3×2,5 | 1,5 |
| RP1-Q05 | B1 | L3 | Pokój 2.02 GN36, GN37, GN62, GN73 | B16 | R3 | YDYp 3×2,5 | 1,0 |
| RP1-Q06 | B1 | L1 | Łazienka 2.03 GN38, GN61 | B16 | R3 | YDYp 3×2,5 | 1,5 |
| RP1-Q07 | B1 | L2 | Pokój 2.04 GN39, GN40, GN70, GN72 | B16 | R1 | YDYp 3×2,5 | 1,0 |
| RP1-Q08 | B1 | L3 | Pokój 2.05 GN41, GN42, GN69, GN71 | B16 | R1 | YDYp 3×2,5 | 1,0 |
| RP1-Q09 | B1 | L1 | Siłownia 2.06 GN44, GN45, GN66–68 | B16 | R1 | YDYp 3×2,5 | 1,0 |
| RP1-Q10 | B1 | L2 | Rekuperator GN46 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | do 2,6 |
| RP1-Q11 | B1 | L3 | PS24-RP1 + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,3 |
| RP1-Q12 | B1 | L1 | Listwa CO LS03 | RCBO B6 | RCBO 30 mA A | YDYp 3×1,5 | 0,1 |
| RP1-Q13 | B2 | L1 | Gniazdo W14 w łazience 2.03, bez grzejnika | RCBO B10 | RCBO 30 mA A | YDYp 3×2,5 | 0,6 |
| RP1-Q14 | B2 | L2 | Bieżnia GN43 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 2,0 |
| RP1-Q21 | N | L1–L3 | Sauna 6 kW + sterownik W16. **Aparat wg pieca** | B16 3P | RCD 4P 25 A A 30 mA | YDY 5×4 | 6,0 |
