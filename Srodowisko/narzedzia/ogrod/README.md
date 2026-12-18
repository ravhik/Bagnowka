# Generator ogrodu E6 i połączenie ogród ↔ dom

Model i generator koncepcji ogrodu **E6 rev. J** (2026-12-18; rev. H z 2026-12-12 + poprawki koordynacji ogród ↔ dom rev. I + zasilanie LED wg reguły D2 domu rev. J), przeniesione 2026-12-18 z
`C:\Projects\Bagnowka_Archiwum\v1_przed_restrukturyzacja\Projekt wnetrz\_generator` (pliki `e6*.py`, `src.py`, `wlib.py`, `qa_overlap.py`).
Zmiany przy przenoszeniu — wyłącznie ścieżki i składanie PDF:

| Plik | Zmiana |
|---|---|
| `src.py` | dokumenty wejściowe z `00_Wejscie/` (PW IS `_generator`, rev2 `_generator`, PB); wyniki do `Srodowisko/_build/ogrod/` (`src.OUTP`, `src.OUT`) |
| `wlib.py`, `e6_*.py` | katalog roboczy `out/` → `Srodowisko/_build/ogrod/out` |
| `e6_kosz.py` | kosztorys rev. G (do porównania kosztów) z `dane/E6_rev_G_kosztorys.csv` (kopia z archiwum) |
| `e6_doc.py` | składanie `E6_ogrod.pdf` przez pymupdf zamiast pypdf (pypdf nie jest w `requirements.txt`) |

Sprawdzenie po przeniesieniu (2026-12-18, Python z `Srodowisko/.venv`): 14 arkuszy DXF — geometria i teksty identyczne z wydaniem rev. H
(porównanie encji z dokładnością 0,1 mm), 17 zestawień CSV — identyczne bajt w bajt, `e6_spojnosc.py` — wszystko zgodne,
`qa_overlap.py --lines` — 0 kolizji opisów. Druku CADCraft, wizualizacji Blender i składania opisu (Edge) nie powtarzano:
opublikowane PDF, DWG i obrazy to pliki wydania rev. H (sumy SHA-256 = archiwum).

## Rev. I (2026-12-18) — poprawki koordynacji na polecenie inwestora

| Zmiana | Gdzie |
|---|---|
| Obrys domu wg projektu konstrukcyjnego: `src.obrys_domu()` liczy lico z modelu domu (rdzeń + ocieplenie PW K K-2 + 2 cm wykończenia PB); `e6.py` ma nazwane lica `X_GW`, `Y_GN`, `X_GE`, `Y_WN`, `X_WE`, `Y_104`, `X_E`, `X_E2`, `Y_S`, `Y_S2`, `X_SW`, `Y_JS`, `Y_KS`, `X_KW`, `Y_114`, `Y_PN` i od nich liczy nawierzchnie, pergolę, meble przy ścianie, punkty na elewacji; `BLD_PB_PTS` zostaje tylko do rejestru zmian | `src.py`, `e6.py`, moduły arkuszy |
| Podkład ścian na arkuszach z modelu domu (`e6.podklad()`), nie z K01 | `e6_plan.py`, `e6_wej.py` |
| Ściemnianie jak w domu: `e6_osw.PWM` (3 moduły boneIO ESP Dimmer LED gen2), `zasilacze()`, `zasilanie_24v()` (kable 24 V, ΔU ≤ 3 %, ρ = 0,0185), `moduly_pwm()`, `KLAWISZ` (KL-T) | `e6_osw.py` |
| Warstwy DXF wg `Srodowisko/szablony/standard.yaml` (`wlib.WARSTWY_STD`, zapis przez `wlib.zapisz`); tabelka z polami Adres i Format | `wlib.py`, `qa_overlap.py` |
| Rejestr zmian: nowe pozycje dopisywane na końcu (WK-E6-52, WE-E6-53…57) — numery rev. H bez zmian | `e6_doc.py` |
| `e6_doc.py` czeka, aż Edge skończy zapis PDF opisu (wcześniej składał stary plik) | `e6_doc.py` |

**Rev. J (2026-12-18):** zasilanie LED wg reguły D2 domu (Specyfikacja elektryki v1) — `e6_osw.FEED` (A: kable 24 V z ZAS-G1 w RG, ≤ 3×2,5 mm², ΔU ≤ 3 %), `e6_osw.LZ` (C: zasilacz lokalny IP67 + wzmacniacz PWM w słupkach SL2–SL4 i przy pergoli, sygnał Cat.6 z RG, 230 V z RG-Q12 przez RG/IO1.DO05, obciążenie ≤ 60 %); `zasilanie_24v()` podaje też spadek, gdyby oprawy zasilić z RG kablem 3×2,5 (uzasadnienie). Kontrola: KT-16, punkt „reguła D2”.

Nie zrobione w rev. I i J: wizualizacje (84) z rev. H — `e6_viz.py` wymaga Pythona z modułem `bpy` (brak w `Srodowisko/.venv`); pismo na arkuszach < 1,8 mm (KT-16, UWAGA).

## Łańcuch (pełna przebudowa ogrodu)

Uruchamiać z tego katalogu: `..\..\.venv\Scripts\python.exe -X utf8 <moduł>.py`.

