# 03 — Teren i ogród (strefa zewnętrzna)

- **Status ogólny:** `E6_REV_H_CZEKA_NA_AKCEPTACJE` — koncepcja ogrodu E6 rev. H z 2026-12-12, przeniesiona do repozytorium 2026-12-18 bez zmian treści (pliki = wydanie rev. H, sumy SHA-256 sprawdzone).
- **Karta strefy:** [`teren.yaml`](teren.yaml) — arkusze, decyzje inwestora, sprawy otwarte. Geometria i rośliny: model `Srodowisko/narzedzia/ogrod/e6.py`.
- **Instalacje terenu i połączenia z domem:** [`01_Baza_Domu/instalacje/teren_ogrod.yaml`](../../01_Baza_Domu/instalacje/teren_ogrod.yaml) → kontrole KT-01…KT-15 w [`03_instalacje/wyciag_instalacji.md`](03_instalacje/wyciag_instalacji.md) (generuje `scal_dom.py`).
- **Tom:** `03_Projekt_Techniczny_Domu/07_Zagospodarowanie_Terenu_i_Ogrod/19_Projekt_Zagospodarowania_Terenu_i_Ogrodu_E6_revH.pdf` (49 stron: opis + 14 arkuszy A2), DWG, PDF arkuszy, 17 zestawień CSV.

## Bramki
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** E6-01 plan zagospodarowania, E6-07 strefa wejścia — czeka na akceptację rev. H.
- **Bramka 2 — Zieleń, materiały i wizualizacje (`02_zielen/`):** E6-02, E6-04, E6-08…E6-14 + 84 wizualizacje — czeka na akceptację rev. H.
- **Bramka 3 — Instalacje (`03_instalacje/`):** E6-03 sondy i sieci, E6-05 nawadnianie, E6-06 oświetlenie, gniazda i krany. Interfejs z domem zapisany w bazie;
  kontrola 2026-12-18: **OK 10, UWAGA 3, NIE 2**. Bramki nie zamykać, dopóki KT-04 i KT-13 mają wynik NIE.

## Ustalenia koordynacji ogród ↔ dom (2026-12-18) — do decyzji, z rekomendacją
Nic z poniższego nie zostało zmienione w projekcie — to propozycje do zatwierdzenia.

| Nr | Ustalenie | Rekomendacja | Kto |
|---|---|---|---|
| KT-13 | 11 z 12 grup oświetlenia ogrodu jest w scenach E6 ściemnianych (5–40 %), a sterowanie E6/rev2 to wyjścia przekaźnikowe boneIO (RG/IO1.DO03–DO06) albo brak przydziału. W RG nie ma kanałów ściemniania. | **A:** ściemnianie po stronie 230 V — zasilacze 24 V ściemnialne (ściemnianie fazowe) + Shelly Pro Dimmer 2PM w RG, jak w domu (lokalna autonomia L0/L1 bez HA); osobna żyła sterowana na grupę w kablach do słupków SL2–SL4. Przy 11 grupach i rezerwie ≥ 30 % potrzeba 8 urządzeń (16 kanałów). Alternatywy: B — sterowniki PWM przy zasilaczach w słupkach (elektronika w ogrodzie), C — sceny tylko wł./wył. (zmiana E6-06). Rekomendacja wstępna — do potwierdzenia przez projektanta WE/SH. | projektant SH + ogrodu → inwestor |
| KT-04 | Obwód RG-Q07 w obliczeniach PT02 (`obliczenia_pt2.py`, spadki napięć) opisany jako „Wallbox W8”, a w rev2 i w E6 to pergola W19 (wallbox w rev2 = RG-Q03, C20 3P, YDY 5×6). Ta sama niezgodność poza ogrodem: RG-Q04, RG-Q05. | Przyjąć numerację rev2 jako obowiązującą (PW elektryki; odwołuje się do niej E6) i poprawić tabelę obwodów w obliczeniach PT02 — osobna zmiana w tomie 11, poza zakresem ogrodu. | projektant WE |
| KT-10 | Przepusty: GN-W1 i GN-W2 (h 0,40, y −3,90) wypadają w trzpieniach T-0.3 i T-0.4 (y −3,92…−3,68); GN-K2 (y −17,69) stoi przed narożem ocieplenia — za puszką nie ma muru; EL1 w osi nośnej SW18; DOL (x 0,00) biegłby w murze SZ9; K-Z (y −7,00) na styku SZ9 i SW01c; K-SL3 (y −9,60) w narożu SZ9 / SZ19. | GN-W1/W2 → y −4,00; GN-K2 zostaje (przesunięcie w pole muru SZ5, y ≥ −17,30, chowa je za oparciem kanapy) — przepust przez SZ5 na y ≈ −17,25 i kabel w warstwie ocieplenia do puszki na bloczku montażowym; EL1 → ≥ 0,2 m od osi SW18; DOL → x ≈ 0,70 obok WYJ-OG; K-Z → y ≈ −6,50 (garaż, bliżej RG); K-SL3 → pole ściany SZ9 w 1.14 (np. y −9,25) albo wspólnie z K-Z. Każde z tych położeń sprawdzone tą samą kontrolą: w polu jednej ściany, poza trzpieniami. | projektant WE / IS + konstruktor |
| KT-11 | Obrys budynku w modelu ogrodu (lica z PB A01) leży 50–100 mm dalej od domu niż lico ocieplenia w modelu domu (K01, PW K) na 6 elewacjach. | Ustalić jedno lico (warstwy elewacji z lamelami?) i przepisać obrys w `e6.py` z `budynek.yaml`; tarasy, opaska i punkty elewacji przesuną się o ≤ 10 cm. | autor PB + projektant ogrodu |
| KT-15 | 51 zmian międzybranżowych E6 (WE 24, WS 18, WK 9) nie jest jeszcze w tomach PT02 (WOD-KAN, CO, elektryka, SH). | Po akceptacji E6 rev. H wprowadzić rejestr do tomów 07, 08, 11, 12 i do `elektryka_sh.yaml` (moduły RG). | inwestor → projektanci |

## Sprawy otwarte E6 rev. H (z opracowania)
Pełna lista z adresatami: `teren.yaml` → `do_potwierdzenia`. Najważniejsze dla inwestora: winogrona trujące dla psa (JRT); świdośliwa W1 zabiera 27 % nieba w oknie 1.04 po 10 latach (W2: 9 %); zgoda projektanta PB na nawiezienie ogrodu; nośność pergoli i płyty pod jacuzzi (konstruktor).

## Uwagi inwestora (do wpisania / doprecyzowania)
- _(Wpisz tutaj decyzje i poprawki dla terenu i ogrodu)_
