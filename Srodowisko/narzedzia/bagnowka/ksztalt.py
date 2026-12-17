# -*- coding: utf-8 -*-
"""Wspólny opis kształtu obiektów biblioteki. Z JEDNEJ listy części powstają: siatka 3D (GLB, IFC, Blender), rzut 2D i widoki (DXF).
Układ lokalny [mm]: x — szerokość (w prawo, patrząc od frontu), y — głębokość (tył = większe y, front patrzy w −y), z — wysokość.
Obiekty przyścienne: ściana w y = 0, front w y = −gł. Obiekty wolnostojące: środek rzutu w (0, 0). Dzięki temu obrót `rot` w danych
znaczy zawsze to samo: 0° = front na płd., 90° = front na wsch., 180° = płn., 270° = zach."""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

JAKOSC = {"niska": 0, "wysoka": 1}


class Czesc:
    """Część obiektu: siatka (V [n×3], F [m×3]), kod materiału i udział w rysunkach 2D."""

    def __init__(self, V, F, mat, nazwa="", plan=True, widok=True, gladka=False, kod=None):
        self.V, self.F, self.mat, self.nazwa = np.asarray(V, float), np.asarray(F, int), mat, nazwa
        self.plan, self.widok, self.gladka, self.kod = plan, widok, gladka, kod
        self._sil = {}

    def kopia(self, **kw):
        c = Czesc(self.V.copy(), self.F.copy(), self.mat, self.nazwa, self.plan, self.widok, self.gladka, self.kod)
        if hasattr(self, "ruch"):
            c.ruch = self.ruch
        for k, v in kw.items():
            setattr(c, k, v)
        return c

    def T(self, M=None, d=(0, 0, 0)):
        V = self.V if M is None else self.V @ np.asarray(M).T
        c = self.kopia()
        c.V = V + np.asarray(d, float)
        if M is not None and np.linalg.det(np.asarray(M)) < 0:
            c.F = c.F[:, ::-1]
        return c

    def bbox(self):
        return self.V.min(0), self.V.max(0)

    def sylwetka(self, os="z"):
        """Rzut siatki na płaszczyznę: z — plan (x, y); y — widok z przodu (x, z); x — widok z prawego boku (y, z)."""
        if os not in self._sil:
            i, j = {"z": (0, 1), "y": (0, 2), "x": (1, 2)}[os]
            P = self.V[:, (i, j)]
            T_ = P[self.F]
            ar = ((T_[:, 1, 0] - T_[:, 0, 0]) * (T_[:, 2, 1] - T_[:, 0, 1]) - (T_[:, 2, 0] - T_[:, 0, 0]) * (T_[:, 1, 1] - T_[:, 0, 1])) / 2
            sel = ar > 1e-2                                   # dla brył zamkniętych wystarczą trójkąty jednej orientacji
            if not sel.any():
                sel = np.abs(ar) > 1e-2
            if sel.any():
                ring = np.concatenate([T_[sel], T_[sel][:, :1]], axis=1)
                g = shapely.union_all(shapely.buffer(shapely.polygons(ring), 0.05, join_style="mitre"))
                self._sil[os] = g.simplify(0.6)
            else:
                self._sil[os] = Polygon()
        return self._sil[os]


