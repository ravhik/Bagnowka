# -*- coding: utf-8 -*-
"""Kontrola arkuszy DXF wobec szablony/standard.yaml: nakładanie napisów, wysokość pisma na papierze, warstwy, skale rzutni, wymiary bez ręcznych nadpisań,
napisy poza rzutnią/ramką, encje na warstwie 0. kontrola_rysunkow.py [nr…]; kod 1, gdy są błędy."""
import csv, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ezdxf
import numpy as np
from ezdxf.enums import TextEntityAlignment as TA
from shapely import affinity
from shapely.geometry import box, Point
from shapely.strtree import STRtree
from bagnowka import cad, sciezki as S
STD = cad.STD
KOD = {v: k for k, v in cad.AL.items()}


def pole(e):
    al, p1, p2 = e.get_placement()
    t = e.dxf.text
    if not t.strip(): return None
    gr = e.dxf.style == "OPIS-B"; h = e.dxf.height
    w = cad.szer(t, h, gr) * e.dxf.get("width", 1.0)
    k = KOD.get(al, "L"); hx = {"L": 0, "C": -.5, "R": -1}[k[-1]]; vy = {"M": -.5, "T": -1, "B": .2}.get(k[0] if len(k) == 2 else "x", 0)
    b = box(p1.x + hx * w, p1.y + vy * h, p1.x + (hx + 1) * w, p1.y + (vy + 1) * h)
    return affinity.rotate(b, e.dxf.rotation, origin=(p1.x, p1.y)) if e.dxf.rotation else b


