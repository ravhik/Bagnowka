# 1.13 — Spiżarnia

- **Status ogólny:** `PROJEKT_V4_DO_AKCEPTACJI` (przeprojektowanie v4 w pełnym silniku fotorealistycznym `P4` wg uwag inwestora 19.12.2026: wyłącznie proste otwarte półki bez szuflad, ciągły blat `L` pod oknem `O11` przechodzący bezpośrednio w półkę regału `PW` na `+91 cm` bez wolnej przerwy, otwarte oba narożniki `NW`/`NE` bez przegród, pełne zagospodarowanie strefy przy drzwiach, drzwi pivotowe `KB-2` `57+57 cm` z 6 wąskimi półkami w tunelu; otwór drzwi 95 cm przyjęty przez inwestora 25.12.2026, P-203; wymaga zgody IS `Z-6`)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI (v4)**
  - `F-1.13_01_Rzut.{pdf,dwg}` (rzut wykonawczy `1:20` A2: proste półki `PW-1..3`, blat `L` stykający się z `PW` na `+91 cm`, wolny blat przed oknem `O11`, otwarte narożniki `NW`/`NE`, zagospodarowana strefa drzwi wew. + 6 półek tunelu pivot, kinematyka `0 kolizji`, tabela przechowywania i nakładka punktów),
  - `F-1.13_02_Rozwiniecia.{pdf,dwg}` (wszystkie 4 ściany spiżarni `1:20`: Widok A wschód `PE`, Widok B zachód `PW` z mikrofalówką `+123`, Widok C północ `O11` z blatem płynnie do `PW-3`, **Widok E strefa przy drzwiach wewnątrz** oraz Widok D elewacja kuchni `KB` `450+450 | 570+570 pivot | 600`),
  - `23_rzut_P4_F.png` (fotorealistyczny rzut 3D z góry całej kuchni, jadalni i spiżarni).
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI (v4)** — 6 fotorealistycznych wizualizacji `Cycles` (`2100 px`, `170` próbek, PBR Poly Haven):
  - `12a_drzwi_zamkniete.png` (kuchnia: spójny rytm frontów `45+45 | 57+57 | 60`),
  - `12b_drzwi_w_polowie.png` (drzwi pivotowe otwarte na `45°`),
  - `13_przejscie_i_polki.png` (drzwi pivotowe otwarte na `90°`, brak kolizji z piekarnikiem i `KL25`),
  - `18_spizarnia_blat.png` (ciągły blat `L` do regału po lewej bez dziury, pusto przed oknem `O11`, otwarta półka `PB-U` bez słupków i szuflad, 4 skrzynki na warzywa, AGD po prawej),
  - `19_spizarnia_regal.png` (regał zachodni `PW-1..3`: blat płynnie przechodzący w półkę `+91`, otwarty narożnik `NW`, mikrofalówka `+123`),
  - `20_spizarnia_strefa_drzwi.png` (strefa przy drzwiach wewnątrz: włącznik `KL-Sp`, listwa z 3 czarnymi haczykami, składany stołek-drabinka i półeczki).
- **Bramka 3 — Instalacje (`03_instalacje/`):** **SKOORDYNOWANA POKOJOWO v4 (WYMAGA ZGODY `Z-6`; otwór 95 cm potwierdzają projektant PB i konstruktor przed murowaniem)**
  - `IE-1.13_Elektryka_SmartHome.{pdf,dwg}` (`GN29` za mikrofalówką `+1340` `RA-Q27`, `GN28` AirFryer `RA-Q26`, `GN83` blat wsch. `RA-Q26`, `GN27` chłodziarka `RA-Q08`, ciągły LED `Sp2b` od `PW` przez `O11` do `PE1`, LED `Sp2a`, przycisk `KL-Sp` na ścianie równolegle z `CZ4`),
  - `IS-1.13_Sanitarne_Wentylacja.{pdf,dwg}` (pomieszczenie chłodne bez pętli CO, bez pionu `S1` (P-192), wywiew `W-1.13` `50 m³/h` `2×51×132` w rogu NE nad AirFryerem `Z-6`),
  - `wyciag_instalacji.md`.

## Komplet instalacji · 25.12.2026

- Podłogówka: brak, decyzja inwestora z 25.12.2026. [CO-1.13](03_instalacje/CO-1.13_Dojscia_petli.pdf) pokazuje pięć par rur z CO01 w garażu do kuchni, jadalni, salonu i komunikacji. Przechodzą przez mur pod oknem O11 i światło D4.
- Woda, kanalizacja i rekuperacja: [IS-1.13 K1](03_instalacje/IS-1.13_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Panel HA1 nie wisi już obok spiżarni, w stałym panelu jest tylko włącznik KL25 (P-231).
- Wywiew 50 m³/h na stałe, 2 kanały (P-237).
- Włącznik KL-Sp na skrętce U/UTP Cat.6 zamiast YDYp, kabel C484 (P-234).
