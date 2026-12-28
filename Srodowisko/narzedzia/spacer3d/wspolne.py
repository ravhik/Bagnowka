# -*- coding: utf-8 -*-
"""Wspólny zapis siatek i linii dla spaceru 3D. Metry, układ projektu: x na wschód, y na północ, z w górę od ±0,00."""
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
OUT = ROOT / "Srodowisko" / "_build" / "spacer3d"
OUT.mkdir(parents=True, exist_ok=True)


class Zapis:
    """Siatki: warstwa, kondygnacja (0, 1, 2 = dach, 9 = teren), pokój, nazwa, materiał, opcjonalnie skrzydło ruchome (dyn)."""

    def __init__(self, nazwa):
        self.nazwa, self.el, self.V, self.F, self.nv, self.nf = nazwa, [], [], [], 0, 0

    def dodaj(self, w, k, pok, nazwa, mat, V, F, dyn=None):
        V, F = np.asarray(V, "f4").reshape(-1, 3), np.asarray(F, "u4").reshape(-1, 3)
        if not len(F):
            return
        u, inv = np.unique(F, return_inverse=True)
        V, F = V[u], inv.reshape(-1, 3).astype("u4")
        self.el.append(dict(w=w, k=k, p=pok, n=nazwa, m=mat, v=[self.nv, len(V)], f=[self.nf, len(F)], **({"dyn": dyn} if dyn else {})))
        self.V.append(V), self.F.append(F)
        self.nv += len(V)
        self.nf += len(F)

    def skrzynki(self, w, k, pok, nazwa, mat, L, dyn=None):
        """Prostopadłościany [((x0, y0, z0), (x1, y1, z1)), …]."""
        V, F = [], []
        for a, b in L:
            x0, y0, z0 = np.minimum(a, b)
            x1, y1, z1 = np.maximum(a, b)
            n = len(V)
            V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
            F += [[n + i for i in t] for t in ((0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7))]
        self.dodaj(w, k, pok, nazwa, mat, V, F, dyn)

    def wielokat(self, w, k, pok, nazwa, mat, g, z, h=0.0, skala=1000.0):
        """Wielokąt shapely → płyta o wierzchu z i grubości h."""
        import shapely
        for P in getattr(g, "geoms", [g]):
            if P.geom_type != "Polygon" or P.area < 1e3 / 1e6 * skala ** 2 * 1e-3:
                continue
            V, F = [], []
            for t in shapely.constrained_delaunay_triangles(P).geoms:
                c = list(shapely.geometry.polygon.orient(t).exterior.coords)[:3]
                F.append([len(V), len(V) + 1, len(V) + 2])
                V += [(x / skala, y / skala, z) for x, y, *_ in c]
            if h:
                for r in [P.exterior, *P.interiors]:
                    c = [(x / skala, y / skala) for x, y, *_ in r.coords]
                    if not r.is_ccw:
                        c = c[::-1]
                    if r is not P.exterior:
                        c = c[::-1]
                    for a, b in zip(c[:-1], c[1:]):
                        n = len(V)
                        V += [(*a, z - h), (*b, z - h), (*b, z), (*a, z)]
                        F += [[n, n + 1, n + 2], [n, n + 2, n + 3]]
            V = np.array(V)
            u, inv = np.unique(V.round(4), axis=0, return_inverse=True)
            self.dodaj(w, k, pok, nazwa, mat, u, inv.reshape(-1)[np.array(F)])

    def teren(self, nazwa, mat, g, z, oczko, fala):
        """Powierzchnia terenu pocięta siatką `oczko` [mm]; fala(x, y) w metrach dodaje pofalowanie (0 przy krawędziach)."""
        import shapely
        from shapely.geometry import box
        x0, y0, x1, y1 = g.bounds
        shapely.prepare(g)
        V, F = {}, []
        for i in range(int((x1 - x0) // oczko) + 1):
            for j in range(int((y1 - y0) // oczko) + 1):
                q = box(x0 + i * oczko, y0 + j * oczko, x0 + (i + 1) * oczko, y0 + (j + 1) * oczko)
                if not g.intersects(q):
                    continue
                c = q if g.contains(q) else g.intersection(q)
                for P in getattr(c, "geoms", [c]):
                    if P.geom_type != "Polygon" or P.area < 100:
                        continue
                    for t in shapely.constrained_delaunay_triangles(P).geoms:
                        k = [(round(x), round(y)) for x, y, *_ in list(shapely.geometry.polygon.orient(t).exterior.coords)[:3]]
                        F.append([V.setdefault(p, len(V)) for p in k])
        P = np.array(list(V), float)
        self.dodaj("ogrod", 9, "ogród", nazwa, mat, np.column_stack([P / 1000, z + fala(P[:, 0], P[:, 1])]), F)

    def walec(self, w, k, pok, nazwa, mat, x, y, z0, z1, r, r2=None, n=28):
        r2 = r if r2 is None else r2
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        V = [(x + r * np.cos(t), y + r * np.sin(t), z0) for t in a] + [(x + r2 * np.cos(t), y + r2 * np.sin(t), z1) for t in a] + [(x, y, z0), (x, y, z1)]
        F = []
        for i in range(n):
            j = (i + 1) % n
            F += [[i, j, n + j], [i, n + j, n + i], [2 * n, j, i], [2 * n + 1, n + i, n + j]]
        self.dodaj(w, k, pok, nazwa, mat, V, F)

    def rury(self, w, k, pok, nazwa, mat, AB, r, n=6):
        """Proste pręty między punktami [(a, b), …]."""
        V, F = [], []
        for a, b in AB:
            a, b = np.array(a, float), np.array(b, float)
            d = (b - a) / (np.linalg.norm(b - a) or 1)
            u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
            u /= np.linalg.norm(u)
            v = np.cross(d, u)
            m = len(V)
            for c in (a, b):
                V += [c + r * (np.cos(t) * u + np.sin(t) * v) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
            for i in range(n):
                j = (i + 1) % n
                F += [[m + i, m + n + i, m + n + j], [m + i, m + n + j, m + j]]
        self.dodaj(w, k, pok, nazwa, mat, V, F)

    def zapisz(self, **dane):
        np.concatenate(self.V).astype("<f4").tofile(OUT / f"{self.nazwa}.v.bin")
        np.concatenate(self.F).astype("<u4").tofile(OUT / f"{self.nazwa}.f.bin")
        (OUT / f"{self.nazwa}.json").write_text(json.dumps(dict(el=self.el, **dane), ensure_ascii=False, default=lambda o: o.item()), "utf8")
        print(self.nazwa, len(self.el), "elementów,", self.nf, "trójkątów")
