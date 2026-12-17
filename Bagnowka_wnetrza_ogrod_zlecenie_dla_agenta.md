# ZLECENIE: koncepcja wnętrz parteru i piętra z oświetleniem + koncepcja ogrodu — dom Bagnówka (dz. 21/27)

Wersja z 2026-12-10, po ankiecie i uzupełnieniu inwestora (budżet etapowy, ściana 2.06/2.07, ogród, sondy).

## Rola
Działasz jako zespół: architekt wnętrz (prowadzący), projektant oświetlenia i architekt krajobrazu. Koordynujesz się z projektem elektryki (PW rev2) i instalacji sanitarnych (PW IS, wydanie 0). Piszesz po polsku. Inwestorzy to Rafał (pracuje z domu) i Emilia. Tam, gdzie brakuje ich decyzji, proponujesz rozwiązanie z uzasadnieniem i oznaczasz je jako „ZAŁOŻENIE — do akceptacji”.

## Cel i zakres
- Koncepcja wnętrz całego domu: parter i piętro, z oświetleniem, sterowaniem i wytycznymi elektrycznymi (gniazda, TV, LAN, audio).
- Koncepcja ogrodu.
- Plan etapów realizacji: etap I do 500 tys. zł (wprowadzenie się), kolejne etapy później.
- Wyniki zamówione przez inwestora:
  - rzuty z meblami;
  - plany sufitów i świateł;
  - rozwinięcia ścian kuchni i łazienek;
  - plan ogrodu z listą roślin.
- Rejestry zmian, które pozwolą mechanicznie zaktualizować PW elektryki i PW IS.
- Poza zakresem: fotorealistyczne wizualizacje 3D i rysunki warsztatowe mebli.
- Inwestorzy przejmują koncepcję od Whitehill („zróbmy lepiej”). Projektujesz własne rozwiązania. Rysunki Whitehill mają klauzulę autorską, więc ich nie kopiujesz ani nie przerysowujesz — traktujesz je jako zapis życzeń inwestorów.