# ---------------------------------------------------------------- podstawowe bryły
def rotm(os, kat):
    c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    return {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[os]


def obroc(czesci, os, kat, wokol=(0, 0, 0)):
    w = np.asarray(wokol, float)
    M = rotm(os, kat)
    return [c.T(None, -w).T(M).T(None, w) for c in czesci]


def przesun(czesci, d):
    return [c.T(None, d) for c in czesci]


def pudlo(x0, x1, y0, y1, z0, z1, mat, r=0.0, n=3, nazwa="", podz=0.0, **kw):
    """Prostopadłościan; r > 0 — krawędzie i naroża zaokrąglone promieniem r (n podziałów łuku)."""
    x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
    h = np.array([(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2])
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    r = min(r, h.min() * 0.999)
    if r <= 0.05:
        V = np.array([[sx, sy, sz] for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)], float) * h + c
        F = [(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4), (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5)]
        return Czesc(V, F, mat, nazwa, **kw)
    # siatka sześcianu z liniami podziału zagęszczonymi w strefie zaokrąglenia
    ang = [math.tan(math.pi / 4 * k / n) for k in range(n + 1)]
    V, F = [], []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        gu, gv = ([-h[w_] + r - r * a for a in reversed(ang)] + _srodek(h[w_] - r, podz) + [h[w_] - r + r * a for a in ang] for w_ in (u, v))
        gu, gv = list(gu), list(gv)
        for s in (-1, 1):
            b = len(V)
            for q in gv:
                for p in gu:
                    w = np.zeros(3)
                    w[ax], w[u], w[v] = s * h[ax], p, q
                    inn = np.clip(w, -(h - r), h - r)
                    d = w - inn
                    V.append(inn + d / np.linalg.norm(d) * r + c)
            m = len(gu)
            for jj in range(len(gv) - 1):
                for ii in range(m - 1):
                    a, b1, c1, d1 = b + jj * m + ii, b + jj * m + ii + 1, b + (jj + 1) * m + ii + 1, b + (jj + 1) * m + ii
                    F += [(a, b1, c1), (a, c1, d1)] if s > 0 else [(a, c1, b1), (a, d1, c1)]
    return spaw(Czesc(V, F, mat, nazwa, gladka=True, **kw))


def _srodek(a, podz):
    """Dodatkowe linie podziału płaskiej części ściany (a — półdługość), co najwyżej co `podz` mm."""
    if not podz or 2 * a <= podz:
        return []
    k = int(math.ceil(2 * a / podz))
    return [-a + 2 * a * i / k for i in range(1, k)]


def spaw(cz, tol=0.01):
    k = np.round(cz.V / tol).astype(np.int64)
    _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    inv = np.asarray(inv).ravel()
    F = inv[cz.F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    cz.V, cz.F = cz.V[idx], F
    return cz


def poducha(x0, x1, y0, y1, z0, z1, mat, r=60, puch=0.0, n=4, nazwa="", podz=60.0, **kw):
    """Element tapicerowany: zaokrąglone pudło z gęstszą siatką, opcjonalnie wypukłe (puch — strzałka wybrzuszenia góry)."""
    x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
    c = pudlo(x0, x1, y0, y1, z0, z1, mat, r=r, n=n, nazwa=nazwa, podz=podz, **kw)
    if puch:
        u, v = (c.V[:, 0] - (x0 + x1) / 2) / ((x1 - x0) / 2), (c.V[:, 1] - (y0 + y1) / 2) / ((y1 - y0) / 2)
        w = np.sqrt(np.clip(1 - u ** 2, 0, 1) * np.clip(1 - v ** 2, 0, 1))
        c.V[:, 2] -= puch * (1 - w) * np.clip((c.V[:, 2] - (z0 + z1) / 2) / ((z1 - z0) / 2), 0, 1)
    return c


def toczony(cx, cy, profil, mat, n=40, nazwa="", os="z", gladka=True, **kw):
    """Bryła obrotowa: profil [(promień, wysokość)…] od dołu do góry; os — oś obrotu."""
    V, F = [], []
    for r, z in profil:
        for k in range(n):
            a = 2 * math.pi * k / n
            V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(profil) - 1):
        for k in range(n):
            a, b, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k
            F += [(a, b, c), (a, c, d)]
    for i, s in ((0, -1), (len(profil) - 1, 1)):
        if profil[i][0] > 0.01:
            q = len(V)
            V.append((0, 0, profil[i][1]))
            for k in range(n):
                a, b = i * n + k, i * n + (k + 1) % n
                F.append((q, a, b) if s > 0 else (q, b, a))
    c = spaw(Czesc(V, F, mat, nazwa, gladka=gladka, **kw))
    if os == "y":
        c = c.T([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    elif os == "x":
        c = c.T([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    return c.T(None, (cx, cy, 0)) if os == "z" else c.T(None, (cx, cy, 0))


def walec(cx, cy, z0, z1, r, mat, r2=None, n=36, faza=0.0, nazwa="", **kw):
    r2 = r if r2 is None else r2
    if faza:
        pr = [(max(r - faza, 0.1), z0), (r, z0 + faza), (r2, z1 - faza), (max(r2 - faza, 0.1), z1)]
    else:
        pr = [(r, z0), (r2, z1)]
    return toczony(cx, cy, pr, mat, n=n, nazwa=nazwa, **kw)


def walec_y(cx, cz, y0, y1, r, mat, n=28, nazwa="", **kw):
    """Walec o osi równoległej do y (pokrętła, nawiewy)."""
    c = toczony(0, 0, [(r, 0), (r, abs(y1 - y0))], mat, n=n, nazwa=nazwa, **kw)
    c = c.T([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    c = c.T(None, (cx, 0, cz))
    lo, hi = c.bbox()
    return c.T(None, (0, min(y0, y1) - lo[1], 0))


def walec_x(cy, cz, x0, x1, r, mat, n=28, nazwa="", **kw):
    c = toczony(0, 0, [(r, 0), (r, abs(x1 - x0))], mat, n=n, nazwa=nazwa, **kw)
    c = c.T([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    c = c.T(None, (0, cy, cz))
    lo, hi = c.bbox()
    return c.T(None, (min(x0, x1) - lo[0], 0, 0))


def rura(pkt, r, mat, n=14, nazwa="", gladz=0, **kw):
    """Rura o promieniu r wzdłuż łamanej (gladz — liczba podziałów Catmulla-Roma)."""
    P = [np.asarray(p, float) for p in pkt]
    if gladz:
        Q = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for k in range(gladz):
                t = k / gladz
                Q.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        P = Q + [P[-1]]
    rr = r if isinstance(r, (list, tuple)) else [r] * len(P)
    V, F = [], []
    t0 = P[1] - P[0]
    t0 /= np.linalg.norm(t0)
    up = np.array([0, 0, 1.0]) if abs(t0[2]) < 0.9 else np.array([1.0, 0, 0])
    nrm = np.cross(t0, up)
    nrm /= np.linalg.norm(nrm)
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        t /= np.linalg.norm(t)
        nrm = nrm - t * nrm.dot(t)
        nrm /= np.linalg.norm(nrm)
        b = np.cross(t, nrm)
        for k in range(n):
            a = 2 * math.pi * k / n
            V.append(p + rr[min(i, len(rr) - 1)] * (math.cos(a) * nrm + math.sin(a) * b))
    for i in range(len(P) - 1):
        for k in range(n):
            a, b1, c1, d1 = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k
            F += [(a, b1, c1), (a, c1, d1)]
    for i, s in ((0, -1), (len(P) - 1, 1)):
        q = len(V)
        V.append(P[i])
        for k in range(n):
            a, b1 = i * n + k, i * n + (k + 1) % n
            F.append((q, a, b1) if s > 0 else (q, b1, a))
    c = Czesc(V, F, mat, nazwa, gladka=True, **kw)
    v = c.V[c.F]
    if np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() < 0:
        c.F = c.F[:, ::-1]
    return c


def wyciag(poly, a0, a1, mat, plaszcz="xy", nazwa="", **kw):
    """Wyciągnięcie wielokąta (także z otworami): płaszczyzna xy → wzdłuż z, xz → wzdłuż y, yz → wzdłuż x."""
    from shapely import constrained_delaunay_triangles
    from shapely.geometry.polygon import orient
    if isinstance(poly, (list, tuple)):
        poly = Polygon(poly)
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    V, F = [], []
    lo, hi = min(a0, a1), max(a0, a1)
    for pg in polys:
        pg = orient(pg)
        for t in constrained_delaunay_triangles(pg).geoms:
            t = orient(t)
            q = list(t.exterior.coords)[:3]
            b = len(V)
            V += [(x, y, hi) for x, y in q] + [(x, y, lo) for x, y in q]
            F += [(b, b + 1, b + 2), (b + 3, b + 5, b + 4)]
        for ring in [pg.exterior, *pg.interiors]:
            c = list(ring.coords)
            for (x1, y1), (x2, y2) in zip(c[:-1], c[1:]):
                b = len(V)
                V += [(x1, y1, lo), (x2, y2, lo), (x2, y2, hi), (x1, y1, hi)]
                F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    cz = spaw(Czesc(V, F, mat, nazwa, **kw))
    if plaszcz == "xz":
        cz.V = cz.V[:, (0, 2, 1)]
        cz.F = cz.F[:, ::-1]
    elif plaszcz == "yz":
        cz.V = cz.V[:, (2, 0, 1)]
    else:
        cz.ekstr = (unary_union(polys), lo, hi)                              # dla IFC: bryła wyciągana zamiast siatki
    return cz


# ---------------------------------------------------------------- obiekt
class Obiekt:
    def __init__(self, czesci):
        self.czesci = [c for c in _plaska(czesci) if c is not None]

    def bbox(self):
        b = [c.bbox() for c in self.czesci]
        return np.min([x[0] for x in b], 0), np.max([x[1] for x in b], 0)

    def widok(self, os="z", min_pole=0.0):
        """Rysunek z zasłanianiem: lista (linie [LineString…], wypełnienie [Polygon], materiał, nazwa) od najdalszych do najbliższych.
        Krawędź części jest widoczna tam, gdzie nie zasłania jej część bliższa oka."""
        kl = {"z": lambda c: c.bbox()[1][2], "y": lambda c: -c.bbox()[0][1], "x": lambda c: c.bbox()[1][0]}[os]
        cz = [c for c in self.czesci if (c.plan if os == "z" else c.widok)]
        cz = sorted(cz, key=kl)
        out, zas = [], Polygon()
        for c in reversed(cz):
            s = c.sylwetka(os)
            if s.is_empty or s.area < min_pole:
                continue
            gr = s.boundary
            wid = gr.difference(zas.buffer(-0.4)) if not zas.is_empty else gr
            pole = s.difference(zas)
            ln = [g for g in (wid.geoms if hasattr(wid, "geoms") else [wid]) if g.geom_type == "LineString" and g.length > 3]
            if ln:
                out.append((ln, pole, c.mat, c.nazwa))
            zas = unary_union([zas, s])
        return out[::-1]

    def obrys(self, os="z"):
        return unary_union([c.sylwetka(os) for c in self.czesci if (c.plan if os == "z" else c.widok)])


def _plaska(x):
    for c in x:
        if isinstance(c, (list, tuple)):
            yield from _plaska(c)
        else:
            yield c
