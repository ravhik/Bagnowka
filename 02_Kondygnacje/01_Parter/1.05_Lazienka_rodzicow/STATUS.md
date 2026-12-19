# 1.05 — Łazienka rodziców

**Status:** DO_AKCEPTACJI (Wersja 3 — komplet 3 bramek: Funkcja 2D + Wnętrze 3D Cycles + Instalacje IE/IS)  
**Powierzchnia netto:** 6,75 m² (201 × 336 cm w tynku; 199 × 334 cm w płytkach)  
**Wysokość w świetle:** **266 cm** (sufit podwieszany GK H2 wodoodporny — decyzja inwestora dla `1.05`, pustka 14 cm na wnęki LED, kanały wentylacji, oprawy wpuszczane i backbox audio)  
**Źródła nadrzędne:** `budynek.yaml` (PW konstrukcji), `00_Bagnówka (1).pdf`, `09.11.2026_Podsumowanie_spotkania_decyzje_inwestorow.docx.pdf`, decyzje inwestora W2/W3 (`2026-12-19`).

| Bramka | Katalog | Stan | Główne pliki |
|---|---|---|---|
| **1. Funkcja 2D** | `01_funkcja/` | **Gotowe do akceptacji (W3)** | `F-1.05_01_Rzut.{pdf,dwg}`, `F-1.05_02_Rozwiniecia.{pdf,dwg}` (1:20 A2) |
| **2. Wnętrze 3D** | `02_wnetrze/` | **Gotowe do akceptacji (W3)** | `05a_Lazienka_Wejscie_Dzien.png`, `05b_Lazienka_Prysznic_Wneka_Wieczor.png`, `05c_Lazienka_Umywalka_Corian_Wieczor.png`, `05d_Lazienka_Noc_LED.png`, `05e_Lazienka_Sciana_Wieszaki_Dzien.png` |
| **3. Instalacje** | `03_instalacje/` | **Gotowe do akceptacji (W3)** | `IE-1.05_Elektryka_SmartHome.{pdf,dwg}`, `IS-1.05_Sanitarne_CO_Wentylacja.{pdf,dwg}`, `wyciag_instalacji.md` |

## Zatwierdzone i wdrożone rozwiązania (Wersja 3)
- **Ogrzewanie WYŁĄCZNIE podłogowe `CO02.05` (BRAK ogrzewania ściennego!)**:
  - Usunięto pętlę ścienną `CO02.06` pochodzącą ze starego projektu `PW IS / CO-01` → **pełna swoboda wiercenia na ścianie zachodniej `SW15`** i **1 dodatkowy wolny obwód rezerwy** na rozdzielaczu `CO02` w pralni `1.03`.
  - Pętla podłogowa `CO02.05` (`T=100 mm`, PEX 16×2, `L ≈ 64 m`) obejmuje całą posadzkę **`5,75 m²`** (w tym pod podwieszaną szafką `+25 cm` oraz posadzkę kabiny do odpływu Viega) → moc **`~430 W`** z dużym zapasem pokrywa obliczeniowe zapotrzebowanie łazienki (`~300 W` przy `-22°C`).
- **Zabudowa umywalkowa Corian `199 cm` ZATWIERDZONA + blendy boczne `40 mm` + ręczniki ponad blatem**:
  - Szuflady `2×2` dąb `F2` (`2 × 95,5 cm`) ujęte po obu stronach **blendami bocznymi `40 mm`** (zero tarcia o ściany/ościeżnice).
  - Haczyki na ręczniki do rąk przeniesione **wyżej nad blat (`h = +122 cm`)** → dolna krawędź ręcznika kończy się na `+91 cm` (`6 cm` nad blatem Corian `+85 cm` i `8,6 cm` nad górną szufladą) — **ZERO kolizji przy pełnym wysuwie szuflad!**
- **Gniazda elektryczne (strefa 3, IP44, RCD 30 mA)**:
  - **ZERO gniazd w szafce pod umywalką** (usunięto `GN9`) i **ZERO gniazd na płytce ryflowanej**.
  - **Pod szafką wiszącą z lustrami (od spodu, ukryte):** po `2×2P+Z IP44` z każdej strony (`GN50a` L, `GN50b` P).
  - **Wewnątrz szafki z lustrami (po otwarciu drzwi):** po `1×2P+Z IP44` z każdej strony (`GN89a` L, `GN89b` P).
  - **Przy sedesie na ładowarkę do telefonu (`GN-WC`):** `2P+Z + USB-C IP44` z klapką na przedściance E w osi przycisku Geberit (`h = +105 cm`, strona N miski — strefa 3, `> 115 cm` od wejścia kabiny!) + otwarta **półka odkładcza `+120..+136 cm`** bezpośrednio nad gniazdem pod szafką dębową (`+136..+264,5 cm`). Plus ukryta rezerwa `GN90` (`h +40`) pod deskę myjącą.
- **Armatura stal szczotkowana (PVD), gładki Geberit Acanto, Radaway Essenza Pro DWJ (drzwi uchylne), wnęka `SW14` 179 cm od ściany do ściany, sufit GK `+2,66 m` z pływającym LED nad prysznicem i niszą LED nad lustrem, Smart Home bez tabletu `PN1` (`KL5` + `KL5-ROL`, `RH05` auto-BOOST, `AU03` IP65 z telefonu).**
