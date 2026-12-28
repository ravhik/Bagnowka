# -*- coding: utf-8 -*-
"""Dane wejściowe dla modeli elewacji i pieczenia, liczone poza Blenderem: obrys tynku parteru, lamele, taras, lista zastąpionych brył.
Wynik: _build/spacer3d/pilot.json"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPoint, Polygon, box
from shapely.ops import unary_union

B = Path(__file__).resolve().parents[3] / "_build/spacer3d"


def wczytaj(n):
    J = json.loads((B / f"{n}.json").read_text("utf8"))
    return J, np.fromfile(B / f"{n}.v.bin", "f4").reshape(-1, 3), np.fromfile(B / f"{n}.f.bin", "u4").reshape(-1, 3)


# bryły zastąpione modelami pilotażu: (plik, początek nazwy, materiał albo None)
ZAST = [("dom", "S-SOFA", None), ("dom", "S-PUF", None), ("dom", "S-FOTEL", None), ("dom", "S-STOLIK", None), ("dom", "S-DYWAN", None), ("dom", "S-RTV", None), ("dom", "S-ZABTV", None), ("dom", "S-TV", None),
        ("dom", "S-AMPL", None), ("dom", "S-KOL-", None), ("dom", "S-FIKUS", None), ("dom", "KOMINEK", None), ("dom", "PODLOGA-P2", None),
        ("dom", "O5 ", "#b78b5c"), ("dom", "O6 ", "#b78b5c"), ("dom", "O7 ", "#b78b5c"), ("dom", "O4-1.07", "#b78b5c"), ("dom", "O9 ", "#b78b5c"),
        ("dom", "*", "elewacja"), ("dom", "D", "blacha"), ("dom", "KOMIN-1", "blacha"),
        *[("dom", n, m) for n in ("O1 ", "O2 ", "O3-", "O4-1.04", "O8-", "O11 ", "Dz1") for m in ("#b78b5c", "#c39c6e")], ("dom", "DG1", None), ("dom", "O10", "#383e42"), *[("dom", "D-", m) for m in ("#f3efe9", "#5c5a57")],
        ("dom", "J-1/1 ", None), ("dom", "J-1/30 ", None),                      # skrajne jętki stoją w IFC przed tynkiem, bo osie krokwi w danych różnią się od K-4 (P-318): ukryte do poprawki
        ("ogrod", "Lamele drewniane elewacji", None), ("ogrod", "Rąbki blachy", None), ("ogrod", "Tarasy, gres", None), ("ogrod", "Pergola bioklimatyczna", None), ("ogrod", "Lamele dachu pergoli", None),
        ("ogrod", "Stół tarasowy", None), ("ogrod", "Krzesła tarasowe", None), ("ogrod", "Kanapa tarasowa", None), ("ogrod", "Fotel tarasowy", None), ("ogrod", "Stolik tarasowy", None),
        ("ogrod", "Krzesło na tarasiku", None), ("ogrod", "Stolik na tarasiku", None), ("ogrod", "Skrzynia-siedzisko", None), ("ogrod", "Grill gazowy", None), ("ogrod", "Jacuzzi", None), ("ogrod", "Donica 50", None), ("ogrod", "Rabata", "kora")]


def zastapione(plik, e):
    return any(p == plik and (n == "*" or e["n"].startswith(n)) and (m is None or e["m"] == m) for p, n, m in ZAST)


if __name__ == "__main__":
    D, DV, DF = wczytaj("dom")
    O, OV, OF = wczytaj("ogrod")
    P = []
    for e in D["el"]:
        if e["m"] == "elewacja" and e["k"] == 0:
            v, f = DV[e["v"][0]:sum(e["v"])], DF[e["f"][0]:sum(e["f"])]
            P += [q for t in v[f][:, :, :2] if (q := Polygon(t)).area > 1e-6]
    ob = Polygon(unary_union(P).buffer(.001, join_style=2).buffer(-.001, join_style=2).exterior).simplify(.002)
    ob = Polygon(ob.union(box(8.07, -4.45, 13.45, float(ob.intersection(box(13.5, -4, 17, 0)).bounds[3]))).exterior).simplify(.002)      # pas tynku nad wnęką wejściową (PB A07, e6.NICHE), lico jak ściana płn. 1.04
    la = next(e for e in O["el"] if e["n"].startswith("Lamele drewniane"))
    v = OV[la["v"][0]:sum(la["v"])].reshape(-1, 8, 3)
    lamele = np.concatenate([v.min(1), v.max(1)], 1)
    Z = {q: [i for i, e in enumerate(J["el"]) if zastapione(q, e)] for q, J in (("dom", D), ("ogrod", O))}
    (B / "pilot.json").write_text(json.dumps(dict(obrys=[[round(float(a) * 1000, 1) for a in p] for p in ob.exterior.coords[:-1]], lamele=(lamele * 1000).round(1).tolist(), taras=O["taras"], zast=Z)), "utf8")
    print("obrys", len(ob.exterior.coords) - 1, "lamele", len(lamele), "zastąpione", {k: len(v) for k, v in Z.items()})