1. `e6.py` — model: strefy, nawierzchnie, rośliny, sieci, słupki, sondy + kontrole (PBC, S-01, K12, taras, wejście, plac zabaw EN 1176). Wariant frontu: zmienna `E6_FRONT=W1…W4` (domyślnie W1).
2. `e6_ros.py`, `e6_naw.py` (nawadnianie), `e6_osw.py` (oświetlenie, sceny), `e6_sun.py` (słońce).
3. Arkusze DXF do `_build/ogrod/out/`: `e6_plan.py` (E6-01, 02, 03, 05, 06), `e6_det.py` (04), `e6_wej.py` (07), `e6_front.py` (08), `e6_rab.py` (09, 10), `e6_warz.py` (11, 12),
   `python -c "import e6_fwar; e6_fwar.sheet_13()"` (13), `python -c "import e6_wino; e6_wino.sheet_14()"` (14).
4. `qa_overlap.py --lines` — kolizje opisów; musi dać 0.
5. CADCraft MCP: DXF → DWG i PDF do `_build/ogrod/DWG`, `_build/ogrod/PDF` (nazwy jak w `e6_doc.SHEETS`), druk zawsze `fit: false`, A2.
   Okna wydruku: E6-01…03, 05, 06 `[[-9110,-47828],[32890,11572]]` 1:100 pion (`landscape: false`); E6-04 A2 poziomo 1:50;
   E6-09 `[[2750,-38650],[17600,-28150]]` 1:25; E6-10 `[[-7100,-39100],[22600,-18100]]`; E6-11 `[[11500,-37900],[41200,-16900]]`;
   E6-12 `[[0,1000],[29700,22000]]`; E6-13 i E6-14 `[[-1200,-18200],[28500,2800]]` 1:50 poziomo. Okna pozostałych arkuszy wypisują moduły (ostatnia linia wyjścia).
6. `e6_viz.py <widok> <rok>` — wizualizacje (bpy, CPU, 1–2,5 min/obraz) do `_build/ogrod/out/viz`. Wymaga Pythona z pakietem `bpy` — w `Srodowisko/.venv` go nie ma.
7. `e6_spojnosc.py` — model ↔ CSV ↔ DXF; musi dać „wszystko zgodne”.
8. `e6_doc.py` — CSV, podglądy, opis HTML → PDF (Edge headless) i `_build/ogrod/E6_ogrod.pdf`.
9. Publikacja: `Srodowisko\.venv\Scripts\python.exe -X utf8 Srodowisko\narzedzia\pt2\scal_dom.py --publikuj --tylko-ogrod`
   (albo bez `--tylko-ogrod` razem z tomami domu).

## Połączenie z instalacjami domu — `teren_dom.py`

- Interfejs (SSOT): `01_Baza_Domu/instalacje/teren_ogrod.yaml` — punkty elektryczne i SH, grupy oświetlenia, kanały modułów RG, trasy kablowe,
  przyłącza WOD-KAN, nawadnianie, sondy PC, AC-Z, sprawy konstrukcyjne. Edytowany ręcznie; po zmianie modelu ogrodu kontrola KT-01 wskaże różnice.
- `scal_dom.py` wywołuje `teren_dom.kontrole()` (KT-01…KT-15), dopisuje sekcję „5. Połączenia z terenem i ogrodem” do wyciągów pomieszczeń
  i zapisuje wyciąg strefy `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.
- Samodzielnie: `..\..\.venv\Scripts\python.exe -X utf8 teren_dom.py` (kod 1, gdy jest wynik NIE).
- Test kontroli: `Srodowisko\testy\test_teren_dom.py` — wstawia błędy w pamięci i sprawdza, że każdy jest wykryty.

| Kontrola | Co sprawdza |
|---|---|
| KT-01 | baza = model ogrodu: położenia ±1 mm, trasy, moc grup, kompletność |
| KT-02 | sekcje nawadniania = model; największa sekcja w zasięgu pompy DZ-P |
| KT-03 | obwody terenu istnieją w rejestrze rev2 |
| KT-04 | obwody w obliczeniach PT02 = rev2: numer i odbiór, zabezpieczenie, przekrój |
| KT-05 | moc opraw na obwodach ≤ moc obwodu rev2 |
| KT-06 | sondy PC: liczba i głębokość = katalog, odległości S-01 |
| KT-07 | przejście solanki trafia pod kolektor SOL w 1.14 |
| KT-08 | linia ogrodowa i dolewka wychodzą z pomieszczenia z zaworem „wyjście ogród” |
| KT-09 | kanalizacja do szamba startuje w osi pionu KS1 |
| KT-10 | przepusty przez ściany parteru: w polu jednej ściany, poza trzpieniami |
| KT-11 | lico ocieplenia w modelu domu = linie ocieplenia PW K K-2 (wektory PDF, ±10 mm); obrys w ogrodzie = model domu + 2 cm (±1 mm) |
| KT-12 | rezerwa modułów boneIO RG ≥ 30 % (IO i PWM); kanały PWM ogrodu = elektryka_sh.yaml = model |
| KT-13 | grupy ściemniane w scenach mają sprzęt jak w domu: 24 V → PWM boneIO, 230 V → Shelly TE; ≤ 5 kanałów i ≤ 10 A na stronę modułu |
| KT-14 | AC-Z rev2 w obrysie z modelu ogrodu |
| KT-15 | odwołania do rejestru zmian E6 istnieją; stan wdrożenia zmian w projektach domu |
| KT-16 | standardy ogrodu = standardy domu: wymiary wg PW K, ±0,00 i osie, katalog, barwa i CRI, ΔU i ρ, RCD 30 mA, YKY, L1, rezerwy, rewizja; rysunki: pismo, tabelka, wysokość napisów ≥ 1,8 mm, warstwy |
