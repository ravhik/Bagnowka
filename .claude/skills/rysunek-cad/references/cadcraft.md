# CADCraft przez MCP

Nie uruchamiaj `cadcraft-cli` samodzielnie — działa jako serwer MCP. Narzędzia: `open`, `save`, `execute`, `query_entities`, `inspect_drawing`, `render`.

**Arkusz → DWG + PDF** (po kolei, jeden arkusz na raz):
```
execute closeall
open  <…>\_robocze\dxf\P-A-01.dxf
save  <…>\DWG\P-A-01.dwg
execute plot {"path":"<…>\\PDF\\P-A-01.pdf","layout":"P-A-01","device":"CADCraft PDF","paper":"ISO A1 (594.00 x 841.00 MM)","landscape":true,"scale":"1:1","fit":false,"lineweights":true,"plotArea":"layout"}
```
A2: `"ISO A2 (420.00 x 594.00 MM)"`. Po zapisie usuń `*.bak`.

| Pułapka | Skutek | Co robić |
|---|---|---|
| `fit: true` (domyślne) | skala ok. 97,6 % | zawsze `fit: false`, `scale: "1:1"` |
| `render` z `path` | nadpisuje wskazany plik PNG-iem | podawaj wyłącznie ścieżkę roboczą |
| `TEXT` z wiersza poleceń | czeka na pustą linię | zakończ pustą linią |
| czcionki SHX | brak polskich znaków w PDF | `arial.ttf`, `arialbd.ttf` |
| wiele otwartych rysunków | druk niewłaściwego | `closeall` przed serią |

Sprawdzone w pilotażu: odcinek 5000 mm w rzutni 1:25 = 200,0 mm na PDF.
