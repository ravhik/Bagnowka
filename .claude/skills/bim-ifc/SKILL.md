---
name: bim-ifc
description: Modelowanie BIM i IFC — budowa i sprawdzanie modelu IFC4 w IfcOpenShell, przegląd w Bonsai (Blender), typy, właściwości, systemy instalacyjne, klasyfikacja, wymagania IDS, wymiana z innymi branżami. Używaj, gdy mowa o IFC, BIM, Bonsai, IfcOpenShell, modelu budynku, właściwościach elementów, przekazaniu modelu projektantowi lub wykonawcy.
---

# BIM i IFC

Model IFC jest **produktem** danych nadrzędnych, nie drugim źródłem. Zmiana wykonana w Bonsai nie wróci do YAML — oglądaj i sprawdzaj w Bonsai, edytuj w danych.

## Dane wejściowe
- Dane `Srodowisko/dane/*.yaml`, klasy IFC z katalogu biblioteki (`ifc`), `szablony/bagnowka.ids`.
- Cel wymiany: koordynacja, przedmiar, przekazanie wykonawcy — od niego zależą właściwości.

## Procedura
1. Uzupełnij dane i klasę IFC obiektu; nie używaj `IfcBuildingElementProxy`, gdy istnieje właściwa klasa.
2. `python Srodowisko/narzedzia/buduj_ifc_budynek.py` — model całego domu (dane: `dane/budynek.yaml` + pozostałe YAML): IFC4, schemat, reguły EXPRESS, IDS. Potem `kontrola_bim.py` — nałożenie na CAD i porównanie z PB i PW K; nową różnicę dopisz do `budynek.yaml → roznice_znane`. (`buduj_ifc.py` buduje tylko strefę P0.)
3. Otwórz w Bonsai w tle: `blender -b -P Srodowisko/narzedzia/blender/bonsai_budynek.py -- plik.ifc wynik.json <katalog podglądów> [projekt.blend]` i obejrzyj podglądy.
4. `python Srodowisko/narzedzia/spojnosc.py` — porównuje IFC, Bonsai, DXF, scenę i zestawienia z danymi.
5. Nowe wymaganie (np. właściwość potrzebna wykonawcy) dopisz do IDS, żeby było sprawdzane zawsze.

## Kryteria odbioru
- 0 błędów schematu i EXPRESS; wszystkie specyfikacje IDS spełnione.
- 100 % elementów danych w IFC, odchyłka położenia ≤ 2 mm; elementy przypisane do kondygnacji, przestrzeni i systemu.
- GUID-y stałe między przebudowami (uuid5 z identyfikatora) — inaczej odbiorca traci komentarze.
- Jednostki mm, układ osi 1/A opisany; orientacja i odniesienie geodezyjne podane albo jawnie oznaczone jako brak.

## Dokumentacja
- [references/ifc.md](references/ifc.md) — struktura modelu, mapowanie klas, właściwości, Bonsai i Blender MCP.
