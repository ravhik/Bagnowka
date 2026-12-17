# -*- coding: utf-8 -*-
"""Trasowanie przewodów po rzucie (A* na siatce 50 mm): przejścia tylko przez wnętrza pomieszczeń
i otwory drzwiowe, kara za zmianę kierunku i za zajęte pasy (przewody układają się równolegle w wiązki)."""
import heapq
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import rooms as R

CELL = 50.0


class Grid:
    def __init__(self, floor, extra_block=(), allow_rects=()):
        doc, msp, ws, wn, dc, labels = R.load(floor)
        W, H = int((R.X1 - R.X0) / CELL), int((R.Y1 - R.Y0) / CELL)
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        tp = lambda p: ((p[0] - R.X0) / CELL, (R.Y1 - p[1]) / CELL)
        gate = [((480.0, 0.0), (5980.0, 0.0))] if floor == 0 else []      # brama garażowa (zamknięcie obrysu)
        for s in ws + wn + gate:
            d.line([tp(s[0]), tp(s[1])], fill=255, width=1)
        bar = np.array(im) > 0
        lab, n = ndimage.label(~bar)
        outside = set(np.unique(np.concatenate((lab[0], lab[-1], lab[:, 0], lab[:, -1])))) - {0}
        dt = ndimage.distance_transform_edt(~bar)
        ids = np.arange(1, n + 1)
        mx = ndimage.maximum(dt, lab, index=ids)
        thin = {int(i) for i, m in zip(ids, mx) if m * CELL < 260.0}
        free = (lab > 0) & ~np.isin(lab, list(outside | thin))
        # odsunięcie od lic ścian o 1 komórkę
        free &= ndimage.binary_erosion(free, iterations=1)
        # ściany wewnętrzne przechodne (tuleje) z karą; zewnętrzne (strefa 650 mm od terenu) — zablokowane
        outm = np.isin(lab, list(outside))
        ext = ndimage.binary_dilation(outm, iterations=int(650 / CELL))
        self.passable = ~free & ~ext
        if floor == 1:   # otwór schodów w stropie
            extra_block = list(extra_block) + [(5722.0, -9578.0, 9882.0, -8578.0)]
        for x1, y1, x2, y2 in extra_block:
            c1, r1 = self._rc_raw(x1, y2)
            c2, r2 = self._rc_raw(x2, y1)
            free[max(0, r1):r2 + 1, max(0, c1):c2 + 1] = False
        for x1, y1, x2, y2 in allow_rects:
            c1, r1 = self._rc_raw(x1, y2)
            c2, r2 = self._rc_raw(x2, y1)
            free[max(0, r1):r2 + 1, max(0, c1):c2 + 1] = True
        self.free = free
        self.use = np.zeros(free.shape, dtype=np.float32)
        self.H, self.W = free.shape

    @staticmethod
    def _rc_raw(x, y):
        return int((x - R.X0) / CELL), int((R.Y1 - y) / CELL)

    def rc(self, x, y):
        c, r = self._rc_raw(x, y)
        return r, c

    def xy(self, r, c):
        return (R.X0 + (c + 0.5) * CELL, R.Y1 - (r + 0.5) * CELL)

    def nearest_free(self, r, c):
        if self.free[r, c]:
            return r, c
        best = None
        for rad in range(1, 60):
            for dr in range(-rad, rad + 1):
                for dc in (-rad, rad) if abs(dr) != rad else range(-rad, rad + 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < self.H and 0 <= cc < self.W and self.free[rr, cc]:
                        d = dr * dr + dc * dc
                        if best is None or d < best[0]:
                            best = (d, rr, cc)
            if best:
                return best[1], best[2]
        return r, c

    def route(self, start, target_mask, turn=6.0, cong=3.0, width=1, wall_cost=14.0):
        """A* (4 kierunki) od punktu start (x,y) do dowolnej komórki maski target_mask."""
        sr, sc = self.nearest_free(*self.rc(*start))
        tr_, tc_ = np.nonzero(target_mask & self.free)
        if len(tr_) == 0:
            return None
        tset = set(zip(tr_.tolist(), tc_.tolist()))
        tcen = (float(tr_.mean()), float(tc_.mean()))
        h = lambda r, c: abs(r - tcen[0]) + abs(c - tcen[1])
        dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        start_states = [(h(sr, sc), 0.0, sr, sc, -1)]
        best = {}
        prev = {}
        pq = start_states
        found = None
        while pq:
            f, g, r, c, d = heapq.heappop(pq)
            key = (r, c, d)
            if best.get(key, 1e18) < g:
                continue
            if (r, c) in tset:
                found = key
                break
            for k, (dr, dc) in enumerate(dirs):
                rr, cc = r + dr, c + dc
                if not (0 <= rr < self.H and 0 <= cc < self.W):
                    continue
                fr = self.free[rr, cc]
                if not fr and not (wall_cost and self.passable[rr, cc]):
                    continue
                ng = g + 1.0 + (turn if (d != -1 and k != d) else 0.0) + cong * float(self.use[rr, cc]) + (0.0 if fr else wall_cost)
                nk = (rr, cc, k)
                if ng < best.get(nk, 1e18):
                    best[nk] = ng
                    prev[nk] = key
                    heapq.heappush(pq, (ng + h(rr, cc) * 0.9, ng, rr, cc, k))
        if not found:
            return None
        path = []
        k = found
        while k in prev:
            path.append((k[0], k[1]))
            k = prev[k]
        path.append((k[0], k[1]))
        path.reverse()
        for r, c in path:
            self.use[max(0, r - width):r + width + 1, max(0, c - width):c + width + 1] += 1.0
        pts = [self.xy(r, c) for r, c in path]
        return simplify(pts)

    def mask_poly(self, poly, grow=0.0):
        """Maska komórek wewnątrz wieloboku (shapely)."""
        from shapely.geometry import Point
        p = poly.buffer(grow) if grow else poly
        x1, y1, x2, y2 = p.bounds
        r1, c1 = self.rc(x1, y2)
        r2, c2 = self.rc(x2, y1)
        m = np.zeros(self.free.shape, dtype=bool)
        from shapely import prepared
        pp = prepared.prep(p)
        for r in range(max(0, r1), min(self.H, r2 + 1)):
            for c in range(max(0, c1), min(self.W, c2 + 1)):
                if pp.contains(Point(*self.xy(r, c))):
                    m[r, c] = True
        return m


def simplify(pts):
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-6:
            continue
        out.append(b)
    out.append(pts[-1])
    return out


def offset_polyline(pts, d):
    """Przesunięcie łamanej ortogonalnej o d (w lewo dodatnie)."""
    from shapely.geometry import LineString
    if len(pts) < 2:
        return pts
    ls = LineString(pts)
    o = ls.offset_curve(d, join_style=2)
    if o.is_empty:
        return pts
    if o.geom_type == "MultiLineString":
        o = max(o.geoms, key=lambda g: g.length)
    return list(o.coords)
