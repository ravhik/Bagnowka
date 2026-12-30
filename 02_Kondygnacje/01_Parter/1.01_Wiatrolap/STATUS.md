# 1.01 — Wiatrołap

- **Status ogólny:** `ZATWIERDZONE_BRAMKA_1_I_2` (zatwierdzone przez inwestora 18.12.2026)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA** (`F-1.01_1.12_01_Rzut.{pdf,dwg}`, `F-1.01_1.12_02_Rozwiniecia.{pdf,dwg}`, 1:20) — układ 1:1 wg `RZUT_WERSJA 3` + przeszklona ścianka loftowa `E06` (`162,5×280 cm`, drzwi `95×276 cm`) + konsola `E01` (`110×23,5 cm`) w narożniku przy `Dz1` + pufa `E04` pod konsolą + zaoblony narożnik `R240` szafy `E12a`/`E12b` + nakładka koordynacyjna punktów EL/SH/WENT.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA** (Wariant A — pionowe lustra `38 cm + 110 cm`, gładki fornir dębowy, `119 cm` bezpiecznego dębu przed drzwiami loftowymi = `+24 cm` zapasu):
  - `06d_Wiatrolap_Sciana_Lustra_Front.png`
  - `06_Wiatrolap_101.png`
  - `06b_Wiatrolap_Zabudowa_W3.png`
- **Bramka 3 — Instalacje (`03_instalacje/`):** **SKOORDYNOWANA POKOJOWO — ROZDZIELONA BRANŻOWO (DO SCALENIA DOMU)**:
  - Elektryka i Smart Home: `IE-1.01_1.12_Elektryka_SmartHome.{pdf,dwg}` (1:20) — oś sufitu `x=10700`, `GN1` pod konsolą, `KN-P1` w strefie bezpiecznej, `W-K2` (d. `GN86`) wyłącznie jako wypust kablowy 24 V DC bez gniazda 230 V, `KL1` przy `Dz1`, `TS01` w dębowym polu ściany z lustrami, `PIR01` w narożniku N-E, `MAN01` w szafie `E12a`.
  - Ogrzewanie, woda, kanalizacja i rekuperacja: arkusze `CO-1.01` i `IS-1.01_K1`, opis niżej.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.01](03_instalacje/CO-1.01_Podlogowka.pdf), pętle CO01.06, rewizja 3. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.01 K1](03_instalacje/IS-1.01_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Czujnik temperatury ukryty w puszce za zaślepką ze szczelinami, bez pokrętła (P-231): TS01 w dębowym polu ściany z lustrami, poza zasięgiem otwartych drzwi loftowych.
- Drzwi domu otwiera odcisk palca, w zapasie kod, telefon i klucz. Zamek rygluje się sam, od środka zawsze działa klamka (P-233).
- Razem z drzwiami zamówić zamek motoryczny 12 V, przepust kablowy i przewód do czytnika. Czytnik wisi na elewacji po stronie klamki, 15 cm od otworu, 1,2 m nad podłogą, więc otwarte drzwi go nie zasłaniają. Model czytnika do doboru (P-233).
- Z panelu i telefonu drzwi domu otwierają się tylko po podaniu kodu (P-233).
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234). Lampa K1c przesunięta poza tor drzwi loftowych.

## Zmiana · 30.12.2026 (P-334)

- **Ścianka loftowa z drzwiami szklanymi `E06` zlicowana ze ścianą od holu `1.02`/`1.10` (`Y = -8574…-8524` zamiast `-8319…-8269`, przesunięcie o `25,5 cm` na południe):** znika głęboki występ muru `SW10` od strony holu, a bezpieczny zapas przed dużym lustrem `E05` rośnie ze `24 cm` do **`46 cm`**. Odświeżono rzut `F-1.01_1.12_01_Rzut` (PDF + DWG) i model 3D.