## Materiały (C:\Projects\Bagnowka)
- `Projekt funkcjonalny\W01_Przyziemie_funkcje.dwg` i `W02_Pietro_funkcje.dwg`: baza układu. Kopie DXF: `Projekt sanitarny\_generator\podklady\K01.dxf` i `K02.dxf` (mm, 1:1, początek osi 1/A, Y ujemne = południe; warstwy A_Sciany_PB, A_Stolarka, W_Meble, W_Numer_*, W_Tabele).
- `Projekt funkcjonalny\00_Bagnówka (1).pdf`: koncepcja Whitehill z 11.2026 — parter v1–v3 i łazienka 2.03. UWAGA: rysunki mają południe u góry, są obrócone o 180° względem W01.
- `Projekt funkcjonalny\01_…docx`, `02_…docx`, `03_…docx`: ankiety Whitehill wypełnione przez Emilię (styl życia, funkcje pomieszczeń, estetyka i budżet). W `word/media` jest ok. 150 obrazów: wzorniki z zaznaczeniami TAK/NIE i inspiracje. Wyodrębnij je i obejrzyj w E0.
- `Projekt funkcjonalny\09.11.2026_Podsumowanie_spotkania_decyzje_inwestorow.docx.pdf`: decyzje inwestorów co do wariantów, pomieszczenie po pomieszczeniu.
- `Projekt funkcjonalny\supialnia, i uwagi do koncepcji.pdf`: mail o sypialni ze zdjęciami łóżka i inspiracji.
- `Projekt funkcjonalny\image.png` (rzut, południe u góry) i `ogrod.png` (widok): szkic ogrodu inwestora z SketchUp.
- `PB_BAGNOWKA_26_08_2026.pdf` (raster): Z01 PZT 1:500, A01/A02 rzuty, A03 dach, A04–A06 przekroje, A07–A08 elewacje, F01 fundamenty.
- `PW konstrukcji.pdf`: ściany nośne, strop żelbetowy 20 cm (spód +2,80), podciągi Poz-0.1…0.5, przepusty.
- `Projekt sanitarny\`: `00_Decyzje_i_zalozenia.md` (D1–D14), `_generator\inst.json` (przybory „fix”, nawiewniki i wywiewniki „vent” z xy), `_generator\site.py` (sondy, zbiorniki, linie ogrodowe), PDF/DWG.
- `Projekt wykonawczy rev2\` i `Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md`: decyzje 0.1 (D1–D14), 3.1 punkty świetlne, 4.3 zestawienie opraw (K1…PG2c), 3.11 teren (OG1–OG3, EL, NAW, ROB, ŚW1–2). To obowiązujący stan elektryki.
- `Projekt referencyjny\Konstruktorska Light schedule.pdf`: wzór zestawienia opraw.
- Narzędzia: venv z ezdxf/PyMuPDF/shapely/Pillow w scratchpadzie (utwórz, jeśli go brak). PDF-y rastrowe renderuj PyMuPDF-em do PNG i kadruj. DOCX czytaj jako ZIP (word/document.xml + word/media).

## Hierarchia źródeł
1. Odpowiedzi inwestora z 2026-12-10 (Załącznik A, [Q]).
2. Podsumowanie spotkania z 09.11.2026 ([S]) i mail o sypialni ([M]).
3. Ankiety Word ([A1]–[A3]).
4. Koncepcja Whitehill.
5. W01/W02, PW IS i PW elektryki.

Ogólna odpowiedź „jak v3” nie unieważnia szczegółowych wyborów z [S]. Każdą sprzeczność wpisujesz do listy K (niżej) i nie rozstrzygasz jej po cichu.

## Fakty ustalone (zweryfikuj w E0, nie wyprowadzaj od nowa)
- **Etap:** budowa jeszcze nie rozpoczęta (stan na 2026-12-10). Dzięki temu można jeszcze zaplanować:
  - puszki i rury w stropie żelbetowym;
  - otwór na zrzut prania;
  - wnęki z nadprożami (półka prysznicowa w 1.05);
  - parapet okna kuchennego pod blat 90–91 cm;
  - przesunięcia ścianek działowych.
- **Powierzchnie i domownicy:** parter 199,11 m², piętro 104,17 m². Dzieci: córka 8 lat (2.02), syn 7 lat (2.04), syn 3 lata (2.05). Pies Jack Russell Terrier.
- **Orientacja:**
  - ulica, wjazd i wejście od północy;
  - garaż 1.15 płn.-zach., gabinet 1.04 płn.-wsch.;
  - kuchnia 1.11 z oknem na zachód i wyjściem na południe;
  - jadalnia 1.10, salon 1.09 i sypialnia 1.07 z przeszkleniami HS na południe.
- **Wysokości:**
  - ±0,00 = 154,00 m n.p.m.;
  - parter ok. 2,80 m do spodu stropu, nadproża okien +2,30;
  - piętro: sufity podwieszane ok. 2,50 m, ścianki kolankowe od północy (2.02–2.04);
  - 2.06 pod szczytem dachu 30° (kalenica +6,88) z przeszkleniem w szczycie (PDLC O9).
- **Elementy stałe:**
  - komin i kominek przy ścianie 1.09/1.08, doprowadzenie powietrza Ø120;
  - pion S1 (5450; −8730) w spiżarni, pion KS1 (11900; −5000) w 1.03;
  - w 1.03: RPral i rozdzielacz CO;
  - w 1.14: R-AUT, RACK, SATEL, kolektor sond SOL i zasobnik;
  - w 1.15: RG, falownik i BESS;
  - w 2.07 (pom. techniczne piętra): AHU, RP1 i rozdzielacz CO piętra — RP1 i rozdzielacz stoją na ścianie 2.06/2.07; ścianę razem z nimi wolno przesunąć (decyzja z 2026-12-10, WE/WS);
  - LZ-S w szafce RTV 1.09, LZ-J pod schodami.
- **Wentylacja:** na parterze kanały płaskie w warstwie stropu. Nawiewniki i wywiewniki w suficie parteru stoją w punktach xy z `inst.json` i trzeba je uwzględnić w planie sufitów. Okap (D5): silnik zewnętrzny, kanał Ø150 na dach, nawiew kompensacyjny, blokada przy gorącym kominku.
- **Ogrzewanie:** podłogowe z chłodzeniem, w łazienkach ścienne. W 2.03 grzejnik elektryczny W14 i mata lustra W13. Pod stałą zabudową bez pętli.
- **Przybory w PW IS (stan do zmiany):**
  - 1.05: 1 umywalka, WC, walk-in;
  - 2.03: 1 umywalka, WC, wanna, walk-in, sauna;
  - 1.08: WC i umywalka;
  - 1.11: zlew z filtrem RO, zmywarka na północ od zlewu, bez przyłącza lodówki;
  - 1.03: pralka, zlew gospodarczy, wpust;
  - 1.15: zlew.
- **Elektryka (D1/D2/D6):**
  - sterowanie BoneIO/ESPHome; LED w grupach A, B, C; ściemnianie 230 V trailing edge;
  - żaluzje fasadowe N1–N8 ze stacją pogodową; karnisze z napędem w 1.04, 1.07, 1.09 i 1.10;
  - panele PoE PN1–PN4; klimatyzacja AC-Z w strefie dziennej.
- **Działka i grunt:** 1123 m², ok. 28 × 40 m. Pow. biologicznie czynna 771,8 m² (68,7 %, minimum 40 %, zapas ok. 320 m² na utwardzenia). Ogród płd. ok. 28 × 15 m, pas zachodni ok. 5,1 m, wschodni ok. 4,5 m, front z podjazdem ok. 7 m. Tarasy na P153,98, teren przy domu P153,53 (różnica ok. 0,45 m). Woda gruntowa 1,0–1,4 m p.p.t., piaski i gliny, klimat Białegostoku (strefa ok. 6a).
- **Infrastruktura w ogrodzie (wiążąca, współrzędne w m, układ osi 1/A):**
  - sondy PC SG1 (1,8; −27,2), SG2 (10,0; −28,3), SG3 (17,8; −27,2), każda ze strefą r = 4 m (bez fundamentów, drzew i wykopów). POŁOŻENIE DO ZMIANY: inwestor chce je bliżej budynku (decyzja z 2026-12-10, zob. E6). Obecnie strefa SG3 zajmuje ok. 21 m² narożnika płd.-wsch. 6×6, strefa SG1 ok. 10 m² narożnika płd.-zach., a rozstaw SG2–SG3 wynosi 7,88 m (< 8 m);
  - rury solanki do punktu (1,7; −21,5) i dalej na północ do 1.14;
  - zbiornik deszczówki ZD Ø2,2 m (−2,9; −19,3) i skrzynki rozsączające (−4,6…−1,2; −23,6…−22,4);
  - studzienka nawadniania NAW (0,86; −19,9) na 8 sekcji;
  - krany na słupkach ZO1 (5,2; 2,6), ZO2 (8,2; −19,3), ZO3 (−3,2; −11,5) i studzienka SO;
  - przyłącze wody wzdłuż x = −3,5;
  - zbiornik szczelny (18,8; 3,6) z dojazdem wozu asenizacyjnego;
  - elektryka (położenia robocze wg E01): OG1, OG2, OG3, EL, ŚW1/ŚW2, ROB, GRUNT, brama BW, furtka;
  - jacuzzi: punkt roboczy w PW IS (9,0; −24,0).

## Brief inwestorów (synteza; źródło w nawiasie)

### Życie codzienne
- Wspólny czas spędzają w kuchni, jadalni i salonie. Przy stole odbywają się prace plastyczne, a później planszówki. Śniadania wspólne tylko w weekendy [A1].
- Goście: okazjonalnie 3–6 osób, przyjęcia rodzinne 10–15 osób [A1].
- Wolą wyraźny podział stref. Dzieci nie bawią się i nie uczą w strefie dziennej. Bez miejsca do pracy w strefie dziennej [A2].
- Najważniejsze: wygoda, funkcjonalność, przytulność, łatwy porządek, wspólny czas, dużo przechowywania. Trzy słowa: smart, przytulny, elegancki [A1].
- Za 10 lat: więcej prywatności dzieci, nauka w pokojach, dom gotowy na starzenie się (bez progów) [A1, Q7].
- Must-have [A1]:
  - ekspres kolbowy Solis Perfetta przy zlewie;
  - szeroki zlew;
  - lodówka Haier 70 wolnostojąca, czarne szkło;
  - miejsce na robota planetarnego;
  - głęboka sofa modułowa z szezlongiem;
  - duży TV;
  - tablet smart home w salonie zamiast rzędu włączników;
  - narożny kominek.
- Trwałość jest kluczowa: „po roku ma wyglądać jak nowe” [A1].

### Styl i materiały [A1–A3, Q9–Q10]
- **Kierunek:** przytulne > nowoczesne > naturalne. Minimalizm elegancki z elementami japandi, skandynawskiego i modern classic. Odwaga projektowa 3/10.
- **Ściany:** jednolicie ciepła biel (biało-kremowa, kaszmir, ok. NCS S 1502-Y50R), bez kolorowych ścian.
- **Drewno:** dąb naturalny lekko przygaszony, o spokojnym usłojeniu. Okleina dopasowana do okien Woodec Turner Oak (koniecznie w wysokiej zabudowie kuchni).
- **Blaty:** konglomerat Technistone Noble Ivory White (polerowany) lub Emperador Beige — bez wyraźnych żył.
- **Metale:** armatura ze stali szczotkowanej (Hansgrohe Talis E się podoba — sprawdź dostępne wykończenia). Czarny metal tylko jako akcent (balustrada, doniczki).
- **NIE:**
  - lamele i płyty ryflowane;
  - zaokrąglone szafki;
  - lakierowane blaty i półki, na których się coś stawia;
  - blaty łazienkowe z płyty meblowej (tylko konglomerat albo Corian);
  - obudowa stelaży WC z płyty meblowej (GK + płytki, szafka nad stelażem);
  - listwy z MDF;
  - firany w salonie;
  - wanna wolnostojąca;
  - bateria nawannowa z wyciąganą słuchawką;
  - umywalki nablatowe, wiszące i okrągłe.
- **TAK:**
  - wszystko zamknięte w szafkach;
  - fronty gładkie i matowe (cienkie ramki dopuszczalne);
  - uchwyty krawędziowe, montowane lub podcięcie frontu; tip-on tylko w górnych szafkach;
  - szuflady wszędzie, gdzie się da (dolna szafka: 1 niska na sztućce + 2 równe);
  - okładzina ścian w strefie wejścia (płyta drewnopodobna albo tapeta zmywalna);
  - tapeta strukturalna 3D podświetlona LED;
  - płytki ryflowane lub drobne białe za lustrem w WC i 1.05;
  - płytki 120×60 pod prysznicem;
  - osprzęt Simon 55 Line w kolorze jasnoszarym matowym lub kaszmirowym (dopasowany do tła).
- **Drzwi:** tradycyjne, wys. 200 cm, gładkie lub fornirowane (ukryte dopuszczalne) [Q13, A2]. Do wiatrołapu dopuszczalne stalowe lub szklane. Wyjątki: garderoba 1.06 — drzwi kasetowe [M], garderoba wejściowa 1.12 — przesuwne, na co dzień otwarte [A3].
- **Listwy przypodłogowe:** proste, typu Vox Espumo. Podaj koszt listew ukrytych [A2].
- **Podłogi:**
  - kuchnia, wiatrołap, łazienki i WC — gres; pokoje (gabinet, sypialnia, piętro) — panele laminowane;
  - w strefie dziennej bez paneli i winylu;
  - pokaż dwa warianty [S]: W1 — gres tylko w kuchni i wiatrołapie, cała jadalnia (z wnęką hokerów) i salon w drewnie; W2 — gres w kuchni, jadalni i strefie kominka, drewno tylko przy sofie. [Q10] skłania się ku W2 (gres jadalni przechodzi w korytarz);
  - dodaj ocenę eksperta: jakie drewno lub deska (lakier matowy twardy), zgodność z podłogówką (R ≤ 0,15 m²K/W), przejście płytka–drewno w jednym poziomie, linia podziału, ewentualnie W3 — gres drewnopodobny wielkoformatowy z wąską fugą. Do każdego wariantu koszt i trwałość.
- **Sufity:** częściowe obniżenia i podwieszenia są akceptowane. Karnisze w zabudowie, ukryte szyny i wnęki LED. W salonie zasłony Wave bez firan, szyny aluminiowe podwójne i dodatkowy tor na lampki [A2].

### Budżet i etapowanie [A3, Q11, decyzja z 2026-12-10]
- Projekt obejmuje cały dom w wersji docelowej, ale realizacja jest etapowa.
- Etap I (wprowadzenie się): do 500 tys. zł. Absolutne minimum: podłogi, drzwi i co najmniej jedna łazienka. Reszta w późniejszych etapach.
- Dużą część prac inwestor wykona sam, więc koszty podajesz osobno: materiały, robocizna wykonawcy, wariant z pracą własną. Oznaczasz prace, które wymagają fachowca lub uprawnień: podłączenia elektryczne (SEP), kominek i komin, hydroizolacje stref mokrych, schody i balustrada, montaż blatów z konglomeratu.
- Deklarowany standard „średni, wyższa półka” (4200–4600 zł/m² wg cennika Whitehill z 2024 r.) dotyczy wersji docelowej, osiąganej etapami.
- Priorytety: 1 kuchnia, 2 łazienki, 3 oświetlenie, 4 sofa i strefa wypoczynku, 5 zabudowy, smart home, dekoracje. Nie oszczędzać na kuchni i podłogach. Oszczędzać na dekoracjach. Zamienniki dopuszczalne. Szukamy kompromisu jakości i ceny. Meble na wymiar zwłaszcza na parterze.
- Etap I musi obejmować wszystko, czego nie da się tanio dorobić później, także w pomieszczeniach wykańczanych w kolejnych etapach:
  - komplet instalacji, puszki i rury w stropie, okablowanie LED, audio i paneli;
  - elementy w wylewce i ścianach wszystkich łazienek: odpływy liniowe ze spadkami, korpusy baterii podtynkowych, stelaże WC, zasilanie sauny;
  - konstrukcje GK z wnękami świetlnymi i karniszami (przed malowaniem i podłogami; taśmy LED mogą dojść później);
  - wnęki z nadprożami, otwór na zrzut prania, przesunięcie ściany 2.06/2.07 z RP1 i rozdzielaczem;
  - balustrada schodów (bezpieczeństwo dzieci);
  - prace ziemne w ogrodzie: sondy, zbiorniki, kable i rury przed zagospodarowaniem.
- Kolejne etapy dzielisz tak, żeby żaden nie niszczył efektów poprzedniego (np. bez kucia płytek i zrywania podłóg). Każdy etap ma koszt i listę prac własnych.

### Pomieszczenia
- **1.01 Wiatrołap** [S v3, A2, A3]:
  - reprezentacyjny i jasny; ściana od pralni bez zmian (dopuszczalne przesunięcie drzwi wejściowych o 5–10 cm pod wnękę konsoli);
  - podwieszana konsolka lub szuflada na klucze, półka na portfel, torebkę, listy i okulary, pufka;
  - lustro do pełnej postaci, niczym nieprzedzielone: pionowe lustra podświetlane LED (pionowe czy półokrągłe — do wyboru w koncepcji);
  - światło główne + LED, okładzina ścian, gniazdo do odkurzacza, panel alarmowy;
  - wideodomofon nie tutaj, tylko w strefie kuchnia–jadalnia–salon;
  - z obu wejść korzystają równie często.
- **1.12 Garderoba wejściowa** [S v3, A2, A3]:
  - buty dla 5 osób: codzienne, sezonowe, sportowe, eleganckie, kalosze, kapcie; szuflady na buty o właściwej głębokości (dziś uginają się dna);
  - kurtki i płaszcze, torebki, plecaki, czapki, szaliki i rękawiczki w szufladach, parasole, kaski dzieci, środki do butów;
  - siedzisko, otwarte wieszaki i szafy zamknięte z pełnymi frontami na uchwyty;
  - LED we wnętrzu szaf; możliwość zamknięcia drzwiami przesuwnymi.
- **1.11 Kuchnia** [S v1, A1–A3, Q20–Q22]:
  - gotują codziennie, zwykle jedna, czasem dwie osoby; priorytety: duży blat, ergonomia, przechowywanie, łatwa czystość;
  - układ wg wariantu 1; blat 90–91 cm (wzrost 175 i 167 cm);
  - półwysep bez zlewu i płyty, głęb. 90–100 cm, dł. ok. 240 cm; od kuchni 3 moduły po 80 cm z 3 szufladami każdy; od stołu płyta drewnopodobna albo materiał blatu; 3 hokery standardowej wysokości;
  - ściana przy półwyspie — pokaż 2 opcje do wyboru: (a) bez witryny, z zabudową GK + LED chowającą zasłonę; (b) witrynka 35 cm z LED, za którą chowa się zasłona i sprzęty. Rafał woli witrynę, Emilia nie;
  - lodówka Haier 70 bez blendy, wnęka max 80 cm;
  - zlew BLANCO ETAGON 700-U (szafka 80), bateria BLANCO CATRIS-S FLEXO FILTER, w szafce obok uzdatniacz Aquaphor Morion;
  - ekspres Solis Perfetta przy zlewie; stale na blacie: ekspres, robot planetarny, czajnik, AirFryer i Sodastream (dwa ostatnie mogą iść do spiżarni);
  - piekarnik w słupku z pirolizą, indukcja 60 cm z 4 polami, okap przyścienny „ładny” (silnik zewnętrzny wg D5), zmywarka 60 pod blatem;
  - segregacja: zmieszane, plastik, szkło, metal; gniazda w ścianie nad blatem; miski i poidło dla psa; szkło dekoracyjne.
- **1.13 Spiżarnia** [S, A2, Q23]:
  - drzwi otwierane do środka (jak v3), druga mała lodówka;
  - zapasy suche, warzywa i owoce, przetwory, napoje, karma, ręczniki papierowe;
  - mikrofalówka, opiekacz, kostkarka, maszynka do lodów, piekarnik do pizzy, mop i środki czystości.
- **1.10 Jadalnia i schody** [A2, S]:
  - stół prostokątny, drewniany, rozkładany: 6 osób na co dzień, 10–15 po rozłożeniu — sprawdź przejścia;
  - 6 krzeseł obrotowych, tapicerowanych, bez podłokietników (np. Kave Home Jenna, Lepukka Alison — do przymiarki); bez ławy;
  - nad stołem jedna duża lampa, kilka lamp albo lampa liniowa — do propozycji; podświetlenie witryny;
  - schody:
    - stopnie drewniane, podstopnice z białych matowych płytek albo stopnie dywanowe;
    - balustrada stalowa ażurowa ze szczeblami pionowymi, pochwyt drewniany;
    - zaproponuj obudowę boku schodów lżejszą niż czarna blacha i rozwiąż pochwyt przy „duszy” oraz jego połączenie z balustradą piętra;
    - pod schodami zabudowa: szafa gospodarcza, stacja robota z wygodnym dojazdem, legowisko psa;
    - LED pod stopniami i kinkiety.
- **1.09 Salon** [S: układ sofy v1, kominek v3; A2; Q6]:
  - sofa modułowa z szezlongiem przy oknie: głęboka, na nóżkach, tkanina gładka lub strukturalna, regulowane zagłówki, podnóżki, bez funkcji spania;
  - kompaktowy fotel obrotowy, jeden większy stolik kawowy, gniazda po obu stronach sofy;
  - TV 85", docelowo 95–98", jako centralny punkt:
    - płytka zabudowa (płyta lub GK) na głębokość wieszaka, z LED, bez wnęki na TV;
    - szafka RTV na nóżkach z blendą, z płyty drewnopodobnej bez lakieru, na dekoder, konsolę PS, pełnowymiarowy amplituner (np. Denon DRA-900H), z LAN i gniazdami;
    - po bokach kolumny wolnostojące;
    - od strony okna miejsce na zasłonę i duży fikus;
  - kominek narożny na drewno, dogrzewający: półka wzdłuż wkładu, schowek na szczotkę i szufelkę, miejsce na drewno;
  - przechowywanie: dokumenty, gry, koce, poduszki, dekoracje sezonowe, świece, albumy, kable;
  - miejsce na choinkę z gniazdem, na obraz lub zdjęcia rodzinne i na kwiat; tablet HA;
  - jedna jednostka klimatyzacji dla salonu, jadalni i kuchni.
- **1.08 WC** [S v3, A2]:
  - na co dzień dla domowników i gości;
  - umywalka prostokątna podblatowa, meblowa lub zintegrowana, z miejscem na mydło i telefon;
  - szafka pod umywalką nie do podłogi, szafka nad stelażem;
  - lustro LED z płytkami ryflowanymi za nim; płytki do połowy wysokości;
  - armatura stojąca, stal lub grafit szczotkowany.
- **1.05 Łazienka rodziców** [S, A2, A3]:
  - 2 osoby, rano i wieczorem, makijaż i golenie;
  - kabina z drzwiami uchylnymi (Radaway), bez brodzika, odpływ liniowy, szer. min. 100 cm, bateria podtynkowa z deszczownicą i klasyczną słuchawką;
  - długa wnęka na kosmetyki w bocznej ścianie, z LED, mało widoczna — przygotuj nadproże lub zbrojenie (WK);
  - płytki jasne kremowo-beżowe, 120×60;
  - 2 umywalki — Emilia chce blat zintegrowany typu Corian; podaj różnicę kosztu względem podblatowych z konglomeratem; alternatywa: podwójna Koło Traffic;
  - blat po obu stronach umywalki, szafka podwieszana z 2 szufladami, nad nią płytka szafka z lustrem i LED oświetlającym blat; usuń szafkę po lewej;
  - WC wiszące z bidettą (bidet, jeśli się zmieści), zabudowa meblowa nad stelażem;
  - wieszaki: 3 ręczniki kąpielowe, 2 do twarzy, 1 do rąk;
  - gniazda: suszarka, prostownica, szczoteczka — przy lustrze albo ukryte w szafce lustrzanej [Q26]; podłogówka.
- **1.06/1.07 Sypialnia z przejściem** [M, Q15]:
  - przejście sypialnia → garderoba → łazienka; szafa w przejściu z drzwiami otwieranymi; do garderoby drzwi kasetowe; LED w szafach;
  - łóżko 180, prawdopodobnie istniejące (tapicer Tapirobek, tkanina Fargotex Zoya 40266, wysoki zagłówek — wymiary do dosłania);
  - szafki nocne z szufladami, kinkiety (bez lamp wiszących), LED za łóżkiem;
  - TV 75" naprzeciw łóżka w płytkiej zabudowie z LED (Ambilight DIY), ewentualnie mała szafka, kwiat w rogu;
  - karnisz dwuszynowy podświetlany LED, zasłony zaciemniające; bez toaletki.
- **1.04 Gabinet** [Q2, Q3, Q12]:
  - Rafał pracuje tu cały tydzień, wieczorem komputer i gry;
  - istniejące biurko (wymiary do pobrania);
  - wideorozmowy: akustyka, tło, światło na twarz, brak odbić w monitorach;
  - okazjonalny nocleg gości na sofie rozkładanej.
- **1.03 Pralnia:** odbiór zrzutu z 2.03; mop i środki czystości [A2].
- **2.01 Hol:** zaproponuj funkcję, np. kącik nauki lub czytania, szafę na pościel [Q18].
- **2.02, 2.04, 2.05 Pokoje dzieci:** mają „rosnąć”. Pokaż układ na dziś i za ok. 8 lat: nauka w pokoju, biurko z oświetleniem zadaniowym, prywatność [Q1, A1].
- **2.03 Łazienka dzieci i SPA** [Q16, Q19, Q24, Q25, S, A2, A3]:
  - jedna łazienka na piętrze (decyzja), głównie dla 3 dzieci, później dla gości i relaksu;
  - wanna przyścienna ok. 180, prostokątna lub owalna, z odpływem nie po środku, budżetowa, możliwa do obudowy, z baterią podtynkową i półką;
  - kabina zamknięta z drzwiami uchylnymi, min. 100×100, odpływ liniowy, deszczownica + słuchawka;
  - wnęki na kosmetyki na ścianie z baterią;
  - jedna większa umywalka z szafką z przegrodami dla każdego dziecka i szufladami pod spodem;
  - WC wiszące z bidettą; lustro podświetlane i podgrzewane;
  - wieszaki na ręczniki przy saunie i przy prysznicu, stołek lub siedzisko;
  - zrzut na pranie w zabudowie z ręcznikami i środkami czystości; bez zabudowy przy wejściu, jeśli sauna ma 210–220;
  - półki przy wannie pod skosem z LED, nastrojowe LED, kosz na pranie, mycie psa słuchawką;
  - sauna sucha dla 2 osób — inwestorzy pytają, czy zmieści się 210×130 (szer. 130–150, ławka 60 + wysuwany stołek), z drzwiami bez kolizji ze skosem (pytanie wysłane też do Elmes); podaj maksymalny wymiar;
  - ogrzewanie: podłogówka + drabinka (W14).
- **2.06 Siłownia** [Q17]:
  - bieżnia, orbitrek, brama do ćwiczeń (wysokość i kotwienie), piłkarzyki;
  - stół do ping-ponga składany, chowany we wnęce kosztem 2.07 — ścianę 2.06/2.07 wolno przesunąć razem z RP1 i rozdzielaczem CO piętra (decyzja z 2026-12-10); nowe położenia RP1 i rozdzielacza z dostępem serwisowym, pętle podłogówki i trasy kabli — rejestry WE/WS;
  - pokaż strefy gry po rozłożeniu stołu;
  - izolacja akustyczna i antywibracyjna podłogi nad 1.07 i 1.09;
  - ewentualnie stacja robota piętra [Q18].
- **2.07 Pomieszczenie techniczne piętra:** odkurzacz pionowy z gniazdem [Q18]; zachowaj dostęp serwisowy do AHU, RP1 i rozdzielacza CO.

### Oświetlenie, sterowanie i wytyczne elektryczne [A1, A2, S, M, Q27–Q29]
- **Ulubione światło:** dekoracyjny LED (zasłony, zabudowy GK, szafki) — „najczęściej go używamy”.
- **Obowiązkowo:**
  - LED zasłon w salonie i sypialni;
  - LED w szafach, zwłaszcza w garderobach;
  - w łazienkach światło główne + nocne LED;
  - w salonie i jadalni światło główne + wieczorowe LED budujące nastrój;
  - sceny, czujniki ruchu, światło nocne.
- **Barwa:** dim-to-warm w salonie i sypialni, stałe 3000 K w pozostałych pomieszczeniach [Q27].
- **Oprawy:** wpuszczane, natynkowe i szynoprzewody są akceptowane; oczka ograniczone (założenie). Nad półwyspem jedna lampa liniowa. W sypialni kinkiety. Na schodach LED pod stopniami i kinkiety.
- **Sterowanie** [Q29]:
  - przyciski monostabilne tam, gdzie funkcji jest mało;
  - panele PoE tam, gdzie jest dużo (np. łazienki główne: rolety, wentylacja, światło) — panel poza strefami łazienkowymi, np. przy drzwiach;
  - w salonie centralny tablet lub większy panel HA;
  - osprzęt Simon 55 Line.
- **Audio:** głośniki sufitowe lub ścienne w kuchni i łazienkach (muzyka z TV lub telefonu) [A2]. W salonie kolumny wolnostojące i amplituner.
- **Gniazda i punkty:**
  - obie strony sofy, półwysep, ściana nad blatem;
  - łazienki (w tym szafka lustrzana i miejsce przy WC [A1]);
  - choinka; gniazda świąteczne nad oknami;
  - odkurzacz w wiatrołapie; robot pod schodami i na piętrze;
  - RTV z LAN; wideodomofon w strefie dziennej;
  - konsola PS i amplituner w szafce RTV.

### Ogród [Q32–Q37, image.png, ogrod.png]
- **Szkic inwestora:**
  - rabaty wzdłuż całego ogrodzenia, trawnik;
  - utwardzony taras w kształcie L przy kuchni i jadalni, od południa i zachodu;
  - kwadrat utwardzony w narożniku płd.-zach.;
  - od frontu podjazd i kolumnowe iglaki przy ogrodzeniu;
  - ogrodzenie frontowe pełne, czarne, na słupkach; pozostałe panelowe.
- **Funkcje:**
  - wypoczynek, grill, taras ze stołem na 6–8 osób, pergola, jacuzzi przy tarasie;
  - mały plac zabaw ok. 6×6 m w narożniku płd.-zach., widoczny z kuchni i tarasu (strefy bezpieczeństwa urządzeń w obrysie);
  - warzywnik ze szklarnią, razem ok. 6×6 m, w narożniku płd.-wsch., kompostownik obok;
  - drewutnia i śmietnik w narożniku płn.-zach.
- **Prywatność:** przede wszystkim od zachodu (taras wypoczynkowy). Nasadzenia z każdej strony: graby, brzozy 'Doorenbos', trawy. Styl nowoczesny.
- **Pielęgnacja i zakres:** 1–2 h tygodniowo, robot koszący i nawadnianie 8 sekcji — tak. Ogrodzenie, bramę, furtkę, śmietnik, rowery i domek narzędziowy projektujesz sam [Q37].

## Sprzeczności do rozstrzygnięcia w E1 (domyślnie przyjmij rozwiązanie w nawiasie i oznacz jako ZAŁOŻENIE)
- K1 Wariant: [Q14] „v3” a [S] wybory per pomieszczenie (kuchnia v1, układ sofy v1, kominek v3, wiatrołap i garderoba v3, WC v3) → [przyjmij [S] dla każdego pomieszczenia].
- K2 Umywalki w 2.03: Whitehill v3 ma 2× 150×50, [A3] mówi „1 większa” → [1 większa z szafką z przegrodami dla 3 dzieci; pokaż też wariant z 2].
- K3 Prysznic w 1.05 i 2.03: PW IS i D12 zakładają walk-in, [S, A2] kabinę z drzwiami uchylnymi → [kabiny; odpływ liniowy, bez brodzika — WS].
- K4 Drzwi: [Q13] standardowe a [M] kasetowe do garderoby 1.06 i [A3] przesuwne w 1.12 → [standardowe 200 cm, z dwoma wyjątkami].
- K5 Sauna: Whitehill 165×110, inwestorzy pytają o 210×130 → [podaj maksymalny wymiar ze skosem; priorytet: sauna, potem zabudowa].
- K6 Ogrzewanie ciepłym powietrzem z kominka (DGP) zaznaczone w [A2] a dom z rekuperacją i podłogówką o niskim zapotrzebowaniu → [bez DGP; opinia eksperta i decyzja].
- K7 Robot i odkurzacz: [A2] spiżarnia, pralnia i pod schodami, [Q18] pom. techniczne i siłownia → [robot parteru pod schodami, robot piętra w 2.06; odkurzacz pionowy w 2.07 i w pralni].
- K8 Podłoga strefy dziennej: W1/W2 z [S] i [Q10] (skłania się ku W2) → [pokaż W1, W2 i W3 z kosztami].
- K9 Budżet — ROZSTRZYGNIĘTE 2026-12-10: etap I do 500 tys. zł (podłogi, drzwi, min. 1 łazienka), reszta etapami, dużo pracy własnej. W E1 plan etapów z kosztami.
- K15 Kuchnia w etapie I — ZAAKCEPTOWANE 2026-12-10 → [kuchnia w etapie I w układzie docelowym; jeśli budżet nie wystarczy — korpusy i AGD docelowe, tańszy blat lub fronty do wymiany później].
- K16 Która łazienka w etapie I — ZAAKCEPTOWANE 2026-12-10 → [2.03 bez sauny (wanna dla 3-latka, łazienka rodzinna) + WC 1.08 jako tani dodatek na parterze; 1.05 w etapie II, z podejściami, stelażem i odpływem z etapu I; uzasadnij kosztem i wygodą].
- K10 Smart home: [A2] „na bazie SATEL INTEGRA” a elektryka D1 (BoneIO/ESPHome + SATEL jako alarm) → [obowiązuje elektryka D1].
- K11 Wiek dzieci: [A1] „7, 8, 2 – w 2028” a [Q1] 8, 7 i 3 lata → [przyjmij Q1].
- K12 Ogród — CZĘŚCIOWO ROZSTRZYGNIĘTE 2026-12-10: warzywnik ze szklarnią ok. 6×6 m (narożnik płd.-wsch.) i plac zabaw ok. 6×6 m (narożnik płd.-zach.) mają pierwszeństwo; sondy idą bliżej budynku (E6). Do sprawdzenia: drewutnia nad przyłączem wody, brzozy (ekspansywne korzenie) przy rurach i zbiornikach, skrzynki rozsączające obok placu zabaw → [bariery korzeniowe, korekty położeń].
- K13 Jacuzzi: punkt roboczy w PW IS (9,0; −24,0) a „przy tarasie” → [nowe położenie przy tarasie salonu; WE/WS].
- K14 Okno kuchenne a blat 90–91 cm, zlew pod oknem i wysoka bateria CATRIS-S → [sprawdź parapet w PB; ewentualnie WK/uzgodnienie z autorem PB przed budową].

## Zasady
1. Nie zmieniasz plików w `Projekt wykonawczy rev2`, `Projekt sanitarny`, `Projekt funkcjonalny` ani w PB. Pracujesz w nowym folderze `C:\Projects\Bagnowka\Projekt wnetrz\` (DWG, PDF, CSV, `_generator`).
2. Ściany:
   - przesuwasz wyłącznie ściany działowe nienośne, maks. o 30 cm;
   - wyjątki: ściana 2.06/2.07 razem z RP1 i rozdzielaczem CO piętra, przesuwana wg potrzeby wnęki na ping-ponga (decyzja z 2026-12-10), oraz przesunięcie drzwi wejściowych o 5–10 cm (wariant do decyzji);
   - przed propozycjami robisz zestawienie ścian nośnych i działowych z PB A01/A02 i PW konstrukcji;
   - nie ruszasz: ścian zewnętrznych, okien (z wyjątkiem K14 jako uzgodnienia), ścian nośnych, schodów, komina, pionów S1/KS1/elektrycznego ani urządzeń i rozdzielnic w 1.03, 1.14, 1.15 i 2.07 (chyba że w wariancie z rejestrem zmian).
3. Ergonomia i przepisy:
   - przejścia ≥ 90 cm (lokalnie min. 75), między blatami 110–120 cm, wokół stołu ≥ 90 cm, także po rozłożeniu;
   - drzwi łazienek ≥ 80 cm (WT 2022); bez progów;
   - strefy łazienkowe PN-HD 60364-7-701; kominek: odległości wg DTR;
   - TV: odległość oglądania ok. 1,2–1,5 × przekątna, środek ekranu ok. 100–110 cm; sprawdź 85" i 98";
   - sauna wg PN-EN 60335-2-53 i DTR.
4. Każda zmiana, która dotyczy innych branż, trafia do rejestru:
   - WE-xx (elektryka): ID z rev2, był/jest, nowy/zmiana/usunięty, wpływ na moduły i obwody;
   - WS-xx (sanitarka): przybór, xy, h, odpływ, wentylacja, podłogówka pod zabudową, kabiny zamiast walk-in;
   - WK-xx (konstrukcja i budowa): otwory w stropie (zrzut), puszki i rury w stropie, nadproża wnęk, parapet okna kuchni.
5. Oświetlenie zachowuje ID z rev2 (K1, S3, J1…) tam, gdzie funkcja zostaje. Nowe ID nadajesz w tej samej konwencji. Grupy A/B/C wg D2, sterowanie zgodne z D1. Sceny realizujesz lokalnie w ESPHome, HA jest tylko nadbudową.
6. Rysunki:
   - generator Python/ezdxf → DXF → CADCraft wyłącznie przez MCP (open → save .dwg → execute plot); nie uruchamiasz cadcraft-cli;
   - `render` z `path` nadpisuje plik — do podglądu `open`, potem `render` bez `path`;
   - teksty z arial.ttf;
   - formaty: rzuty i plany sufitów A2 1:50, rozwinięcia 1:25, ogród A2 1:100 (detale 1:50);
   - kontrola QA nakładania tekstów i symboli musi dać 0.
7. Po każdym etapie STOP: pokazujesz wynik (PNG podglądu i krótki raport) oraz listę decyzji. Bez akceptacji nie idziesz dalej. Twierdzenia o zgodności popierasz automatyczną kontrolą.

## Etapy
- **E0 Inwentaryzacja (bez projektowania):**
  - tabela pomieszczeń: pow., wysokości, okna z orientacją i parapetami, drzwi;
  - ściany nośne i działowe; elementy stałe z xy;
  - porównanie W01 ↔ Whitehill ↔ PW IS ↔ rev2 z rozbieżnościami, w tym zrzut 2.03 → 1.03 (wspólny pas rzutów ok. 0,44 m przy x 11,70–12,14 m, obok KS1 i pralki), kuchnia a kanał okapu, J1 a oś stołu;
  - doświetlenie 2.03, sufit 2.06, szerokość ściany TV w salonie, maksymalna sauna w 2.03, parapet kuchni (K14);
  - przegląd obrazów z ankiet (TAK/NIE ze wzorników).
  - Wynik: `E0_inwentaryzacja.pdf` i CSV.
- **E1 Brief i etapy:** program funkcjonalny (kto, co, gdzie, ile przechowywania — mb szaf i szuflad na buty, kurtki, zapasy), rozstrzygnięcia K1–K16 z rekomendacją. Plan etapów realizacji: etap I do 500 tys. zł (wprowadzenie się) i kolejne etapy z kolejnością i zależnościami. Kosztorys wskaźnikowy w podziale: materiały / robocizna wykonawcy / praca własna.
- **E2 Układ funkcjonalny:**
  - parter wg wyborów [S] plus ewentualne usprawnienia, a dla każdego pomieszczenia z decyzją otwartą 2 warianty: ściana przy półwyspie (witryna albo GK), lustro w wiatrołapie, umywalki 1.05 i 2.03, ping-pong;
  - piętro, w tym pokoje dzieci dziś i za ok. 8 lat;
  - rzuty z meblami 1:50 z wymiarami przejść;
  - macierz ocen: funkcja, światło dzienne, ergonomia, przechowywanie, akustyka, koszt zmian w branżach (liczba pozycji WE/WS/WK); rekomendacja.
- **E3 Materiały i kolory:** karta materiałów per pomieszczenie (podłogi W1–W3, płytki, fronty, blaty, armatura, drzwi, listwy, okładziny); paleta NCS; zestawienie wykończeń (CSV) z orientacyjną ceną i zamiennikami; koszt Corian a konglomerat.
- **E4 Oświetlenie i wytyczne elektryczne:**
  - plan sufitów (RCP) 1:50: obniżenia, szczeliny i karnisze z wymiarami i wysokościami, oprawy, nawiewniki, czujniki, AP, głośniki;
  - rzut wytycznych elektrycznych: gniazda, TV, LAN, audio, panele, przyciski, wideodomofon;
  - zasada warstw (ogólne, zadaniowe, akcentowe, dekoracyjne, nocne); CRI ≥ 90 w kuchni, łazienkach i garderobach; UGR < 19 przy biurkach; natężenia: blat i biurko 500 lx, lustro 300–500 lx w płaszczyźnie pionowej, komunikacja 100 lx; obliczenie metodą sprawności;
  - bez oczek nad głowami na sofie i łóżku; boczne oświetlenie twarzy przy lustrach; nocą bez efektu „czarnego lustra” w przeszkleniach HS (koordynacja z ogrodem);
  - tabela opraw w formacie 4.3 rozszerzona o lm, W, CCT, CRI, UGR, IP, montaż, otwór, grupę A/B/C, sterowanie i sceny (Rano, Gotowanie, Kolacja, Film, Goście, Noc, Wyjście, Nieobecność);
  - rejestr WE-xx względem rev2.
- **E5 Rozwinięcia** 1:25: kuchnia (wszystkie ściany + półwysep), spiżarnia, 1.05, 1.08, 2.03, ściana TV w salonie i sypialni, wiatrołap z garderobą — z wysokościami gniazd, opraw, armatury i nisz.
- **E6 Ogród:**
  - strefowanie i plan 1:100 z rzędnymi (taras ok. 0,45 nad ogrodem: stopnie, siedziska, LED w stopniach);
  - nawierzchnie, pergola, jacuzzi (fundament, zasilanie), plac zabaw, warzywnik ze szklarnią i kompostownik, drewutnia, śmietnik, ogrodzenie, brama i furtka, rowery i narzędzia;
  - lista roślin z warstwami, wysokościami docelowymi, odstępami i odpornością na wodę gruntową i mróz;
  - podział nawadniania na 8 sekcji; oświetlenie ogrodu z korektą OG1–OG3 i EL (2700 K, bez olśnienia w salonie i u sąsiadów);
  - nowe położenie sond PC bliżej budynku (decyzja z 2026-12-10):
    - poza narożnikami 6×6, tarasami, jacuzzi i stopami pergoli;
    - kryteria z PW IS S-01: rozstaw ≥ 8 m, od budynku ≥ 4 m, od granic ≥ 4 m, od zbiorników ≥ 3 m; odstępstwa oznaczasz do uzgodnienia z wiertnikiem i w projekcie robót geologicznych;
    - wstępny test (2026-12-10): rząd SG1 ok. (2,0; −19,0), SG2 ok. (10,0; −22,0), SG3 ok. (18,0; −22,0) spełnia te kryteria (budynek ≥ 4,1 m, ZD 3,8 m, rozstawy 8,5 i 8,0 m) i nie wchodzi w narożniki 6×6. Wymaga przeniesienia studzienki NAW (1,5 m od SG1), a strefy sond sięgają pasa tarasu — sprawdź pergolę i jacuzzi;
    - krótsze trasy solanki do 1.14; rejestr WS (S-01, `site.py`) i WE (E01);
  - kontrola kolizji K12; pielęgnacja, etapowanie, koszt; rejestry WE/WS.
- **E7 Pakiet:** `Bagnowka_Koncepcja_wnetrz_i_ogrodu.pdf` (opis + arkusze), DWG, CSV (pomieszczenia, wykończenia, oprawy, gniazda, rośliny), rejestry WE/WS/WK, plan etapów realizacji z kosztorysem (etap I ≤ 500 tys. zł) i listą prac własnych, lista decyzji otwartych.

## Kontrole jakości (automatyczne, wynik w raporcie)
- Kolizje:
  - meble ↔ skrzydła drzwi i okien (także drzwi sauny ↔ skos);
  - zabudowy ↔ grzejniki, piony i nawiewniki;
  - oprawy i głośniki ↔ nawiewniki, podciągi i belki;
  - rośliny, fundamenty i nawierzchnie ↔ strefy sond, trasy rur, zbiorniki i kable.
- Kompletność: każde pomieszczenie ma światło ogólne, sterowanie przy wejściu i co najmniej jedną scenę; każdy przybór ma pozycję WS; każda oprawa ma ID, grupę i sterowanie; każde życzenie z briefu ma status (spełnione / wariant / odrzucone z uzasadnieniem).
- Spójność ID między rzutem, CSV i rejestrem WE.

## Format raportu końcowego każdego etapu
Co zrobione (z liczbami z kontroli), decyzje do podjęcia (opcje z rekomendacją), ryzyka, koszt zmian w branżach i koszt realizacji, lista plików.

## Załącznik A — odpowiedzi inwestora (Q1–Q39)
Format: odpowiedź po „→”. Puste pole oznacza przyjęcie wartości domyślnej [w nawiasie] jako ZAŁOŻENIA. ★ = pytanie blokujące start E2.

**A. Domownicy i życie codzienne**
- Q1 ★ Wiek dzieci; czy pokoje mają „rosnąć” (horyzont 10–15 lat)? →  pokoj 2/2 córka 8 lat, pokoj 2/4 Syn 7lat, pokoj 2/5 Syn 3latka. Tak pokoj przewidziane pod rośnięcie dzieci
- Q2 ★ Praca zdalna: kto, ile dni, wideorozmowy (akustyka, tło)? [1 osoba, gabinet 1.04] → Tylko ja praktycznie cały tydzień roboczy, plus po godzinach lubię sobie popracować przy komputerze lub pograć w gry
- Q3 ★ Goście nocujący: jak często, na ile? Czy 1.04 to głównie gabinet, czy pokój gościnny? [gabinet z rozkładaną sofą] → rzadko ale w razie potrzeby chchiałbym aby spali w gabinecie
- Q4 Zwierzęta (myjka, posadzki, miejsce na legowisko)? [brak] →  będzie piesek jack russle terier. Legowisko gdzieś pod schodami albo w salonie albo gdzieś w korytarzu
- Q5 Codzienne wejście: rodzina przez garaż i 1.12, goście przez 1.01? Ile kurtek i butów sezonowo, sprzęt sportowy, wózki? tak; 5 osób × 3 pary + sezonowe
- Q6 Wieczory: TV i filmy (kino domowe, soundbar, głośniki sufitowe?), gry, czytanie, muzyka, wspólne gotowanie? → tv 85 cali ale przewidziane docelowo kiedys 98 cali. Wzmacniacz i głośniki kolumnowe słuchanie muzyki, oglądanie kominka, gry.
- Q7 Wzrost domowników i leworęczność (blaty, umywalki, wieszaki); dostępność w przyszłości (bez progów)? blat 90 cm, bez progów

**B. Styl, materiały, budżet**
- Q8 ★ 3–5 zdjęć wnętrz, które się podobają, i 1–2, które nie (z komentarzem, co konkretnie) → Załączyłem dokumenty Word które zawierają inspiracje.
- Q9 Kierunek: ciepły minimalizm / japandi / skandynawski / nowoczesna klasyka / inny; baza jasna czy ciemna? [ciepły minimalizm, jasna baza, drewno]  → Załączyłem dokumenty Word które zawierają inspiracje.
- Q10 Materiały już wybrane: gatunek i kolor deski w salonie, format gresu, materiały elewacji, które mają „wejść” do środka?  → Załączyłem dokumenty Word które zawierają inspiracje. Mam problem z podłogą na parterze. Nie chcę dawać paneli laminowanych bo wymagają dylatacji na tak dużej powierzchni, panele winylowe rysują się, deska wartwowa też się rysuje i jest droga. Myślałem żeby dać gres w jadalni przechodzący na korytarz, a w salonie dać drewniną podłgę, a w pokojach( gabinet i sypialnia z garderbobą) panele laminowane
- Q11 ★ Budżet: wykończenie + meble na wymiar + oświetlenie + meble wolnostojące + ogród (kwoty lub zł/m²); gdzie inwestować, gdzie oszczędzać?  Budżet umiarkowany. Meble raczej na wymiar (zwłaszacza na parterze), oświetlenie musi być przemyślane, chce mieć LEDY robiące klimat któe będę mógł konfigurować w różne sceny smart home. Trudo mi powiedzieć kwotę.
- Q12 Meble i przedmioty, które zostają lub już są kupione (wymiary), np. narożnik 390×170, lodówka Haier 70?  → Biurok do biura

**C. Układ i ściany**
- Q13 ★ Maksymalne przesunięcie ścian działowych [30 cm]; zgoda na drzwi przesuwne chowane w ścianie, drzwi bezościeżnicowe, drzwi do sufitu (h 2,40–2,60)? → drzwi wolałbym standardowe
- Q14 ★ Który wariant Whitehill (v1/v2/v3) jest najbliższy i co w nim lubicie, a czego nie? → v3
- Q15 Master suite: przejście sypialnia → garderoba → łazienka bez wychodzenia na korytarz? Czy garderoba 4,6 m² wystarczy dla 2 osób? [tak / do oceny] → tak ponieważ w przejściu obok garderoby też bedą szafy
- Q16 ★ Piętro: jedna łazienka dla trojga dzieci. Rozdzielić WC w 2.03, dodać WC/umywalkę kosztem 2.06 lub 2.01, czy zostawić? [rozważyć wariant] → jedna łazienka, tam ma być wanna, prysnic i sauna.
- Q17 Funkcja 2.06: siłownia, pokój rodzinny, gościnny, gier? Jaki sprzęt (bieżnia, rower, atlas: waga, hałas, drgania)? →  SIŁOWNIA. Bierznia, orbitrek, brama do ćwiczeń, stół do piłkarzyków i stół do pinponga chowany do wnęki przy pomieszczeniu technicznym (tam trzeba przesunąć ściankę).
- Q18 Hol 2.01 (18,9 m²): kącik nauki lub czytania, szafa na pościel, schowek na odkurzacz, stacja robota sprzątającego? [kącik + szafa] → Zaproponuj coś. Odkurzacz powinien być chowany w pomieszczeniu technicznym. Robot do przemyślenia, możę powinien być w siłownik?
- Q19 Zrzut na pranie 2.03 → 1.03 mimo ograniczeń (ok. 0,44 m wspólnego pasa, otwór w stropie)? [tak, jeśli wykonalny] → tak, chcemy zrzut na pranie

**D. Kuchnia**
- Q20 Jak gotujecie (codziennie czy okazjonalnie, ile osób naraz)? Półwysep: tylko blat i siedziska (ile miejsc), czy ze zlewem lub płytą? [blat + 3 hokery] →  dużo gotujemy, praktycznie codziennie. zwykle jedna osoba ale czasami we dwoje. Półwysep bez niczego 
- Q21 AGD: piekarnik i mikrofala/parowar na wysokości oczu, ekspres w zabudowie, kostkarka, druga zmywarka, szuflada próżniowa, zamrażarka w spiżarni? →  inforamcje powinny być w załączonych dokumentach word. Ekespres kolbowy solis perfetta. Mikrofalówka, robot planetarny i airfryer w spiżarni
- Q22 Okap: przyścienny, sufitowy czy blatowy, przy silniku zewnętrznym (D5)? [przyścienny w zabudowie] → Przyścienny wolnostojący ładnie wyglądający 
- Q23 Spiżarnia 1.13: drzwi czy otwarte przejście; co tam trzymacie (zapasy, drobne AGD, druga lodówka)? → drzwi jak w koncepcji V3. Druga mała lodówka w spiżarni

**E. Łazienki i SPA**
- Q24 ★ 1.05 i 2.03: potwierdzenie dwóch umywalek i bidetty (wymaga zmiany PW IS); wanna wolnostojąca czy przyścienna; deszczownica + słuchawka, nisza, ławka? → Jak w koncepcji v3
- Q25 Sauna 2.03 (165×110): pewna? Ile osób? Prysznic schładzający obok wystarczy? [tak, 2 os.] →  pewna, 2 os.
- Q26 WC myjące (zasilanie), gniazda przy lustrze (suszarka, szczoteczki), szafka z gniazdem wewnątrz? → Normalne wc, Tak gniazda przy lustrze albo lustro na drzwiach szafki i tam w szafce ukryte gniazda

**F. Oświetlenie i sterowanie**
- Q27 Barwa światła: stała 2700–3000 K czy regulowana (CCT, dim-to-warm)? dim-to-warm w salonie i sypialni, 3000 K stałe w pozostałych → 
- Q28 Oczka w suficie: akceptowane, ograniczone czy wyłącznie światło pośrednie (szczeliny, profile) + lampy dekoracyjne? [ograniczone] → 
- Q29 Sceny i obsługa: jakie sceny, panele PoE vs przyciski, głos? [sceny z E4, przyciski + panele] → W miejscach gdzie nie ma dużo elementów do sterowania chce przyciski monostabilne. W miejscach gdzie jest dużo elementów do sterowania chcę panele PoE (np. w łazienkach głównych do sterowania roletami, wentylacją, oświetlniem i nie wiem czym jeszcze), w salonie myślę że wypadąłoby mieć panel centralny z Home Assitant w postaci tabletu lub wiekszego panelu.
- Q30 ★ Etap budowy: czy strop nad parterem jest już zabetonowany? Ściany działowe postawione? (decyduje o puszkach stropowych, zrzucie, obniżeniach) → Budowa jeszcze nie rozpoczęta
- Q31 Wybrane lampy dekoracyjne (nad stołem, nad półwyspem, kinkiety): model, ciężar, wysokość zawieszenia? →  nie mam

**G. Ogród**
- Q32 ★ Sposób używania: wypoczynek, grill lub kuchnia letnia, plac zabaw, boisko (piłka, kosz), warzywnik, zioła, sad, oczko wodne, szklarnia, kompostownik? → wypoczynek, grill, mały plac zabaw w południowo zachodnim rogu, warzywnik ze szklarnią w południowo wschodnim rogu, kompostownik blisko warzywniaka. Drewutnia i miejsce na śmietnik gdzieś w północno zachodnim narożniku
- Q33 Taras: ile osób przy stole, strefa lounge, zadaszenie, pergola lub markiza; jacuzzi przy tarasie czy w głębi ogrodu (wymiary i masa)? [stół 8 os. + lounge; jacuzzi przy tarasie salonu] →  przy stole minimum 6 osób idalnie 8. Pergola, jacuzi przy tarasie.
- Q34 Prywatność: od których stron, wysokość żywopłotu lub ogrodzenia, hałas z ulicy? → zwłasza od strony zachodniej gdzie jest taras wypoczynkowy. Ale z każdej strony jakieś nasadzenia graby, brzyzy dorenbos, trawy
- Q35 Ile czasu na pielęgnację tygodniowo; robot koszący i nawadnianie 8 sekcji — zgoda? -> 1–2 h/tydz.; tak
- Q36 Rośliny: ulubione i zakazane (alergie, trujące dla dzieci i zwierząt), drzewa owocowe, styl (naturalistyczny / nowoczesny / formalny)? nowoczesny
- Q37 Ogrodzenie, brama, furtka, śmietnik, rowery, domek narzędziowy: gotowe czy do zaprojektowania? → sam wybierz.

**H. Zakres i współpraca**
- Q38 Oczekiwane wyniki: rzuty z meblami, plan sufitów i świateł, rozwinięcia kuchni i łazienek, moodboard, zestawienia z cenami, plan ogrodu z listą roślin? (fotorealistyczne wizualizacje 3D poza zakresem — SketchUp projektantki) → rzyty z mebalmi, plan sufitów i świateł, rozwiniecia kcuni i łazienek, plan ogrodu z listą roślin.
- Q39 Rola projektantki Whitehill: prowadzi dalej wnętrza (my dajemy wytyczne i weryfikację), czy koncepcję przejmujemy? → Zróbmy lepiej od niej

**Uzupełnienie inwestora z 2026-12-10 (po ankiecie, dosłownie):**
> Budżet się nie domyka, ale do 500 tys chcemy zrobić absolutne minimum żeby się wprowadzić czyli podłogi drzwi i minimum jedną łazienkę. Reszta ma być zarpojektowana i robiona etapi w późniejszym terminie. Dużo prac bede wykonywał samemu, wiec koszt robocizny będzie znacznie mniejszy. Co do wnęki na stół do pingponga to ścianę razem z rozdzielnicami możemy przesunąć. Co do ogrodu. Szklarnia z warzywniakiem ma zająć okolo 6x6m, podobnie plac zabaw. Myslę żę sondy powinny być gdzies bliżej budynku.
