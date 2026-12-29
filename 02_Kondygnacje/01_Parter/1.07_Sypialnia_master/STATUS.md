# 1.07 — Sypialnia rodziców

- **Status ogólny:** `ZATWIERDZONY` przez inwestora 26.12.2026 (rev. 6, P-239). Strop monolityczny `+2,80 m`, oprawy natynkowe `h = 120 mm` (P-229), `TS06` w murowanej `SW15`, bez tabletu `PN2` (P-231).
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA.** Arkusze A1 w parach `.pdf` + `.dwg` (wspólne z garderobą 1.06):
  - `F-1.06_1.07_01_Rzut` (1:20): rzut z kreskowaniem murów, zabudowami, łukami otwierania drzwi i skrzydeł szafy, wymiarami w mm, oś TV = oś łóżka, droga nocna, komplet punktów EL/SH wg SSOT, zestawienie 19 pozycji, ergonomia (wymiary i 9 scenariuszy z ludźmi), tabela przyjętych decyzji `D1–D5`;
  - `F-1.06_1.07_02_Rozwiniecia` (1:25): widoki A (ściana TV + szafa), A1 (szafa — wnętrze), B (ściana łóżka), C (okno, karnisz), D (ściana płn.), E (przejście — drzwi kasetowe i lustro), F/G (zabudowy garderoby) + detale: S1 wieniec lameli z LED (1:5), S2 zabudowa TV i konsola (1:10), S3 cokół szafy z LED nocnym (1:5);
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA.** 6 wizualizacji Cycles 1920 px z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/syp_dane.py`):
  - `07a_Sypialnia_Sciana_TV_Wieczor` — ściana TV wieczorem: halo zabudowy dosuniętej do szafy, konsola „lewitująca” od zasłon do szafy, roślina na konsoli;
  - `07f_Sciana_TV_Seans` — seans: włączony TV (kadr kinowy o zmierzchu), halo SM7 jako światło tła, LED nocny w cokole;
  - `07b_Sypialnia_Lozko_Wieczor` — lamele z LED SM8, gładka ściana z boku z obrazem, kinkiety, wiszące szafki nocne;
  - `07c_Przejscie_LED_nocny` — noc: LED w cokole szafy i pod konsolą (PIR08), natynkowe tuby `SM1a–SM1d`;
  - `07d_Sypialnia_Dzien`, `07e_Przejscie_Szafa_Dzien` — dzień (czyste narożniki `O4`, natynkowe tuby `SM1a–SM1d`);
- **Bramka 3 — Instalacje (`03_instalacje/`):** komplet punktów, do podpisu branżowego. Punkty zsynchronizowane w `punkty_parter_baza.json` (rewizja `IE-1.07` nr 6).

## Rozwiązanie (skrót — rev. 6, 26.12.2026)
- **Ściana TV (rev. 5):**
  - **płyta drewnopodobna / fornir dąb `F2`** (`3088 × 1700 × 69`, pionowe usłojenie, ten sam dekor co lamele za łóżkiem), odsunięta `50 mm` od ściany i dosunięta bokiem do kaszmirowej szafy `SZ-P`; uchwyt TV ukryty w wycięciu `900 × 450`; **halo LED `SM7` (`2700 K`)** na 3 krawędziach; szczelina `35 mm` za TV na Ambilight DIY; TV w osi łóżka;
  - **soundbar `SB-TV`** (`1150 × 110 × 65`, czarny mat, np. Sony BRAVIA Theatre Bar 8 / Sonos Arc Ultra) stojący na blacie konsoli F4 dokładnie w osi 75″ TV (`z +480…+545`, nie zasłania dolnego halo `SM7`, HDMI eARC z `HD01`, zasilanie z `GN58`);
  - **konsola stojąca** `3623 × 350 × 480` od pakietu zasłony (luz `30 mm`) do boku szafy, cokół cofnięty `80` z LED nocnym `SM5c`, fronty F4 `3 × 575 + 3 × 626`, roślina w doniczce na konsoli przy oknie;
  - **czujnik CO₂/RH/T `TH02` ukryty od spodu płyty TV `PTV`** na północnym skraju przy szafie (`+60 cm`, `94 cm` od ekranu TV, dolny pasek `SM7` przerwany na ostatnich `15 cm`) — bok szafy `SZ-P` całkowicie gładki;
  - **czujnik temperatury `TS06`** (`LS02.Z3`) w **zlicowanej bezramkowej osłonie szczelinowej w kolorze tynku** na murowanej ścianie `SW15` w przejściu (`15465 / -11050, h = 1480`) — poza widokiem z łóżka i ściany TV, 100% zgodny z `CT-01…CT-04`.
- **Ściana z boku łóżka (`ZG-S`):** gładka, w kolorze ściany, `0…2800`, płyta GK na zabudowie garderoby, bez dębu i bez LED. Narożnik `R = 150 mm` też w kolorze ściany. Dąb `ZG-W` zaczyna się za narożnikiem, od strony przejścia, przy szczelinie cienia 3 mm. Na ścianie jeden obraz `700 × 900` (do wyboru). Drzwi kasetowe `D-1.06` bez zmian.
- **Szafa SZ-P** w przejściu: 6 skrzydeł `560` F4 otwieranych + stała blenda `100` z łącznikiem `KL8`. LED nocny biegnie jedną linią przez cokoły szafy i konsoli (`SM5a/c`, `PIR08`).
- **TV Sony BRAVIA 75″**, oś ekranu `+1,25`. Odległość oczu z łóżka `3,48 m`, kąt `27°`; nogi łóżka → konsola `1460`.
- **Za łóżkiem dębowe lamele `BZ-E` `h 1,30`:** listwy `30 × 18` co `45` na ciemnej płycie, razem `40 mm`, bez filcu, wieniec z LED `SM8`. Nad szafkami gładkie pola na gniazda i łączniki (`+0,54…+0,78`), pod kinkietami gładkie klocki. Dekor ten sam co płyta za TV.
- **Szafki nocne wiszące** (`h +0,25…+0,55`) z gotową oprawą nocną `SM9` pod spodem; ma własny czujnik ruchu i światła (P-284). Nad nimi **kinkiety** z ruchomą głowicą do czytania i światłem w górę, `h 1,15`.
- **Karnisz** w maskownicy od ściany do ściany, LED `SM4` ściemniany, zasłony zaciemniające, napęd `N4`.

## Decyzje inwestora (wszystkie przyjęte)
- **D1 — PRZYJĘTA 2026-12-19 (P-145):** garderoba 1.06 w zabudowie meblowej zamiast ścianek SW16 i SW15; `budynek.yaml`: SW16 usunięta, SW15 skrócona, D-1.06 kasetowe w ścianie meblowej, granice 1.06 | 1.07 — zob. `1.06/STATUS.md`.
- **D2 — PRZYJĘTA 2026-12-19 (P-146):** drzwi D-1.07 z zawiasami po stronie wsch.; `budynek.yaml` zmieniony (zawias x 15,225), `KL8` przeniesiony na stałą blendę szafy (`10,5 cm` od ościeża).
- **D3 — PRZYJĘTA 2026-12-26 (P-239):** za łóżkiem dębowe lamele `h = 130 cm` z LED `SM8` zamiast litej płyty; ściana z boku gładka w kolorze ściany.
- **D4 — PRZYJĘTA 2026-12-26 (P-239):** za TV płyta drewnopodobna w dekorze lameli zamiast zieleni `98A196`; halo LED `SM7`, konsola i roślina bez zmian.
- **D5 — PRZYJĘTA 2026-12-26:** kinkiety z ruchomą głowicą + oprawy nocne `SM9N/S` pod szafkami. P-284: gotowe oprawy z własnym czujnikiem ruchu i światła, stałe 230 V, bez boneIO.

## Koordynacja bazy punktów (zamknięta w Bramce 3)
- Wszystkie dawne błędy bazy rev2 (`KL8` w świetle drzwi, `N3`/`N4` przy/w ościeżu `O4`, `TH02` poza ścianą) zostały naprawione i zatwierdzone w `punkty_parter_baza.json` (0 błędów reguły KP-01/KP-02 w `kontrola_punktow.py` oraz CT w `kontrola_czujnikow.py`).
- Kanały (P-211): moduł `RPral/PWM3`, `SM4` CH1–2, `SM7` CH3 (`2700 K`), `SM8` CH4; `KL6` IO2.DI14–15, `KL7` IO2.DI16. Oprawy `SM1a–SM1d` natynkowe dark-light `h = 120 mm` pod stropem `+2,80 m` (P-229).

## Do potwierdzenia przed produkcją
- Wymiary posiadanego łóżka Tapirobek (pomiar z natury przed zamówieniem lameli) i prześwit pod łóżkiem dla robota sprzątającego.
- Model TV Sony (BRAVIA 7 / 8), wymiary i rozstaw VESA z karty producenta.
- Nośność kotew szafek nocnych (SZ17) oraz ramy zabudowy TV i uchwytu TV (SW18).

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.07](03_instalacje/CO-1.07_Podlogowka.pdf), pętle CO02.08, CO02.09, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.07 K1](03_instalacje/IS-1.07_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Klimatyzacja: jednostka W2 zostaje nad drzwiami D-1.07 (decyzja inwestora 29.12.2026). Za ścianą wezgłowia, na osobnej płycie w opasce, stoją trzy jednostki zewnętrzne (P-322); nic nie kotwić do elewacji. Arkusze [IS-K1](../../Klimatyzacja/IS-K1_Klimatyzacja_parter.pdf), [IS-K2](../../Klimatyzacja/IS-K2_Klimatyzacja_poddasze.pdf), [IS-K3](../../Klimatyzacja/IS-K3_Klimatyzacja_podejscia.pdf), [IS-K4](../../Klimatyzacja/IS-K4_Klimatyzacja_rozwiniecia.pdf), [IS-K5](../../Klimatyzacja/IS-K5_Klimatyzacja_detale.pdf), [IS-K6](../../Klimatyzacja/IS-K6_Klimatyzacja_materialy_i_proby.pdf).
- Elektryka i Smart Home: [IE-1.07 K1](03_instalacje/IE-1.07_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Tablet PN2 usunięty razem z przewodem, bez zaślepki (P-231).
- Czujnik temperatury ukryty w puszce za zaślepką ze szczelinami, bez pokrętła (P-231): TS06 w murowanej ścianie SW15.
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234). Rząd lamp odsunięty od skrzydeł szafy na X 14920. Nawiew N-1.07 w tej samej linii.

## Alarm i czujniki · 28.12.2026

- Czujka dymu DET10 na suficie w osi lamp, w połowie między SM1b i SM1c (P-291).
