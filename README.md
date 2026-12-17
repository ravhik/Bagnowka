# Dom jednorodzinny Bagnówka — dokumentacja i model BIM/CAD

Prywatne repozytorium projektowe domu jednorodzinnego (parter + poddasze, dz. 21/27, Białystok).

> **UWAGA O PRYWATNOŚCI:** Repozytorium zawiera dane projektu prywatnego — musi pozostać **Private** na GitHubie. Nie zapisuj w repozytorium haseł, kluczy API ani plików `secrets.yaml`.

## Struktura katalogów

| Katalog / plik | Zawartość | Status |
|---|---|---|
| `Parter PT02/` | Kompleksowy projekt parteru `1.01–1.15` (18 tomów `00–18`, 25 wizualizacji Cycles, 18 arkuszy CAD, IFC4, FreeCAD, ESPHome; w tym zaktualizowany wiatrołap/garderoba wg `RZUT_WERSJA 3`) | **Aktywny** |
| `Poddasze PD09/` | Aktualny projekt aranżacji i instalacji poddasza (`2.01–2.07`) | **Aktywny** |
| `Pilotaz P4 projekt docelowy/` | Zaakceptowany projekt strefy dziennej (`1.09–1.11`, `1.13`) | **Zaakceptowany** |
| `Srodowisko/` | Jedno źródło danych (`dane/*.yaml`, `punkty_parter_baza.json`), generatory `narzedzia/pt2/`, `narzedzia/pd9/`, `narzedzia/bagnowka/` | **Aktywny** |
| `Projekt wykonawczy rev2/` | Obowiązujący projekt wykonawczy elektryki, Smart Home (BoneIO/SATEL/LAN) | **Tylko odczyt** |
| `Projekt sanitarny/`, `Projekt funkcjonalny/`, `Projekt wnetrz/`, `PROJEKT_DOMU_BAGNÓWKA/` | Dokumenty wejściowe, decyzje inwestorów (m.in. `09.11.2026`), PB, PWK, PT IS | **Tylko odczyt** |
| `.claude/`, `AGENTS.md`, `CLAUDE.md`, `.mcp.json` | Instrukcje i skille branżowe dla agentów projektowych | **Aktywny** |

Stare, zastąpione iteracje (`PD01–PD08`, `P1–P3`, `PT01`, `rev1`, `_archiwum`) zostały bezpiecznie zarchiwizowane lokalnie poza repozytorium w `C:\Projects\Bagnowka_Archiwum\`.

## Praca z Git i Git LFS

Pliki binarne (`.blend`, `.ifc`, `.pdf`, `.png`, `.jpg`, `.dwg`, `.step`, `.FCStd`, `.xlsx`, `.docx`) są śledzone przez **Git LFS** (`.gitattributes`). Katalogi `.venv/`, `_robocze/`, `__pycache__/` i pliki tymczasowe są wykluczone w `.gitignore`.

### Podpięcie do nowego prywatnego repozytorium na GitHubie
```powershell
git remote add origin https://github.com/<TWOJ-LOGIN>/bagnowka.git
git push -u origin main --tags
```
