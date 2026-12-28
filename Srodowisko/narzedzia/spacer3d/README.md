# Spacer 3D

`bash zbuduj.sh` tworzy `02_Kondygnacje/Spacer_3D/Bagnowka_Spacer_3D.html`: jeden plik, bez serwera i bez sieci.

| Plik | Rola |
|---|---|
| `ifc_siatki.py` | siatki z `Parter.ifc` i `Poddasze.ifc`, pamięć podręczna w `_build/spacer3d` |
| `eksport_ogrod.py` | teren, ogród, rośliny i instalacje terenu z `narzedzia/ogrod/e6*.py` |
| `eksport_dom.py` | bryły domu, trasy instalacji z `01_Baza_Domu`, siatka chodzenia; `--chod` liczy samo chodzenie |
| `zamienniki.py` | proste modele zamiast brył zastępczych z IFC (auta, rowery, WC, kanapa w gabinecie) |
| `kontrola.py` | przejezdność drzwi, osiągalność pomieszczeń, główne trasy; błąd przerywa budowanie |
| `pakuj.mjs`, `fazuj.mjs` | upraszczanie siatek, fazy 2–5 mm na wypukłych krawędziach, klasy wykończenia (tkanina, stal, ceramika, gres, lustro) |
| `pieczenie.mjs`, `bvh.mjs` | globalne oświetlenie: śledzenie promieni, 5 odbić, sondy co 0,3 m dla nieba, 9 położeń słońca i lamp (ok. 1 min, 8 wątków) |
| `zloz.mjs` | złożenie HTML |
| `app/app.js` | scena, spacer, X-Ray, rury, panel, utrzymanie płynności |
| `app/swiatlo.js`, `app/silnik.js`, `app/lampy.js` | niebo Rayleigha i Mie, sondy, odbicia pokojowe PMREM, lampy; N8AO → Bloom → ACES/sRGB → SMAA |
| `app/piksele.js`, `app/tekstury.js`, `app/tekstury_w.js` | proceduralne tekstury PBR liczone w wątkach roboczych i przypisanie materiałów |
| `app/rosliny.js` | rośliny, źdźbła trawy i kamyki (InstancedMesh) |

Jakość: Wysoka (szkło z transmisją, RectAreaLight w oknach, reflektory z cieniem, MSAA 2×), Średnia, Szybka. Wybór automatyczny wg karty, potem wg płynności.
Shadery three.js są zmieniane przez podstawienie fragmentów: po aktualizacji biblioteki aplikacja zgłosi błąd „brak fragmentu shadera”.
Test w konsoli: `await SPACER.fps()`, `SPACER.plynnosc`.

Uproszczenia: trasy kabli parteru wyznacza algorytm (projekt podaje tylko punkt, obwód i rozdzielnicę); poziomy kanalizacji i nawadniania są orientacyjne; sondy 100 m pokazano jako 12 m.
Po zmianie IFC, YAML albo modelu ogrodu uruchom `zbuduj.sh` ponownie.
