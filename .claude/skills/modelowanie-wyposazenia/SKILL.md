---
name: modelowanie-wyposazenia
description: Realistyczne modelowanie mebli, AGD, armatury, osprzętu, rozdzielnic, opraw i urządzeń technicznych oraz prowadzenie lokalnej biblioteki obiektów (2D, 3D, metadane, strefy użytkowe i serwisowe). Używaj, gdy trzeba dodać, poprawić albo zamienić dowolny przedmiot w projekcie, sprawdzić jego wymiary u producenta lub gdy render czy rysunek pokazuje „klocek” zamiast produktu.
---

# Modelowanie wyposażenia i biblioteka

Każdy obiekt ma **jeden opis kształtu** w `Srodowisko/narzedzia/bagnowka/obiekty.py`. Z niego powstaje bryła 3D, rzut i widoki. Dzięki temu symbol na rysunku nie może mieć innego wymiaru niż model — nie dorysowuj osobnych symboli 2D mebli.

## Dane wejściowe
- Producent, model, karta katalogowa lub rysunek techniczny (szer. × gł. × wys., odstępy montażowe, przyłącza). Link zapisz w `zrodlo`.
- Sposób montażu (podłoga, ściana, sufit, zabudowa), strona frontu, punkt odniesienia.

## Procedura
1. Znajdź wymiary u producenta; gdy się nie da — u sprzedawcy; gdy produkt nie jest wybrany — obiekt referencyjny. Poziom zaufania zapisz w `wer`: `producent` > `handlowe` > `projekt` > `referencyjne`.
2. Dodaj wpis w `biblioteka/katalog.yaml`: id, nazwa, producent, model, `wym`, `wer`, `zrodlo`, strefy `uzyt` i `serw` (prostopadłościany w układzie obiektu), `odst`, `przyl`, `ifc`.
3. Dodaj funkcję `@ob("ID")` w `obiekty.py`. Układ lokalny: front do −y; obiekty ścienne mają tył w y = 0, wolnostojące są wyśrodkowane; mm. Buduj z `pudlo`, `poducha`, `walec`, `toczony`, `rura`, `wyciag` — zamknięte bryły.
4. Detale, które widać z 1–3 m, modeluj (szczeliny, promienie, uchwyty, nóżki, przyciski); niewidoczne opisz w metadanych. Pierścień rób przez `wyciag` z otworem — `toczony` zasklepia środek krążkiem.
5. Test: `python Srodowisko/testy/test_ksztalt.py`, `test_biblioteka.py`, potem `narzedzia/biblioteka.py` (zapisuje `rzut.dxf`, `widok.dxf`, `model.glb`, `meta.json`).
6. Wyrenderuj zbliżenie (`narzedzia/podglad.sh V06 60 1300`) i obejrzyj je. Test geometrii nie wykryje, że przedmiot wygląda źle.

## Kryteria odbioru
- Gabaryt bryły = `wym` z katalogu (± 1 mm), bryły zamknięte, objętość dodatnia, test 0 błędów.
- Obiekt ma rzut, widok, model GLB, metadane, strefę użytkową **i** serwisową oraz źródło wymiarów.
- Obiekty `referencyjne` są tak opisane w zestawieniu — nie udają wybranego produktu.
- Nie kopiujesz cudzych modeli 3D bez licencji; model z zewnątrz wymaga zapisanej licencji i sprawdzenia skali.

## Dokumentacja
- [references/biblioteka.md](references/biblioteka.md) — pola katalogu, układ lokalny, klasy IFC, lista kategorii i typowe błędy.
