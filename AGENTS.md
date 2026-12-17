# Projekt Bagnówka — instrukcja dla agentów

Dom jednorodzinny (parter + poddasze, dz. 21/27, Białystok). Język pracy i dokumentów: **polski**. Inwestor oczekuje jakości dokumentacji wykonawczej, pełnych tabel i rozwiązań sprawdzonych, nie szkiców.

## 1. Jedno źródło danych
Budynek (ściany, konstrukcja, dach, stolarka — wszystkie kondygnacje) i strefa dzienna (1.09, 1.10, 1.11, 1.13) są opisane w `Srodowisko/dane/*.yaml` i `Srodowisko/biblioteka/katalog.yaml`. Z nich powstają rysunki, IFC, wizualizacje, schematy, zestawienia i konfiguracja automatyki.

- Zmieniaj YAML (albo generator), **nigdy** DWG, IFC, CSV ani YAML ESPHome — zostaną nadpisane.
- Po zmianie: `python Srodowisko/narzedzia/buduj.py` (Python z `Srodowisko/.venv/Scripts/python.exe -X utf8`). Wybrane kroki: `buduj.py model zestawienia` — podmienią swoje wiersze w `wyniki_testow.csv`. Potem CADCraft (DWG, PDF) → `pdf_obraz.py` → `raport_p2.py` → `komplet.py`.
- Każda zmiana względem przyjętych dokumentów ma wpis P-xx w `projekt.yaml → rejestr_zmian` (było, jest, dlaczego, status, adresat).
- Bieżąca praca: **P3 — koncepcja** w `Pilotaz P3 koncepcja/` (10 arkuszy P3-01…P3-10, raport, rendery), oddana 2026-12-14, czeka na wybór inwestora. Wymagania: `Srodowisko/dane/brief_P3.md`, rozwiązania i uzasadnienia: `koncepcja_P3.md`. Ostatnie pełne wydanie: P2 (`Pilotaz P2 kuchnia-spizarnia-schody/`). Wydań P0, P1 i P2 nie zmieniaj; ich dane są w `_archiwum/`.
- Warianty: dane nadrzędne = **W2** (od P3); nakładki `dane/wariant_W3.yaml`, `wariant_B.yaml`, `wariant_L.yaml`, `wariant_D.yaml`, łączone znakiem plus: `Model(wariant="W3+B")` albo `BAG_WARIANT`. Zmianę wspólną wpisuj do danych nadrzędnych.
- Potok koncepcji: `scena_kuchni.py` → `renderuj_p3.py podglad|final` → `scenariusze_p3.py` → `analiza_p3.py` → `rysuj.py` → CADCraft → `pdf_obraz.py` → `raport_p3.py`. `buduj.py`, `zestawienia.py`, `automatyka.py` i `komplet.py` są jeszcze ustawione na P2 — dostosować po wyborze koncepcji.
- Pozostałe pomieszczenia: obowiązują dotychczasowe projekty (tabela niżej) do czasu migracji po akceptacji pilotażu.

| Dane | Zawartość |
|---|---|
| `projekt.yaml` | osie, zakres, stan prawny, źródła, rejestr zmian |
| `budynek.yaml` | cały dom: rzędne, ściany, otwory, trzpienie, fundamenty, dach, pomieszczenia, znane sprzeczności dokumentów |
| `architektura.yaml` | ściany, otwory, belki, schody, kominek, posadzki, karnisze |
| `wyposazenie.yaml`, `zabudowy.yaml` | meble i sprzęt; ciągi, moduły, blaty, okładziny |
| `instalacje.yaml`, `sprzet_automatyki.yaml` | punkty, oprawy, LED, sceny, obwody, moduły; zaciski boneIO |
| `materialy.yaml`, `wymagania.yaml` | wykończenia; reguły sprawdzane automatycznie ze źródłem |

## 2. Dokumenty tylko do odczytu
PB, PW konstrukcji, PT IS, `Projekt wykonawczy rev1/rev2`, `Projekt sanitarny`, `Projekt wnetrz` (E0–E6). Zmiana przyjętego dokumentu wymaga zgody inwestora — przygotuj propozycję w rejestrze.
**Nie rozpoczynaj przebudowy dokumentacji całego domu, dopóki inwestor nie zaakceptuje pilotażu.**

## 3. Skille (`.claude/skills/`)
Przeczytaj właściwy SKILL.md przed pracą; zwykle potrzeba dwóch lub trzech naraz.

