# 1.11 — Kuchnia

- **Status ogólny:** `ZATWIERDZONE_BRAMKA_1_I_2` (opracowanie `P4 F` zintegrowane do projektu domu 18.12.2026)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA** (`P4-02`, `P4-03`, `P4-04`, `P4-08`, `P4-11` w parach `.pdf` + `.dwg` + `23_rzut_P4_F.png`) — układ `P4 F`: ciąg okienny ze zlewem `BLANCO ETAGON 700-U` + filtr `Aquaphor Morion` + zmywarka + indukcja + okap dachowy, półwysep z blatem kamiennym `B1` (`Technistone Noble Ivory White`) i 3 hokerami, wysoka zabudowa kaszmirowa z piekarnikiem `NEFF Slide&Hide`, lodówką `Haier 70` bez blendy, kącikiem kawowym i ukrytymi drzwiami do spiżarni (otwierane do wewnątrz).
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA** (komplet 12 ujęć z `P4 F`: `01_kuchnia_od_jadalni.png`, `03_wysoka_zabudowa.png`, `04_wejscie_do_kuchni.png`, `05_polwysep_bok_kamienny.png`, `06_polwysep_od_stolu.png`, `07_polwysep_od_zlewu.png`, `08_zaslona_zsunieta.png`, `09_zaslona_rozsunieta.png`, `10_kacik_kawowy.png`, `12c_spizarnia_i_piekarnik_otwarte.png`, `20_szuflady.png`, `21_wieczor_gotowanie.png`).
- **Bramka 3 — Instalacje (`03_instalacje/`):** **SKOORDYNOWANA POKOJOWO (DO SCALENIA DOMU)** — opublikowane arkusze wykonawcze `P4-12_Punkty_Elektryczne.{pdf,dwg}`, `P4-13_Oswietlenie_Sterowanie.{pdf,dwg}`, `P4-14_WodKan_Wentylacja.{pdf,dwg}` + `wyciag_instalacji.md` + konfiguracje BoneIO/ESPHome `P4 F` (do potwierdzenia w etapie scalania: kompensacja okapu `Z-7` i bateria `BLANCO CATRIS-S` / `Aquaphor`).
- **Źródło geometrii SSOT:** `Srodowisko/dane/zabudowy.yaml`, `wyposazenie.yaml` (wariant `F`); bryły FreeCAD/STEP (`KA, KB, KC, KD, KK, KS`) w archiwum `Pilotaz P4 projekt docelowy/Stolarka CAD/`.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.11](03_instalacje/CO-1.11_Podlogowka.pdf), pętle CO01.01, CO01.03, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.11 K1](03_instalacje/IS-1.11_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.11 K1](03_instalacje/IE-1.11_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).
