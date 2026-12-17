---
name: zabudowy-stolarskie
description: Projektowanie zabudów stolarskich — kuchnie, szafy, słupki, witryny, szafki RTV, drzwi ukryte; podział na moduły, fronty, okucia (Blum), rozkrój płyt, rysunki warsztatowe, STEP dla stolarza. Używaj przy każdej szafce, froncie, blacie, cokole i okuciu oraz gdy potrzebny jest rozkrój, lista formatek lub rysunek do produkcji.
---

# Zabudowy stolarskie

Parametry ciągu (`zabudowy.yaml`) są jednym źródłem dla płyt 3D, rozkroju, widoków i STEP. Formatki nie dopisuje się ręcznie.

## Dane wejściowe
- Wymiar wnęki w świetle tynków (przed produkcją — **pomiar z natury**), krzywizny, piony instalacji, gniazda.
- Karty AGD i zlewu (wnęka, wentylacja, wycięcie), system okuć, materiały i obrzeża.
- `Srodowisko/dane/zabudowy.yaml`: `standard` (płyta 18, front 19, HDF 8, fuga 3, fuga pod blatem 4, cokół 100/50), `ciagi`, `blaty`, `okladziny`, `polki`.

## Procedura
1. Ułóż moduły od elementów sztywnych: oś zlewu = oś okna, płyta, pion, zmywarka obok zlewu. Resztę wyrównaj blendami ≥ 15 mm przy ścianach.
2. Sprawdź AGD: wnęka, drogi powietrza, gniazdo **obok** urządzenia, nie za nim.
3. Sprawdź kinematykę: szuflada przy ścianie, drzwi przy słupku, kąt otwarcia, kolizja uchwytów w narożniku.
4. Szczeliny: między frontami 3 mm, **front–blat 4 mm** (przy 1,5 mm szuflady ocierają o blat — błąd wykryty w pilotażu), za korpusami 25 mm na przewody i krzywiznę.
5. Zmień YAML → `test_model.py` (rozkrój = bryły) → `stolarka_freecad.py` (STEP, FCStd, brak przenikania płyt).
6. Narysuj arkusz warsztatowy: widok frontów, korpusy bez frontów, przekroje przez każdy typ szafki, detale 1:5, rozkrój, okucia, zasady wykonania. Wymiary w mm.

Nowe układy od P2: `REG` (regał), `WITR2` (witryna z pełnymi plecami), `PAN/SD/SR/SW/SK` (fronty ze skosem pod schodami — ciąg z polem `skos`), drzwi ukryte otwierane na zewnątrz (`drzwi.do_srodka: false`).
Błędy z P2, których nie powtarzaj: element wysuwny szerszy niż przerwa w cokole; szafki 3 × 80 w blacie 240 (zapomniane boki); linia cokołu urwana na drzwiach ukrytych; rzecz codzienna (odkurzacz) w głębi szafy za rzadko używaną; płyta narysowana jako bryła bez wiersza w rozkroju (pilnuje tego `zabudowa.rozkroj_a_model` w `test_model.py` — płyty ze skosem dopisuj przez `formatka()`).

## Kryteria odbioru
- 0 przenikań płyt poza połączeniami na nut i wręb; liczba brył STEP = liczba formatek.
- Suma modułów i blend = wymiar wnęki; każdy wymiar na rysunku leży na krawędzi modelu (`kontrola_rysunkow.py`).
- Rozkrój podaje wymiar, grubość, materiał, obrzeże, moduł; czego nie wiesz (np. tył szuflady), piszesz „wg karty Blum”, nie zgadujesz.
- Rysunek ma adnotację o pomiarze z natury i stan „nie do realizacji”, dopóki inwestor nie zatwierdzi.

## Dokumentacja
- [references/standard.md](references/standard.md) — płyty, okucia, nawiasy wymiarowe, AGD, lista kontrolna przed produkcją.
