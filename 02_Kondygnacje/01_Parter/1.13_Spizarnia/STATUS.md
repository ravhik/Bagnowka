# 1.13 — Spiżarnia

- **Status ogólny:** `PROJEKT_V2_DO_AKCEPTACJI` (gruntowne przeprojektowanie v2 wg uwag inwestora 18.12.2026 — układ równoległy bez martwych narożników, drzwi pivot `KB-2` z cofniętą osią zawiasu, mikrofalówka na regale zachodnim `PW-2`, wolna ściana okna `O11`; wymaga formalnych zgód IS/WK `Z-1`, `Z-3`, `Z-6`)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI (v2)** — nowe arkusze wykonawcze `1:20` (A2) w parach `.pdf` + `.dwg`:
  - `F-1.13_01_Rzut.{pdf,dwg}` (rzut funkcjonalno-wymiarowy z układem równoległym `PW-1..3` / `PE-1..3`, pełnym promieniem otwarcia drzwi pivot `KB-2` o osi zawiasu `x=5620`, wolnym polem `152 cm` przed oknem `O11`, tabelą przechowywania, ergonomią i nakładką punktów instalacyjnych),
  - `F-1.13_02_Rozwiniecia.{pdf,dwg}` (rozwinięcia ścian `PW`, `PE`, `PN` z oknem `O11` oraz widok `D` spójności rytmu frontów wysokiej zabudowy `KB` w kuchni: `480+480 | 580+579 | 600`),
  - wcześniejsze arkusze `P4 F` (`P4-02`, `P4-10`, `P4-11`) pozostają w folderze jako punkt odniesienia do czasu zatwierdzenia v2 i synchronizacji całej strefy kuchennej.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI (v2)** — 3 fotorealistyczne wizualizacje Cycles GPU w nowym układzie:
  - `13a_Spizarnia_Wejscie_Pivot.png` (widok z kuchni — rytm frontów `KB` i otwarte drzwi pivot `KB-2` bez kolizji z `KL25`/`HA1`),
  - `13b_Spizarnia_Wschod_AGD_Okno.png` (zabudowa `PE-1..3`, blat z mikserem/tosterem/AirFryerem pod wywiewem `W-1.13`, wolne okno `O11` ze stołkiem pod parapetem),
  - `13c_Spizarnia_Zachod_Mikrofalowka_Regal.png` (regał `PW-1..3` z mikrofalówką na wysokości klatki piersiowej `h+102 cm` i wysuwanymi ażurowymi skrzynkami na warzywa).
- **Bramka 3 — Instalacje (`03_instalacje/`):** **SKOORDYNOWANA POKOJOWO v2 (WYMAGA ZGÓD `Z-1`, `Z-3`, `Z-6`)** — rozdzielone branżowo arkusze wykonawcze `1:20` w parach `.pdf` + `.dwg` + odświeżony `wyciag_instalacji.md`:
  - `IE-1.13_Elektryka_SmartHome.{pdf,dwg}` (nowy przycisk `KL-Sp` wewnątrz na lewym ościeżu `h+1100` równolegle z `CZ4`, weryfikacja braku kolizji z `KL25`/`HA1` na `ZS-0`, przeniesione gniazdo `GN29` za mikrofalówką w `PW-2` na `RA-Q27`, `GN28` AirFryer na `RA-Q26`, `GN83` (robot/opiekacz) na `RA-Q26`, `GN27` chłodziarka na `RA-Q08`, oprawa `Sp1`, LED `Sp2a`/`Sp2b`, `DET03` i `CZ4` w osi sufitu poza belką `Poz-0.5`),
  - `IS-1.13_Sanitarne_Wentylacja.{pdf,dwg}` (wywiew `W-1.13` przeniesiony nad AirFryer na `[5700,-7320]`, zwiększony do `50 m³/h` `2×51×132` — `Z-6`; obowiązkowe przesunięcie pionu kanalizacyjnego `S1` na `x=4385..4700` poza światło drzwi pivot — `Z-3`; pomieszczenie chłodne bez pętli podłogówki CO; brak kolizji z instalacją WOD-KAN),
  - do formalnego zatwierdzenia przez projektanta IS / konstruktora: `Z-1` (poszerzenie otworu `D4` do `1159 mm`), `Z-3` (przesunięcie pionu `S1` w lewo), `Z-6` (wywiew `50 m³/h`).
