# Generator ogrodu E6 i połączenie ogród ↔ dom

Model i generator ogrodu **E6 rev. P** (2026-12-28; rev. K zaakceptowana 2026-12-27, zmiany K → P w `e6_kosz.CHANGES`), przeniesione 2026-12-18 z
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

**Rev. L (2026-12-28, P-286):** oświetlenie włącz / wyłącz na przekaźnikach RG/IO1, oprawy z własnymi zasilaczami — `e6_osw.WYJ`, `KABLE`, `LZ`, `REZERWA`, `zasilanie_230v()`, `zasilacze()`. Usunięte `PWM`, `FEED`, `moduly_pwm()`, `zasilanie_24v()` (opisane wyżej dla rev. I i J — stan historyczny).

**Rev. P (2026-12-28, P-300…P-314):** woda ogrodu ze studni i zbiornika 5 m³, 6 sekcji nawadniania, sprawdzanie zasięgu zraszaczy, arkusz E6-13 z `e6_woda.py`; rozmieszczenie zraszaczy liczy `e6_zraszacze_opt.py`.

**Wizualizacje (2026-12-29):** wszystkie widoki rev. P. Elewacja domu w `e6_viz.py` bierze pola lameli, ościeża i lico tynku z `budynek.yaml: elewacja_lamele` (P-319, P-320), okna 220 mm za licem, szkło mleczne do +1,60 w 1.03 i 1.05 (P-321).

**Rev. K (2026-12-27):** bez winorośli i drzewa przed 1.04 (usunięte `e6_wino.py`, `e6_fwar.py`), preriowiec zamiast ostnicy, arkusze z `wlib.DRUK_A0` drukowane na A0, pozostałe napisy podniesione do 1,8 mm (`wlib.hmin`), druk skryptem `e6_druk.py`, wizualizacje w Blenderze 5.2 na karcie graficznej.

## Łańcuch (pełna przebudowa ogrodu)

Uruchamiać z tego katalogu: `..\..\.venv\Scripts\python.exe -X utf8 <moduł>.py`.

1. `e6.py` — model: strefy, nawierzchnie, rośliny, sieci, słupki, sondy + kontrole (PBC, S-01, K12, taras, wejście, plac zabaw EN 1176).
2. `e6_ros.py`, `e6_naw.py` (nawadnianie), `e6_osw.py` (oświetlenie, sceny), `e6_sun.py` (słońce).
3. Arkusze DXF do `_build/ogrod/out/`: `e6_plan.py` (E6-01, 02, 03, 05, 06), `e6_det.py` (04), `e6_wej.py` (07), `e6_front.py` (08), `e6_rab.py` (09, 10), `e6_warz.py` (11, 12). Moduły są niezależne, można je uruchomić równolegle.
4. `qa_overlap.py --lines` — kolizje opisów; musi dać 0.
5. `e6_druk.py [E6-01 …]` — CADCraft MCP: DXF → DWG i PDF do `_build/ogrod/DWG`, `_build/ogrod/PDF`; okno z obrysu arkusza, `fit: false`, A0 dla `wlib.DRUK_A0`, reszta A2.
6. `blender.exe -b -P e6_viz_blender.py -- 01:10,02:10` — wizualizacje do `_build/ogrod/out/viz` (GPU, ok. 35 s/obraz). Ustawić `BLENDER_USER_RESOURCES` na pusty katalog:
   bez tego Blender przy starcie z ustawieniami fabrycznymi odinstalowuje i odtwarza biblioteki dodatku Bonsai.
7. `e6_spojnosc.py` — model ↔ CSV ↔ DXF; musi dać „wszystko zgodne”.
8. `e6_doc.py` — CSV, podglądy, opis HTML → PDF (Edge headless) i `_build/ogrod/E6_ogrod.pdf`.
9. Publikacja: `Srodowisko\.venv\Scripts\python.exe -X utf8 Srodowisko\narzedzia\pt2\scal_dom.py --publikuj --tylko-ogrod`
   (albo bez `--tylko-ogrod` razem z tomami domu).

## Połączenie z instalacjami domu — `teren_dom.py`

- Interfejs (SSOT): `01_Baza_Domu/instalacje/teren_ogrod.yaml` — punkty elektryczne i SH, grupy oświetlenia, kanały modułów RG, trasy kablowe,
  przyłącza WOD-KAN, nawadnianie, sondy PC, klimatyzacja, sprawy konstrukcyjne. Edytowany ręcznie; po zmianie modelu ogrodu kontrola KT-01 wskaże różnice.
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
| KT-14 | jednostki AC-W2, AC-W3, AC-W17: obrys i obwód jak w klimatyzacja.yaml, płyta w opasce żwirowej |
| KT-15 | odwołania do rejestru zmian E6 istnieją; stan wdrożenia zmian w projektach domu |
| KT-16 | standardy ogrodu = standardy domu: wymiary wg PW K, ±0,00 i osie, katalog, barwa i CRI, ΔU i ρ, RCD 30 mA, YKY, L1, rezerwy, rewizja; rysunki: pismo, tabelka, wysokość napisów ≥ 1,8 mm, warstwy |
