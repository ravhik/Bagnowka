# Projekt Bagnówka — instrukcja dla agentów

Dom jednorodzinny (parter + poddasze, dz. 21/27, Białystok). Język pracy i dokumentów: **polski**. Inwestor oczekuje jakości dokumentacji wykonawczej, pełnych tabel i rozwiązań sprawdzonych, nie szkiców.

**Cel nadrzędny:** kompletny projekt techniczny instalacji sanitarnych (WOD-KAN, CO, chłodzenie pasywne, rekuperacja, klimatyzacja), elektrycznych i Smart Home (BoneIO / ESPHome / Home Assistant / SATEL), poprzedzony przemyślanym, zaakceptowanym projektem wnętrz wszystkich pomieszczeń.

## 1. Struktura projektu i jedno źródło danych (SSOT)
Projekt ma strukturę hybrydową (modułowe pokoje + centralne systemy instalacyjne) wersjonowaną w **Git + Git LFS** (gałąź `main`, repozytorium prywatne):

| Katalog / plik | Rola | Zasada edycji |
|---|---|---|
| `00_Wejscie/` | Dokumenty bazowe: PB, PWK, PT IS, `Projekt funkcjonalny`, `Projekt sanitarny`, `Projekt wykonawczy rev2` | **TYLKO DO ODCZYTU** — zmiana wymaga zgody inwestora i wpisu w rejestrze |
| `01_Baza_Domu/` | **SSOT całego domu**: `budynek.yaml`, `standardy.yaml`, `katalog_produktow.yaml` oraz `instalacje/{wod_kan,ogrzewanie_co,wentylacja_ac,elektryka_sh}.yaml`, `punkty_parter_baza.json` i `instalacje/teren_ogrod.yaml` (instalacje terenu i ich połączenia z domem) | Edytuj tutaj globalne standardy, produkty i systemy instalacyjne |
| `02_Kondygnacje/` | Praca iteracyjna **pokój po pokoju**: `01_Parter/1.01…1.15`, `02_Poddasze/2.01…2.07`, `03_Zewnetrze/` (teren i ogród E6: `teren.yaml`, bramki `01_funkcja`, `02_zielen`, `03_instalacje`) | W każdym pokoju edytuj `pokoj.yaml` (w strefie zewn. `teren.yaml`) i `STATUS.md`; **nie edytuj ręcznie** `03_instalacje/wyciag_instalacji.md` |
| `03_Projekt_Techniczny_Domu/` | **Scalony projekt techniczny całego domu**: `01_Projekt_Wnetrz`, `02_Instalacje_Sanitarne`, `03_Instalacje_Elektryczne`, `04_SmartHome_i_Teletechnika`, `05_Koordynacja_BIM_CAD`, `06_Zestawienia_i_Kontrola`, `07_Zagospodarowanie_Terenu_i_Ogrod` | Generowany ze źródeł (`scal_dom.py --model --publikuj`), nie edytuj ręcznie PDF/DWG/IFC/XLSX |
| `Srodowisko/` | Silnik Python (`.venv`), skrypty (`narzedzia/pt2/`, model i generator ogrodu `narzedzia/ogrod/`), biblioteki, normy, szablony, bufor buildu `_build/` (ignorowany przez Git) | Skrypty generujące i walidujące |

- **Nigdy** nie edytuj ręcznie DWG, IFC, PDF, CSV, XLSX ani `03_instalacje/wyciag_instalacji.md` — zostaną nadpisane.
- **Synchronizacja po zmianie w pokoju lub bazie:**
  `Srodowisko\.venv\Scripts\python.exe -X utf8 Srodowisko\narzedzia\pt2\scal_dom.py --model`
  (scala wszystkie `pokoj.yaml` + `01_Baza_Domu/` → aktualizuje `Srodowisko/dane/parter_PT02.yaml`, przelicza `model_pt2.py` w `Srodowisko/_build/parter/` i odświeża wyciągi `03_instalacje/wyciag_instalacji.md`; sprawdza też połączenia ogród ↔ dom — kontrole KT-01…KT-16 z `narzedzia/ogrod/teren_dom.py`, w tym obrys wg PW K (KT-11) i standardy domu w ogrodzie (KT-16) — i dopisuje je do wyciągów pomieszczeń oraz `03_Zewnetrze/03_instalacje/`).
