# 03 — Teren i ogród (strefa zewnętrzna)

- **Status ogólny:** `E6_REV_J_CZEKA_NA_AKCEPTACJE` — koncepcja ogrodu E6 rev. J z 2026-12-18 = rev. H (2026-12-12) + poprawki koordynacji ogród ↔ dom (rev. I) + zasilanie LED wg reguły D2 domu (rev. J), polecenia inwestora z 2026-12-18.
- **Karta strefy:** [`teren.yaml`](teren.yaml) — arkusze, decyzje inwestora, sprawy otwarte. Geometria i rośliny: model `Srodowisko/narzedzia/ogrod/e6.py`.
- **Instalacje terenu i połączenia z domem:** [`01_Baza_Domu/instalacje/teren_ogrod.yaml`](../../01_Baza_Domu/instalacje/teren_ogrod.yaml) → kontrole KT-01…KT-16 w [`03_instalacje/wyciag_instalacji.md`](03_instalacje/wyciag_instalacji.md) (generuje `scal_dom.py`).
- **Tom:** `03_Projekt_Techniczny_Domu/07_Zagospodarowanie_Terenu_i_Ogrod/19_Projekt_Zagospodarowania_Terenu_i_Ogrodu_E6_revJ.pdf` (opis 38 stron + 14 arkuszy A2), DWG, PDF arkuszy, 17 zestawień CSV.

## Bramki
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** E6-01 plan zagospodarowania, E6-07 strefa wejścia — czeka na akceptację rev. J.
- **Bramka 2 — Zieleń, materiały i wizualizacje (`02_zielen/`):** E6-02, E6-04, E6-08…E6-14 + 84 wizualizacje (z rev. H) — czeka na akceptację rev. J.
- **Bramka 3 — Instalacje (`03_instalacje/`):** E6-03 sondy i sieci, E6-05 nawadnianie, E6-06 oświetlenie, gniazda i krany. Interfejs z domem zapisany w bazie.
  Kontrola 2026-12-18 po poprawkach: KT-01…KT-14 OK, KT-15 UWAGA (stan wdrożenia rejestru), KT-16 UWAGA (pismo na arkuszach < 1,8 mm — patrz niżej).

## Polecenie inwestora 2026-12-18 i co zrobiono (rev. I)
„Popraw te błędy. Jeśli chodzi o budynek, jako ostateczne wymiary przyjmij projekt konstrukcyjny, bo to on będzie stanowił podstawę dla wykonawcy. Upewnij się również, że do wykonania projektu ogrodu przyjęte są te same standardy co do budynku.”

