# -*- coding: utf-8 -*-
"""Oba modele IFC pokazują aktualną rekuperację: komplet zaworów w miejscach z bazy, kanały płaskie, bez okapu z wyrzutem (P-324…P-330)."""
import sys
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import pytest

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "narzedzia"), str(R / "narzedzia/pt2")]
import rekuperacja_ifc as RI  # noqa: E402

PLIKI = [next(R.glob("_build/parter/18_*/IFC/Bagnowka_PT02.ifc")), R / "_build/pd10/IFC/Bagnowka_PD10.ifc"]


@pytest.mark.parametrize("plik", PLIKI, ids=lambda p: p.stem)
def test_model(plik):
    f = ifcopenshell.open(str(plik))
    el = {e.Tag: e for e in f.by_type("IfcElement")}
    assert len({e.GlobalId for e in f.by_type("IfcRoot")}) == len(f.by_type("IfcRoot"))
    Z = RI.zawory()
    maja = {k for k in el if k and k[:4] in ("N-1.", "N-2.", "W-1.", "W-2.")}
    assert maja == set(Z)
    assert set(RI.kanaly()) <= set(el) and {"RU-W-1.14", "KAN-CZERP", "KAN-WYRZ", *(f"ROZ-{k}" for k in ("E1", "E2", "M04", "M07", "S2")), "NG", "AHU"} <= set(el)
    assert not {"KN-1.11", "K-OK", "KAN-OKAP", "WP", "NP", "WG"} & set(el)
    u = ifcopenshell.geom.settings()
    u.set("use-world-coords", True)
    for k, (x, y, z, *_) in Z.items():
        v = ifcopenshell.geom.create_shape(u, el[k]).geometry.verts
        sr = [(min(v[i::3]) + max(v[i::3])) * 500 for i in range(3)]
        assert abs(sr[0] - x) < 60 and abs(sr[1] - y) < 60 and abs(sr[2] - z) < 160, (k, sr, (x, y, z))


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
