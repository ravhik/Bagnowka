# -*- coding: utf-8 -*-
"""Model IFC zawiera lamele, ocieplenie 25 cm i jednostki zewnętrzne z bazy; tynk nie zasłania okien ani pól lameli (P-319, P-320, P-322)."""
import sys
from pathlib import Path

import ifcopenshell
import yaml
from shapely.geometry import box

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "narzedzia"), str(R / "narzedzia/pt2")]
import elewacja_ifc as E  # noqa: E402

BUD = yaml.safe_load((E.BAZA / "budynek.yaml").read_text("utf8"))
KL = yaml.safe_load((E.BAZA / "instalacje/klimatyzacja.yaml").read_text("utf8"))


def test_ifc_ma_elementy():
    tagi = {e.Tag for e in ifcopenshell.open(str(next(R.glob("_build/parter/18_*/IFC/Bagnowka_PT02.ifc")))).by_type("IfcElement")}
    assert not ({f"LAM-{n}" for n in BUD["elewacja_lamele"]["pola"]} | set(KL["jednostki_zewn"]) | {"AC-PLYTA", "ELEW-25-E", "ELEW-25-S", "ELEW-25-K", "ELEW-25-SZCZYT"}) - tagi


def test_tynk_nie_zaslania():
    cz = E.tynk(BUD["elewacja_lamele"], E.otwory())
    for k, i in (("E", 1), ("S", 0), ("K", 0)):
        T = [box(b[0][i], b[0][2], b[1][i], b[1][2]) for b in (c.bbox() for c in cz[k])]
        lico = {"E": 18100, "S": -17780, "K": -13660}[k]
        pola = [box(p["zakres"][0], 0, p["zakres"][1], 2300) for p in BUD["elewacja_lamele"]["pola"].values() if p["baza"] == lico]
        okna = [box(o["rect"][i], (o.get("z") or [0, 2300])[0], o["rect"][i + 2], (o.get("z") or [0, 2300])[1]) for o in E.otwory().values() if o["kond"] == 0 and o["strona"] == ("E" if i else "S") and abs(o["rect"][2 if i else 1] - lico) == 220]
        assert pola and okna
        if k == "K":
            assert len(okna) == 2                              # O6 i O7 z architektura.yaml
        assert max(t.intersection(q).area for t in T for q in pola + okna) < 1


def test_jednostki_stoja_na_plycie():
    P = KL["posadowienie"]["plyta"]
    for j in KL["jednostki_zewn"].values():
        assert box(*P["box"]).contains(box(*j["box"])) and j["z"][0] >= P["z"][1]
