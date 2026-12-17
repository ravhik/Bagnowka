# -*- coding: utf-8 -*-
"""Geometria pomieszczeń z podkładu architektonicznego (K01/K02): wieloboki pomieszczeń,
powierzchnie, lica ścian zewnętrznych i okna — dane wejściowe do OZC i rozmieszczenia pętli.

Metoda: raster 20 mm (Pillow) z lic ścian A_Sciany_PB, stolarki, cięciw drzwi (zawias -> końce
łuku) i linii zamykających CLOSE; etykietowanie obszarów (scipy.ndimage.label) od numerów
pomieszczeń; wielobok = suma pasów wierszy (shapely) uproszczona do 25 mm.
Otwarte przestrzenie (kuchnia/jadalnia/salon, hol) dzielone liniami umownymi CLOSE."""
import json
import math
import sys
from pathlib import Path

import ezdxf
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

GEN = Path(__file__).parent
DOOR_114 = (770.0, -9880.0, 1790.0, -9420.0)
RES = 20.0                      # mm / px
X0, Y0, X1, Y1 = -600.0, -18200.0, 18600.0, 600.0

# linie zamykające otwory bez drzwi i podziały umowne otwartych przestrzeni (mm, układ osi 1/A)
CLOSE = {
    0: [((480.0, 0.0), (5980.0, 0.0)),                       # brama garażowa (otwór)
        ((4680.0, -8885.0), (5560.0, -8885.0)),              # otwór 1.13 -> 1.10
        ((6460.0, -8900.0), (6460.0, -13440.0)),             # podział umowny kuchnia 1.11 | jadalnia 1.10
        ((9000.0, -12570.0), (13470.0, -12570.0)),           # podział umowny jadalnia 1.10 | salon 1.09
        ((9000.0, -12570.0), (9000.0, -13260.0)),
        ((9680.0, -8540.0), (11560.0, -8540.0)),             # wiatrołap 1.01 | komunikacja 1.10
        ((11530.0, -8530.0), (11530.0, -9920.0)),            # wiatrołap 1.01 | komunikacja 1.02
        ],
    1: [],
}


def ent_lines(e):
    t = e.dxftype()
    if t == "LINE":
        return [((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y))]
    if t == "LWPOLYLINE":
        pts = [(p[0], p[1]) for p in e.get_points()]
        if e.closed and len(pts) > 2:
            pts.append(pts[0])
        return list(zip(pts[:-1], pts[1:]))
    return []


def load(floor):
    doc = ezdxf.readfile(str(GEN / "podklady" / ("K01.dxf" if floor == 0 else "K02.dxf")))
    msp = doc.modelspace()
    wall_segs, win_segs, door_chords, labels = [], [], [], []
    x1d, y1d, x2d, y2d = DOOR_114
    for e in msp:
        lay = e.dxf.layer
        if lay == "W_Numer_pomieszczenia" and e.dxftype() == "TEXT":
            labels.append((e.dxf.text.strip(), (e.dxf.insert.x, e.dxf.insert.y)))
        elif lay == "A_Sciany_PB":
            wall_segs += ent_lines(e)
        elif lay == "A_Stolarka":
            if floor == 0 and e.dxftype() in ("LINE", "LWPOLYLINE", "ARC"):
                pts = ([(e.dxf.center.x, e.dxf.center.y)] if e.dxftype() == "ARC" else
                       [p for s in ent_lines(e) for p in s])
                if pts and all(x1d - 80 <= px <= x2d + 80 and -10600 <= py <= y2d + 120 for px, py in pts):
                    continue  # drzwi 1.14 zlikwidowane (rev2 U1.3)
            if e.dxftype() == "ARC":
                c, r = e.dxf.center, e.dxf.radius
                for a in (e.dxf.start_angle, e.dxf.end_angle):
                    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
                    # cięciwa wydłużona o 150 mm za zawias i 100 mm za koniec skrzydła (domyka szczelinę przy ościeżu)
                    door_chords.append(((c.x - 150 * ux, c.y - 150 * uy), (c.x + (r + 100) * ux, c.y + (r + 100) * uy)))
            else:
                win_segs += ent_lines(e)
    if floor == 0:  # zamurowanie drzwi 1.14
        wall_segs += [((x1d - 20, -9420.0), (x2d + 20, -9420.0)), ((x1d, -9420.0), (x1d, y1d)), ((x2d, -9420.0), (x2d, y1d)),
                      ((x1d, y1d), (x2d, y1d))]
    return doc, msp, wall_segs, win_segs, door_chords, labels


def to_px(p):
    return ((p[0] - X0) / RES, (Y1 - p[1]) / RES)


