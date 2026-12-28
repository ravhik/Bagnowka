# Spacer 3D

`bash zbuduj.sh` tworzy `02_Kondygnacje/Spacer_3D/Bagnowka_Spacer_3D.html`: jeden plik, bez serwera i bez sieci.

| Plik | Rola |
|---|---|
| `ifc_siatki.py` | siatki z `Parter.ifc` i `Poddasze.ifc`, pamięć podręczna w `_build/spacer3d` |
| `eksport_ogrod.py` | teren, ogród, rośliny i instalacje terenu z `narzedzia/ogrod/e6*.py` |
| `eksport_dom.py` | bryły domu, trasy instalacji z `01_Baza_Domu`, siatka chodzenia; `--chod` liczy samo chodzenie |
| `zamienniki.py` | proste modele zamiast brył zastępczych z IFC (auta, rowery, WC, kanapa w gabinecie) |
| `kontrola.py` | przejezdność drzwi, osiągalność pomieszczeń, główne trasy; błąd przerywa budowanie |
| `pakuj.mjs`, `zloz.mjs`, `app/` | upraszczanie siatek, złożenie HTML, kod aplikacji (three.js) |

Uproszczenia: trasy kabli parteru wyznacza algorytm (projekt podaje tylko punkt, obwód i rozdzielnicę); poziomy kanalizacji i nawadniania są orientacyjne; sondy 100 m pokazano jako 12 m.
Po zmianie IFC, YAML albo modelu ogrodu uruchom `zbuduj.sh` ponownie.