| Zadanie | Skill |
|---|---|
| ściany, schody, przepisy | `architektura-mieszkaniowa` |
| ustawienie stref, kuchnia, ciągi | `uklady-funkcjonalne` |
| wysokości, komfort, wykończenia | `ergonomia-wnetrz` |
| nowy przedmiot, wymiary producenta | `modelowanie-wyposazenia` |
| szafki, fronty, rozkrój, STEP | `zabudowy-stolarskie` |
| rysunki, DWG, PDF | `rysunek-cad` |
| IFC, Bonsai, IDS | `bim-ifc` |
| rendery | `wizualizacje-architektoniczne` |
| oprawy, luksy, sceny | `oswietlenie` |
| gniazda, obwody, rozdzielnice | `instalacje-elektryczne-pl` |
| boneIO, ESPHome, Home Assistant | `automatyka-boneio` |
| LAN, PoE, SATEL, czujki, audio | `teletechnika` |
| zmiana dotyczy więcej niż jednej branży | `koordynacja-miedzybranzowa` |
| przed słowem „gotowe” | `kontrola-jakosci` |

## 4. Narzędzia
| Narzędzie | Do czego | Uwaga |
|---|---|---|
| CADCraft (MCP) | DXF → DWG, PDF, przegląd rysunku | nie uruchamiać `cadcraft-cli` ręcznie; druk zawsze `fit: false`; po druku `pdf_obraz.py` (obrazy rastrowe) |
| ezdxf | generowanie rysunków | |
| IfcOpenShell, ifctester | IFC4, EXPRESS, IDS | |
| Blender 5.2 LTS + Bonsai 0.9.0 | rendery, przegląd IFC | ścieżka: `BLENDER_PATH` w `.mcp.json` |
| Blender MCP 1.0.3 | praca interaktywna w Blenderze | wymaga uruchomionego Blendera z dodatkiem MCP |
| FreeCAD 1.1 (`freecadcmd`) | bryły stolarki, STEP, przenikanie | działa bez okna |
| FreeCAD MCP Bridge | praca interaktywna w FreeCAD | token i zgodę nadaje **użytkownik**; nie generuj tokenu za niego. Przy błędzie InvalidHTTPResponse (AVG) — pośrednik `Srodowisko/mcp/freecad_stdio.py` |
| uvx esphome | walidacja automatyki | warunki Windows: skill `automatyka-boneio` |

Nowe narzędzie: najpierw sprawdź, czy istniejące nie wystarczy; potem test na kopii danych w `Srodowisko/testy`; wersja i suma kontrolna do raportu. Nie wyłączaj antywirusa ani weryfikacji certyfikatów.

## 5. Zasady pracy
1. Wymiar, parametr i przepis muszą mieć źródło. Brak źródła → napisz „założenie” albo „do potwierdzenia”.
2. Nie zmieniaj decyzji inwestora po cichu. Obowiązują m.in.: bez sufitów podwieszanych; LED tylko w karniszach, zabudowach, cokołach, witrynie, pod półkami i w stopniach; TV bez wnęki; kominek narożny w wariancie v3.
3. Obejrzyj każdy wynik wizualny. Skrypty nie widzą, że czegoś brakuje.
4. Znaleziony typ błędu zamień w regułę (`wymagania.yaml`, `kontrola*.py`) i dopisz przypadek do `testy/test_kontroli.py`.
5. Dane osobowe i pliki projektu nie trafiają do usług zewnętrznych bez zgody inwestora. Haseł i kluczy nie zapisuj w projekcie.
6. Projektant i sprawdzający z uprawnieniami podpisują dokumentację sami; pola podpisów zostają puste.
7. Ergonomię sprawdzaj scenariuszami z ludźmi (`bagnowka/scenariusze.py`). Zablokowana droga w codziennej sytuacji albo konieczność przestawiania mebli to **błąd**, nie uwaga. Zero kolizji geometrycznych nie oznacza dobrego projektu.

## 6. Kiedy praca jest skończona
- `buduj.py` — wszystkie kroki OK; `.claude/skills/kontrola-jakosci/scripts/komplet.py` — bez braków.
- Arkusze i rendery obejrzane; rejestr zmian uzupełniony; decyzje dla inwestora wypisane z rekomendacją.
- Raport mówi wprost, czego nie zrobiono i czego nie sprawdzono.
