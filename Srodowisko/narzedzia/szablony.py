# -*- coding: utf-8 -*-
"""Szablony rysunków z szablony/standard.yaml → szablony/*.dxf (DWG: CADCraft MCP). Każdy: warstwy, rodzaje linii, style pisma i wymiarów, tabelka z atrybutami, rzutnie w skalach;
instalacyjny ma dodatkowo bloki symboli (1 jednostka = 1 mm papieru → wstawiać ze skalą rysunku) i legendę."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import cad, rzuty as R, sciezki as S
from bagnowka.model import Model
ZN = dict(TYTUL="TYTUŁ RYSUNKU", NR="X-Y-00", REW="P0", SKALA="1:__", DATA="RRRR-MM", STADIUM="STADIUM", BRANZA="BRANŻA", INWESTOR="INWESTOR", OBIEKT="OBIEKT", ADRES="adres, działka, obręb")
def szablon(plik, fmt, tytul, opis, skala, rz, symbole=False):
    r = cad.Rys(fmt, "ARKUSZ", tytul, opis, "BRANŻA", skala, M, "STADIUM")
    for e in r.p.query("INSERT"):
        for a in e.attribs:
            if a.dxf.tag in ZN: a.dxf.text = ZN[a.dxf.tag]
    for x, y, w, h, s, t in rz:
        r.rzutnia(x, y, w, h, (0, 0), s); r.pt(t, x, y + h + 3, 3.0, gr=True)
    if symbole:
        R.legenda(r, 640, r.Hp - 39, [q[0] for q in R.SYM], krok=8)
    f = S.SZABL / plik; r.d.saveas(f); a = r.d.audit(); print(f.name, "błędów audytu:", len(a.errors)); return len(a.errors)
if __name__ == "__main__":
    M = Model()
    n = szablon("SZ-A1-architektura.dxf", "A1", "SZABLON — rzut, przekrój, widoki", "Wymiary w cm; układ X/Y w osiach budynku, ±0,00 = posadzka gotowa parteru", "1:25", [(26, 90, 590, 460, 25, "Rzut   1:25"), (636, 330, 190, 200, 10, "Detal   1:10")])
    n += szablon("SZ-A1-instalacje.dxf", "A1", "SZABLON — rzut instalacji", "Podkład architektoniczny przyciemniony; punkt = identyfikator z danych nadrzędnych", "1:25", [(26, 90, 590, 460, 25, "Rzut   1:25")], True)
    n += szablon("SZ-A1-warsztatowy.dxf", "A1", "SZABLON — rysunek warsztatowy", "Wymiary w mm; tolerancje i okucia wg tabel; przed produkcją wymiar z natury", "1:10, 1:5", [(26, 380, 380, 170, 10, "1  Widok frontów   1:10"), (430, 380, 380, 170, 10, "2  Widok korpusów   1:10"), (26, 120, 380, 220, 10, "A–A  Przekrój   1:10"), (430, 170, 190, 170, 5, "D1  Detal   1:5")])
    n += szablon("SZ-A2-schemat.dxf", "A2", "SZABLON — schemat ideowy", "Symbole PN-EN 60617; identyfikatory obwodów z danych nadrzędnych", "—", [(22, 70, 560, 310, 1, "Schemat")])
    sys.exit(1 if n else 0)
