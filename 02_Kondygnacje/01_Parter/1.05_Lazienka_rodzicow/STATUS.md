# 1.05 — Łazienka rodziców

**Status:** DO_AKCEPTACJI (Wersja 2 — komplet 3 bramek: Funkcja 2D + Wnętrze 3D Cycles + Instalacje IE/IS)  
**Powierzchnia netto:** 6,75 m² (201 × 336 cm w tynku; 199 × 334 cm w płytkach)  
**Wysokość w świetle:** **266 cm** (sufit podwieszany GK H2 wodoodporny — świadomy wyjątek zatwierdzony przez inwestora dla `1.05`, pustka 14 cm na wnęki LED, kanały wentylacji, oprawy wpuszczane i backbox audio)  
**Źródła nadrzędne:** `budynek.yaml` (PW konstrukcji), `00_Bagnówka (1).pdf`, `09.11.2026_Podsumowanie_spotkania_decyzje_inwestorow.docx.pdf`, decyzje inwestora W2 (`2026-12-19`).

| Bramka | Katalog | Stan | Główne pliki |
|---|---|---|---|
| **1. Funkcja 2D** | `01_funkcja/` | **Gotowe do akceptacji (W2)** | `F-1.05_01_Rzut.{pdf,dwg}`, `F-1.05_02_Rozwiniecia.{pdf,dwg}` (1:20 A2) |
| **2. Wnętrze 3D** | `02_wnetrze/` | **Gotowe do akceptacji (W2)** | `05a_Lazienka_Wejscie_Dzien.png`, `05b_Lazienka_Prysznic_Wneka_Wieczor.png`, `05c_Lazienka_Umywalka_Corian_Wieczor.png`, `05d_Lazienka_Noc_LED.png`, `05e_Lazienka_Sciana_Wieszaki_Dzien.png` |
| **3. Instalacje** | `03_instalacje/` | **Gotowe do akceptacji (W2)** | `IE-1.05_Elektryka_SmartHome.{pdf,dwg}`, `IS-1.05_Sanitarne_CO_Wentylacja.{pdf,dwg}`, `wyciag_instalacji.md` |

## Zatwierdzone i wdrożone rozwiązania (Wersja 2)
- **Wykończenie całej armatury i okuć — STAL SZCZOTKOWANA (PVD)**: baterie `Hansgrohe Talis E 110`, zestaw `Raindance S 300 + ShowerSelect`, bidetta `BD1`, przycisk `Geberit Sigma 30`, minimalistyczny uchwyt papieru toaletowego, okucia/zawiasy/wspornik kabiny `Radaway`, ruszt odpływu `Viega`, klamki i 6 haczyków na ręczniki.
- **Kabina `Radaway Essenza Pro DWJ` 179×200 cm (drzwi uchylne, szkło 8 mm)**: ścianka stała E (`99 cm`, chroni strefę WC, ze skośnym wspornikiem) + drzwi uchylne W (`80 cm`, na zawiasach szkło-szkło otwierane na zewnątrz bez kolizji z WC, ręcznikami i drzwiami `D-1.05`).
- **Wnęka prysznicowa OD ŚCIANY DO ŚCIANY (`SW14`, 179×32×11 cm, `h +115..+147 cm`, LED IP67)** + **pływający sufit podwieszany GK H2 (`+2,66 m`) z obwodową szczeliną LED 2700K (`W+S+E`)** w części prysznicowej.
- **Miska WC `Geberit Acanto` rimless — idealnie gładka ceramika (ZERO ryflowania)** na stelażu `Duofix Sigma 112` w przedściance E (gł. 20 cm, ZERO kucia ściany nośnej `SZ`), nad stelażem zlicowana szafka dębowa dociągnięta pod sufit GK (`+122..+264,5 cm`).
- **Blat Corian Glacier White ZATWIERDZONY (`196×52 cm`, 2 misy, wolny blat 27/38/27 cm)** + `2×2` pełne szuflady w fornirze dąb F2 + LED nocny `Ł3`.
- **Szafka lustrzana `196×105 cm` — 3 gładkie lustra (ZERO LED na szkle!)**:
  - oświetlenie LED **pod szafką** (`Ł2d`, 3000K CRI≥95) + **w zabudowie sufitu GK nad szafką** (`Ł2g`, 3000K CRI≥95),
  - **gniazda ukryte (ZERO widocznych gniazd na płytce ryflowanej!)**: od spodu szafki po `2×2P+Z IP44` z każdej strony (`GN50a`, `GN50b`) + wewnątrz szafki po `1×2P+Z IP44` z każdej strony (`GN89a`, `GN89b`).
- **Architektura Smart Home (rekomendacja ekspercka wdrożona w W2)**:
  - **Rezygnacja z tabletu `PN1`** → na ścianie W przy drzwiach 1 czysta ramka 2-krotna: `KL5` (4-klawiszowy: Dzień / Relaks+mata `W1` / Noc LED / Audio-BOOST) + `KL5-ROL` (2-klawiszowy góra/dół dla rolety `O3-1.05`). Zyskana przestrzeń rozszerzyła strefę wieszaków `L05` do **4 haczyków** w bezpiecznej strefie wiercenia nad `CO02.06`.
  - **Czujnik wilgoci `RH05` (24V/RS485)** w suficie przy wywiewie `W-1.05` → automatyczny tryb `BOOST` rekuperacji `Zehnder Q600` (do `100 m³/h`) po wykryciu pary spod prysznica.
  - **Muzyka pod prysznicem**: głośnik sufitowy stereo-single `IP65` (`AU03`) z puszką akustyczną (backbox) w suficie GK + wzmacniacz strefowy w RACK `1.14` (AirPlay 2 / Spotify Connect bezpośrednio z telefonu, auto-wyciszenie po 10 min braku obecności `MW3`).