| Nr | Było (rev. H) | Jest (rev. I) | Kontrola |
|---|---|---|---|
| KT-11 | Obrys domu w ogrodzie z PB A01 — lico 40–130 mm dalej od domu niż w PW K | Obrys z modelu domu: rdzeń i ocieplenie parteru wg PW K K-2 (EPS 20 cm, przy narożach skrzydła wsch. i salonu 25 cm) + 2 cm warstwy wykończeniowej wg PB. Od nowego lica liczone: tarasy, chodnik (1,08 m), tarasik (1,57 m), podest (5,36 m), pergola (10,22 × 4,12), grill, skrzynia, kanapa, rury spustowe, AC-Z i punkty na elewacji. Podkład ścian na arkuszach z modelu domu zamiast K01 | OK: 22 odcinki elewacji = linie ocieplenia PW K K-2 (±10 mm), ogród = model domu |
| KT-13 | 11 z 12 grup ściemnianych w scenach na przekaźnikach RG/IO1.DO03–DO06 albo bez przydziału | Standard domu dla LED 24 V: 3 moduły boneIO ESP Dimmer LED gen2 w RG-A (PWM1: LB, LW, DOJ, DRF, ELW; PWM2: PG1, PG2, EL, GIR; PWM3: DRO, TRA, SZK; rezerwa 37,5–62,5 %), klawisz KL-T na tarasie (wejścia PWM2, L1). Moduły dopisane do `elektryka_sh.yaml` | OK |
| D2 (rev. J) | Rev. I: wszystkie zasilacze w RG, kable 24 V do 47 m (YDY 3×6 do pergoli, YKY 4×4 do SL2) | Reguła D2 domu: w słupkach SL2–SL4 i przy pergoli zasilacz lokalny IP67 (60/40/40/240 W, obciążenie ≤ 60 %) ze wzmacniaczem PWM — z RG tylko sygnał po Cat.6 i 230 V z RG-Q12 przez RG/IO1.DO05; z RG (ZAS-G1 240 W) tylko oprawy przy domu, front i rabata zach., kable ≤ 4×1,5 mm², ΔU ≤ 2,80 %. Z RG kablem 3×2,5 pergola miałaby 6,27 %, SL2 3,19 % | KT-16 OK (punkt D2) |
| KT-04 | Obliczenia PT02: RG-Q07 „Wallbox”, RG-Q04 „RPral”, RG-Q05 „PC”; RG-Q01 C25/6 mm²; RA-Q21 2,5 mm²; RP-Q10 | `obliczenia_pt2.py` wg rev2: RG-Q03 wallbox C20 YDY 5×6, RG-Q33 RPral C25 5×6, RG-Q31 sprężarka PC C16 5×4, RG-Q01 C40 5×10, RA-Q21 5×4, RPral-Q10. Kontrola sprawdza teraz także zabezpieczenie i przekrój | OK (9 obwodów zgodnych z rev2) |
| KT-10 | GN-W1/W2 w trzpieniach, GN-K2 bez muru, EL1 w osi SW18, DOL w murze SZ9, K-Z i K-SL3 na stykach ścian | GN-W1/W2 y −4,00; GN-K2 przepust przez SZ5 na y −17,25 (kabel 0,44 m w EPS); EL1 x 13,25; DOL x 0,70; K-Z y −6,50; K-SL3 przez przepust K-Z z garażu; nowy KL-T | OK (17 przepustów w polu jednej ściany) |
| KT-15 | 51 zmian E6 poza tomami domu | Rejestr 57 pozycji (rev. I: WK-E6-52, WE-E6-53…57); w bazie domu wdrożone moduły RG/PWM, zwolnione wyjścia, obwody PT02. Reszta czeka na akceptację E6 | UWAGA (stan wdrożenia) |
| KT-16 (nowa) | — | Standardy ogrodu = standardy domu: wymiary wg PW K, ±0,00 i osie, katalog (boneIO PWM / Shelly), 2700 K i CRI ≥ 90, ΔU ≤ 3 % i ρ = 0,0185, RCD 30 mA, YKY w gruncie, L1, rezerwy ≥ 30 %; rysunki: Arial, tabelka z polami Adres i Format, warstwy wg `szablony/standard.yaml` (dodana gałąź Z — teren i zieleń) | UWAGA: pismo < 1,8 mm |

## Do decyzji inwestora
- **Pismo na arkuszach E6 (KT-16):** 2164 z 3675 napisów ma 1,2–1,7 mm, a standard rysunków domu wymaga ≥ 1,8 mm. Podniesienie pisma wymaga nowego układu arkuszy.
  **Rekomendacja:** plany 1:100 (E6-01…03, 05, 06) na A1, tabele i legendy na osobnym arkuszu zestawień; ok. 1 dzień pracy z ponownym drukiem i kontrolą.
- **Akceptacja E6 rev. I** — potem wdrożenie pozostałych zmian WE/WS/WK z rejestru do tomów PT02 (elektryka, WOD-KAN, CO) i konfiguracji ESPHome modułów RG/PWM1–3.
- Sprawy otwarte z opracowania: `teren.yaml` → `do_potwierdzenia`. Wśród nich: zgoda projektanta PB na nawiezienie ogrodu; nośność pergoli i płyty pod jacuzzi; model KL-T i zasilaczy 24 V.

## Czego nie zrobiono
- Wizualizacje (84) są z rev. H i nie były renderowane ponownie. Generator `e6_viz.py` wymaga Pythona z modułem `bpy`, którego nie ma w `Srodowisko/.venv`. Dom na obrazach ma obrys z PB A01, różnice lica wynoszą do 13 cm.
- Nie uruchomiono `scal_dom.py --model` ani nie wydano tomów domu (w tym tomu 11 z poprawionymi obliczeniami).

## Uwagi inwestora (do wpisania / doprecyzowania)
- _(Wpisz tutaj decyzje i poprawki dla terenu i ogrodu)_

## Decyzje inwestora · 26.12.2026 (P-224)

- Bez winorośli. Rysunki E6 rev. J jeszcze ją pokazują, zniknie w następnej rewizji.
- Podniesienie terenu o 0,4–0,6 m po zgodzie projektanta.
- Bez drzewa przed oknem gabinetu (wariant W4). Rysunki E6 rev. J jeszcze je pokazują, zniknie w następnej rewizji.
- Furtkę domownik otwiera kodem lub telefonem, gościom otwiera się z panelu albo telefonu, można nadać kod czasowy. Stacja w słupku potrzebuje klawiatury kodowej (P-233).
