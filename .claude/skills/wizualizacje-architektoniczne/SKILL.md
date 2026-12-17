---
name: wizualizacje-architektoniczne
description: Wizualizacje architektoniczne w Blenderze (Cycles) — kadry wnętrz, światło dzienne i wieczorne sceny, materiały PBR, ekspozycja i balans bieli, rendery zgodne z projektem. Używaj przy każdym renderze, wizualizacji, „pokaż jak to będzie wyglądać”, porównaniu wariantów na obrazie oraz ocenie jakości istniejących renderów.
---

# Wizualizacje architektoniczne

Render ma pokazywać projekt, a nie go upiększać: geometria, oprawy (lm, K, rozsył) i poziomy scen pochodzą z danych. Nie dostawiaj świateł i mebli, których w projekcie nie ma; światło pomocnicze wolno dać tylko poza strefą (hol) i trzeba to napisać.

## Dane wejściowe
- `scena.npz/json` z `bagnowka.scena.zapisz(Model(), …)`; `materialy.yaml`; sceny oświetleniowe z `instalacje.yaml`.
- Cel obrazu (decyzja inwestora, kontrola, prezentacja), kadr, pora dnia, scena światła.

## Procedura
1. Odśwież scenę z danych (nigdy nie renderuj starej).
2. Kadr: kamera 1,50–1,60 m, obiektyw 18–24 mm dla wnętrza, piony pionowe, przesunięcie zamiast pochylenia. Pokaż to, o czym ma zdecydować odbiorca.
3. Próba: `bash Srodowisko/narzedzia/podglad.sh V01,V06 40 1100`.
4. Oceń liczbowo: `python .claude/skills/wizualizacje-architektoniczne/scripts/ocena_renderu.py <katalog>`; oceń wzrokowo według listy z [references/render.md](references/render.md).
5. Render końcowy: `blender -b --factory-startup -P Srodowisko/narzedzia/blender/render.py -- <scena> <katalog> V01,… --s 220 --w 1920`. Kuchnia: `scena_kuchni.py`, potem `render_kuchnia.py` (kadry R01–R09, okleina i dekoracje CC0 z `pobierz_zewnetrzne.py`, stan otwarty szuflad, rzut ortogonalny).
   Duże powierzchnie dębu: okleina cięta prosto (`dab_prosty` w `render_p3.py`); fotografia z „płomieniami” powtarza się na każdym froncie i wygląda monotonnie.
   Od P2: `scena_kuchni.py` (warianty i stany otwarcia), potem `renderuj_p2.py podglad` (wszystkie kadry ok. 10 min) i dopiero po kontrolach geometrii `renderuj_p2.py final` (ok. 4–5 min na kadr; `--ponow` nadpisuje). Warianty porównuj z tych samych kamer (C1–C4). Elewacja ortogonalna E1 najszybciej pokazuje błędy linii i podziałów.
6. Obejrzyj każdy plik w pełnym rozmiarze; popraw model w bibliotece, jeśli przedmiot wygląda sztucznie.

## Kryteria odbioru
- `ocena_renderu.py` bez uwag; brak dominanty barwnej, prześwietleń i szumu.
- Każdy element kadru istnieje w danych; sceny wieczorne mają poziomy ze scen HA.
- Podpis: numer widoku, pora/scena, rewizja danych. Tło za oknem oznaczone jako poglądowe.
- Tekstury i HDRI z licencją (obecnie Poly Haven CC0 i materiały proceduralne).

## Dokumentacja
- [references/render.md](references/render.md) — ustawienia, widoki, lista kontrolna, ograniczenia sprzętu.
