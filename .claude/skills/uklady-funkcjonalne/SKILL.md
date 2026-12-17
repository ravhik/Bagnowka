---
name: uklady-funkcjonalne
description: Projektowanie układów funkcjonalnych mieszkania — rozmieszczenie stref, kuchnia i trójkąt roboczy, spiżarnia, jadalnia, salon, ciągi komunikacyjne, przechowywanie, drogi „zakupy → spiżarnia → kuchnia → stół”. Używaj przy każdej propozycji ustawienia mebli lub zmianie układu pomieszczenia, porównywaniu wariantów oraz gdy ktoś mówi, że coś „nie działa”, „jest ciasno” albo „nie ma gdzie postawić”.
---

# Układy funkcjonalne

Układ ocenia się po tym, co domownicy robią, a nie po tym, czy meble się mieszczą. Najpierw opisz czynności, potem przypisz im miejsce, dopiero na końcu rysuj.

## Dane wejściowe
- Brief inwestora: `Bagnowka_wnetrza_ogrod_zlecenie_dla_agenta.md` i ustalenia ze spotkań (rejestr zmian P-xx, `Projekt wnetrz/CSV`).
- `architektura.yaml`, `wyposazenie.yaml`, `zabudowy.yaml`; skład rodziny, nawyki, sprzęt posiadany (patrz brief).
- Otwory i kierunki otwierania, instalacje, których nie wolno przenosić bez zgody (piony, płyta, zlew, komin).

## Procedura
1. Wypisz scenariusze dnia (śniadanie w pośpiechu, gotowanie we dwoje, zakupy z garażu przez O11, goście, film, sprzątanie robotem). Każdy scenariusz = droga na rzucie.
2. Sprawdź, gdzie drogi się krzyżują: otwarte drzwi lodówki, piekarnika, zmywarki i szuflady muszą zostawić przejście albo kolizja musi być świadoma.
3. Zmierz układ: `python .claude/skills/uklady-funkcjonalne/scripts/uklad_kuchni.py` i `kontroluj.py` (grupy „ergonomia”, „strefa”); `kinematyka_kuchni.py` otwiera każdy front w 4 położeniach i liczy wolne przejście.
4. Gdy są warianty, porównaj je na tych samych miarach (tabela: przejścia, długość blatu, pojemność, kolizje, koszt zmian instalacji). Daj jedną rekomendację i powód. Warianty opisuje `bagnowka/warianty.py` (funkcja zmieniająca dane w pamięci).
5. Sprawdź układ w trzech stanach: normalny, rozłożony (stół 340), wszystko otwarte.
6. Zmianę wpisz do YAML i rejestru; przekaż branżom, których dotyczy (gniazda, oprawy, nawiewy idą za meblami).

7. Stronę zawiasu lodówki i drzwi ukrytych wybieraj z liczb: `kinematyka.przejscia(m)` (najwęższe wejście w kolejnych stanach), `kinematyka.pary(m)` (co się wyklucza), `kinematyka.przyciski(m)`. W P2 zmiana zawiasu lodówki dała 71 zamiast 23 cm przejścia.

8. Policz codzienne sytuacje z ludźmi przy urządzeniach: `scenariusze_p3.py` (najszerszą drogę szuka `scenariusze.droga`). Nowy układ dopisz jako wariant i porównaj tą samą miarą. W P2 wszystkie kontrole geometryczne były zielone, a obok osoby przy piekarniku zostawało 15 cm.
9. Zanim zaproponujesz drzwi na zewnątrz, sprawdź głębokość zabudowy przed ścianą: skrzydło w licu frontów może schować się w tym tunelu.

## Kryteria odbioru
- Każdy scenariusz z briefu ma wykonalną drogę; przejścia główne ≥ 90 cm, robocze w kuchni ≥ 90 (dwie osoby ≥ 120).
- Suma trójkąta roboczego 4,0–6,6 m, blat między zlewem a płytą ≥ 60 cm (zalecane 90), odkładczy ≥ 30 cm po obu stronach płyty.
- Układ nie kłóci się z decyzją inwestora; jeśli kwestionujesz decyzję, napisz to wprost jako propozycję.
- Wartości pochodzą ze skryptu, nie z oceny „na oko”.

## Dokumentacja
- [references/miary.md](references/miary.md) — miary stref, przejść i składowania z podaniem, które są przepisem, a które zaleceniem.
