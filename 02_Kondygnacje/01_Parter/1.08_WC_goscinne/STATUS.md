# 1.08 — WC gościnne

- **Status ogólny:** `PROJEKT_W4` (**FINAL, 100% spójny z zatwierdzoną Łazienką rodziców `1.05`**, wszystkie detale ergonomiczne i świetlne dopracowane, gotowy do akceptacji)
- **Powierzchnia w świetle tynków:** `2,85 m²` (`1770 × 1610 mm`; w płytkach `1750 × 1590 mm`; PB: `2,95 m²` w stanie surowym), wysokość `2800 mm` (**bez sufitu podwieszanego**, strop monolityczny)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** GOTOWE do odbioru (`F-1.08_01_Rzut.{pdf,dwg}`, `F-1.08_02_Rozwiniecia.{pdf,dwg}` — skala `1:20`, A2, ergonomia **10/10 OK**, 0 kolizji)
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** GOTOWE do odbioru (**5 fotorealistycznych wizualizacji Blender 5.2 Cycles GPU 1920 px**, w tym scena wieczorna, scena nocna SPA LED i widok otwartej 5-półkowej szafki nad Geberitem)
- **Bramka 3 — Instalacje (`03_instalacje/`):** GOTOWE do odbioru (`IE-1.08_Elektryka_SmartHome.{pdf,dwg}`, `CO-1.08_Podlogowka.{pdf,dwg}`, `IS-1.08_K1_Woda_Kanalizacja_Rekuperacja.{pdf,dwg}`, `wyciag_instalacji.md`)

## Architektura wnętrz W4 FINAL (100% spójność z `1.05 Łazienką rodziców`)
1. **Wspólne DNA materiałowe z `1.05`:**
   - **Posadzka (`P5`) i ściany:** ciepły piaskowy gres wielkoformatowy `120×60 cm` (`R10/B`, fuga `2 mm`).
   - **Portal umywalkowy (`96 cm`, ściana S):** **pionowe płytki ryflowane 3D** (identyczne jak w `1.05`!) od monobloku Corian (`+78,5 cm`) do górnego kanału LED (`+277,5 cm`), pod konsolą gładki gres dla łatwego sprzątania.
   - **Meble:** fornir naturalny **dąb `F2`** z pionowym usłojeniem i bezuchwytowymi frontami (podchwyty / tip-on).
   - **Armatura i okucia:** **STAL SZCZOTKOWANA PVD** (podtynkowa bateria ścienna `Hansgrohe` z mieszaczem po prawej ręce, przycisk `Geberit Sigma 30`, ścienny uchwyt papieru z półeczką na telefon `Keuco / Hansgrohe AddStoris`, podwieszana szczotka WC, poziomy reling ręcznika `30 cm`, klamka i zamek drzwi `D-WC`).
   - **Miska WC:** idealnie gładka ceramika **`Geberit Acanto` rimless** (bez bidetty wg decyzji z 09.11.2026).
2. **Ultrasmukła, lewitująca konsola umywalkowa `96 cm` (`W03`) + przemyślana `57 cm` strefa ręcznika:**
   - Całkowita wysokość bryły to zaledwie **`30 cm`** (`+54,5..+85 cm`) — lewituje **`54,5 cm` nad posadzką**!
   - Monolityczny blok **`Corian Glacier White`** (`96 × 44 × 6,5 cm`) ze zintegrowaną bezspoinowo misą (`52 × 32 cm`, oś `x = 13010` = oś podejścia `U2`) oraz **podtynkową baterią ścienną** (`+100 cm`, wylewka w osi `13010`, mieszacz ergonomicznie po prawej ręce `x = 12905`).
   - Smukła **`24 cm` szuflada dębowa `F2`** (`1` czysty bezuchwytowy front) zaprojektowana specjalnie jako **organizer gościnny** (chusteczki higieniczne, zapas mydła, środki higieniczne dla gości, ręczniczki zapasowe) + ciągły **LED nocny `WC2a`** pod spodem (`+54,5 cm`).
   - **Strefa `57 cm` gładkiego gresu między konsolą a zabudową WC (`x = 11905..12475`):** elegancki **poziomy reling `30 cm` ze stali szczotkowanej (`AK3`, `h = +92 cm`)** z naturalnie przewieszonym ręcznikiem lnianym do rąk (w zasięgu ręki tuż przy mydle, ponad `81 cm` od miski WC!) oraz **dyskretne gniazdo serwisowe `GN13` IP44** schowane nisko na `h = +35 cm` (górna część ściany w `100%` czysta!).
