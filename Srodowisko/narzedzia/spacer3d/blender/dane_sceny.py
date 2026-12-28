# -*- coding: utf-8 -*-
"""Dane wejściowe dla modeli elewacji i pieczenia, liczone poza Blenderem: obrys tynku parteru, lamele, taras, lista zastąpionych brył.
Wynik: _build/spacer3d/pilot.json"""
import json
import sys
from pathlib import Path

import numpy as np
import yaml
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
        ("ogrod", "Lamele drewniane elewacji", None), ("ogrod", "Rąbki blachy", None), ("ogrod", "Tarasy, gres", None), ("ogrod", "Pergola bioklimatyczna", None), ("ogrod", "Lamele dachu pergoli", None),
        ("ogrod", "Stół tarasowy", None), ("ogrod", "Krzesła tarasowe", None), ("ogrod", "Kanapa tarasowa", None), ("ogrod", "Fotel tarasowy", None), ("ogrod", "Stolik tarasowy", None),
        ("ogrod", "Krzesło na tarasiku", None), ("ogrod", "Stolik na tarasiku", None), ("ogrod", "Skrzynia-siedzisko", None), ("ogrod", "Grill gazowy", None), ("ogrod", "Jacuzzi", None), ("ogrod", "Donica 50", None), ("ogrod", "Rabata", "kora")]


def pola(EL):
    """Lamele, membrana i wnęki w ociepleniu z elewacja_lamele: skrajne lamele dokładnie przy otworach, potem ościeża z cieńszych lameli."""
    sz, gr = EL["lamela"]
    sg, gg = EL["lamela_glifu"]
    L, T, W = [], [], []
    def dodaj(gdzie, os_x, u0, u1, v0, v1, z0, z1):
        v0, v1 = sorted((v0, v1))
        gdzie.append([u0, v0, z0, u1, v1, z1] if os_x else [v0, u0, z0, v1, u1, z1])
    for n, p in EL["pola"].items():
        x, (a, b), (z0, z1), s, y = p["os"] == "x", p["zakres"], p["z"], p["na_zewn"], p["baza"]
        k = round((b - a - sz) / 85)
        for i in range(k + 1):
            u = a + (b - a - sz) * i / k
            dodaj(L, x, u, u + sz, y, y + s * gr, z0, z1)
        dodaj(T, x, a, b, y, y + s * 4, z0, z1)
        G = p.get("glify", {})
        W.append(dict(x=x, a=a - 25 * ("a" in G), b=b + 25 * ("b" in G), y=y, s=s, z0=z0, z1=z1, skos=bool(p.get("skos"))))
        for kon, yr in p.get("glify", {}).items():
            u, w = (a, -1) if kon == "a" else (b, 1)
            q = [*sorted((u, u + w * 25)), *sorted((yr + s * 2, y + s * 2))]          # warstwa tynku ościeża ustępuje lamelom
            W.append(dict(x=x, a=q[0], b=q[1], y=q[2], y1=q[3], s=1, z0=z0, z1=z1, skos=bool(p.get("skos"))))
            d = abs(y - yr) - 5
            m = round((d - sg) / 82) + 1
            for i in range(m):
                v = yr + s * (5 + (d - sg) * i / (m - 1))
                dodaj(L, x, *sorted((u + w * 3, u + w * (3 + gg))), v, v + s * sg, z0 + 4, z1)
            dodaj(T, x, *sorted((u, u + w * 3)), yr + s * 2, y + s * 4, z0 + 4, z1)
    return L, T, W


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
    BUD = yaml.safe_load((B.parents[2] / "01_Baza_Domu/budynek.yaml").read_text("utf8"))
    EL = BUD["elewacja_lamele"]
    g = EL["tynk_grubszy"]                                                  # P-319: biały tynk w jednym licu, cieńsze ocieplenie tylko w polach lameli
    pasy = [[18080, -11849, g["E"], -5659], [12840, g["S"], 16200, -17760], [4330, g["K"], 8840, -13640]]
    ob = Polygon(unary_union([ob, *[box(*[v / 1000 for v in q]) for q in pasy]]).exterior).simplify(.002)
    lamele, membrana, wneki = pola(EL)
    Z = {q: [i for i, e in enumerate(J["el"]) if zastapione(q, e)] for q, J in (("dom", D), ("ogrod", O))}
    (B / "pilot.json").write_text(json.dumps(dict(obrys=[[round(float(a) * 1000, 1) for a in p] for p in ob.exterior.coords[:-1]], lamele=lamele, membrana=membrana, wneki=wneki, pasy=pasy, taras=O["taras"], zast=Z)), "utf8")
    print("obrys", len(ob.exterior.coords) - 1, "lamele", len(lamele), "zastąpione", {k: len(v) for k, v in Z.items()})