- **Ogród:** geometria, rośliny i obliczenia w modelu `Srodowisko/narzedzia/ogrod/e6.py` (łańcuch: `narzedzia/ogrod/README.md`); to, co dom ma dostarczyć ogrodowi, w `01_Baza_Domu/instalacje/teren_ogrod.yaml`. Publikacja samego ogrodu: `scal_dom.py --publikuj --tylko-ogrod`.
- **Pełna przebudowa i publikacja do `03_Projekt_Techniczny_Domu/`:** `obliczenia_pt2.py` → `bim_pt2.py` → `blender_pt2.py` → `cad_pt2.py` → CADCraft (`cadcraft_pt2.py`) → `scal_dom.py --publikuj`. Tomy całego domu (PT03) składa `scal_projekt.py` z aktualnych arkuszy w `02_Kondygnacje/`, więc najpierw odśwież arkusze pokoi. `wydanie_pt2.py` i tomy PT02 są nieaktualne.
- **Archiwum historyczne:** wszystkie wcześniejsze wydania (`P0–P4`, `PD01–PD09`, `PT01`, stan sprzed restrukturyzacji) znajdują się poza repozytorium w `C:\Projects\Bagnowka_Archiwum\`. Nie zmieniaj ich.

## 2. Metodyka pracy pokojami — 3 bramki odbioru
Każdy pokój w `02_Kondygnacje/` przechodzi po kolei 3 bramki (zapisywane w `STATUS.md`):
1. **Bramka 1 — Funkcja 2D (`01_funkcja/`)**: układ ścian, drzwi, mebli, ergonomia i przejścia. **Obowiązkowo w parze `.pdf` + `.dwg`** w skali wykonawczej `1:20` lub `1:25` (rzut z kreskowaniem murów, stolarką z łukami otwierania, detalami wnętrz zabudów, pełnym wymiarowaniem w mm/cm, tabelą ergonomii + rozwinięcia kluczowych ścian od `±0,00` oraz **koordynacyjną nakładką punktów instalacyjnych** na osobnych warstwach CAD: `O-OPRAWA`, `O-LED`, `E-GNIAZDO`, `E-STEROWANIE`, `T-AUTOMATYKA`, `T-SSWIN`, `S-WENTYLACJA`).
2. **Bramka 2 — Wnętrze 3D (`02_wnetrze/`)**: stylistyka, materiały, zabudowy, wizualizacje.
3. **Bramka 3 — Instalacje (`03_instalacje/` → `01_Baza_Domu/instalacje/` → `03_Projekt_Techniczny_Domu/`)**: w `03_instalacje/` pokoju publikujemy automatyczny wyciąg `wyciag_instalacji.md` oraz **rozdzielone branżowo rysunki wykonawcze w parach `.pdf` + `.dwg`** (1:20 lub 1:25):
   - **Elektryka i Smart Home (`IE-*`, `P4-13`)**: zwymiarowane osie opraw, wypustów LED, gniazd, łączników, czujników, tabela obwodów i kanałów BoneIO/SATEL,
   - **Instalacje sanitarne (`CO-*`, `IS-*`)**: **rzeczywisty układ rur** — dwunitkowy (ślimakowy) układ podłogówki (zasilanie/powrót **na całej posadzce, także pod meblami i zabudową**; przy oknach do podłogi rury zagęszczone — zasady inwestora P-01, P-02 w skillu `instalacje-sanitarne`), rzeczywiste trasy hydrauliki WOD-KAN (ZW/CWU/CYR/kanalizacja wg PW IS) oraz kanałów wentylacji mechanicznej.
   Po zamrożeniu pokoi scalamy instalacje zbiorcze kondygnacji (trasy główne, rozdzielnice, schematy jednokreskowe, bilanse) w `03_Projekt_Techniczny_Domu/`.

Po zatwierdzeniu pokoju lub partii pokoi zapisz czysty commit w Gicie (np. `1.01/1.12: zatwierdzony układ Wersja 3`).

## 3. Skille (`.claude/skills/`)
Przeczytaj właściwy `SKILL.md` przed pracą; zwykle potrzeba dwóch lub trzech naraz.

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
| podłogówka, wentylacja, wod-kan, arkusze IS | `instalacje-sanitarne` |
| boneIO, ESPHome, Home Assistant | `automatyka-boneio` |
| LAN, PoE, SATEL, czujki, audio | `teletechnika` |
| zmiana dotyczy więcej niż jednej branży | `koordynacja-miedzybranzowa` |
| przed słowem „gotowe” | `kontrola-jakosci` |

## 4. Narzędzia
| Narzędzie | Do czego | Uwaga |
|---|---|---|
| CADCraft (MCP) | DXF → DWG, PDF, przegląd rysunku | nie uruchamiać `cadcraft-cli` ręcznie; druk zawsze `fit: false`; po druku kontrola rastrowa PDF |
| ezdxf | generowanie rysunków | |
| IfcOpenShell, ifctester | IFC4, EXPRESS, IDS | |
| Blender 5.2 LTS + Bonsai 0.9.0 | rendery Cycles GPU, przegląd IFC | ścieżka: `BLENDER_PATH` w `.mcp.json` |
| Blender MCP 1.0.3 | praca interaktywna w Blenderze | wymaga uruchomionego Blendera z dodatkiem MCP |
| FreeCAD 1.1 (`freecadcmd`) | bryły stolarki, STEP, przenikanie | działa bez okna |
| FreeCAD MCP Bridge | praca interaktywna w FreeCAD | token i zgodę nadaje **użytkownik**; nie generuj tokenu za niego. Przy błędzie InvalidHTTPResponse (AVG) — pośrednik `Srodowisko/mcp/freecad_stdio.py` |
| uvx esphome | walidacja automatyki | warunki Windows: skill `automatyka-boneio` |
| Git + Git LFS | kontrola wersji | duże pliki binarne śledzone w LFS; nie commituj sekretów (`secrets.yaml`, `.env`, klucze) |

Nowe narzędzie: najpierw sprawdź, czy istniejące nie wystarczy; potem test na kopii danych w `Srodowisko/testy`; wersja i suma kontrolna do raportu. Nie wyłączaj antywirusa ani weryfikacji certyfikatów.

## 5. Zasady pracy
1. Wymiar, parametr i przepis muszą mieć źródło. Brak źródła → napisz „założenie” albo „do potwierdzenia”. **Ostateczne wymiary budynku daje projekt konstrukcyjny (`00_Wejscie/PW konstrukcji.pdf`) — podstawa dla wykonawcy (decyzja inwestora 2026-12-18)**; PB i W01/W02 tylko tam, gdzie PW K nie rozstrzyga (działówki, warstwy wykończenia). Ogród i każde opracowanie terenu bierze obrys domu z modelu (`budynek.yaml` + `architektura.yaml`) i stosuje te same standardy co dom.
2. Nie zmieniaj decyzji inwestora po cichu. Obowiązują m.in.: bez sufitów podwieszanych; LED tylko w karniszach, zabudowach, cokołach, witrynie, lustrach, panelach TV, wnęce kabiny, pod półkami, w szafach i w stopniach; TV bez wnęki; kominek narożny w wariancie v3; lokalna autonomia Smart Home L0/L1 bez Home Assistant; rezerwy modułów ≥ 30%; zakaz kucia ścian nośnych i przegrody REI 60 pod rozdzielnice.
3. Obejrzyj każdy wynik wizualny (render i arkusz PDF). Skrypty nie widzą, że czegoś brakuje.
4. Znaleziony typ błędu zamień w regułę kontrolną (`obliczenia_pt2.py` / `wymagania.yaml`) i dopisz test.
5. Dane osobowe i pliki projektu nie trafiają do usług zewnętrznych bez zgody inwestora. Haseł i kluczy nie zapisuj w projekcie.
6. Projektant i sprawdzający z uprawnieniami podpisują dokumentację sami; pola podpisów zostają puste.
7. Ergonomię sprawdzaj scenariuszami z ludźmi. Zablokowana droga w codziennej sytuacji albo konieczność przestawiania mebli to **błąd**, nie uwaga. Zero kolizji geometrycznych nie oznacza dobrego projektu.

## 6. Kiedy praca jest skończona
- `scal_dom.py --model` i wybrane kroki branżowe — wszystkie OK, bez kolizji i błędów QA.
- Arkusze PDF i rendery obejrzane wizualnie; `STATUS.md` pokoju i rejestr zmian zaktualizowane; decyzje dla inwestora wypisane z rekomendacją.
- Zmiany zapisane czystym commitem w Gicie.
- Raport mówi wprost, czego nie zrobiono i czego nie sprawdzono.
