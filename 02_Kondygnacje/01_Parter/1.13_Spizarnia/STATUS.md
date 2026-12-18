# 1.13 — Spiżarnia

- **Status ogólny:** `PROJEKT_V3_DO_AKCEPTACJI` (przeprojektowanie v3 w pełnym fotorealistycznym silniku `P4` wg uwag inwestora 18.12.2026: wyłącznie proste otwarte półki bez szuflad, ciągły blat `L` pod oknem `O11` z pustą strefą przed oknem i otwartym narożnikiem bez przegród, mikrofalówka na półce regału zachodniego `PW-2`, drzwi pivotowe `KB-2` `57+57 cm` spójne z kuchnią; wymaga formalnych zgód IS/WK `Z-1`, `Z-3`, `Z-6`)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI (v3)** — arkusze wykonawcze `1:20` (A2) w parach `.pdf` + `.dwg` + fotorealistyczny rzut 3D z góry `23_rzut_P4_F.png`:
  - `F-1.13_01_Rzut.{pdf,dwg}` (rzut funkcjonalno-wymiarowy v3: proste otwarte półki `PW-1..3`, wolne podejście `50,5 cm` do `PW-3`, ciągły blat `L` pod oknem `O11` z otwartą półką narożną `PB-L` bez słupka w rogu NE, drzwi pivotowe `KB-2` o osi `x=5639`, tabela przechowywania, kontrola ergonomii i kinematyki `0 kolizji`, nakładka punktów instalacyjnych),
  - `F-1.13_02_Rozwiniecia.{pdf,dwg}` (rozwinięcia ścian `PE`, `PW`, `PN` z oknem `O11` + widok `D` spójności rytmu frontów wysokiej zabudowy `KB` w kuchni: `450+450 | 570+570 | 600` — bez wąskiego paska `24 cm`!).
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI (v3)** — 5 fotorealistycznych wizualizacji `Cycles` (`2100 px`, `170` próbek, PBR Poly Haven, pełna scena kuchni + jadalni + spiżarni `P4`):
  - `12a_drzwi_zamkniete.png` (widok z kuchni — spójny rytm frontów `45+45 | 57+57 | 60`, brak wąskiego paska),
  - `12b_drzwi_w_polowie.png` (drzwi pivotowe otwarte na `45°` — cofnięta oś zawiasu `24 cm` od strony piekarnika),
  - `13_przejscie_i_polki.png` (drzwi pivotowe otwarte na `90°` — wejście w dębowym tunelu, brak kolizji z piekarnikiem i `KL25`/`HA1`, w głębi wolny blat pod oknem i otwarty narożnik),
  - `18_spizarnia_blat.png` (wnętrze: blat pod oknem `O11` w 100% pusty, ciągła otwarta półka narożna `L` bez słupka i bez szuflad, 3 drewniane skrzynki na warzywa, AGD na blacie wschodnim z AirFryerem pod wywiewem),
  - `19_spizarnia_regal.png` (wnętrze: regał zachodni `PW-1..3` z prostymi otwartymi półkami, mikrofalówką na półce `PW-2` `+108 cm` i wolnym dostępem do `PW-3`).
- **Bramka 3 — Instalacje (`03_instalacje/`):** **SKOORDYNOWANA POKOJOWO v3 (WYMAGA ZGÓD `Z-1`, `Z-3`, `Z-6`)** — rozdzielone branżowo arkusze wykonawcze `1:20` w parach `.pdf` + `.dwg` + odświeżony `wyciag_instalacji.md`:
  - `IE-1.13_Elektryka_SmartHome.{pdf,dwg}` (`GN29` za mikrofalówką na `PW-2` obwód `RA-Q27`, `GN28` AirFryer `RA-Q26`, `GN83` blat wsch. `RA-Q26`, `GN27` chłodziarka za otwartą półką `RA-Q08`, LED `Sp2a` pod półkami wsch. i `Sp2b` nad oknem `O11`, nowy przycisk `KL-Sp` po lewej od wejścia równolegle z `CZ4`, weryfikacja `72 cm` luzu do `KL25`/`HA1`),
  - `IS-1.13_Sanitarne_Wentylacja.{pdf,dwg}` (pomieszczenie chłodne bez pętli CO, obowiązkowe przesunięcie pionu `S1` `Z-3`, wywiew `W-1.13` zwiększony do `50 m³/h` `2×51×132` w rogu NE nad AirFryerem `Z-6`).
