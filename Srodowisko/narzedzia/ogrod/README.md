# Generator ogrodu E6 i połączenie ogród ↔ dom

Model i generator koncepcji ogrodu **E6 rev. H** (2026-12-12), przeniesione 2026-12-18 z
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
6. `e6_viz.py <widok> <rok>` — wizualizacje (bpy, CPU, 1–2,5 min/obraz) do `_build/ogrod/out/viz`.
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
| KT-04 | numery obwodów terenu w obliczeniach PT02 = rev2 |
| KT-05 | moc opraw na obwodach ≤ moc obwodu rev2 |
| KT-06 | sondy PC: liczba i głębokość = katalog, odległości S-01 |
| KT-07 | przejście solanki trafia pod kolektor SOL w 1.14 |
| KT-08 | linia ogrodowa i dolewka wychodzą z pomieszczenia z zaworem „wyjście ogród” |
| KT-09 | kanalizacja do szamba startuje w osi pionu KS1 |
| KT-10 | przepusty przez ściany parteru: w polu jednej ściany, poza trzpieniami |
| KT-11 | obrys budynku w modelu ogrodu = lico ocieplenia w modelu domu (±30 mm, założenie) |
| KT-12 | rezerwa modułów boneIO RG ≥ 30 % po zmianach E6 |
| KT-13 | grupy oświetlenia ściemniane w scenach mają sprzęt do ściemniania |
| KT-14 | AC-Z rev2 w obrysie z modelu ogrodu |
| KT-15 | odwołania do rejestru zmian E6 istnieją; stan wdrożenia zmian w projektach domu |
