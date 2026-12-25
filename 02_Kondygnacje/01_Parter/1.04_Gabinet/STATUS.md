# 1.04 — Gabinet / pokój gościnny

- **Status ogólny:** `BRAMKI 1 i 2 ZATWIERDZONE (rev. 4, 2026-12-20) • BRAMKA 3 DO UZGODNIEŃ BRANŻOWYCH`. Gabinet programisty wg wytycznych inwestora z 2026-12-19. Pełni też rolę pokoju gościnnego (kanapa DL) i jest przygotowany na drugą sypialnię na starość (wariant S). Rev. 2 wprowadza uwagi inwestora do rev. 1, rev. 3 — uwagi do rev. 2 (dwie tury z 2026-12-19), rev. 4 — uwagi do rev. 3: cały osprzęt rozplanowany na nowo. Rejestr: P-162…P-182.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA** przez inwestora 2026-12-20. Arkusze A1 w parach `.pdf` + `.dwg`:
  - `F-1.04_01_Rzut` (1:20) zawiera:
    - rzut z kreskowaniem murów, zabudową, meblami i sprzętem,
    - łuki otwierania (drzwi, skrzydła okien, witryna, szuflady, drukarka),
    - wymiary w mm i nakładkę punktów EL/SH (zmiany oznaczone `*`),
    - zestawienie 15 pozycji, ergonomię (33 wymiary, 15 scenariuszy z ludźmi) i obliczenie oświetlenia,
    - wariant S (1:25) z tabelą punktów przy szafce nocnej oraz tabelę decyzji D1–D15;
  - `F-1.04_02_Rozwiniecia` (1:25) zawiera:
    - widoki A (ściana od pralni: witryna LEGO w narożniku, ryflowana zabudowa TV, komoda 3 × 600, wnęka drukarki), B (płn.: okno O4 bez zasłony, biurko, kwiatek), C (wsch.: okno O3, stoliczek / szafka nocna, KL4), D (płd.: kanapa w narożniku, galeria zdjęć, drzwi),
    - detale S1 witryna — dno w linii blatu komody (1:10), S2 wnęka drukarki i zabudowa TV nad nią (1:10), S3 stanowisko pracy siedząc / stojąc z zasięgiem stóp (1:20);
  - `F-1.04_03_SmartHome` (1:20) zawiera:
    - nakładkę punktów z osiami ramek zwymiarowanymi od lic ścian i tabelę 27 punktów (sterowanie, zmiana względem bazy),
    - detale osprzętu: S4 wejście, S5 przy kanapie / szafce nocnej, S6 za biurkiem (1:10), S7 klawisze z piktogramami (1:2) i tabelę działania każdego klawisza,
    - punkty usunięte, logikę L0/L1/L2, 9 scen i bilans modułów boneIO / SATEL;
  - `PT02-W03.pdf` — poprzedni szkic, zostaje do czasu akceptacji.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA** przez inwestora 2026-12-20. Wizualizacje Cycles z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/gab_dane.py`). Modele szczegółowe są w `render_modele.py`:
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
  - `04i_Biurko_Gniazda_Dzien` — pod biurkiem: LAN01 i GN7 w ramce poziomej, w jednej linii, poza strefą stóp (bez fotela);
  - `04j_Gabinet_Wejscie_Osprzet_Dzien` — ściana przy wejściu: trzy ramki na jednej osi przy klamce (bez fotela);
  - `04k_Klawisze_Wejscie_Detal` — zbliżenie klawiszy przy wejściu: żaluzje (okno wsch. i płn.) i światło;
  - `04l_Gabinet_Kanapa_KL4_USB_Dzien` — przy kanapie: KL4 i gniazdo z USB-C w jednej ramce, pod nią gniazda lampki i stałe;
  - `08_Gabinet_104_Praca`, `08b_Gabinet_104_Tlo_Sofa` — poprzedni szkic PT02.
- **Bramka 3 — Instalacje (`03_instalacje/`):** **OPRACOWANA 2026-12-20, do uzgodnień branżowych** (projektant elektryki, projektant sanitarny, konstruktor). Arkusze w parach `.pdf` + `.dwg`:
  - `IE-1.04_Elektryka_SmartHome` (A1, 1:20) — punkty, 8 wiązek przewodów, 28 kabli z długościami, 5 obwodów z obliczeniami, puszki, 15 tulei i otwór nawiewnika w stropie **do wykonania przed betonowaniem**;
  - `IE-1.04_02_Schemat_polaczen` (A2) — schemat zasilania i zacisków RPral, kabel klawiszy żyła po żyle, odcięcie drukarki przez SATEL (L0), układ napędu żaluzji, próby odbiorowe;
  - `IS-1.04_Sanitarne_CO_Wentylacja` (A1, 1:20) — rzeczywisty przebieg rur pętli CO02.03 i CO02.04, dojścia do rozdzielacza i kanały nawiewu (1:50), przekrój posadzki, nawiewnik, bilans ciepła i chłodu;
  - `SmartHome_ESPHome/` — konfiguracje modułów RPral (IO1, IO3, PWM2) dla 1.04, sprawdzone poleceniem `esphome config` 2026.11.3, oraz sceny Home Assistant; nie były kompilowane ani uruchomione na sprzęcie;
  - `wyciag_instalacji.md` — wyciąg z bazy domu.
  Źródło: `Srodowisko/narzedzia/pt2/gab_instalacje.py` (obliczenia, trasy, zapis do bazy), `cad_gabinet_inst.py`, `gab_esphome.py`; test `Srodowisko/testy/test_gab_instalacje.py`.

## Instalacje w skrócie (Bramka 3)
- **Ogrzewanie (zasady inwestora z 2026-12-20):** rury PE-Xa 16×2 na całej posadzce, także pod witryną, komodą, kanapą i biurkiem, co 100 mm. Przy oknach do podłogi O3 i O4 strefa 8 rur co 50 mm. Dwie pętle: zach. 86,1 m i wsch. 72,2 m, nastawy 1,44 i 1,08 l/min. Wchodzą progiem drzwi, nie przez ścianę nośną.
- **Moc:** 651 W bez mebli przy stracie 558 W. Z dywanem i meblami 518 W (pod komodą i witryną przyjęto 0 W), czyli pełne 20 °C do ok. −19 °C na zewnątrz; przy −22 °C pusty pokój ma ok. 19,2 °C.
- **Skutek rur pod zabudową:** przy −22 °C posadzka pod komodą i witryną nagrzewa się do ok. 32 °C (szacunek), a panele mają zwykle granicę 27–28 °C. Cokół dostaje kratki wentylacyjne; granicę sprawdzić w karcie paneli. W całej posadzce zakaz wiercenia.
- **Lato:** chłodzenie podłogą daje ok. 178 W, a zyski w dzień pracy to ok. 600 W (szacunek). Pokój przekroczy 26 °C — decyzja D16.
- **Wentylacja:** 60 m³/h, 720 ppm CO2 przy jednej osobie, 853 ppm przy dwóch śpiących.
- **Elektryka:** nowy obwód `RPral-Q17` (RCBO B10) dla drukarki 3D z przekaźnikiem K-3D; pozostałe obwody istniejące. Spadki napięcia ≤ 1,2 %.
- **Wod-kan:** w pokoju nie ma przyborów ani rur.

## Osprzęt — gniazda, klawisze, czujniki (rev. 4)
Źródło: `gab_dane.RAMKI`. Wszystkie ramki poziome, Simon 55 Line kaszmir, cztery wysokości osi w całym pokoju.

| Miejsce | Wysokość | Ramka (od lewej, patrząc na ścianę) | Działanie |
|---|---|---|---|
| Wejście, strona klamki (oś x 15,13) | +1,50 | `TS04` temperatura, `TH08` CO2 / wilgotność | podłogówka, wentylacja |
| jw. | +1,05 | `KL3-ROL` żaluzje, `KL3` światło (bliżej drzwi) | żaluzje: lewa kolumna okno wsch. O3 ↑/↓, prawa okno płn. O4 ↑/↓; światło: G1 (przytrzymanie ściemnia), Wieczór (przytrzymanie wyłącza wszystko) |
| jw. | +0,30 | `GN53` gniazdo ogólne, `LN01` oprawa nocna | odkurzacz; noc: ruch → 2 min |
| Przy kanapie / szafce nocnej (oś y −5,81) | +0,70 | `KL4` (od okna), `GN8` 2P+Z z USB-C | G1, lampka; przytrzymanie — Dobranoc |
| jw., za stoliczkiem | +0,30 | `GN8a` sterowane (lampka), `GN8b` stałe | wariant S: napęd łóżka regulowanego |
| Za biurkiem | +0,30 | `LAN01` 2 × RJ45 i w tej samej linii `GN7` 4 × 2P+Z | całość poza strefą stóp i poniżej ruchu blatu |
| Za TV (ukryte) | +1,35 | `GN51` 3 × 2P+Z, `LAN08` 2 × RJ45 | TV, konsola |
| Wnęka drukarki (ukryte) | +0,35 | `GN3D` sterowane | odcięcie z czujki dymu DET09 (L0) |

- Klawisze przy wejściu i przy łóżku działają bez Home Assistant i bez sieci (L1). Wyjątek: poziom G1 w scenach i gaszenie G1 w „wyłącz wszystko” / Dobranoc ustawia HA, bo ściemniacz jest w sieci; bez HA G1 gasi się klawiszem słońca.
- Przy biurku nie ma klawiszy na ścianie: żaluzję O3 prowadzi słońce (HA), ręcznie — z komputera albo klawiszem przy wejściu (2,8 m od fotela).
- Nad blatem nie ma gniazd w ścianie, bo blat jeździ 0,62…1,27 i zahaczałby o wtyczki.

## Rozwiązanie (skrót, rev. 4)
- **Stanowisko pracy (płn.-wsch.):**
  - biurko 1800 × 800 z elektryczną regulacją (siedząc +0,75, stojąc ok. +1,15);
  - okno O4 z lewej strony — bez odbić w ekranie;
  - monitor 49″ 32:9 na ramieniu, oko → ekran 840 mm;
  - lampka monitorowa; ściana za monitorem bez panelu (uwaga inwestora do rev. 2);
  - **stopy przy ścianie** (uwaga inwestora): osłonę ściany inwestor odrzucił. GN7 (ramka pozioma 4×) i LAN01 są w jednej linii przy prowadnicy kabli, poza strefą stóp (oś fotela ± 450, reguła G-08), więc wtyczki nie są kopane. Ściana ma farbę klasy 1 odporności na szorowanie (PN-EN 13300), ślady się zmywa. Opcja do własnego wyboru: podnóżek ergonomiczny;
  - **kwiatek na biurku** w prawym tylnym narożniku (pilea / zamiokulkas, Ø 140, ok. 0,43 m) — światło z O3 i O4 (uwaga inwestora: fikus przy kanapie nie pasował);
  - bez stacji klawiszy na ścianie — sterowanie przy wejściu (uwaga inwestora do rev. 3), żaluzje automatycznie i z komputera.
- **Ściana od pralni (zach.):**
  - **jeden mebel** (uwaga inwestora: poprawić design komody i zabudowy TV): witryna, komoda i zabudowa TV połączone bokami, wspólne linie — cokół cofnięty 80 (jak konsola 1.07), szuflady w jednej linii, blat dębowy +0,70 przechodzi w dno ekspozycji witryny, góra witryny i zabudowy +2,20;
  - **witryna LEGO** 800 × 450 × 2200 w narożniku przy O4 (blenda 40 — bez pasa przy ścianie po usunięciu zasłony, reguła G-09): 6 poziomów co 243 od +0,70, LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem, 2 szuflady;
  - **komoda pod TV** 1800 × 450 × 700 = 3 moduły po 600 (wnęka drukarki | szuflady AMS i filamentów | szuflady dokumentów A4), push-to-open; wnęka drukarki wyłożona antracytem jak plecy witryny;
  - **zabudowa TV** 1800 × 1500 z MDF ryflowanego (frezy pionowe co 50) w kolorze F4 — ta sama barwa co komoda i witryna, faktura odróżnia ją od frontów; połączona bokiem z witryną, stoi na blacie komody; halo LED G6 na krawędzi górnej i płd.; ukryty uchwyt, kable w przestrzeni 50 → przepust w blacie, bez kucia muru nośnego. Alternatywa (D9): gładki panel antracyt jak plecy witryny;
  - TV 65″: środek ekranu +1,30, z łóżka i z rozłożonej kanapy ok. 3,3 m na wprost.
- **Drukarka na podłożu, które nie buja się (uwaga inwestora):**
  - Bambu Lab P1S stoi w otwartej wnęce M1 komody przy drzwiach: płyta granitowa 30 na tłumikach, dno 36 mm, cokół pełny na posadzce, korpus przykręcony do SW11;
  - AMS w szufladzie M2 obok, ładowany z góry po wysunięciu;
  - gniazdo sterowane GN3D, nad wnęką czujka dymu DET09 (odcięcie sprzętowe L0);
  - drukarka jest po stronie wypływu powietrza (nawiew przy O4 → podcięcie drzwi).
- **Ściana od łazienki (płd.):**
  - kanapa DL 2050 × 990 **dosunięta do narożnika** z oknem O3;
  - przy jej wsch. końcu, przy oknie, **stoliczek** Ø 400 z trawertynu i lampką;
  - po rozłożeniu kanapy stoliczek zostaje na miejscu jako stolik nocny gościa;
  - nad kanapą **galeria 3 zdjęć 50 × 70** (tryptyk, rev. 3) w osi kanapy, dół 200 nad oparciem; w wariancie S nad łóżkiem bez szkła, zawieszki z blokadą; zdjęcia są tłem wideorozmów — wybrać neutralne;
  - między drzwiami a kanapą jedna oś osprzętu: czujniki, klawisze, gniazdo z oprawą nocną — nad kanapą tylko zdjęcia.
- **Wariant S (sypialnia na starość):**
  - łóżko 140 × 200 zagłówkiem do ściany wsch., w obrysie rozłożonej kanapy;
  - szafka nocna 380 × 380 w miejscu stoliczka, przy oknie;
  - **KL4 nad szafką** (uwaga inwestora), od strony okna, 97 mm wolnego od boku zagłówka: k1 — światło górne G1, k2 — lampka w gnieździe sterowanym GN8a; lampka (abażur Ø 200) stoi po stronie okna i nie zasłania łącznika (kontrola w tabeli ergonomii);
  - GN8 z USB-C w tej samej ramce, za szafką gniazdo stałe GN8b na napęd łóżka regulowanego;
  - światło nocne: czujnik w stropie CZ11, LN01 przy drzwiach i LED w cokołach komody i witryny;
  - zaciemnienie: żaluzje fasadowe z zamkniętymi lamelami (bez zasłon);
  - zamiana mebli bez kucia.
- **Oświetlenie:**
  - jedna oprawa centralna G1 Ø 600 (≥ 5000 lm, ściemniana) zamiast G1a, G1b i G4 (wytyczna) + lampka monitorowa;
  - natężenie: klawiatura 650 lx, środek pokoju 449 lx, strefa notatek 273 lx (UWAGA — zalecenie 300);
  - **okna bez karniszy, maskownic i zasłon** (uwaga inwestora) — żaluzje fasadowe N1, N2 dają zacienienie, prywatność i zaciemnienie; LED G3 usunięty, scena Wieczór: G1 30 % + witryna G5 + halo G6.

## Decyzje dla inwestora (rekomendacja w nawiasie)
- **D1** — układ (uwagi inwestora): biurko płn.-wsch.; ściana od pralni — witryna w narożniku + komoda 3 × 600 z TV 65″; kanapa DL w narożniku płd.-wsch. ze stoliczkiem przy oknie (TAK).
- **D2** — oprawa centralna G1 ściemniana (nowy moduł RPral/DIM2, ok. 450 zł) + lampka monitorowa zamiast G1a, G1b, G4 (TAK).
- **D3** — biurko z elektryczną regulacją wysokości (TAK).
- **D4** — witryna z LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem (TAK).
- **D5** — okna O3, O4 bez karniszy, maskownic i zasłon — żaluzje fasadowe N1, N2; G3a i G3b usunięte, RPral/PWM2 4 / 8 (rezerwa 50 %) (TAK).
- **D6** — okna: O4 zawiasy zach., O3 zawiasy płd. — przed zamówieniem stolarki Woodec (TAK). O3 na oścież po przesunięciu stoliczka / szafki; uchył bez kolizji.
- **D7** — nawiew N-1.04 przed oknem O4 (15,15 / −4,80) — do projektanta wentylacji (TAK).
- **D8** — drukarka we wnęce komody na sztywnym podłożu + GN3D sterowane + czujka DET09 z odcięciem L0 (TAK). Alternatywa: drukarka na podłodze (podest) — tańsza, ale wymaga przyklęku i zajmuje podłogę.
- **D9** — zabudowa TV z MDF ryflowanego F4 kaszmir, połączona bokiem z witryną, LED G6 na krawędzi górnej i płd. (wł./wył. z IO1.DO11, zasilacz lokalny) (TAK). Alternatywa: gładki panel antracyt jak plecy witryny — TV wyłączony ginie w tle, halo mocniejsze, ale ściana ciemniejsza.
- **D10** — bez osłony ściany pod biurkiem (decyzja inwestora); GN7 / LAN01 przy prowadnicy kabli poza strefą stóp, ściana farbą klasy 1 (TAK). Opcja: podnóżek ergonomiczny.
- **D11** — galeria 3 zdjęć 50 × 70 nad kanapą, bez panelu za monitorem (TAK). Bez filcu pogłos jest nieco większy (wideorozmowy); opcja: te same zdjęcia drukowane na panelach akustycznych 40 mm.
- **D12** — witryna w narożniku (blenda 40) i komoda 3 × 600 jako jeden mebel: szuflady w jednej linii, dno ekspozycji dąb w linii blatu, cokół cofnięty 80, wnęka drukarki w antracycie (TAK).
- **D13** — kwiatek na biurku zamiast fikusa przy kanapie (TAK).
- **D14** — klawisze światła i żaluzji w jednej ramce przy wejściu, każde okno osobno; bez stacji na ścianie przy biurku; gniazda biurka poziomo w linii z LAN (TAK).
- **D15** — opcja: blok 2 × 230 V + USB-C na blacie pod monitorem, zasilany z listwy w koszu (można dokupić później; telefon i laptop ładuje USB-C monitora).

- **D16 (otwarta)** — rezerwa pod klimatyzację: 2 peszle Ø40, przewód i odpływ skroplin w ociepleniu elewacji wsch., ok. 4 m od jednostki AC-Z (TAK — tania teraz, kucie elewacji później). Jednostka referencyjna MXZ-3F68 ma 3 porty, zajęte przez W2, W3 i W17 — przy zgodzie wybrać model 4-portowy przed zakupem.

## Błędy w bazie punktów wykryte przy projekcie (1.04 poprawione 2026-12-20)
- N1, N2 (zasilanie żaluzji fasadowych) h 1,10 w świetle okien O3 i O4 — reguła KP-01; propozycja: puszki nad nadprożem h 2,45.
- TS04 15,10 / −7,04 i GN53 15,23 / −7,23 nie leżą na ścianie — KP-02; propozycja: ściana płd., oś wejścia x 15,13, h 1,50 i 0,30.
- `IO1.DI08` przypisano dwa razy: PNO01 (1.04) i KL-1.03 (pralnia); propozycja: CZ11 zamiast PNO01 na IO1.DI12.
- **Do rozstrzygnięcia poza gabinetem (P-181), przed prefabrykacją RPral:**
  - `IO2.DI03–DI06` mają jednocześnie klawisze łazienki 1.05 (KL5, KL5-ROL) i klawisze przy łóżku 1.07 (KL6, KL7);
  - `PWM1.CH3–CH4` mają jednocześnie LED łazienki 1.05 (Ł6-LED, Ł2) i WC 1.08 (WC2);
  - `PWM2`: baza punktów i `elektryka_sh.yaml` podają różne kanały dla K2, SM4 i SM7. LED witryny G5 ma CH8, wolny w obu.

## Błędy rev. 3 poprawione w rev. 4
Stała kontrola: reguły G-10 i G-11 w `Srodowisko/testy/test_gab_kolizje.py`.
- ID zajęte w innych pokojach: KL5 (1.05), TH04 (2.06), DET08 i linia Z48 (2.07), witryna i halo TV jako W1 / W2 (1.05 / 1.07) → KL3-ROL, TH08, DET09 i Z42, G5, G6.
- „Wieczór” był podłączony tylko do PWM2, a halo TV i lampka są na IO1 — bez sieci scena by nie zadziałała; teraz styk równolegle na oba moduły (jak KL6.k2 w 1.07).
- Ramka GN3D zachodziła 4 mm na przegrodę wnęki drukarki.
- W pokoju nie było ani jednego wolnego gniazda dostępnego bez sięgania za mebel — przywrócone GN53.

## Do potwierdzenia przed produkcją
- Osprzęt Simon 55: gniazdo 2P+Z z USB-C w jednym module, klawisze 2- i 4-krotne 24 V z piktogramami, zaślepki dla czujników — dostępność w kolorze kaszmir. Puszki z przegrodą, gdzie SELV sąsiaduje z 230 V (KL4 | GN8).
- Linia SATEL Z42 dla DET09 — w dokumentach projektu wolna, potwierdzić z konfiguracją centrali.
- Łóżko w wariancie S przyjęto 140 × 200 (wytyczna podaje „140x120”). Szafka nocna zachodzi 155 mm na pas okna O3. Łóżko 120 × 200 mieści się bez tego.
- Modele: monitor 49″ 32:9, lampka monitorowa, TV 65″ (wymiary i VESA z karty), kanapa DL (wymiary po rozłożeniu, prześwit dla robota).
- AMS obok drukarki: długość rur PTFE wg instrukcji Bambu Lab. Serwis pokrywy P1S po wysunięciu drukarki z wnęki (luz nad drukarką 51 mm).
- Witryna i komoda: pomiar z natury, kotwienie do SW11; nośność półek ESG 8; szuflady z teczkami A4 — wysokość boków wg karty Blum.
- Zdjęcia do galerii — wybór inwestora. Strefa stóp ± 450 od osi fotela to założenie.
- Zaciemnienie żaluzjami fasadowymi (lamele zamknięte) — stopień zaciemnienia potwierdzić z kartą żaluzji przed zamówieniem.
- Punkty, oprawy, pętle, nawiew i moduły RPral są w bazie domu, model zsynchronizowany 2026-12-20. Położenie RPral i CO02 pochodzi z modelu pralni 1.03, która jest jeszcze zmieniana — po jej zatwierdzeniu uruchomić `gab_instalacje.py --zapisz-baze`, `cad_gabinet_inst.py` i druk, długości przeliczą się same.
- Konstruktor: otwór Ø150 i 15 tulei Ø32–Ø50 w stropie (tabela na IE-1.04), głębokość bruzd pionowych w ścianach zewnętrznych.
- Projektant sanitarny: dojścia pętli w 1.02 i 1.03, nawiewnik 15,15 / −4,80, jastrych 77 mm. Projektant elektryki: obwód Q17, K-3D, pętla zwarcia (założono 0,5 Ω do RPral).
- Poddasze: przewody i kanały 1.04 leżą w styropianie podłogi pokoju 2.04 — uwzględnić przed wylewką.

## Uwagi inwestora
- 2026-12-20 (do IS-1.04): nie omijać mebli w układzie podłogówki, przy oknach do podłogi zagęścić rury, zapisać w skillu dla pozostałych pomieszczeń — **wprowadzone**: IS-1.04, skill `instalacje-sanitarne` (zasady P-01, P-02).
- 2026-12-20: rev. 4 zaakceptowana („ok”), zlecony projekt instalacji sanitarnych, elektrycznych i Smart Home — **Bramka 3**. Opcja D15 (blok gniazd na blacie) bez decyzji — można dodać później.
- 2026-12-19 (do rev. 1): kanapa dosunięta do narożnika; przy kanapie stoliczek, nie szafka nocna, bliżej okna; łącznik światła bliżej okna, w wersji z łóżkiem 140 nad szafką nocną; na ścianie z witryną TV 65″ nad komodami; drukarka na podłodze albo w stabilnej szafie; najwyższa jakość modeli — **wprowadzone w rev. 2**.
- 2026-12-19 (do rev. 2): zabudowa za TV spójna z meblami obok; zamiast zielonego panelu nad kanapą obrazy / zdjęcia; usunąć panel za monitorem; coś na ścianie przy biurku, bo stopy dotykają ściany — **wprowadzone w rev. 3**.
- 2026-12-19 (do rev. 3): przycisk żaluzji zewnętrznych i oświetlenia przy wejściu; gniazda przy biurku w poziomie; przeanalizować rozmieszczenie wszystkich gniazd i włączników z uwzględnieniem Smart Home — **wprowadzone w rev. 4**.
- 2026-12-19 (do rev. 2, druga tura): usunąć osłonę ściany pod biurkiem; usunąć karnisze — pokój ma żaluzje fasadowe, nic w oknach; kwiat przy kanapie nie pasuje — znaleźć lepsze miejsce; poprawić design komody i zabudowy TV — **wprowadzone w rev. 3**.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.04](03_instalacje/CO-1.04_Podlogowka.pdf), pętle CO02.03, CO02.04, rewizja 1. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania. Pętle na starszym arkuszu IS są nieaktualne.
- Woda, kanalizacja i rekuperacja: [IS-1.04 K1](03_instalacje/IS-1.04_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).
