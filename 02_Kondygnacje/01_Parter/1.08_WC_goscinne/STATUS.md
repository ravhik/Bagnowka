# 1.08 — WC gościnne

- **Status ogólny:** `ZATWIERDZONY` (**W9 FINAL — zaakceptowany przez inwestora 2026-12-26**; komplet 3 bramek: Funkcja 2D + Wnętrze 3D Cycles + Instalacje IE/IS; płytki do `+120 cm` równo z Geberitem + ciepła matowa farba wyżej, okrągłe ścięte lustro Ø 112 cm przy narożniku E + stojąca bateria nablatowa PVD, spójne z `1.05`)
- **Powierzchnia w świetle tynków:** `2,85 m²` (`1770 × 1610 mm`; w płytkach `1750 × 1590 mm`; PB: `2,95 m²` w stanie surowym), wysokość `2660 mm` (**sufit podwieszany GK H2** jak w `1.05`, pustka 140 mm; decyzja inwestora 26.12.2026, `P-241`). Lampa `WC1`, czujnik `MW4` i zawór wywiewny są wpuszczane w sufit
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONE (W9)** (`F-1.08_01_Rzut.{pdf,dwg}`, `F-1.08_02_Rozwiniecia.{pdf,dwg}` — skala `1:20`, A2, ergonomia **10/10 OK**, 0 kolizji)
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONE (W9)** (**5 fotorealistycznych wizualizacji Blender 5.2 Cycles GPU 1920 px**, w tym widok dzienny, scena wieczorna, scena nocna SPA LED i otwarta 5-półkowa szafka nad Geberitem)
- **Bramka 3 — Instalacje (`03_instalacje/`):** **ZATWIERDZONE (W9)** (`IE-1.08_Elektryka_SmartHome.{pdf,dwg}`, `CO-1.08_Podlogowka.{pdf,dwg}`, `IS-1.08_K1_Woda_Kanalizacja_Rekuperacja.{pdf,dwg}`, `wyciag_instalacji.md`)

## Architektura wnętrz W9 FINAL (płytki do `+120 cm` + ścięty okrąg Ø 112 przy narożniku E + bateria nablatowa)
1. **Płytki na wszystkich ścianach DO WYSOKOŚCI ZABUDOWY GEBERITU (`0..+120 cm`) + ciepła farba wyżej:**
   - **`0..+120 cm` (posadzka `P5` + dolna strefa wszystkich 4 ścian):** ciepły piaskowy gres wielkoformatowy `120×60 cm` (`R10/B`, dokładnie 2 pełne płyty poziomo bez docinek!), idealnie zlicowany z wysokością płytek na stelażu Geberit (`+120 cm`) i wykończony dyskretnym `2 mm` profilem ze stali szczotkowanej PVD.
   - **`+120..+266 cm` (górna strefa wszystkich ścian):** aksamitna, matowa zmywalna farba ceramiczna w ciepłym odcieniu piaskowego kaszmiru — nadaje małemu WC wyjątkową lekkość, przytulność i butikowy charakter.
   - **Meble, armatura i ceramika (100% DNA `1.05`):** fornir naturalny **dąb `F2`** z pionowym usłojeniem i bezuchwytowymi frontami, **STAL SZCZOTKOWANA PVD** (stojąca bateria nablatowa `Hansgrohe`, przycisk `Geberit Sigma 30`, uchwyt papieru z półeczką na telefon `AK1`, podwieszana szczotka `AK2`, reling `AK3`, klamka `D-WC`), gładka miska **`Geberit Acanto` rimless** (bez bidetty).
