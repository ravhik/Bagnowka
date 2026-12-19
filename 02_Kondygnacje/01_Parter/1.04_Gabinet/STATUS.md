# 1.04 — Gabinet / pokój gościnny

- **Status ogólny:** `KONCEPCJA_DO_AKCEPTACJI rev. 2` (2026-12-19). Gabinet programisty wg wytycznych inwestora z 2026-12-19. Pełni też rolę pokoju gościnnego (kanapa DL) i jest przygotowany na drugą sypialnię na starość (wariant S). Rev. 2 wprowadza uwagi inwestora do rev. 1. Rejestr: P-162…P-167.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI.** Arkusze A1 w parach `.pdf` + `.dwg`:
  - `F-1.04_01_Rzut` (1:20) zawiera:
    - rzut z kreskowaniem murów, zabudową, meblami i sprzętem,
    - łuki otwierania (drzwi, skrzydła okien, witryna, szuflady, drukarka),
    - wymiary w mm i nakładkę punktów EL/SH (zmiany oznaczone `*`),
    - zestawienie 15 pozycji, ergonomię (21 wymiarów, 10 scenariuszy z ludźmi) i obliczenie oświetlenia,
    - wariant S (1:25) z tabelą punktów przy szafce nocnej oraz tabelę decyzji;
  - `F-1.04_02_Rozwiniecia` (1:25) zawiera:
    - widoki A (ściana od pralni: witryna LEGO, komody, TV 65″, wnęka drukarki), B (płn.: okno O4, biurko, panel), C (wsch.: okno O3, stoliczek / szafka nocna, KL4), D (płd.: kanapa w narożniku, panel, roślina, drzwi),
    - detale S1 witryna (1:10), S2 wnęka drukarki i TV nad nią (1:10), S3 stanowisko pracy siedząc / stojąc (1:20);
  - `F-1.04_03_SmartHome` (1:20) zawiera:
    - nakładkę punktów zwymiarowaną od lic ścian i tabelę 26 punktów (sterowanie, zmiana względem bazy),
    - punkty usunięte, logikę L0/L1/L2, 8 scen i bilans modułów boneIO / SATEL;
  - `PT02-W03.pdf` — poprzedni szkic, zostaje do czasu akceptacji.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI.** Wizualizacje Cycles z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/gab_dane.py`). Modele szczegółowe są w `render_modele.py`:
  - auta LEGO z przekrojów nadwozia z nadkolami, felgami, zaciskami i tabliczkami,
  - drukarka P1S z wnętrzem i AMS ze szpulami,
  - TV, fotel z giętym oparciem siatkowym, klawiatury z klawiszami,
  - łóżko z pikowanym zagłówkiem, stoliczek z trawertynu.

  Tło za oknem to HDRI poglądowe. Kadry:
  - `04a_Gabinet_Biurko_Dzien` — stanowisko pracy w dzień;
  - `04b_Gabinet_Sciana_TV_Witryna_Wieczor` — wieczór: TV 65″ na zabudowie z halo LED, komody z drukarką we wnęce, podświetlona witryna;
  - `04c_Gabinet_Kanapa_Tlo_Rozmow` — widok kamery z monitora (tło wideorozmów): kanapa w narożniku, stoliczek przy oknie, roślina;
  - `04d_Gabinet_Goscie_Noc` — tryb gościnny nocą: kanapa rozłożona, lampka na stoliczku, światło nocne;
  - `04e_Gabinet_Stanowisko_Wieczor` — stanowisko wieczorem z lampką monitorową;
  - `04f_Wariant_S_Sypialnia_Wieczor` — wariant S: łóżko 140 × 200, szafka nocna przy oknie z KL4 nad nią, TV włączony;
  - `04g_Witryna_LEGO_Detal` — zbliżenie witryny z modelami 1:8;
  - `04h_Wneka_Drukarki_Dzien` — drukarka we wnęce komód, szuflada z AMS wysunięta;
  - `08_Gabinet_104_Praca`, `08b_Gabinet_104_Tlo_Sofa` — poprzedni szkic PT02.
- **Bramka 3 — Instalacje (`03_instalacje/`):** czeka na zamrożenie Bramek 1 i 2. Propozycja punktów jest w `gab_dane.PUNKTY` i na arkuszu `F-1.04_03`; `punkty_parter_baza.json` bez zmian.

## Rozwiązanie (skrót, rev. 2)
- **Stanowisko pracy (płn.-wsch.):**
  - biurko 1800 × 800 z elektryczną regulacją (siedząc +0,75, stojąc ok. +1,15);
  - okno O4 z lewej strony — bez odbić w ekranie;
  - monitor 49″ 32:9 na ramieniu, oko → ekran 840 mm;
  - lampka monitorowa, panel akustyczny z filcu 7B8978 za biurkiem;
  - stacja KL5 przy biurku (światło, żaluzje, witryna).
- **Ściana od pralni (zach.):**
  - przy oknie **witryna LEGO** 800 × 450 × 2200 — 6 poziomów, LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem;
  - przy niej **komody pod TV** 1650 × 450 × 700 (uwaga inwestora): nad nimi **TV 65″** na zabudowie z płyt z LED na 3 krawędziach — ukryty uchwyt i kable, bez kucia muru nośnego (preferencja z sypialni 1.07);
  - środek ekranu +1,30, z łóżka i z rozłożonej kanapy 3,30 m na wprost.
- **Drukarka na podłożu, które nie buja się (uwaga inwestora):**
  - Bambu Lab P1S stoi w otwartej wnęce M1 komód przy drzwiach: płyta granitowa 30 na tłumikach, dno 36 mm, cokół pełny na posadzce, korpus przykręcony do SW11;
  - AMS w szufladzie M2 obok, ładowany z góry po wysunięciu;
  - gniazdo sterowane GN3D, nad wnęką czujka dymu DET08 (odcięcie sprzętowe L0);
  - drukarka jest po stronie wypływu powietrza (nawiew przy O4 → podcięcie drzwi).
- **Ściana od łazienki (płd.):**
  - kanapa DL 2050 × 990 **dosunięta do narożnika** z oknem O3;
  - przy jej wsch. końcu, przy oknie, **stoliczek** Ø 400 z trawertynu i lampką;
  - po rozłożeniu kanapy stoliczek zostaje na miejscu jako stolik nocny gościa;
  - nad kanapą panel akustyczny, przy zach. końcu roślina.
- **Wariant S (sypialnia na starość):**
  - łóżko 140 × 200 zagłówkiem do ściany wsch., w obrysie rozłożonej kanapy;
  - szafka nocna 380 × 380 w miejscu stoliczka, przy oknie;
  - **KL4 nad szafką** (uwaga inwestora): k1 — światło górne G1, k2 — lampka w gnieździe sterowanym GN8a; lampka stoi po stronie okna, żeby abażur nie zasłaniał łącznika (kontrola w tabeli ergonomii);
  - GN8 z USB-C nad szafką;
  - światło nocne: czujnik w stropie CZ11, LN01 przy drzwiach i LED w cokołach komód;
  - zamiana mebli bez kucia.
- **Oświetlenie:**
  - jedna oprawa centralna G1 Ø 600 (≥ 5000 lm, ściemniana) zamiast G1a, G1b i G4 (wytyczna) + lampka monitorowa;
  - natężenie: klawiatura 650 lx, środek pokoju 449 lx, strefa notatek 273 lx (UWAGA — zalecenie 300);
  - karnisz z LED tylko nad O4.

## Decyzje dla inwestora (rekomendacja w nawiasie)
- **D1** — układ rev. 2 (uwagi inwestora): biurko płn.-wsch.; ściana od pralni — witryna + komody z TV 65″; kanapa DL w narożniku płd.-wsch. ze stoliczkiem przy oknie (TAK).
- **D2** — oprawa centralna G1 ściemniana (nowy moduł RPral/DIM2, ok. 450 zł) + lampka monitorowa zamiast G1a, G1b, G4 (TAK).
- **D3** — biurko z elektryczną regulacją wysokości (TAK).
- **D4** — witryna z LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem (TAK).
- **D5** — O3 bez zasłony, karnisz z LED tylko nad O4; kanał PWM po G3b zasila witrynę (TAK).
- **D6** — okna: O4 zawiasy zach., O3 zawiasy płd. — przed zamówieniem stolarki Woodec (TAK). O3 na oścież po przesunięciu stoliczka / szafki; uchył bez kolizji.
- **D7** — nawiew N-1.04 przed oknem O4 (15,15 / −4,80) — do projektanta wentylacji (TAK).
- **D8** — drukarka we wnęce komód na sztywnym podłożu + GN3D sterowane + czujka DET08 z odcięciem L0 (TAK). Alternatywa: drukarka na podłodze (podest) — tańsza, ale wymaga przyklęku i zajmuje podłogę.
- **D9** — TV 65″ na zabudowie z płyt z LED W2 (wł./wył. z IO1.DO11, zasilacz lokalny — kanały PWM bez zmian) (TAK).

## Błędy w bazie punktów wykryte przy projekcie (do poprawy w Bramce 3)
- N1, N2 (zasilanie żaluzji fasadowych) h 1,10 w świetle okien O3 i O4 — reguła KP-01; propozycja: puszki nad nadprożem h 2,45.
- TS04 15,10 / −7,04 nie leży na ścianie — KP-02; propozycja: ściana płd. nad zach. końcem kanapy h 1,50.
- Przydział kanałów RPral/PWM2 w `punkty_parter_baza.json` (G3a/G3b CH5, SM7 CH6-7) jest niezgodny z `elektryka_sh.yaml` (G3a/b CH2-3, SM7 CH4-5). Problem znany z 1.07; ujednolicić w Bramce 3 dla 1.04 i 1.07 razem.

## Do potwierdzenia przed produkcją
- Łóżko w wariancie S przyjęto 140 × 200 (wytyczna podaje „140x120”). Szafka nocna zachodzi 155 mm na pas okna O3. Łóżko 120 × 200 mieści się bez tego.
- Modele: monitor 49″ 32:9, lampka monitorowa, TV 65″ (wymiary i VESA z karty), kanapa DL (wymiary po rozłożeniu, prześwit dla robota).
- AMS obok drukarki: długość rur PTFE wg instrukcji Bambu Lab. Serwis pokrywy P1S po wysunięciu drukarki z wnęki (luz nad drukarką 51 mm).
- Witryna i komody: pomiar z natury, kotwienie do SW11; nośność półek ESG 8.
- Synchronizacja modelu domu (`scal_dom.py --model`) nie została uruchomiona 2026-12-19, bo w drzewie roboczym są niezatwierdzone zmiany sesji łazienki 1.05 (`parter_PT02.yaml`, `punkty_parter_baza.json`). Uruchomić po ich zatwierdzeniu.

## Uwagi inwestora
- 2026-12-19 (do rev. 1): kanapa dosunięta do narożnika; przy kanapie stoliczek, nie szafka nocna, bliżej okna; łącznik światła bliżej okna, w wersji z łóżkiem 140 nad szafką nocną; na ścianie z witryną TV 65″ nad komodami; drukarka na podłodze albo w stabilnej szafie; najwyższa jakość modeli — **wprowadzone w rev. 2**.
