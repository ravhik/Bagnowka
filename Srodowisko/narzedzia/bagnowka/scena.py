# -*- coding: utf-8 -*-
"""Eksport modelu do pliku sceny (npz + json) dla Blendera i do GLB biblioteki. Blender nie interpretuje danych projektu — dostaje gotowe bryły."""
import json

import numpy as np


def zapisz(model, plik, pomin=()):
    """Zapis: siatki wszystkich części (mm, osie budynku), kody materiałów, oprawy i profile LED z fotometrią."""
    V, F, cz, nv, nf = [], [], [], 0, 0
    for e in model.elementy:
        if e.id in pomin:
            continue
        for c in e.czesci:
            if getattr(c, "symbol", False):
                continue
            V.append(c.V.astype(np.float32))
            F.append(c.F.astype(np.int32))
            cz.append(dict(el=e.id, grupa=e.grupa, mat=c.mat, nazwa=c.nazwa, gladka=bool(c.gladka), v=[nv, nv + len(c.V)], f=[nf, nf + len(c.F)]))
            nv += len(c.V)
            nf += len(c.F)
    np.savez_compressed(plik.with_suffix(".npz"), V=np.concatenate(V), F=np.concatenate(F))
    opr = [{k: v for k, v in o.items() if k not in ("opis",)} for o in model.inst["oprawy"]]
    from shapely import constrained_delaunay_triangles
    from shapely.geometry import box
    from shapely.ops import unary_union

    def siatka2d(g):
        out = []
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon" and p.area > 100:
                t = [list(q.exterior.coords)[:3] for q in constrained_delaunay_triangles(p).geoms]
                out.append(([[round(a, 1), round(b, 1)] for q in t for a, b in q], [[3 * i, 3 * i + 1, 3 * i + 2] for i in range(len(t))]))
        return out
    # wypełnienia przekroju dla rzutu z góry (cięcie +2,25): mury oraz wysoka zabudowa
    wys = unary_union([unary_union([c.sylwetka("z") for c in e.czesci if c.V[:, 2].max() > 2250 and "skrzydło" not in c.nazwa and "pochwyt" not in c.nazwa]).envelope for e in model.elementy if e.grupa == "zabudowa" and e.id.startswith(("KB-", "KK-")) and e.bbox()[1][2] > 2250 and e.id not in ("KB-2", "KB-G")] + [box(4720, -9615, 5520, -9596)])
    wys = unary_union([wys, box(3761, -9615, 4720, -8975), box(5640, -9615, 6480, -8975), box(2635, -9475, 2803, -8975), box(2803, -9375, 3761, -8975)]).difference(model.obrys_scian(2240))
    wys = unary_union([wys, *[c.sylwetka("z") for i in ("EKR-N", "EKR-K", "S1-OB") for e in model.elementy if e.id == i for c in e.czesci]])
    mur = unary_union([model.obrys_scian(2240).buffer(60, join_style="mitre").buffer(-60, join_style="mitre")])
    okna = [box(*o["rect"]) for o in model.ar["otwory"].values() if o["typ"] not in ("otwor", "drzwi")]
    ram = unary_union([c.sylwetka("z") for e in model.elementy if e.grupa == "stolarka" for c in e.czesci if c.nazwa == "rama"])
    szyb = unary_union([c.sylwetka("z") for e in model.elementy if e.grupa == "stolarka" for c in e.czesci if c.nazwa == "pakiet szybowy"])
    s_ = model.ar["schody"]
    info = dict(poche_mury=siatka2d(mur), poche_okna=siatka2d(unary_union([ram.intersection(unary_union(okna))])), poche_szyby=siatka2d(szyb.difference(ram.buffer(-5))), poche_schody=siatka2d(box(6480, s_["rect"][1] + 20, s_["rect"][2] - 11 * s_["gl"], s_["rect"][3] - 15).difference(mur)), poche_zabudowa=siatka2d(wys), czesci=cz, materialy=model.mat, oprawy=opr, led=model.inst["led"], karnisze=model.ar["karnisze"], sceny=model.inst["sceny"], posadzki=model.ar["posadzki"], schody=model.ar["schody"],
                rewizja=model.pr["projekt"]["rewizja"], wariant=model.wariant, polwysep=model.polwysep_wolny, owoce=next(([w["xy"][0], w["xy"][1]] for w in model.wy if w["id"] == "K-OWOCE"), None))
    plik.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    return len(cz)
