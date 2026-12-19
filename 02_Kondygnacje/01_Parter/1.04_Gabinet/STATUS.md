# 1.04 — Gabinet / pokój gościnny

- **Status ogólny:** `KONCEPCJA_DO_AKCEPTACJI rev. 3` (2026-12-19). Gabinet programisty wg wytycznych inwestora z 2026-12-19. Pełni też rolę pokoju gościnnego (kanapa DL) i jest przygotowany na drugą sypialnię na starość (wariant S). Rev. 2 wprowadza uwagi inwestora do rev. 1, rev. 3 — uwagi do rev. 2 (dwie tury z 2026-12-19). Rejestr: P-162…P-172.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI.** Arkusze A1 w parach `.pdf` + `.dwg`:
  - `F-1.04_01_Rzut` (1:20) zawiera:
    - rzut z kreskowaniem murów, zabudową, meblami i sprzętem,
    - łuki otwierania (drzwi, skrzydła okien, witryna, szuflady, drukarka),
    - wymiary w mm i nakładkę punktów EL/SH (zmiany oznaczone `*`),
    - zestawienie 14 pozycji, ergonomię (27 wymiarów, 12 scenariuszy z ludźmi) i obliczenie oświetlenia,
    - wariant S (1:25) z tabelą punktów przy szafce nocnej oraz tabelę decyzji D1–D13;
  - `F-1.04_02_Rozwiniecia` (1:25) zawiera:
    - widoki A (ściana od pralni: witryna LEGO w narożniku, ryflowana zabudowa TV, komoda 3 × 600, wnęka drukarki), B (płn.: okno O4 bez zasłony, biurko, kwiatek), C (wsch.: okno O3, stoliczek / szafka nocna, KL4), D (płd.: kanapa w narożniku, galeria zdjęć, drzwi),
    - detale S1 witryna — dno w linii blatu komody (1:10), S2 wnęka drukarki i zabudowa TV nad nią (1:10), S3 stanowisko pracy siedząc / stojąc z zasięgiem stóp (1:20);
  - `F-1.04_03_SmartHome` (1:20) zawiera:
    - nakładkę punktów zwymiarowaną od lic ścian i tabelę 25 punktów (sterowanie, zmiana względem bazy),
    - punkty usunięte, logikę L0/L1/L2, 8 scen i bilans modułów boneIO / SATEL;
  - `PT02-W03.pdf` — poprzedni szkic, zostaje do czasu akceptacji.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI.** Wizualizacje Cycles z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/gab_dane.py`). Modele szczegółowe są w `render_modele.py`:
  - auta LEGO z przekrojów nadwozia z nadkolami, felgami, zaciskami i tabliczkami,
  - drukarka P1S z wnętrzem i AMS ze szpulami,
  - TV, fotel z giętym oparciem siatkowym, klawiatury z klawiszami,
  - łóżko z pikowanym zagłówkiem, stoliczek z trawertynu,
  - zdjęcia w ramach z passe-partout i szkłem akrylowym (tryptyk: jedna panorama na trzy ramy),
  - kwiatek (pilea) z liśćmi tarczowatymi, żaluzje fasadowe z lamelami (kadry nocne).

  Tło za oknem to HDRI poglądowe. Kadry:
  - `04a_Gabinet_Biurko_Dzien` — stanowisko pracy w dzień;
  - `04b_Gabinet_Sciana_TV_Witryna_Wieczor` — wieczór: witryna, komoda i ryflowana zabudowa TV jako jeden mebel, halo LED, drukarka we wnęce, podświetlona witryna;
  - `04c_Gabinet_Kanapa_Tlo_Rozmow` — widok kamery z monitora (tło wideorozmów): kanapa w narożniku, galeria zdjęć, stoliczek przy oknie;
  - `04d_Gabinet_Goscie_Noc` — tryb gościnny nocą: kanapa rozłożona, lampka na stoliczku, światło nocne, żaluzje fasadowe opuszczone;
  - `04e_Gabinet_Stanowisko_Wieczor` — stanowisko wieczorem z lampką monitorową;
  - `04f_Wariant_S_Sypialnia_Wieczor` — wariant S: łóżko 140 × 200, szafka nocna przy oknie z KL4 nad nią, TV włączony;
  - `04g_Witryna_LEGO_Detal` — zbliżenie witryny z modelami 1:8;
  - `04h_Wneka_Drukarki_Dzien` — drukarka we wnęce komody wyłożonej antracytem, szuflada z AMS wysunięta;
  - `04i_Biurko_Gniazda_Dzien` — pod biurkiem: GN7 i LAN01 przy prowadnicy kabli, poza strefą stóp (bez fotela);
  - `08_Gabinet_104_Praca`, `08b_Gabinet_104_Tlo_Sofa` — poprzedni szkic PT02.
- **Bramka 3 — Instalacje (`03_instalacje/`):** czeka na zamrożenie Bramek 1 i 2. Propozycja punktów jest w `gab_dane.PUNKTY` i na arkuszu `F-1.04_03`; `punkty_parter_baza.json` bez zmian.

## Rozwiązanie (skrót, rev. 3)
- **Stanowisko pracy (płn.-wsch.):**
  - biurko 1800 × 800 z elektryczną regulacją (siedząc +0,75, stojąc ok. +1,15);
  - okno O4 z lewej strony — bez odbić w ekranie;
  - monitor 49″ 32:9 na ramieniu, oko → ekran 840 mm;
  - lampka monitorowa; ściana za monitorem bez panelu (uwaga inwestora do rev. 2);
  - **stopy przy ścianie** (uwaga inwestora): osłonę ściany inwestor odrzucił. GN7 (ramka pionowa) i LAN01 są przy prowadnicy kabli, poza strefą stóp (oś fotela ± 450, reguła G-08), więc wtyczki nie są kopane. Ściana ma farbę klasy 1 odporności na szorowanie (PN-EN 13300), ślady się zmywa. Opcja do własnego wyboru: podnóżek ergonomiczny;
  - **kwiatek na biurku** w prawym tylnym narożniku (pilea / zamiokulkas, Ø 140, ok. 0,43 m) — światło z O3 i O4 (uwaga inwestora: fikus przy kanapie nie pasował);
  - stacja KL5 przy biurku (światło, żaluzje, witryna).
- **Ściana od pralni (zach.):**
  - **jeden mebel** (uwaga inwestora: poprawić design komody i zabudowy TV): witryna, komoda i zabudowa TV połączone bokami, wspólne linie — cokół cofnięty 80 (jak konsola 1.07), szuflady w jednej linii, blat dębowy +0,70 przechodzi w dno ekspozycji witryny, góra witryny i zabudowy +2,20;
  - **witryna LEGO** 800 × 450 × 2200 w narożniku przy O4 (blenda 40 — bez pasa przy ścianie po usunięciu zasłony, reguła G-09): 6 poziomów co 243 od +0,70, LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem, 2 szuflady;
  - **komoda pod TV** 1800 × 450 × 700 = 3 moduły po 600 (wnęka drukarki | szuflady AMS i filamentów | szuflady dokumentów A4), push-to-open; wnęka drukarki wyłożona antracytem jak plecy witryny;
  - **zabudowa TV** 1800 × 1500 z MDF ryflowanego (frezy pionowe co 50) w kolorze F4 — ta sama barwa co komoda i witryna, faktura odróżnia ją od frontów; połączona bokiem z witryną, stoi na blacie komody; halo LED W2 na krawędzi górnej i płd.; ukryty uchwyt, kable w przestrzeni 50 → przepust w blacie, bez kucia muru nośnego. Alternatywa (D9): gładki panel antracyt jak plecy witryny;
  - TV 65″: środek ekranu +1,30, z łóżka i z rozłożonej kanapy ok. 3,3 m na wprost.
- **Drukarka na podłożu, które nie buja się (uwaga inwestora):**
  - Bambu Lab P1S stoi w otwartej wnęce M1 komody przy drzwiach: płyta granitowa 30 na tłumikach, dno 36 mm, cokół pełny na posadzce, korpus przykręcony do SW11;
  - AMS w szufladzie M2 obok, ładowany z góry po wysunięciu;
  - gniazdo sterowane GN3D, nad wnęką czujka dymu DET08 (odcięcie sprzętowe L0);
  - drukarka jest po stronie wypływu powietrza (nawiew przy O4 → podcięcie drzwi).
- **Ściana od łazienki (płd.):**
  - kanapa DL 2050 × 990 **dosunięta do narożnika** z oknem O3;
  - przy jej wsch. końcu, przy oknie, **stoliczek** Ø 400 z trawertynu i lampką;
  - po rozłożeniu kanapy stoliczek zostaje na miejscu jako stolik nocny gościa;
  - nad kanapą **galeria 3 zdjęć 50 × 70** (tryptyk, rev. 3) w osi kanapy, dół 200 nad oparciem; w wariancie S nad łóżkiem bez szkła, zawieszki z blokadą; zdjęcia są tłem wideorozmów — wybrać neutralne;
  - między drzwiami a kanapą wolna ściana (TS04, TH04, KL3) — wejście bez przeszkód.
- **Wariant S (sypialnia na starość):**
  - łóżko 140 × 200 zagłówkiem do ściany wsch., w obrysie rozłożonej kanapy;
  - szafka nocna 380 × 380 w miejscu stoliczka, przy oknie;
  - **KL4 nad szafką** (uwaga inwestora): k1 — światło górne G1, k2 — lampka w gnieździe sterowanym GN8a; lampka stoi po stronie okna, żeby abażur nie zasłaniał łącznika (kontrola w tabeli ergonomii);
  - GN8 z USB-C nad szafką;
  - światło nocne: czujnik w stropie CZ11, LN01 przy drzwiach i LED w cokołach komody i witryny;
  - zaciemnienie: żaluzje fasadowe z zamkniętymi lamelami (bez zasłon);
  - zamiana mebli bez kucia.
- **Oświetlenie:**
  - jedna oprawa centralna G1 Ø 600 (≥ 5000 lm, ściemniana) zamiast G1a, G1b i G4 (wytyczna) + lampka monitorowa;
  - natężenie: klawiatura 650 lx, środek pokoju 449 lx, strefa notatek 273 lx (UWAGA — zalecenie 300);
  - **okna bez karniszy, maskownic i zasłon** (uwaga inwestora) — żaluzje fasadowe N1, N2 dają zacienienie, prywatność i zaciemnienie; LED G3 usunięty, scena Wieczór: G1 30 % + witryna W1 + halo W2.

## Decyzje dla inwestora (rekomendacja w nawiasie)
- **D1** — układ (uwagi inwestora): biurko płn.-wsch.; ściana od pralni — witryna w narożniku + komoda 3 × 600 z TV 65″; kanapa DL w narożniku płd.-wsch. ze stoliczkiem przy oknie (TAK).
- **D2** — oprawa centralna G1 ściemniana (nowy moduł RPral/DIM2, ok. 450 zł) + lampka monitorowa zamiast G1a, G1b, G4 (TAK).
- **D3** — biurko z elektryczną regulacją wysokości (TAK).
- **D4** — witryna z LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem (TAK).
- **D5** — okna O3, O4 bez karniszy, maskownic i zasłon — żaluzje fasadowe N1, N2; G3a i G3b usunięte, RPral/PWM2 4 / 8 (rezerwa 50 %) (TAK).
- **D6** — okna: O4 zawiasy zach., O3 zawiasy płd. — przed zamówieniem stolarki Woodec (TAK). O3 na oścież po przesunięciu stoliczka / szafki; uchył bez kolizji.
- **D7** — nawiew N-1.04 przed oknem O4 (15,15 / −4,80) — do projektanta wentylacji (TAK).
- **D8** — drukarka we wnęce komody na sztywnym podłożu + GN3D sterowane + czujka DET08 z odcięciem L0 (TAK). Alternatywa: drukarka na podłodze (podest) — tańsza, ale wymaga przyklęku i zajmuje podłogę.
- **D9** — zabudowa TV z MDF ryflowanego F4 kaszmir, połączona bokiem z witryną, LED W2 na krawędzi górnej i płd. (wł./wył. z IO1.DO11, zasilacz lokalny) (TAK). Alternatywa: gładki panel antracyt jak plecy witryny — TV wyłączony ginie w tle, halo mocniejsze, ale ściana ciemniejsza.
- **D10** — bez osłony ściany pod biurkiem (decyzja inwestora); GN7 / LAN01 przy prowadnicy kabli poza strefą stóp, ściana farbą klasy 1 (TAK). Opcja: podnóżek ergonomiczny.
- **D11** — galeria 3 zdjęć 50 × 70 nad kanapą, bez panelu za monitorem (TAK). Bez filcu pogłos jest nieco większy (wideorozmowy); opcja: te same zdjęcia drukowane na panelach akustycznych 40 mm.
- **D12** — witryna w narożniku (blenda 40) i komoda 3 × 600 jako jeden mebel: szuflady w jednej linii, dno ekspozycji dąb w linii blatu, cokół cofnięty 80, wnęka drukarki w antracycie (TAK).
- **D13** — kwiatek na biurku zamiast fikusa przy kanapie (TAK).

## Błędy w bazie punktów wykryte przy projekcie (do poprawy w Bramce 3)
- N1, N2 (zasilanie żaluzji fasadowych) h 1,10 w świetle okien O3 i O4 — reguła KP-01; propozycja: puszki nad nadprożem h 2,45.
- TS04 15,10 / −7,04 nie leży na ścianie — KP-02; propozycja: ściana płd. nad zach. końcem kanapy h 1,50.
- Przydział kanałów RPral/PWM2 w `punkty_parter_baza.json` (G3a/G3b CH5, SM7 CH6-7) jest niezgodny z `elektryka_sh.yaml` (G3a/b CH2-3, SM7 CH4-5). Problem znany z 1.07; ujednolicić w Bramce 3 dla 1.04 i 1.07 razem.

## Do potwierdzenia przed produkcją
- Łóżko w wariancie S przyjęto 140 × 200 (wytyczna podaje „140x120”). Szafka nocna zachodzi 155 mm na pas okna O3. Łóżko 120 × 200 mieści się bez tego.
- Modele: monitor 49″ 32:9, lampka monitorowa, TV 65″ (wymiary i VESA z karty), kanapa DL (wymiary po rozłożeniu, prześwit dla robota).
- AMS obok drukarki: długość rur PTFE wg instrukcji Bambu Lab. Serwis pokrywy P1S po wysunięciu drukarki z wnęki (luz nad drukarką 51 mm).
- Witryna i komoda: pomiar z natury, kotwienie do SW11; nośność półek ESG 8; szuflady z teczkami A4 — wysokość boków wg karty Blum.
- Zdjęcia do galerii — wybór inwestora. Strefa stóp ± 450 od osi fotela to założenie.
- Zaciemnienie żaluzjami fasadowymi (lamele zamknięte) — stopień zaciemnienia potwierdzić z kartą żaluzji przed zamówieniem.
- Synchronizacja modelu domu (`scal_dom.py --model`) nie została uruchomiona 2026-12-19, bo w drzewie roboczym są niezatwierdzone zmiany sesji łazienki 1.05 (`parter_PT02.yaml`, `punkty_parter_baza.json`). Uruchomić po ich zatwierdzeniu.

## Uwagi inwestora
- 2026-12-19 (do rev. 1): kanapa dosunięta do narożnika; przy kanapie stoliczek, nie szafka nocna, bliżej okna; łącznik światła bliżej okna, w wersji z łóżkiem 140 nad szafką nocną; na ścianie z witryną TV 65″ nad komodami; drukarka na podłodze albo w stabilnej szafie; najwyższa jakość modeli — **wprowadzone w rev. 2**.
- 2026-12-19 (do rev. 2): zabudowa za TV spójna z meblami obok; zamiast zielonego panelu nad kanapą obrazy / zdjęcia; usunąć panel za monitorem; coś na ścianie przy biurku, bo stopy dotykają ściany — **wprowadzone w rev. 3**.
- 2026-12-19 (do rev. 2, druga tura): usunąć osłonę ściany pod biurkiem; usunąć karnisze — pokój ma żaluzje fasadowe, nic w oknach; kwiat przy kanapie nie pasuje — znaleźć lepsze miejsce; poprawić design komody i zabudowy TV — **wprowadzone w rev. 3**.
