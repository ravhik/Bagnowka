---
name: ergonomia-wnetrz
description: Ergonomia i projektowanie wnętrz — wysokości, odległości, strefy użytkowe mebli i urządzeń, materiały, kolory, proporcje, oś widzenia TV, komfort siedzenia i pracy. Używaj przy doborze i ustawieniu mebli, doborze wykończeń, wysokości blatów, półek, luster, obrazów, gniazd i włączników oraz przy każdej kontroli „czy to będzie wygodne”.
---

# Ergonomia i projektowanie wnętrz

## Dane wejściowe
- Wzrost i potrzeby użytkowników (brief); wymiary realnych modeli z `Srodowisko/biblioteka/katalog.yaml` — nie „typowe”.
- `materialy.yaml` (wykończenia P1, P2, Ś1, F1, F2, B1 z NCS/RAL), `wymagania.yaml` (reguły sprawdzane automatycznie).
- Przyjęta koncepcja (`Projekt wnetrz`, etapy E2–E5) — paleta i materiały są zaakceptowane.

## Procedura
1. Dla każdego mebla odczytaj strefę użytkową i serwisową z katalogu; ustaw obiekt tak, by strefy nie wchodziły w ściany ani w drogi.
2. Sprawdź ciało w ruchu: siadanie, wstawanie, otwieranie, sięganie (górna półka, tył blatu, uchwyt okna nad zlewem).
3. Sprawdź wzrok: oś ekranu względem oka, odblask okna i opraw na TV, widok z sofy na kominek i ogród.
4. Dobierz wykończenie z `materialy.yaml`. Nowy materiał = nowy wpis z NCS/RAL, producentem, klasą ścieralności/antypoślizgu i warunkami (strefa mokra, ogrzewanie podłogowe, ogień).
5. Nową regułę ergonomiczną dopisz do `wymagania.yaml` ze źródłem — wtedy pilnuje jej skrypt przy każdej zmianie.
6. Uruchom `python Srodowisko/narzedzia/kontroluj.py -v` i obejrzyj wizualizację z wysokości oczu (1,55–1,60 m).

## Kryteria odbioru
- 0 błędów w grupach „ergonomia”, „strefa”, „głowy”; każda UWAGA ma decyzję: poprawić albo przyjąć z uzasadnieniem.
- Każde wykończenie ma kod, kolor NCS/RAL i miejsce użycia; ten sam kod na rysunku, w zestawieniu i na renderze.
- Nie dodajesz elementów, których inwestor nie chce: bez sufitów podwieszanych, LED tylko w maskownicach karniszy, zabudowach i stopniach.

## Dokumentacja
- [references/wymiary.md](references/wymiary.md) — wysokości i zasięgi; które wartości są decyzją w Bagnówce.
