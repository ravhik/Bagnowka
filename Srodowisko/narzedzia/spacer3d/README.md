# Spacer 3D

`bash zbuduj.sh` tworzy `02_Kondygnacje/Spacer_3D/Bagnowka_Spacer_3D.html` i folder `dane/` obok niego. Bez serwera i bez sieci; HTML i `dane/` trzeba przenosić razem.
Po zmianie modeli najpierw `BLENDER=…/blender.exe bash zbuduj_modele.sh`, potem `zbuduj.sh`.

## Modele z Blendera (pilotaż: salon 1.09, elewacja z dachem, taras, rabata południowa)

| Krok | Plik | Wynik |
|---|---|---|
| tekstury PBR (barwa, normalna, ORM) z Poly Haven CC0 i własne | `blender/pobierz.py`, `blender/tekstury.py` | `biblioteka/spacer3d/tekstury/` |
| modele, jeden `.blend` na model | `blender/modele_*.py`, wspólne `blender/bl.py` | `biblioteka/spacer3d/modele/<grupa>/` |
| lista zastąpionych brył, obrys tynku, lamele | `blender/dane_sceny.py` | `_build/spacer3d/pilot.json` |
| scena w kolekcjach, UV mapy światła | `blender/scena.py` | `biblioteka/spacer3d/sceny/pilotaz.blend` |
| wypał nieba i lamp (Cycles CUDA, OIDN) | `blender/piecz.py`, `lm_koduj.py` | `_build/spacer3d/lm/` |
| GLB: KTX2 (ETC1S, normalne UASTC), kwantyzacja, meshopt | `blender/eksport_glb.py`, `paczki.mjs`, `ktx.mjs` | `Spacer_3D/dane/*.glb` i te same dane jako `*.js` |
| wczytanie, materiały, rośliny z 3 poziomami szczegółu | `app/modele.js` | — |

- **Ręczne poprawki:** otwórz model `.blend` w Blenderze, popraw, zapisz. Skrypt rozpoznaje zmienioną sumę MD5 i nie nadpisuje pliku (wymusza to dopiero `--nadpisz`). Potem `zbuduj_modele.sh scena salon zewn glb` i `zbuduj.sh`.
- **Dlaczego `.js` obok `.glb`:** przeglądarka nie pozwala stronie otwartej z dysku czytać plików przez fetch, a skrypt z base64 działa. GLB są do Blendera i innych programów.
- **Światło powierzchni z mapą:** niebo i lampy z mapy, słońce na żywo z cieniem, jego odbicie z sond. Reszta domu nadal używa samych sond.
- **Założenia (brak w projekcie):** rynny Ø 125, rury Ø 90, profile okien 82 mm, progi, modele mebli tarasowych, książki, wazon i grafiki.
- **Etap 2, architektura (`modele_elewacja.py`, `modele_stolarka.py`):** okna, Dz1, brama DG1, okna dachowe i 12 kompletów drzwi wewnętrznych powstają z gabarytów IFC i `budynek.yaml`. Nad wnęką wejścia jest pas tynku i podsufitka +2,30 (PB A07, `e6.NICHE`). Drzwi wewnętrzne wg zatwierdzonego holu 1.02. Założenia: profile, okucia, strona klamek okien, pochwyt Dz1, prowadnice bramy, czapy wylotów dachowych, wielkość kratek.
- **Zawiasy:** `pakuj.mjs` zapisuje listę `zawiasy` ze wszystkich brył ruchomych IFC, także zastąpionych; aplikacja tworzy z niej grupy drzwi, a skrzydła z GLB trafiają do nich po polu `dyn`.
- **Elewacja z lamelami:** pola, ościeża i grubości ocieplenia są w `01_Baza_Domu/budynek.yaml`, sekcja `elewacja_lamele` (P-319, P-320). Tynk ma jedno lico, cieńsze ocieplenie jest tylko pod lamelami. Lamele glifów 50 × 20 to założenie.
- **Więźba** stoi w osiach z K-4 (P-318). Skrajne jętki mieszczą się w ociepleniu.
- **Szkło mleczne** do +1,60 mają okna 1.03 (P-321, wysokość to założenie) i 1.05.
- **Decyzja inwestora 2026-12-28:** murek z jasnej cegły z PB (A07, A08) przy narożniku salonu to donica architekta; nie modelujemy, obowiązuje własny projekt ogrodu.

| Plik | Rola |
|---|---|
| `ifc_siatki.py` | siatki z `Parter.ifc` i `Poddasze.ifc`, pamięć podręczna w `_build/spacer3d` |
| `eksport_ogrod.py` | teren, ogród, rośliny i instalacje terenu z `narzedzia/ogrod/e6*.py` |
| `eksport_dom.py` | bryły domu, trasy instalacji z `01_Baza_Domu`, siatka chodzenia; `--chod` liczy samo chodzenie |
| `zamienniki.py` | proste modele zamiast brył zastępczych z IFC (auta, rowery, WC, kanapa w gabinecie) |
| `kontrola.py` | przejezdność drzwi, osiągalność pomieszczeń, główne trasy; błąd przerywa budowanie |
| `pakuj.mjs`, `fazuj.mjs` | upraszczanie siatek, fazy 2–5 mm na wypukłych krawędziach, klasy wykończenia (tkanina, stal, ceramika, gres, lustro) |
| `pieczenie.mjs`, `bvh.mjs` | globalne oświetlenie: śledzenie promieni, 5 odbić, sondy co 0,3 m dla nieba, 9 położeń słońca i lamp (ok. 1 min, 8 wątków) |
| `paczki.mjs` | GLB do przeglądarki i mapy światła |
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