def sprawdz(f):
    d = ezdxf.readfile(f); bl = []; nr = f.stem
    lay = next(l for l in d.layouts if l.name != "Model")
    rz = [v for v in lay.query("VIEWPORT") if v.dxf.id != 1]
    rz = [(v.dxf.center.x, v.dxf.center.y, v.dxf.width, v.dxf.height, v.dxf.view_center_point.x, v.dxf.view_center_point.y, v.dxf.view_height / v.dxf.height) for v in rz]
    for r in rz:
        if min(abs(r[6] - s) for s in STD["skale"]) > 1e-3: bl.append(("skala", f"rzutnia w skali 1:{r[6]:.3f}"))
    okna = [(box(r[4] - r[2] * r[6] / 2, r[5] - r[3] * r[6] / 2, r[4] + r[2] * r[6] / 2, r[5] + r[3] * r[6] / 2), r[6]) for r in rz]
    m = d.modelspace(); T = []
    for e in m:
        if e.dxf.layer == "0": bl.append(("warstwa 0", e.dxftype()))
        elif e.dxf.layer not in STD["warstwy"]: bl.append(("warstwa spoza standardu", e.dxf.layer))
        if e.dxftype() == "TEXT": T.append(e)
        elif e.dxftype() == "DIMENSION":
            if e.dxf.get("text", "") not in ("", "<>"): bl.append(("wymiar nadpisany", e.dxf.text))
            b = d.blocks.get(e.dxf.geometry)
            T += [q for q in b if q.dxftype() in ("TEXT",)]
            for q in b:
                if q.dxftype() == "MTEXT":
                    h = q.dxf.char_height; t = q.text.split(";")[-1]; w = cad.szer(t, h); c = q.dxf.insert
                    a = math.degrees(math.atan2(q.dxf.text_direction.y, q.dxf.text_direction.x)) if q.dxf.hasattr("text_direction") else q.dxf.get("rotation", 0)
                    T.append((affinity.rotate(box(c.x - w / 2, c.y - h / 2, c.x + w / 2, c.y + h / 2), a, origin="center"), t, h))
    P = []
    for e in T:
        if isinstance(e, tuple): P.append(e)
        else:
            g = pole(e)
            if g is not None: P.append((g, e.dxf.text, e.dxf.height))
    tree = STRtree([p[0] for p in P]); npoza = 0; poza = []
    for i, (g, t, h) in enumerate(P):
        w = [(o, s) for o, s in okna if o.contains(Point(g.centroid))]
        if not w: npoza += 1; poza.append(t); continue
        o, s = w[0]
        if h / s < STD["pismo"]["min_wys"] - .05 and t not in "0123456789APMWGDTZCK≈ZBHAMWPNPIR2×LCO₂3~KN": bl.append(("pismo < 1,8 mm", f"{t!r} {h / s:.2f}"))
        if not o.buffer(1).contains(g): bl.append(("napis ucięty rzutnią", t))
        for j in tree.query(g):
            if j > i:
                a = g.intersection(P[j][0]).area
                if a > .12 * min(g.area, P[j][0].area): bl.append(("napis na napisie", f"{t!r} × {P[j][1]!r}"))
    KX, KY = [], []                                                                # współrzędne narysowanej geometrii (krawędzie pionowe / poziome)
    def zbierz(e):
        t = e.dxftype()
        if t == "LINE": pk = [e.dxf.start, e.dxf.end]
        elif t == "LWPOLYLINE": pk = [type(e.dxf.extrusion)(p[0], p[1]) for p in e.get_points("xy")]
        elif t in ("CIRCLE", "ARC"): c, q = e.dxf.center, e.dxf.radius; pk = [c, c + (q, 0), c - (q, 0), c + (0, q), c - (0, q)]
        elif t == "INSERT":
            pk = [e.dxf.insert]; [zbierz(v) for v in e.virtual_entities()]
        else: return
        if t == "LWPOLYLINE" and len(pk) > 2:                                       # małe symbole i urządzenia: wymiar do osi
            x, y = [q.x for q in pk], [q.y for q in pk]
            if max(x) - min(x) < 1100 and max(y) - min(y) < 1300: pk.append(type(pk[0])((min(x) + max(x)) / 2, (min(y) + max(y)) / 2))
        KX.extend((p.x, p.y) for p in pk); KY.extend((p.y, p.x) for p in pk)
    for e in m:
        if e.dxftype() != "DIMENSION" and e.dxf.layer not in ("X-OPISY", "X-WYMIARY", "W-WYPELNIENIE", "A-SCIANA-KRESK"): zbierz(e)
    KX, KY = np.array(sorted(KX)).reshape(-1, 2), np.array(sorted(KY)).reshape(-1, 2)
    for e in (m.query("DIMENSION") if len(KX) else ()):                              # arkusz bez rysunku wektorowego: wymiary leżą na obrazie rzutu (P3-01), wartości pochodzą z modelu
        pion = abs(e.dxf.angle % 180 - 90) < 1; K = KY if pion else KX
        for q in (e.dxf.defpoint2, e.dxf.defpoint3):
            v, u = (q.y, q.x) if pion else (q.x, q.y)
            jest = lambda w: (np.abs(K[slice(*np.searchsorted(K[:, 0], (w - 1.6, w + 1.6))), 1] - u) < 12000).any()
            if not (jest(v) or jest(v - 15) or jest(v + 15)):                          # ± 15 mm: wymiar w świetle muru przy narysowanym tynku 
                W = K[np.abs(K[:, 1] - u) < 4000][:, 0]; n = W[np.abs(W - v).argmin()] if len(W) else float("nan")
                bl.append(("wymiar poza krawędzią", f"{'y' if pion else 'x'} = {v:.0f} (wymiar {e.get_measurement():.0f}), najbliższa krawędź {n:.1f}"))
    if npoza: bl.append(("napis poza rzutniami", f"{npoza}: " + " | ".join(poza[:14])))
    PP = []
    for e in lay:
        if e.dxftype() == "TEXT": PP.append((pole(e), e.dxf.text, e.dxf.height))
        if e.dxftype() == "INSERT" and not e.dxf.name.startswith("S-"):              # litery w symbolach legendy są znakami graficznymi
            PP += [(pole(a), a.dxf.text, a.dxf.height) for a in e.attribs] + [(pole(v), v.dxf.text, v.dxf.height) for v in e.virtual_entities() if v.dxftype() == "TEXT"]
    W, H = (round(v) for v in (lay.dxf.paper_width, lay.dxf.paper_height)); PP = [p for p in PP if p[0] is not None]; ram = box(20, 10, W - 10, H - 10)
    tree = STRtree([p[0] for p in PP]); tab = box(W - 190, 10, W - 10, 66)
    for i, (g, t, h) in enumerate(PP):
        if h < STD["pismo"]["min_wys"] - .01: bl.append(("pismo < 1,8 mm (arkusz)", f"{t!r} {h:.2f}"))
        if not ram.contains(g): bl.append(("napis poza ramką", t))
        for j in tree.query(g):
            if j > i and g.intersection(PP[j][0]).area > .12 * min(g.area, PP[j][0].area): bl.append(("napis na napisie (arkusz)", f"{t!r} × {PP[j][1]!r}"))
    O = []                                                                          # obrazy: w ramce, nie na tabelce, nie na sobie
    for e in lay.query("IMAGE"):
        p, u, v, s = e.dxf.insert, e.dxf.u_pixel, e.dxf.v_pixel, e.dxf.image_size
        O.append(box(p.x, p.y, p.x + u.x * s.x, p.y + v.y * s.y))
    for i, g in enumerate(O):
        if g.intersection(tab).area > 1: bl.append(("obraz na tabelce", f"({g.bounds[0]:.0f}; {g.bounds[1]:.0f})"))
        if not ram.buffer(.5).contains(g): bl.append(("obraz poza ramką", f"({g.bounds[0]:.0f}; {g.bounds[1]:.0f})"))
        if any(g.intersection(q).area > 1 for q in O[i + 1:]): bl.append(("obraz na obrazie", f"({g.bounds[0]:.0f}; {g.bounds[1]:.0f})"))
    return bl, len(P) + len(PP), len(m.query("DIMENSION"))


if __name__ == "__main__":
    S.katalogi(); wy = []; n = 0
    for f in sorted(S.WYJ["dxf"].glob("*.dxf")):
        if len(sys.argv) > 1 and f.stem not in sys.argv[1:]: continue
        bl, nt, nd = sprawdz(f); n += len(bl)
        print(f"{f.stem}: napisów {nt}, wymiarów {nd}, uwag {len(bl)}")
        for k, v in bl[:40]: print("   ", k, "|", v)
        wy += [[f.stem, nt, nd, len(bl), "; ".join(f"{k}: {v}" for k, v in bl)]]
    with open(S.WYJ["qa"] / "kontrola_rysunkow.csv", "w", newline="", encoding="utf-8-sig") as q: csv.writer(q, delimiter=";").writerows([["Arkusz", "Napisy", "Wymiary", "Uwagi", "Szczegóły"]] + wy)
    sys.exit(1 if n else 0)