def raster(floor, extra=()):
    doc, msp, ws, wn, dc, labels = load(floor)
    W, H = int((X1 - X0) / RES), int((Y1 - Y0) / RES)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for s in ws + wn + dc + list(CLOSE[floor]) + list(extra):
        d.line([to_px(s[0]), to_px(s[1])], fill=255, width=2)
    return np.array(im) > 0, labels, ws, wn


def region_poly(mask):
    rects = []
    for r in range(mask.shape[0]):
        row = mask[r]
        if not row.any():
            continue
        idx = np.flatnonzero(np.diff(np.concatenate(([0], row.view(np.int8), [0]))))
        for a, b in zip(idx[::2], idx[1::2]):
            x1, x2 = X0 + a * RES, X0 + b * RES
            y2, y1 = Y1 - r * RES, Y1 - (r + 1) * RES
            rects.append(box(x1, y1, x2, y2))
    p = unary_union(rects)
    # domknięcie: obszar wolny + pół grubości linii rastra (lico ściany)
    p = p.buffer(RES, join_style=2).buffer(0)
    return p.simplify(25.0)


_CACHE = {}
ROOM_LAB = {}


def labelled(floor):
    """(lab, outside_ids, room->lab_id) — raster etykiet do klasyfikacji krawędzi (OZC)."""
    if floor not in _CACHE:
        bar, labels, ws, wn = raster(floor)
        lab, n = ndimage.label(~bar)
        outside = set(np.unique(np.concatenate((lab[0], lab[-1], lab[:, 0], lab[:, -1])))) - {0}
        dt = ndimage.distance_transform_edt(~bar)
        ids = np.arange(1, n + 1)
        mx = ndimage.maximum(dt, lab, index=ids)
        walls = {int(i) for i, m in zip(ids, mx) if m * RES < 280.0 and int(i) not in outside}
        _CACHE[floor] = (lab, outside, labels, walls)
    return _CACHE[floor]


def lab_at(floor, x, y):
    lab, outside, labels, walls = labelled(floor)
    c, r = to_px((x, y))
    r, c = int(r), int(c)
    if 0 <= r < lab.shape[0] and 0 <= c < lab.shape[1]:
        v = int(lab[r, c])
        return 0 if v in walls else v      # wnętrze ściany traktowane jak linia
    return -1


def footprint(floor):
    """Obrys budynku na kondygnacji (wszystko poza obszarem zewnętrznym, łącznie ze ścianami)."""
    lab, outside, labels, walls = labelled(floor)
    mask = ~np.isin(lab, list(outside))
    return region_poly(mask).buffer(0)


def rooms(floor, verbose=False):
    bar, labels, ws, wn = raster(floor)
    lab, n = ndimage.label(~bar)
    outside = set(np.unique(np.concatenate((lab[0], lab[-1], lab[:, 0], lab[:, -1]))))
    res, by_lab = {}, {}
    for name, (x, y) in labels:
        c, r = to_px((x, y))
        lid = lab[int(r), int(c)]
        if lid == 0:  # etykieta na linii — szukaj w sąsiedztwie
            win = lab[int(r) - 5:int(r) + 6, int(c) - 5:int(c) + 6]
            nz = win[win > 0]
            lid = int(np.bincount(nz).argmax()) if nz.size else 0
        by_lab.setdefault(lid, []).append(name)
        res[name] = lid
    out = {}
    for name, lid in res.items():
        if lid in outside or lid == 0:
            if verbose:
                print(f"{name:6s} WYCIEK na zewnątrz", file=sys.stderr)
            continue
        out[name] = region_poly(lab == lid)
        ROOM_LAB.setdefault(floor, {})[name] = lid
    if verbose:
        for name in sorted(res):
            lid = res[name]
            share = [m for m in by_lab.get(lid, []) if m != name]
            if name in out:
                p = out[name]
                b = p.bounds
                print(f"{name:6s} A={p.area / 1e6:7.2f} m2  bbox=({b[0]:.0f},{b[1]:.0f})-({b[2]:.0f},{b[3]:.0f})"
                      + (f"  WSPÓLNE z {share}" if share else ""))
    return out


def save_png(floor, path):
    bar, labels, ws, wn = raster(floor)
    lab, n = ndimage.label(~bar)
    rng = np.random.default_rng(1)
    col = rng.integers(60, 255, size=(n + 1, 3), dtype=np.uint8)
    col[0] = 0
    img = col[lab]
    img[bar] = 0
    Image.fromarray(img).resize((img.shape[1] // 2, img.shape[0] // 2)).save(path)


if __name__ == "__main__":
    for fl in (0, 1):
        print("=== kondygnacja", fl)
        rooms(fl, verbose=True)
    if len(sys.argv) > 1:
        save_png(0, sys.argv[1] + "_0.png")
        save_png(1, sys.argv[1] + "_1.png")
