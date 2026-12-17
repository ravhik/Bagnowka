# Biblioteka obiektów

**Pliki:** `biblioteka/katalog.yaml` (źródło), `katalog.csv` (spis), `biblioteka/obiekty/<kategoria>/<ID>/{rzut.dxf, widok.dxf, model.glb, meta.json}` (generowane — nie edytować).

| Pole | Znaczenie |
|---|---|
| `wym` | szer., gł., wys. [mm] wg źródła |
| `wer` | producent / handlowe / projekt / referencyjne |
| `uzyt`, `serw` | lista prostopadłościanów `[x0, y0, z0, x1, y1, z1]` w układzie obiektu |
| `odst` | odstępy wymagane przez producenta |
| `przyl` | przyłącza: 230 V, 400 V, ZW, CW, K, LAN, Ø kanału |
| `ifc` | klasa i typ predefiniowany, np. `[IfcElectricAppliance, REFRIGERATOR]` |

**Warstwy DXF:** OBRYS, SZCZEGOL, STREFA-UZYTKOWA, STREFA-SERWISOWA, PUNKT-WSTAWIENIA. **GLB:** metry, oś Y w górę, materiały PBR.

**Prefiksy:** AGD-, ARM-, MEB-, RTV-, EL- (osprzęt, rozdzielnice), TT- (teletechnika), OSW-, TE- (technika), DEK-.

**Błędy znalezione w pilotażu**
- Wymiary „z pamięci” różniły się od kart: ETAGON 700-U ma obrys 73 × 46, nie 70 × 44; krzesło Jenna 50 × 62; Denon DRA-900H jest głęboki na 33,9 cm i nie mieścił się w szafce 36.
- Centrala Q600 725 × 570 × 850, a PW IS zakładał 570 × 440 — przy podmianie modelu zawsze sprawdź serwis i przyłącza.
- Materiał „czarny” w pełnym słońcu renderuje się jako szary: to poprawne, nie „naprawiaj” go czernią 0.
