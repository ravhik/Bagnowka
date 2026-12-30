# 1.10 — Jadalnia i schody

- **Status ogólny:** `ZATWIERDZONE_BRAMKA_1_I_2` (opracowanie `P4 F` zintegrowane do projektu domu 18.12.2026)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA** (`P4-02`, `P4-08`, `P4-11` w parach `.pdf` + `.dwg` + `23_rzut_P4_F.png`; spiżarnię pokazuje `F-1.13`) — stół dębowy rozkładany `200→340×100 cm` + 6 krzeseł, schody z ażurową czarną balustradą i dębową poręczą, zabudowa pod schodami `ZS` (z wnęką na stację robota Roborock `RB1` i włącznikiem `KL25`).
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA** (komplet 7 ujęć dziennych i wieczornych z `P4 F`: `01_kuchnia_od_jadalni.png`, `02_kuchnia_i_schody.png`, `14_panel_wlacznik.png`, `16a_elewacja.png`, `17a_robot_jadalnia.png`, `17b_robot_wyjazd.png`, `22_wieczor_kolacja.png`).
- **Bramka 3 — Instalacje (`03_instalacje/`):** arkusze K1 niżej. Obwody i sceny oświetlenia: [P4-13](03_instalacje/P4-13_Oswietlenie_Sterowanie.pdf). Do potwierdzenia przy scalaniu: woda i odpływ robota `Z-4`. Klimatyzator `W3` na ścianie WC zostaje, dmucha w stronę salonu (P-198).
- **Źródło geometrii SSOT:** `Srodowisko/dane/zabudowy.yaml`, `wyposazenie.yaml`, `architektura.yaml` (wariant `F`).
- **Uwaga koordynacyjna:** przejście z `1.10`/`1.02` do `1.01 Wiatrołap` zamyka teraz zatwierdzona **przeszklona ścianka loftowa do sufitu (`E06`)** w czarnej ramie (spójna z czarną balustradą schodów i lampą nad półwyspem). Ostateczną decyzję dot. granicy płytek P1 / deski P2 w jadalni można ew. zweryfikować przy omawianiu Salonu `1.09`.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.10](03_instalacje/CO-1.10_Podlogowka.pdf), pętle CO01.01, CO01.02, rewizja 3. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.10 K1](03_instalacje/IS-1.10_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Klimatyzacja: jednostka W3 na ścianie WC. Arkusze [IS-K1](../../Klimatyzacja/IS-K1_Klimatyzacja_parter.pdf), [IS-K2](../../Klimatyzacja/IS-K2_Klimatyzacja_poddasze.pdf), [IS-K3](../../Klimatyzacja/IS-K3_Klimatyzacja_podejscia.pdf), [IS-K4](../../Klimatyzacja/IS-K4_Klimatyzacja_rozwiniecia.pdf), [IS-K5](../../Klimatyzacja/IS-K5_Klimatyzacja_detale.pdf), [IS-K6](../../Klimatyzacja/IS-K6_Klimatyzacja_materialy_i_proby.pdf).
- Elektryka i Smart Home: [IE-1.10 K1](03_instalacje/IE-1.10_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Podłoga: płytki. Stacja robota ze stałą wodą i odpływem (P-220), Z-4 czeka na projektanta sanitarnego.
- Gniazdo GN84 na lampki świąteczne włącza scena (P-216).
- Miski psa przy ścianie WC (P-221).
- Mocowania bramek na dole i na górze schodów (P-218): [WZ-1](../../Wzmocnienia/WZ-1_Wzmocnienia_i_bramki.pdf).
- Główny panel HA1 na ścianie WC od jadalni, 1450 mm nad podłogą. Przy schodach zostaje tylko włącznik KL25 (P-231).
- KL25 ma osiem klawiszy (P-331 zastępuje układ czterech klawiszy z P-231).
- Żaluzja N7 nie zjeżdża przy otwartych drzwiach tarasowych (P-231).
- Czujnik temperatury ukryty w puszce za zaślepką ze szczelinami, bez pokrętła (P-231): TS09 w ramce KL10 na wysokości 110 cm, ściana WC (P-281). Strefa dzienna grzeje według średniej z TS08 i TS09, co listwa LS01 musi obsłużyć.
- Programy sterowania: [SmartHome_ESPHome](03_instalacje/SmartHome_ESPHome). Skompilowane, nie sprawdzone na urządzeniach.
- Panel HA1 jest też domofonem furtki: obraz, rozmowa, przycisk otwarcia. Musi mieć mikrofon i głośnik. Puszka WD1 usunięta razem z przewodem (P-233).
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234).
- Przejście przy schodach można zapalić przyciskiem RĘKA w R-AUT, gdy zawiedzie sterownik (P-235).

## Zmiana · 29.12.2026 (P-327)

- Dwa nawiewy po 45 m³/h: 9500 i 7000 / −12402, poza końcami stołu, ok. 56 cm od karnisza K-O6. Sektor zaworu od strony okna zaślepiony.

## Zmiana · 29.12.2026 (P-331)

- KL10 to główny punkt przy wejściu z holu: ramka 3-krotna z TS09 i dwoma TP4.01, drugi kabel C507. Pod HA1 nie ma łączników.
- KL11 zostaje: od maskownicy zasłony do ramki jest 145 mm.
- N7 nie zjeżdża przy otwartych drzwiach (KT09), a po ich otwarciu podnosi się sama (Home Assistant).
- Program ESPHome napisany od nowa dla jednego modułu IO1; skompilowane IO1, PWM1 i PWM2.
- Inwestor zatwierdził układ klawiszy i logikę (P-332). Przed zamknięciem prefabrykacji R-AUT obowiązuje lista czterech prób: rozdział 5 dokumentu niżej i P4-13.
- Pełna tabela klawiszy, zamówienie i bilans żył: [Sterowanie strefy dziennej](03_instalacje/Sterowanie_strefy_dziennej.md). Działanie na prawdziwych modułach niesprawdzone.

## Zmiana · 30.12.2026 (P-333)

- **Uporządkowana ściana WC w 2 pionowych osiach** (wizualizacja [23_sciana_z_tabletem.png](02_wnetrze/23_sciana_z_tabletem.png)):
  - **Oś 1 (`Y = -10034`, 150 mm od naroża przy holu):** czujka `PIR04` (`H +2400`) + pionowa ramka `KL10` (`2 × TP4.01/142`, ramka `TR2/142`, `H +1100/+1171`, jak `KL25`; czujnik `TS09` ukryty w puszce pod dolnym klawiszem, bez osobnej zaślepki).
  - **Oś 2 (`Y = -10984`, oś klimatyzatora `W3`):** klimatyzator `W3` (`H +2350`) + tablet `HA1` (`H +1450`) + podwójne gniazdo `GN92` (`H +300`).
- **Usunięto `KL11`** (całe sterowanie salonu i osłon `N5+N6` na `KL10`); punkt `J4d` wyrównany do osi lamp salonu `X = 11120` (`Y = -12300`, rytm 1350 mm z `S1a–S1d`).
- Odświeżono arkusze [P4-13](03_instalacje/P4-13_Oswietlenie_Sterowanie.pdf) (rew. `P4.3`), [IE-1.10_K1](03_instalacje/IE-1.10_K1_Elektryka_SmartHome.pdf) (PDF + DWG), [Sterowanie strefy dziennej](03_instalacje/Sterowanie_strefy_dziennej.md), konfiguracje [SmartHome_ESPHome](03_instalacje/SmartHome_ESPHome) oraz Spacer 3D. Działanie na fizycznych modułach nie sprawdzone.

## Zmiana · 30.12.2026 (P-334 — zaakceptowany wariant `W8`)

- **Ściana z tabletem (`SW19a`) i wejście do strefy prywatnej (`1.02`):**
  - Zaoblenie narożnika muru `SW19a/SW19c` **`R = 80 mm`** (bez pełnej przedścianki GK — lico `X = 11525` bez zmian).
  - **Tapeta winylowa `Vinylpex Henry`** (`450 g/m²`, `B-s1, d0`) w pasie `0,08…2,70 m` od skrzydełka GK kominka przez zaoblenie `R = 80 mm` aż do rogu przy sypialni w holu `1.02`.
  - **Listwa sufitowa `100 mm`** (`+2,70…+2,80 m`, nowoczesny profil dwuschodkowy w kolorze sufitu) na zamkniętym architektonicznie odcinku `3,27 mb` od zlicowanych drzwi szklanych `E06` (`Y = -8574`), nad zlicowanym sufitem GK `1.02`, do krawędzi skrzydełka GK kominka (zwrotka `45°`). Nie wymaga kontynuacji w pozostałej części otwartej strefy dziennej.
  - **Listwa przypodłogowa `Mardom Decor MD018` + `MD018F Flex` (`80 × 13 mm`, $R_{\min} = 80\text{ mm}$)** w ciepłym kaszmirze dobranym do opasek drzwi i tapety — zwrotka `45°` na skrzydełku GK, płynny łuk `R = 80 mm` do holu `1.02`.
  - **Osprzęt bliżej zaoblenia (bez układu „choinki” i bez obrazu pod `W3`):** `KL10` (`2 × TP4.01/142`, ramka pionowa `TR2`, ukryty `TS09` pod dolnym klawiszem: `Y = -10070`, `H +1315/+1386`) obok tabletu `HA1` (`Y = -10380`, `H +1350`, przerwa `165 mm` / `310 mm` między osiami), pod parą gniazdo `GN92` (`Y = -10225`, `H +300`), nad `KL10` czujka `PIR04` (`Y = -10070`, `H +2350`); klimatyzator `W3` bez zmian na osi `Y = -10984` (`H +2350`).
- **Kominek narożny zaoblony (`R = 80 mm`) i zagłębiony (`80 mm`) + pionowy LED `S6`:**
  - Obudowa cofnięta o `65 mm` (`X = 11590`) za krótkie skrzydełko GK (`50 mm`, gr. `22 mm`) kryjące pionowy LED `S6` (`2,70 m`, `18 W`, `3000 K`, `R-AUT/PWM2.CH6`, zasilacz `LZ-S`, kabel `C510`, sterowany lokalnie z `S3–S5` oraz z `HA1`).
  - Narożnik SW kominka zaoblony `R = 80 mm`, okładzina do sufitu w wąskich pionowych płytkach szkliwionych *zellige/kit-kat* (`~24 × 250 mm`, 5 pełnych pasków na łuku); wkład `BeF Home Feel 7 CL` zagłębiony `80 mm` w czarnej stalowej wnęce; niepalna ława/parapet ze spieku trawertynowego `Ś9` (`+0,395…+0,425 m`, `R = 90 mm`, bez zdublowanej półki dębowej); pod spodem ciągłe płytki `P1` i `LED S5`.
- **Ścianka loftowa `E06`:** przesunięta na `Y = -8574…-8524` (zlicowana ze ścianą od holu).
- **Finalne wizualizacje 3D (`1920 px`):** [23_sciana_z_tabletem.png](02_wnetrze/23_sciana_z_tabletem.png) (dzień), [24_sciana_z_tabletem_wieczor.png](02_wnetrze/24_sciana_z_tabletem_wieczor.png) (wieczór), [25_kominek_zaoblony_zellige.png](02_wnetrze/25_kominek_zaoblony_zellige.png) (zbliżenie 3/4 na zaoblony kominek). Odświeżono arkusze `IE-1.10_K1`, `P4-13`, `Sterowanie_strefy_dziennej.md`, ESPHome (`r-aut-pwm2.yaml`), IFC i `PT03`. Działanie na fizycznych modułach nie sprawdzone.
