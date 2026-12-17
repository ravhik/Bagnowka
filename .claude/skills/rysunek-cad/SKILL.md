---
name: rysunek-cad
description: Profesjonalny rysunek CAD — arkusze DWG/DXF/PDF, warstwy, skale, wymiarowanie, tabelki, opisy, rozwinięcia, przekroje, detale, drukowanie przez CADCraft MCP. Używaj zawsze, gdy powstaje, zmienia się lub jest drukowany jakikolwiek rysunek, także gdy ktoś prosi o „rzut”, „PDF”, „plan do druku” albo zgłasza nachodzące napisy czy złą skalę.
---

# Rysunek CAD

Rysunki generuje Python z danych nadrzędnych (ezdxf), a **CADCraft przez MCP** otwiera je, zapisuje DWG i drukuje PDF. Edycja pojedynczego DWG zginie przy następnej przebudowie — poprawkę rób w generatorze.

## Dane wejściowe
- Dane `Srodowisko/dane/*.yaml`, standard `Srodowisko/szablony/standard.yaml`, szablony `Srodowisko/szablony/SZ-*.dxf`.
- Numer, tytuł, format, skala, odbiorca rysunku (stolarz potrzebuje mm i detali, elektryk — punktów od ścian).

## Procedura
1. Wybierz szablon i skalę, w której najmniejszy napis ma ≥ 1,8 mm na papierze. Model 1:1 w mm, arkusz w układzie papieru z rzutniami w skali.
2. Rysuj funkcjami `Rys`: `wymiary` (encje DIMENSION), `opis` (unika kolizji), `odnosnik`, `tabela`, `rzutnia`. **Położenia wymiarów bierz z modelu**, nie wpisuj liczb z pamięci — w pilotażu wymiar cokołu nie pasował do narysowanego cokołu.
3. `python Srodowisko/narzedzia/rysuj.py <nr>` → `kontrola_rysunkow.py <nr>`.
4. Konwersja i druk: patrz [references/cadcraft.md](references/cadcraft.md). Zawsze `fit: false`. CADCraft nie drukuje obrazów rastrowych — po druku uruchom `pdf_obraz.py`, który podkłada je z DXF i składa komplet. Szybki podgląd bez CADCraft: `podglad_dxf.py` (linie przerywane oceniaj dopiero na PDF z CADCraft).
5. Obejrzyj PDF: cały arkusz, potem wycinki w 100–110 dpi (`pdf2png.py plik.pdf 110 x0 y0 x1 y1`). Skrypt nie zobaczy brakującego blatu ani elementu zasłoniętego błędnie.
6. Popraw przyczynę, powtórz od kroku 3 dla wszystkich arkuszy, których dotyczy.

## Kryteria odbioru
- `kontrola_rysunkow.py`: 0 uwag (napisy, pismo, warstwy, skale, nadpisane wymiary, wymiary poza krawędzią).
- PDF w dokładnej skali i formacie; DWG i PDF nowsze niż dane (`kontrola-jakosci/scripts/komplet.py`).
- Rysunek ma: numer, tytuł, skalę, datę, rewizję, stadium, północ i podziałkę (rzuty), tabele bez ucinania treści, puste pola podpisów osób z uprawnieniami.
- Obejrzany wzrokowo w całości i w zbliżeniu.

## Dokumentacja
- [references/cadcraft.md](references/cadcraft.md) — polecenia MCP, pułapki druku.
- [references/standard.md](references/standard.md) — skład arkuszy, konwencja opisów, normy.
