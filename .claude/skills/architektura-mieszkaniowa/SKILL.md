---
name: architektura-mieszkaniowa
description: Architektura budynków mieszkalnych w Polsce — rzuty, przekroje, przegrody, schody, doświetlenie, zgodność z warunkami technicznymi (WT 2026 i WT 2002). Używaj zawsze, gdy zadanie dotyczy ścian, okien, drzwi, schodów, wysokości, powierzchni pomieszczeń, kominka, przepisów budowlanych albo zmiany układu domu Bagnówka — także wtedy, gdy ktoś pyta tylko „czy tak można”.
---

# Architektura budynków mieszkalnych

Projekt ma podpisanego projektanta (PB) i konstruktora (PW K). Ten skill przygotowuje i sprawdza rozwiązania; nie zastępuje ich decyzji. Dlatego każdą ingerencję w mur, strop, otwór lub przewód kominowy opisuj jako propozycję z odesłaniem do właściwej branży.

## Dane wejściowe
- `Srodowisko/dane/projekt.yaml` — osie, zakres, stan prawny, rejestr zmian; `Srodowisko/dane/architektura.yaml` — ściany, otwory, belki, schody, kominek, posadzki.
- PB (`PB_BAGNOWKA_26_08_2026.pdf`), PW konstrukcji (`PW konstrukcji.pdf`) — tylko do odczytu.
- **Data złożenia wniosku o pozwolenie** — decyduje, które WT obowiązują. Gdy `stan_prawny.wybrane` jest puste: sprawdzaj wobec ostrzejszego z obu i napisz to w wyniku.

## Procedura
1. Ustal zakres i przeczytaj dotknięte wpisy YAML razem z rejestrem zmian — część „błędów” to świadome decyzje.
2. Porównaj geometrię z PB **i** PW K. Gdy się różnią, konstrukcja rozstrzyga o elementach nośnych; rozbieżność wpisz do rejestru (kto ma ją rozstrzygnąć: WK konstruktor, WE elektryka, WS sanitarne, AW wnętrza).
3. Wprowadź zmianę w YAML, nigdy w DWG/IFC. Wymiary w mm, w osiach budynku; prostokąty `[x0, y0, x1, y1]` w stanie surowym, tynk dolicza model.
4. Uruchom `python .claude/skills/architektura-mieszkaniowa/scripts/sprawdz_wt.py`, potem `kontroluj.py`.
5. Obejrzyj skutki na rzucie **i** w przekroju: pod biegiem schodów, pod belkami, przy ościeżach. Najwięcej kolizji powstaje w trzecim wymiarze (przykład: bieg schodów wchodzący w naroże spiżarni, P-18).
6. Dopisz wpis do `rejestr_zmian` (było / jest / dlaczego / status / rejestr).

## Kryteria odbioru
- `sprawdz_wt.py` kończy się kodem 0; każdy wymóg ma podany paragraf i wartość zmierzoną z modelu.
- Wymiary sumują się do osi; otwory podane w świetle muru, meble w świetle tynku — i rysunek mówi, które są które.
- Żadna zmiana elementu nośnego, komina, otworu w stropie nie ma statusu „wprowadzone” bez wzmianki o akceptacji branży.
- Cytat przepisu sprawdzony w pliku z `Srodowisko/normy/`, nie z pamięci.

## Dokumentacja
- [references/wt.md](references/wt.md) — paragrafy WT 2026/2002 użyte w projekcie i okres przejściowy. Czytaj przed powołaniem się na przepis.
- Pełne teksty: `Srodowisko/normy/WT_2026_tekst.txt`, `WT_2002_tekst.txt` (szukaj po `§ 63.`).
