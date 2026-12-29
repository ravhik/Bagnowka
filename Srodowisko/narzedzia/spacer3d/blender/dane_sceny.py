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

from strefy import STREFY

B = Path(__file__).resolve().parents[3] / "_build/spacer3d"


def wczytaj(n):
    J = json.loads((B / f"{n}.json").read_text("utf8"))
    return J, np.fromfile(B / f"{n}.v.bin", "f4").reshape(-1, 3), np.fromfile(B / f"{n}.f.bin", "u4").reshape(-1, 3)


# bryły zastąpione modelami pilotażu: (plik, początek nazwy, materiał albo None)
ZAST = [("dom", "S-SOFA", None), ("dom", "S-PUF", None), ("dom", "S-FOTEL", None), ("dom", "S-STOLIK", None), ("dom", "S-DYWAN", None), ("dom", "S-RTV", None), ("dom", "S-ZABTV", None), ("dom", "S-TV", None),
        ("dom", "S-AMPL", None), ("dom", "S-KOL-", None), ("dom", "S-FIKUS", None), ("dom", "KOMINEK", None), ("dom", "PODLOGA-P2", None), *[("dom", n, None) for n in ("LAM-", "ELEW-25", "AC-PLYTA", "AC-W")],
        ("dom", "O5 ", "#b78b5c"), ("dom", "O6 ", "#b78b5c"), ("dom", "O7 ", "#b78b5c"), ("dom", "O4-1.07", "#b78b5c"), ("dom", "O9 ", "#b78b5c"),
        ("dom", "*", "elewacja"), ("dom", "D", "blacha"), ("dom", "KOMIN-1", "blacha"),
        *[("dom", n, m) for n in ("O1 ", "O2 ", "O3-", "O4-1.04", "O8-", "O11 ", "Dz1") for m in ("#b78b5c", "#c39c6e")], ("dom", "DG1", None), ("dom", "O10", "#383e42"), *[("dom", "D-", m) for m in ("#f3efe9", "#5c5a57")],
        ("ogrod", "Lamele drewniane elewacji", None), ("ogrod", "Rąbki blachy", None), ("ogrod", "Tarasy, gres", None), ("ogrod", "Pergola bioklimatyczna", None), ("ogrod", "Lamele dachu pergoli", None),
        ("ogrod", "Stół tarasowy", None), ("ogrod", "Krzesła tarasowe", None), ("ogrod", "Kanapa tarasowa", None), ("ogrod", "Fotel tarasowy", None), ("ogrod", "Stolik tarasowy", None),
        ("ogrod", "Krzesło na tarasiku", None), ("ogrod", "Stolik na tarasiku", None), ("ogrod", "Skrzynia-siedzisko", None), ("ogrod", "Grill gazowy", None), ("ogrod", "Jacuzzi", None), ("ogrod", "Donica 50", None), ("ogrod", "Rabata", "kora"),
        *[("ogrod", n, None) for n in ("Ogrodzenie frontowe", "Brama wjazdowa", "Furtka", "Wiata na pojemniki", "Drewutnia", "Domek gospodarczy", "Drewno kominkowe", "Wieża placu", "Piaskownica", "Daszek wieży", "Zjeżdżalnia", "Huśtawka", "Pień", "Ławka", "Stacja robota", "Płyta pod jedn", "AC-W", "SL1", "SL2", "SL3", "SL4", "Skrzynia", "Szklarnia", "Kompost", "Właz", "OG", "EL")]]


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


# strefa dzienna (1.10, 1.11): bryła IFC → (model biblioteki, materiał); wnętrza szafek i zapasy zostają w starej paczce
BARWY = {"#f3efe9": "front_b", "#beb1a0": "front_k", "#c39c6e": "dab_p", "#746a5e": "cokol", "#eee8dd": "kamien", "#d6c6b0": "trawertyn", "#b88f61": "dab_x", "#262626": "czarny", "#bfb4a6": "tapic", "#1c1c1c": "guma", "#babab6": "stal",
         "#cbd0cc": "stal", "#0e0e0f": "czszklo", "#0a0b0d": "ekran", "#f0eee8": "szkliwo", "#f4f4f0": "bialy", "#ece5dc": "tynkw", "#c4baaa": "pvd", "#dad0c2": "listwa_g", "#383e42": "antr"}