3. **Designerskie lustro — czysty półokrąg `180°` wychodzący ze ściany E (`WC3`):**
   - Bezramowe szkło kryształowe w idealnej geometrii **półkola `R = 69 cm`** (`69 × 138 cm`, `+117..+255 cm`) wychodzącego prosto ze ściany wschodniej `E` z aksamitnym **HALO LED `3000 K, CRI≥95`**.
   - W osi umywalki (`x = 13010`) dolna krawędź łuku jest na **`+131,7 cm` (`46,7 cm` nad blatem Corian i `31,7 cm` nad baterią podtynkową — ZERO chlapania i pełny oddech nad armaturą!)**, a góra sięga `+240,3 cm`.
4. **Monolityczna zabudowa Geberitu (1:1 jak nad WC w `1.05`!) z architektoniczną szczeliną LED:**
   - `0..+120 cm`: gładki piaskowy gres `120×60`, przycisk `Sigma 30`, ścienny uchwyt papieru z półeczką na telefon (`AK1`, `+72 cm`) i podwieszana szczotka WC (`AK2`, `+13,5..43 cm` — czysta podłoga!).
   - `+120..+122,6 cm`: **26 mm szczelina cieniowa z ukrytym ciepłym LED `2700 K` (`WC2b`)**, na której dębowa szafka efektownie lewituje nad Geberitem.
   - `+122,6..+278,5 cm`: **czysty monolit 3-frontowej szafki dębowej `F2` tip-on do sufitu** (`115 × 156 × 22 cm`, cofnięta blenda `15 mm`) z **5 półkami** (dolna już na `+124,4 cm` w pełnym zasięgu ręki!) na środki czystości, zapas `30+` rolek papieru toaletowego i ręczniki gościnne.
5. **Spójny architektoniczny efekt LED (bez sufitu podwieszanego i bez dodatkowych modułów `RPral`!):**
   - **`WC3` (`IO2.DO08`):** miękkie **HALO LED `3000 K`** wzdłuż czystego półokręgu `R = 69 cm`.
   - **`WC2a` (`PWM1.CH3`):** ciągły **LED `2700 K` IP65 pod lewitującą konsolą `96 cm`** (`+54,5 cm`) — automatyczna scena nocna (`MW4`, 15%).
   - **`WC2b` (`PWM1.CH4`):** **świetlna rama `Γ` przy portalu ryfli 3D** (pionowa linia światła `+85..+278 cm` — bez ogonka pod szafką! — połączona z górnym profilem myjącym ryfle `+278 cm`) oraz **szczelina świetlna pod lewitującą szafką nad Geberitem** (`+121 cm`). Rezerwa `RPral/PWM1` pozostaje `37,5%` (`≥ 30%`).

## Komplet instalacji · 26.12.2026
- Podłogówka: [CO-1.08](03_instalacje/CO-1.08_Podlogowka.pdf), pętla `CO02.10`, rewizja 2. Rury w jednej warstwie, bez pętli ściennych (`CO02.11` usunięte). Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.08 K1](03_instalacje/IS-1.08_K1_Woda_Kanalizacja_Rekuperacja.pdf). Osie przyborów w W4 (`U2 x=13010`, `WC2 y=-10550`) są w 100% zgodne z trasami z tego arkusza.
- Elektryka i Smart Home: [IE-1.08](03_instalacje/IE-1.08_Elektryka_SmartHome.pdf) (W4 — 11 pkt, architektoniczny LED, rezerwa `PWM1 = 37,5%`).
- Moc CO: podłoga daje `92 W` z potrzebnych `245 W` przy `−22 °C` — inwestor przyjął to 25.12.2026, bez dogrzewania (`P-184`). Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).