2. **Strefa umywalkowa — lewitująca konsola `96 cm` (`W03`) + bateria nablatowa + OKRĄGŁE ŚCIĘTE LUSTRO `Ø 112 cm` (`WC3`):**
   - **Konsola (`+54,5..+85 cm` = `30 cm` wys.):** monoblok **`Corian Glacier White`** (`96 × 44 × 6,5 cm`, tylna półka `9,6 cm`, oś `x = 13010` = oś podejścia `U2`) + **stojąca bateria nablatowa stal szczotkowana PVD** (`+85..+102,5 cm` — 100% czysta ściana!) + smukła **`24 cm` szuflada dębowa `F2`** (organizer gościnny) + ciągły **LED nocny `WC2a`** pod spodem (`+54,5 cm`).
   - **Designerskie bezramowe OKRĄGŁE LUSTRO ŚCIĘTE (`Ø 112 cm`, `R = 56 cm`):**
     - Ścięte **NIE przez środek** (ucięte `16 cm` z prawej strony koła — odległość środka od ścięcia `40 cm = 71,4%` promienia), a **prosta ścięta krawędź (`wys. 78,4 cm`) przylega bezpośrednio do narożnika ściany E (`x = 13435`)**.
     - Szerokość całkowita lustra to dokładnie **`96 cm` (`x = 12475..13435` — co do milimetra równo z lewitującą konsolą!)**, a środek koła (`x = 13035`) wypada niemal dokładnie w osi baterii nablatowej (`13010`)!
     - Montaż w całości na gładkiej malowanej ścianie tuż nad linią płytek (**`+122..+234 cm`**: `2 cm` nad linią płytek `+120 cm` — zero uskoku montażowego! — **`37 cm` nad blatem Corian i `19,5 cm` nad baterią nablatową — ZERO chlapania** oraz `32 cm` oddechu od sufitu!).
     - **Jedwabiste, ściemniane obwodowe HALO LED `3000 K, CRI≥95` (`WC3`, `PWM1.CH4`):** aksamitna ciepła aureola na matowej malowanej ścianie.
   - **Strefa `57 cm` między konsolą a zabudową WC (`x = 11905..12475`):** elegancki **poziomy reling `30 cm` ze stali szczotkowanej (`AK3`, `h = +92 cm` — na płytkach!)** z ręcznikiem lnianym (`81,4 cm` od miski WC) oraz **dyskretne gniazdo serwisowe `GN13` IP44** nisko na `h = +35 cm`.
3. **Monolityczna zabudowa Geberitu (`W01`) — BEZ LED-a nad Geberitem:**
   - `0..+120 cm`: gładki piaskowy gres `120×60` (równo z linią płytek reszty ścian!), przycisk `Sigma 30`, uchwyt papieru z półką na telefon (`AK1`, `+72 cm`) i podwieszana szczotka WC (`AK2`, `+13,5..43 cm`).
   - `+120,4..+264,5 cm`: **czysty, bezpośredni styk stolarski `4 mm` (BEZ świecącej szczeliny LED!)** + **monolityczna 3-frontowa szafka dębowa `F2` tip-on do sufitu** (`115 × 144 × 22 cm`, **5 półek** od `+122,2 cm`) na środki czystości, zapas `30+` rolek papieru i ręczniki gościnne.
4. **Czyste, 2-strefowe ściemniane oświetlenie architektoniczne LED (bez nowych modułów `RPral`):**
   - **`WC1` (`IO2.DO08`):** lampa wpuszczana dark-light 36°, 3000 K, IP44, głębokość do 75 mm.
   - **`WC3` (`PWM1.CH4`):** ściemniane obwodowe **HALO LED `3000 K`** za okrągłym ściętym lustrem `Ø 112 cm` (dzień 100%, wieczór SPA 75%, noc 12%).
   - **`WC2a` (`PWM1.CH3`):** ciągły **LED `2700 K` IP65 pod lewitującą konsolą `96 cm`** (`+54,5 cm`) — efekt lewitacji + automat nocny (`MW4`, 15%). Rezerwa `RPral/PWM1` pozostaje `37,5%` (`≥ 30%`).

## Komplet instalacji · 26.12.2026
- Podłogówka: [CO-1.08](03_instalacje/CO-1.08_Podlogowka.pdf), pętla `CO02.10`, rewizja 2. Rury w jednej warstwie, bez pętli ściennych (`CO02.11` usunięte). Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.08 K1](03_instalacje/IS-1.08_K1_Woda_Kanalizacja_Rekuperacja.pdf). Osie przyborów w W9 (`U2 x=13010`, `WC2 y=-10550`) są w 100% zgodne z trasami z tego arkusza.
- Elektryka i Smart Home: [IE-1.08](03_instalacje/IE-1.08_Elektryka_SmartHome.pdf) (W9 — 10 pkt, ściemniane HALO ściętego okręgu `Ø 112` `PWM1.CH4` + LED pod konsolą `PWM1.CH3`, rezerwa `PWM1 = 37,5%`).
- Moc CO: podłoga daje `92 W` z potrzebnych `245 W` przy `−22 °C` — inwestor przyjął to 25.12.2026, bez dogrzewania (`P-184`). Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Zmiana · 28.12.2026 (P-281)

- Czujnik `TS07` w ramce włącznika `KL9` na H 1100. Arkusze `F-1.08_01`, `F-1.08_02`, `IE-1.08` w rewizji W11. Wizualizacje pokazują jeszcze osobną zaślepkę.
- Czujnik obecności mikrofalowy MW4: światło świeci, dopóki ktoś jest w WC (P-298).