GRUPY = [("KA-", "ciag_zach"), ("KD-", "ciag_zach"), ("B-KA", "ciag_zach"), ("O-S7", "ciag_zach"), ("KC-", "polwysep"), ("KS-", "polwysep"), ("B-KC", "polwysep"), ("KB-", "wysoka"), ("KK-", "wysoka"), ("K-HOKER", "hokery"), ("K-O6", None),
         ("K-SYFON", None), ("K-SORT", None), ("K-ZMYW", None), *[(n, "agd") for n in ("K-PLYTA", "K-ZLEW", "K-OKAP", "K-BATERIA", "K-PIEK", "K-LOD", "K-EKSPRES", "K-MLYNEK", "K-CZAJNIK")], ("K-", "drobiazgi"), ("J-KRZ", "krzesla"), ("J-STOL", "stol"), ("J-", "drobiazgi"),
         ("SCHODY", "schody"), ("ZS-", "zabudowa_schody"), ("L2-1.10", "listwy"), ("L2-1.11", "listwy"), ("J1 ", "lampa"), ("PODLOGA-P1", "posadzka")]


def dzienna(e):
    g = next((g for p, g in GRUPY if e["n"].startswith(p)), None)
    if not g or e["k"] or e["n"].startswith("K-O4S") or e["w"] == "osprzet" and e["m"] == "#d5cec4" or e["m"] in ("szklo", "#ffe2b2", "#ebe7e0") or e["m"] == "#383e42" and g in ("ciag_zach", "polwysep", "wysoka", "zabudowa_schody"):
        return None
    m = BARWY.get(e["m"], e["m"])
    if g == "posadzka":
        m = "gres"
    elif g == "schody":
        m = {"#b88f61": "dab_y", "#f4f4f0": "bialy", "#f3efe9": "bialy"}.get(e["m"], m)
    elif g == "lampa" and e["m"] == "#ece4d4":
        m = "klosz"
    elif e["n"].startswith("K-LOD") and e["m"] == "#383e42":
        m = "czarny"
    elif e["n"].startswith("K-PLYTA") and e["m"] == "#cbd0cc":
        m = "nadruk"
    return g, m


try:
    OSP = set(json.loads((B / "osprzet.json").read_text("utf8"))["zast"])
except FileNotFoundError:
    OSP = set()


GOTOWE = {p for q in STREFY.values() for p in q.get("poms", ())}


def nowe_pokoje(i, e):
    """Bryły IFC zastąpione modelami sypialni z garderobą i osprzętem."""
    if e["n"].startswith(("POS-1", "P3-WARSTWY")) and e["w"] == "podlogi" or e["n"].split(" ")[0] in ("RG", "RACK", "RPral", "SATEL", "W10-INV", "W8-EV"):
        return True
    if e["p"] in GOTOWE and e["w"] in ("wyposazenie", "urzadzenia") and not e.get("dyn") and not e["n"].startswith(("N-", "W-", "Z-", "ZS-", "L1-", "L2-")):
        return True
    return i in OSP or e["n"].startswith(("POS-1.07", "POS-1.06", "ZG-")) or e["p"] in ("1.06", "1.07") and e["w"] == "wyposazenie" and not e.get("dyn") and not e["n"].startswith(("N-1", "W-1"))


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
    DZ = {i: q for i, e in enumerate(D["el"]) if (q := dzienna(e))}
    Z = {q: [i for i, e in enumerate(J["el"]) if zastapione(q, e) or q == "dom" and (i in DZ or nowe_pokoje(i, e) or e["n"].startswith("K-O6"))] for q, J in (("dom", D), ("ogrod", O))}
    (B / "pilot.json").write_text(json.dumps(dict(obrys=[[round(float(a) * 1000, 1) for a in p] for p in ob.exterior.coords[:-1]], lamele=lamele, membrana=membrana, wneki=wneki, pasy=pasy, taras=O["taras"], zast=Z, dzienna=DZ)), "utf8")
    print("obrys", len(ob.exterior.coords) - 1, "lamele", len(lamele), "zastąpione", {k: len(v) for k, v in Z.items()})
