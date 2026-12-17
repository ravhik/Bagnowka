# -*- coding: utf-8 -*-
"""E6 — generator roślin 3D do wizualizacji (Blender/bpy): każdy gatunek z projektu ma własny pokrój, liść, kwiat i rozmiar wg e6_ros.GROWTH.
Geometria liczona w numpy (liście i źdźbła jako czworokąty), zwracana jako siatki Blendera; kolor w atrybucie 'Col'."""
import math

import bpy
import numpy as np

UP = np.array([0.0, 0.0, 1.0])


def nrm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def srgb(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def vary(rng, n, rgb, v=0.16, h=0.06):
    """n kolorów (liniowych) wokół rgb (0–255)."""
    base = srgb(rgb)[None]
    k = np.clip(1 + v * rng.normal(size=(n, 1)), 0.45, 1.6)
    return np.clip(base * k * (1 + h * rng.normal(size=(n, 3))), 0.001, 1)


class Geo:
    def __init__(self):
        self.V, self.F, self.C, self.M, self.n = [], [], [], [], 0

    def add(self, V, F, C, mat):
        V, F = np.asarray(V, np.float32).reshape(-1, 3), np.asarray(F, np.int64).reshape(-1, 4)
        if not len(F):
            return
        C = np.asarray(C, np.float32)
        if C.ndim == 1:
            C = np.repeat(C[None], len(V), 0)
        self.V.append(V)
        self.F.append(F + self.n)
        self.C.append(C)
        self.M.append(np.full(len(F), mat, np.int32))
        self.n += len(V)

    # ---- liście: romb o osi D, normalnej N
    def leaves(self, P, D, N, L, W, col, mat=0, droop=0.15):
        n = len(P)
        if not n:
            return
        D = nrm(D)
        S = nrm(np.cross(D, N))
        L, W = np.broadcast_to(L, (n,))[:, None], np.broadcast_to(W, (n,))[:, None]
        V = np.stack([P, P + D * L * .45 + S * W * .5, P + D * L - UP * L * droop, P + D * L * .45 - S * W * .5], 1)
        self.add(V, np.arange(4 * n).reshape(n, 4), np.repeat(col, 4, 0), mat)

    # ---- źdźbła: łuk od podstawy; az — kierunek pochylenia, t0 — pochylenie u dołu, bend — wygięcie [rad]
    def blades(self, B, az, L, w, t0, bend, c0, c1, seg=4, mat=0):
        n = len(B)
        if not n:
            return
        L, w = np.broadcast_to(L, (n,)), np.broadcast_to(w, (n,))
        t0, bend = np.broadcast_to(t0, (n,)), np.broadcast_to(bend, (n,))
        ca, sa = np.cos(az), np.sin(az)
        side = np.stack([-sa, ca, np.zeros(n)], 1)
        pts, cols, p = [], [], np.array(B, float)
        for i in range(seg + 1):
            s = i / seg
            ww = (w * (1 - s) ** .7 * .5 + 1e-4)[:, None]
            pts += [p - side * ww, p + side * ww]
            cc = c0 * (1 - s) + c1 * s
            cols += [cc, cc]
            a = t0 + bend * (s + .5 / seg)
            p = p + np.stack([np.sin(a) * ca, np.sin(a) * sa, np.cos(a)], 1) * (L / seg)[:, None]
        V = np.stack(pts, 1)
        C = np.stack(cols, 1)
        k = 2 * (seg + 1)
        f = np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(seg)])
        F = (np.arange(n)[:, None, None] * k + f[None]).reshape(-1, 4)
        self.add(V, F, C.reshape(-1, 3), mat)
        return p

    # ---- rurki: odcinki A→B o promieniach ra, rb
    def tubes(self, A, B, ra, rb, col, k=5, mat=1):
        A, B = np.asarray(A, float), np.asarray(B, float)
        n = len(A)
        if not n:
            return
        d = nrm(B - A)
        ref = np.where(np.abs(d[:, 2:3]) > .9, np.array([[1.0, 0, 0]]), UP[None])
        u = nrm(np.cross(d, ref))
        v = np.cross(d, u)
        a = np.arange(k) * 2 * math.pi / k
        ring = np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]
        V = np.concatenate([A[:, None] + ring * np.broadcast_to(ra, (n,))[:, None, None], B[:, None] + ring * np.broadcast_to(rb, (n,))[:, None, None]], 1)
        f = np.array([[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)])
        F = (np.arange(n)[:, None, None] * 2 * k + f[None]).reshape(-1, 4)
        c = np.asarray(col, np.float32)
        c = np.repeat(c[None], n * 2 * k, 0) if c.ndim == 1 else np.repeat(c, 2 * k, 0)
        self.add(V, F, c, mat)

    def florets(self, P, N, s, col, mat=2):
        """Małe płatki: kwadrat prostopadły do N, losowo obrócony."""
        n = len(P)
        if not n:
            return
        N = nrm(N)
        ref = np.where(np.abs(N[:, 2:3]) > .9, np.array([[1.0, 0, 0]]), UP[None])
        u = nrm(np.cross(N, ref))
        v = np.cross(N, u)
        s = np.broadcast_to(s, (n,))[:, None]
        V = np.stack([P - u * s, P - v * s * .9, P + u * s, P + v * s * .9], 1)
        self.add(V, np.arange(4 * n).reshape(n, 4), np.repeat(col, 4, 0), mat)

    def box(self, a, b, col, mat=0):
        x0, y0, z0 = a
        x1, y1, z1 = b
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.add(V, F, srgb(col), mat)

    def mesh(self, name, mats, smooth=None):
        V, F, C, M = np.concatenate(self.V), np.concatenate(self.F), np.concatenate(self.C), np.concatenate(self.M)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.ravel())
        me.loops.add(len(F) * 4)
        me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
        me.polygons.add(len(F))
        me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 4, 4, dtype=np.int32))
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", M)
        me.polygons.foreach_set("use_smooth", (M == 1) if smooth is None else np.full(len(F), smooth))
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1), np.float32)], 1).ravel())
        me.update(calc_edges=True)
        return me


# ---------------------------------------------------------------- szkielet drzewa
def rot_about(v, axis, a):
    c, s = math.cos(a), math.sin(a)
    return v * c + np.cross(axis, v) * s + axis * (axis @ v) * (1 - c)


def branch(rng, p, d, L, r, n, up, wob):
    """Łamana gałęzi: lista punktów i promieni."""
    pts, rad = [np.array(p, float)], [r]
    d = np.array(d, float)
    for i in range(n):
        d = d + UP * up / n + rng.normal(size=3) * wob / n
        d /= np.linalg.norm(d)
        pts.append(pts[-1] + d * L / n)
        rad.append(r * (1 - .85 * (i + 1) / n))
    return pts, rad


def skeleton(rng, stems, lev, envelope):
    """stems: [(punkty, promienie)], lev: lista słowników (n, kąt, dł., up, wob, seg, start). Zwraca segmenty i końcówki (p, d)."""
    A, B, ra, rb = [], [], [], []
    tips = []

    def put(pts, rad):
        for i in range(len(pts) - 1):
            A.append(pts[i]); B.append(pts[i + 1]); ra.append(rad[i]); rb.append(max(rad[i + 1], .0012))

    def grow(pts, rad, k):
        put(pts, rad)
        if k >= len(lev):
            for i in range(1, len(pts)):
                tips.append((pts[i], pts[i] - pts[i - 1]))
            return
        q = lev[k]
        m = len(pts) - 1
        for j in range(q["n"]):
            t = q.get("start", .2) + (1 - q.get("start", .2)) * ((j + rng.uniform(.1, .9)) / q["n"])
            f = t * m
            i = min(int(f), m - 1)
            p = pts[i] + (pts[i + 1] - pts[i]) * (f - i)
            ax = nrm(pts[i + 1] - pts[i])
            perp = nrm(np.cross(ax, rng.normal(size=3)))
            d = rot_about(ax, perp, math.radians(q["ang"] * rng.uniform(.75, 1.25)))
            L = q["L"](p, t, rng) if callable(q["L"]) else q["L"] * rng.uniform(.7, 1.2)
            if envelope is not None and k == 0:
                L = min(L, envelope(p[2]) * rng.uniform(.8, 1.12))
            if L < .04:
                continue
            r = min((rad[i] + (rad[i + 1] - rad[i]) * (f - i)) * .55, q.get("r", .03))
            grow(*branch(rng, p, d, L, r, q["seg"], q["up"], q["wob"]), k + 1)
    for pts, rad in stems:
        grow(pts, rad, 0)
    return (np.array(A), np.array(B), np.array(ra), np.array(rb)), (np.array([t[0] for t in tips]), np.array([t[1] for t in tips]))


def tree_mesh(name, mats, seed, h, w, stems, lean, zb, lev, leaf, n_leaf, rgb, bark, r0, env, season="lato", spread=0.12, leaf_keep=1.0, wob=.25):
    rng = np.random.default_rng(seed)
    st = []
    a0 = rng.uniform(0, 6.28)
    for k in range(stems):
        a = a0 + k * 2 * math.pi / stems + rng.uniform(-.3, .3)
        le = math.radians(rng.uniform(*lean))
        d = np.array([math.sin(le) * math.cos(a), math.sin(le) * math.sin(a), math.cos(le)])
        hh = h * (rng.uniform(.84, 1.0) if stems > 1 else .97)
        p0 = (spread * math.cos(a), spread * math.sin(a), -.05)
        st.append(branch(rng, p0, d, hh, r0 * rng.uniform(.8, 1.1), 10, .25, wob))
    segs, tips = skeleton(rng, st, lev, env)
    g = Geo()
    A, B, ra, rb = segs
    big = ra > .012
    g.tubes(A[big], B[big], ra[big], rb[big], srgb((255, 255, 255)), 7, 1)
    g.tubes(A[~big], B[~big], ra[~big], rb[~big], srgb(bark), 3, 3)
    P, D = tips
    P = P[P[:, 2] > zb * .8]
    if season != "zima" or leaf_keep > 0:
        keep = leaf_keep if season == "zima" else 1.0
        n = int(n_leaf * keep)
        i = rng.integers(0, len(P), n)
        Q = P[i] + rng.normal(size=(n, 3)) * leaf * .9
        dd = nrm(rng.normal(size=(n, 3)) + np.array([0, 0, -.35]))
        nn = nrm(rng.normal(size=(n, 3)) * .8 + UP)
        L = leaf * rng.uniform(.7, 1.25, n)
        c = vary(rng, n, (150, 112, 70) if season == "zima" else rgb, .2, .05)
        g.leaves(Q, dd, nn, L, L * .68, c, 0)
    return g.mesh(name, mats)


# ---------------------------------------------------------------- gatunki; mats = [liść, kora/łodyga, kwiat, gałązki]
def birch(name, mats, seed, h, w, season):
    zb = min(2.2, .33 * h)
    env = lambda z: w / 2 * math.sqrt(max(.04, 1 - ((z / h - .58) / .5) ** 2)) * .86 if z > zb else .0
    k = max(.55, min(1.0, h / 9))
    lev = [dict(n=int(17 + 9 * k), ang=52, L=9.0, up=.10, wob=.5, seg=5, start=zb / h, r=.03), dict(n=6, ang=48, L=w * .16 * k, up=-.25, wob=.8, seg=3, start=.25, r=.01),
           dict(n=5, ang=42, L=.22 + .05 * k, up=-.9, wob=.8, seg=2, start=.15, r=.004)]
    return tree_mesh(name, mats, seed, h, w, 4, (5, 13 if h > 5 else 9), zb, lev, .062, int(15000 + 26000 * k), (116, 146, 66), (92, 72, 62), .016 * h ** .85 * .55 + .012, env, season, .14, 0.0)


def hornbeam(name, mats, seed, h, w, season):
    env = lambda z: w / 2 * 1.35 * min(1.0, .62 + 1.6 * z / h) * math.sqrt(max(.02, 1 - max(0, (z / h - .45) / .56) ** 2.3))
    lev = [dict(n=int(60 + 9 * h), ang=36, L=5.0, up=1.0, wob=.25, seg=4, start=.05, r=.016), dict(n=6, ang=36, L=.16 + .16 * w, up=.5, wob=.6, seg=2, start=.15, r=.006),
           dict(n=4, ang=45, L=.13 + .04 * w, up=.2, wob=.7, seg=2, start=.2, r=.003)]
    return tree_mesh(name, mats, seed, h, w, 1, (0, 1), .15, lev, .062, int(13000 + 8200 * h * max(.8, w)), (92, 128, 58), (112, 100, 88), .012 * h + .012, env, season, 0, .16, .04)


def obelisk(name, mats, seed, h, w, season):
    env = lambda z: w / 2 * 1.25 * math.sqrt(max(.03, 1 - ((z / h - .5) / .56) ** 2))
    lev = [dict(n=18, ang=32, L=3.0, up=.9, wob=.4, seg=3, start=.16, r=.012), dict(n=6, ang=40, L=.3, up=.5, wob=.6, seg=2, start=.2, r=.004)]
    return tree_mesh(name, mats, seed, h, w, 5, (2, 7), .6, lev, .06, int(9000 + 2500 * h), (112, 142, 82), (96, 86, 80), .020, env, season, .12, 0.0)


def lamarck(name, mats, seed, h, w, season):
    zb = min(1.4, .28 * h)
    env = lambda z: w / 2 * math.sqrt(max(.04, 1 - ((z / h - .62) / .46) ** 2)) * .8 if z > zb else .0
    lev = [dict(n=14, ang=48, L=6.0, up=.5, wob=.5, seg=4, start=.28, r=.02), dict(n=6, ang=45, L=.2 * w, up=.25, wob=.7, seg=3, start=.25, r=.007), dict(n=5, ang=45, L=.22, up=.1, wob=.7, seg=2, start=.2, r=.003)]
    return tree_mesh(name, mats, seed, h, w, 6, (8, 19), zb, lev, .062, int(12000 + 4200 * w * h / 3), (122, 146, 78), (98, 88, 80), .012 * h + .006, env, season, .16, 0.0)


def robin(name, mats, seed, h, w, season):
    """Świdośliwa 'Robin Hill': wielopniowa, korona owalna, wzniesiona (węższa od Lamarcka)."""
    zb = min(1.2, .26 * h)
    env = lambda z: w / 2 * math.sqrt(max(.04, 1 - ((z / h - .58) / .46) ** 2)) * .85 if z > zb else .0
    lev = [dict(n=14, ang=32, L=.34 * w, up=.7, wob=.4, seg=4, start=.26, r=.017), dict(n=6, ang=40, L=.2 * w, up=.35, wob=.6, seg=3, start=.25, r=.006), dict(n=5, ang=45, L=.2, up=.15, wob=.7, seg=2, start=.2, r=.003)]
    return tree_mesh(name, mats, seed, h, w, 4, (4, 11), zb, lev, .05, int(9000 + 4000 * w * h / 3), (126, 150, 88), (98, 88, 80), .011 * h + .005, env, season, .16, 0.0)


def vine(name, mats, seed, h, w, season):
    """Winorośl, Guyot pojedynczy: pień do 0,6 m, łoza pozioma na drucie 0,70 (wzdłuż osi Y, długość w), 8 pionowych pędów do wysokości h, grona przy dolnym drucie."""
    rng = np.random.default_rng(seed)
    g = Geo()
    bark = srgb((104, 82, 62))
    P = np.array([[0, -.04, 0], [.012, -.02, .2], [-.008, 0, .42], [0, .02, .62]])
    g.tubes(P[:-1], P[1:], .016, .014, bark, 7, 1)
    young = h < 1.0
    zc = .70
    if not young:
        c = np.array([[0, .02 + (w * .86) * t, .62 + (zc - .62) * min(1, t * 4)] for t in np.linspace(0, 1, 9)])
        c[:, 1] -= .05
        g.tubes(c[:-1], c[1:], .007, .005, bark, 6, 1)
    ns = 3 if young else 9
    y0 = np.linspace(-.05, w * .84, ns) if not young else np.zeros(ns)
    tops = np.stack([rng.normal(size=ns) * .05, y0 + rng.normal(size=ns) * .04, np.full(ns, h) * rng.uniform(.93, 1.03, ns)], 1)
    base = np.stack([np.zeros(ns), y0, np.full(ns, .45 if young else zc)], 1)
    g.tubes(base, tops, .0042, .002, srgb((142, 116, 78) if season == "zima" else (122, 138, 74)), 5, 3)
    if season == "zima":
        return g.mesh(name, mats)
    nl = 26 if young else 34
    t = np.tile(np.linspace(.02, 1.0, nl), ns) + rng.normal(size=ns * nl) * .01
    k = np.repeat(np.arange(ns), nl)
    q = base[k] * (1 - t[:, None]) + tops[k] * t[:, None]
    m = len(q)
    s = np.where(rng.uniform(size=m) < .5, -1.0, 1.0)
    out = np.stack([s * rng.uniform(.5, 1, m), rng.normal(size=m) * .7, rng.uniform(-.1, .4, m)], 1)
    q = q + nrm(out) * rng.uniform(.03, .16, (m, 1))
    q[:, 2] = np.minimum(q[:, 2], h + .02)
    keep = (q[:, 2] > (.3 if young else .88)) | (rng.uniform(size=m) < .35)                # strefa gron odsłonięta
    q, s, out = q[keep], s[keep], out[keep]
    m = len(q)
    N = np.stack([s * .9, rng.normal(size=m) * .35, rng.uniform(.2, .7, m)], 1)
    col = vary(rng, m, (112, 146, 64), .2)
    L = .105 * rng.uniform(.75, 1.2, m)
    for a in (-.85, 0, .85):                                   # liść trójklapowy
        D = np.stack([s * .25 * math.cos(a), np.full(m, math.sin(a)), np.full(m, -math.cos(a) * .8)], 1)
        g.leaves(q, D + out * .15, N, L * (1.0 if a == 0 else .85), L * .78, col, 0, .1)
    if not young:
        ng = 14
        yy = rng.uniform(0, w * .84, ng)
        for i in range(ng):
            c0 = np.array([rng.choice([-1, 1]) * rng.uniform(.02, .06), yy[i], zc + rng.uniform(.02, .14)])
            nb = 70
            z = rng.uniform(0, 1, nb)
            r = .034 * (1 - z) ** .6 + .006
            a = rng.uniform(0, 6.283, nb)
            pb = c0 + np.stack([r * np.cos(a), r * np.sin(a), -z * .15], 1)
            for _ in range(3):
                g.florets(pb, rng.normal(size=(nb, 3)), .0085, vary(rng, nb, (206, 208, 124), .1), 2)
    return g.mesh(name, mats)


def shoots(g, rng, P, D, L, n_needles, nl, col0, col1, snow=0.0, mat=0, nw=.0022):
    """Pędy iglaste: oś + igły spiralnie."""
    m = len(P)
    D = nrm(D)
    t = rng.uniform(.0, 1, (m, n_needles))
    ref = np.where(np.abs(D[:, 2:3]) > .9, np.array([[1.0, 0, 0]]), UP[None])
    u = nrm(np.cross(D, ref))
    v = np.cross(D, u)
    a = rng.uniform(0, 6.283, (m, n_needles))
    rad = np.cos(a)[..., None] * u[:, None] + np.sin(a)[..., None] * v[:, None]
    L = np.broadcast_to(L, (m,))
    base = P[:, None] + D[:, None] * (t * L[:, None])[..., None]
    nd = nrm(rad + D[:, None] * .75)
    q, nd = base.reshape(-1, 3), nd.reshape(-1, 3)
    n = len(q)
    c = vary(rng, n, col0, .2, .05) * (1 - t.reshape(-1, 1)) + vary(rng, n, col1, .18, .05) * t.reshape(-1, 1)
    if snow > 0:
        s = (rng.uniform(size=n) < snow * np.clip(np.repeat(D[:, 2], n_needles) * .5 + .55, 0, 1))
        c[s] = srgb((236, 240, 246))
    side = nrm(np.cross(nd, rng.normal(size=(n, 3))))
    ll = nl * rng.uniform(.7, 1.15, n)
    V = np.stack([q - side * nw * .6, q + side * nw * .6, q + nd * ll[:, None] + side * nw * .25, q + nd * ll[:, None] - side * nw * .25], 1)
    g.add(V, np.arange(4 * n).reshape(n, 4), np.repeat(c, 4, 0), mat)


def pine(name, mats, seed, h, w, season, mops=True):
    rng = np.random.default_rng(seed)
    g = Geo()
    n = int(170 + 420 * w * h * 1.6)
    v = nrm(rng.normal(size=(n, 3)))
    v[:, 2] = np.abs(v[:, 2])
    r = rng.uniform(.80, 1.0, (n, 1))
    lump = 1 + .10 * np.sin(v[:, :1] * 5 + seed) * np.cos(v[:, 1:2] * 6)
    P = v * r * lump * np.array([w / 2, w / 2, h * .92])
    P[:, 2] += .02
    D = nrm(v * .6 + UP * .9 + rng.normal(size=(n, 3)) * .2)
    L = .09 + .05 * w
    P = P - D * L * .6
    shoots(g, rng, P, D, L, 46, .042, (44, 72, 44), (92, 126, 66), .10 if season == "zima" else 0, nw=.0032)
    k = int(30 + 40 * w)
    q = nrm(rng.normal(size=(k, 3)))
    q[:, 2] = np.abs(q[:, 2])
    g.tubes(np.zeros((k, 3)) + [0, 0, .03], q * [w * .42, w * .42, h * .75], .012, .006, srgb((96, 74, 56)), 4, 1)
    # ciemny rdzeń
    m = 900
    vv = nrm(rng.normal(size=(m, 3)))
    vv[:, 2] = np.abs(vv[:, 2])
    g.leaves(vv * [w * .36, w * .36, h * .7] * rng.uniform(.6, 1, (m, 1)), rng.normal(size=(m, 3)), rng.normal(size=(m, 3)), .10, .06, vary(rng, m, (30, 46, 30)), 0)
    return g.mesh(name, mats)


def hedge_seg(name, mats, seed, h, w, L, season, batter=.10):
    """Odcinek strzyżonego żywopłotu świerkowego długości L (oś wzdłuż x), przekrój trapezowy."""
    rng = np.random.default_rng(seed)
    g = Geo()
    wt = lambda z: w / 2 - batter * (z / h)
    den = 430
    P, D = [], []
    for s in (-1, 1):
        n = int(L * h * den)
        x, z = rng.uniform(-L / 2, L / 2, n), rng.uniform(.04, h, n)
        P.append(np.stack([x, s * (wt(z) - .05 + rng.normal(size=n) * .018), z], 1))
        D.append(np.stack([rng.normal(size=n) * .55, np.full(n, s * 1.0), rng.normal(size=n) * .45 + .25], 1))
    n = int(L * w * den * 1.3)
    P.append(np.stack([rng.uniform(-L / 2, L / 2, n), rng.uniform(-wt(h), wt(h), n), h - .05 + rng.normal(size=n) * .016], 1))
    D.append(np.stack([rng.normal(size=n) * .5, rng.normal(size=n) * .5, np.full(n, 1.0)], 1))
    P, D = np.concatenate(P), np.concatenate(D)
    shoots(g, rng, P, D, rng.uniform(.06, .10, len(P)), 24, .017, (46, 74, 44), (98, 134, 70), .10 if season == "zima" else 0, nw=.0034)
    g.box((-L / 2, -w / 2 + .10, 0), (L / 2, w / 2 - .10, h - .12), (20, 32, 20), 0)
    if season == "zima":
        n = int(L * w * 2600)
        x, y = rng.uniform(-L / 2, L / 2, n), rng.uniform(-wt(h), wt(h), n)
        g.florets(np.stack([x, y, np.full(n, h + .012) + rng.uniform(0, .03, n)], 1), UP[None] + rng.normal(size=(n, 3)) * .3, .035, np.repeat(srgb((240, 244, 250))[None], n, 0), 2)
    return g.mesh(name, mats)


def hedge_end(name, mats, seed, h, w, season):
    rng = np.random.default_rng(seed)
    g = Geo()
    n = int(w * h * 620)
    z = rng.uniform(.04, h, n)
    y = rng.uniform(-1, 1, n) * (w / 2 - .10 * z / h)
    P = np.stack([rng.normal(size=n) * .02 - .03, y, z], 1)
    D = np.stack([np.ones(n), rng.normal(size=n) * .45, rng.normal(size=n) * .45 + .2], 1)
    shoots(g, rng, P, D, .08, 24, .017, (34, 58, 36), (78, 112, 58), .10 if season == "zima" else 0, nw=.0034)
    return g.mesh(name, mats)


def young_spruce(name, mats, seed, h, w, season):
    """Młody świerk w pojemniku: stożek ugałęziony od ziemi, okółki gałęzi z gęstymi pędami."""
    rng = np.random.default_rng(seed)
    g = Geo()
    g.tubes([(0, 0, 0)], [(0, 0, h * .97)], .013, .004, srgb((110, 84, 62)), 5, 1)
    n = int(950 * h * w / .5)
    z = h * rng.beta(1.0, 1.7, n) * .97 + .03
    a = rng.uniform(0, 6.283, n)
    R = (w / 2 * (1 - z / h) ** .75 + .035) * (1 + .12 * np.sin(5 * a + 9 * z))
    r = R * np.sqrt(rng.uniform(.25, 1, n))
    P = np.stack([r * np.cos(a), r * np.sin(a), z], 1)
    D = np.stack([np.cos(a), np.sin(a), rng.uniform(.1, .7, n)], 1) + rng.normal(size=(n, 3)) * .35
    shoots(g, rng, P - nrm(D) * .04, D, .085, 34, .019, (44, 72, 46), (92, 128, 66), .18 if season == "zima" else 0, nw=.0036)
    k = int(60 * h)
    zz = np.linspace(.06, h * .9, k)
    aa = np.arange(k) * 2.4
    rr = w / 2 * (1 - zz / h) ** .75 * .85
    g.tubes(np.stack([np.zeros(k), np.zeros(k), zz], 1), np.stack([rr * np.cos(aa), rr * np.sin(aa), zz + .03], 1), .004, .002, srgb((110, 84, 62)), 3, 1)
    return g.mesh(name, mats)


# ---------------------------------------------------------------- trawy
def tuft(g, rng, n, L, w, rb, t0, bend, c0, c1, seg=4, mat=0, zb=0.0):
    a = rng.uniform(0, 6.283, n)
    r = rb * np.sqrt(rng.uniform(0, 1, n))
    B = np.stack([r * np.cos(a), r * np.sin(a), np.full(n, zb)], 1)
    az = a + rng.normal(size=n) * .5
    l = L * rng.uniform(.6, 1.08, n)
    return g.blades(B, az, l, w * rng.uniform(.7, 1.2, n), t0 * rng.uniform(.2, 1.4, n), bend * rng.uniform(.5, 1.3, n), vary(rng, n, c0, .15), vary(rng, n, c1, .15), seg, mat), az


def sesleria(name, mats, seed, h, w, season):
    rng = np.random.default_rng(seed)
    g = Geo()
    win = season == "zima"
    n = int(330 * max(.35, w / .45))
    tuft(g, rng, n, .95 * h * 1.15, .0045, w * .16, .5, 1.15, (112, 138, 54) if not win else (132, 134, 78), (172, 192, 92) if not win else (180, 168, 112), 4)
    if h > .3:
        tip, az = tuft(g, rng, 22, h * 1.25, .0016, w * .14, .25, .35, (150, 160, 90), (196, 190, 140), 4)
        q = tip + rng.normal(size=(22, 3)) * .002
        for k in range(16):
            g.florets(q - UP * .0045 * k + rng.normal(size=(22, 3)) * .003, rng.normal(size=(22, 3)), .0045, vary(rng, 22, (236, 230, 206) if not win else (206, 190, 150), .1), 2)
    return g.mesh(name, mats)


def feather(name, mats, seed, h, w, season):
    """Ostnica 'Pony Tails': bardzo cienkie źdźbła, jasne, pochylone w jedną stronę."""
    rng = np.random.default_rng(seed)
    g = Geo()
    n = int(520 * max(.3, w / .4))
    win = season == "zima"
    a = rng.uniform(0, 6.283, n)
    r = w * .12 * np.sqrt(rng.uniform(0, 1, n))
    B = np.stack([r * np.cos(a), r * np.sin(a), np.zeros(n)], 1)
    az = np.where(rng.uniform(size=n) < .55, .6 + rng.normal(size=n) * .6, a)
    g.blades(B, az, 1.25 * h * rng.uniform(.6, 1.1, n), .0026, .28 * rng.uniform(.2, 1.5, n), 1.25 * rng.uniform(.5, 1.3, n),
             vary(rng, n, (140, 152, 84) if not win else (170, 150, 100), .12), vary(rng, n, (232, 218, 172) if not win else (206, 186, 136), .10), 5)
    return g.mesh(name, mats)


def deschampsia(name, mats, seed, h, w, season):
    rng = np.random.default_rng(seed)
    g = Geo()
    win = season == "zima"
    tuft(g, rng, int(240 * max(.35, w / .5)), h * .62, .0038, w * .15, .5, 1.1, (84, 116, 52) if not win else (140, 126, 78), (124, 150, 72) if not win else (176, 156, 100), 4)
    if h > .4:
        m = 24
        tip, az = tuft(g, rng, m, h * 1.0, .0018, w * .12, .2, .35, (160, 150, 90), (206, 184, 112), 4)
        for k in range(46):
            t = rng.uniform(0, 1, (m, 1))
            q = tip - UP * t * h * .34 + rng.normal(size=(m, 3)) * np.array([.045, .045, .02]) * (.25 + t)
            g.florets(q, rng.normal(size=(m, 3)), .0042, vary(rng, m, (226, 200, 122) if not win else (196, 170, 112), .12), 2)
    return g.mesh(name, mats)


def miscanthus(name, mats, seed, h, w, season, cut=False):
    rng = np.random.default_rng(seed)
    g = Geo()
    win = season == "zima"
    n = int(230 * max(.25, w))
    c0, c1 = ((78, 110, 50), (138, 158, 84)) if not win else ((176, 150, 98), (206, 184, 132))
    tuft(g, rng, n, h * .95, .0085, w * .16, .22, 1.25, c0, c1, 6)
    if h > 1.0:
        m = 20
        tip, az = tuft(g, rng, m, h * 1.0, .005, w * .12, .10, .22, (150, 140, 90), (190, 160, 120), 5)
        col = (212, 190, 176) if not win else (224, 212, 190)
        for k in range(9):                              # wiecha: wachlarz jasnych pędzelków
            ph = rng.uniform(0, 6.283, m)
            B = tip - UP * (.015 * k)
            g.blades(B, ph, .17 * rng.uniform(.8, 1.2, m), .006, .25 + .05 * k, .7, vary(rng, m, col, .08), vary(rng, m, (236, 224, 210), .06), 3, 2)
    return g.mesh(name, mats)


# ---------------------------------------------------------------- byliny
def spikes(g, rng, n, h, rb, spread, stem_rgb, fl_rgb, fl_len, dens, size, t0=.18):
    a = rng.uniform(0, 6.283, n)
    r = rb * np.sqrt(rng.uniform(0, 1, n))
    d = nrm(np.stack([np.cos(a) * t0 * spread * rng.uniform(.2, 1.3, n), np.sin(a) * t0 * spread * rng.uniform(.2, 1.3, n), np.ones(n)], 1))
    A = np.stack([r * np.cos(a), r * np.sin(a), np.zeros(n)], 1)
    H = h * rng.uniform(.75, 1.08, n)[:, None]
    g.tubes(A, A + d * H, .0016, .001, srgb(stem_rgb), 3, 3)
    t = np.linspace(0, 1, dens)
    for s in t:
        q = A + d * (H - fl_len * (1 - s))
        k = 3
        for _ in range(k):
            off = nrm(rng.normal(size=(n, 3)) * [1, 1, .3]) * size * 1.2 * (1 - .6 * s)
            g.florets(q + off, off, size * (1 - .45 * s), vary(rng, n, fl_rgb, .16), 2)


def mound(g, rng, n, w, h, leaf, rgb, zmin=0.0, wl=.45, fill=.55):
    v = nrm(rng.normal(size=(n, 3)))
    v[:, 2] = np.abs(v[:, 2])
    P = v * rng.uniform(fill, 1, (n, 1)) * [w / 2, w / 2, h] + [0, 0, zmin]
    L = leaf * rng.uniform(.7, 1.2, n)
    g.leaves(P, nrm(v + rng.normal(size=(n, 3)) * .6), nrm(v * .4 + UP + rng.normal(size=(n, 3)) * .5), L, L * wl, vary(rng, n, rgb, .18), 0)


def salvia(name, mats, seed, h, w, season, bloom=True):
    rng = np.random.default_rng(seed)
    g = Geo()
    if season == "zima":
        spikes(g, rng, 14, h * .9, w * .12, 1, (80, 62, 50), (96, 76, 60), .18, 12, .004)
        return g.mesh(name, mats)
    mound(g, rng, int(420 * max(.4, w / .4)), w * .95, h * .34, .07, (92, 122, 66), wl=.42)
    if bloom and h > .3:
        spikes(g, rng, 24, h, w * .16, 1, (70, 44, 84), (104, 72, 178), .24, 22, .0072)
    return g.mesh(name, mats)


def lavender(name, mats, seed, h, w, season, bloom=True):
    rng = np.random.default_rng(seed)
    g = Geo()
    mound(g, rng, 900, w, h * .62, .036, (128, 140, 118) if season != "zima" else (134, 136, 122), wl=.16)
    if bloom and season != "zima" and h > .25:
        spikes(g, rng, 60, h, w * .2, 2.2, (120, 132, 104), (126, 104, 190), .055, 7, .0062, .3)
    return g.mesh(name, mats)


def nepeta(name, mats, seed, h, w, season, bloom=True):
    rng = np.random.default_rng(seed)
    g = Geo()
    if season == "zima":
        spikes(g, rng, 12, h * .6, w * .2, 2, (96, 80, 64), (120, 104, 84), .15, 8, .005)
        return g.mesh(name, mats)
    mound(g, rng, 900, w, h * .55, .032, (122, 142, 104), wl=.6)
    if bloom and h > .3:
        spikes(g, rng, 46, h, w * .26, 2.4, (120, 130, 100), (140, 134, 208), .2, 13, .0085, .3)
    return g.mesh(name, mats)


def mixed_herbs(name, mats, seed, h, w, season):
    rng = np.random.default_rng(seed)
    g = Geo()
    rgb = [(112, 136, 78), (142, 152, 124), (96, 126, 66)][seed % 3]
    mound(g, rng, 900, w, h * .85, .022, rgb if season != "zima" else (128, 122, 92), wl=.55)
    return g.mesh(name, mats)


# ---------------------------------------------------------------- krzewy
def hydrangea(name, mats, seed, h, w, season, kind="lime"):
    rng = np.random.default_rng(seed)
    g = Geo()
    win = season == "zima"
    ns = int(10 + 22 * min(1, w / 1.4))
    a = rng.uniform(0, 6.283, ns)
    el = np.arccos(rng.uniform(.30, 1.0, ns))
    v = np.stack([np.sin(el) * np.cos(a), np.sin(el) * np.sin(a), np.cos(el)], 1)
    top = v * [w / 2 * .92, w / 2 * .92, h * .86] + [0, 0, h * .05]
    top[:, 2] = np.maximum(top[:, 2], h * .28)
    B = np.stack([.10 * w * np.cos(a), .10 * w * np.sin(a), np.zeros(ns)], 1)
    mid = (B + top) / 2 + UP * h * .10
    st = srgb((122, 92, 66))
    g.tubes(B, mid, .006, .005, st, 4, 1)
    g.tubes(mid, top, .005, .003, st, 4, 1)
    if not win:
        n = int(1500 * max(.25, w * h / 2.2))
        i = rng.integers(0, ns, n)
        t = rng.uniform(.15, 1, (n, 1))
        P = np.where(t < .5, B[i] + (mid[i] - B[i]) * t * 2, mid[i] + (top[i] - mid[i]) * (t * 2 - 1)) + rng.normal(size=(n, 3)) * [.05 * w, .05 * w, .03]
        D = nrm(rng.normal(size=(n, 3)) * [1, 1, .35] + v[i] * .5)
        L = rng.uniform(.08, .13, n) * (1 if kind == "lime" else 1.1)
        g.leaves(P, D, nrm(UP + rng.normal(size=(n, 3)) * .35), L, L * (.55 if kind == "lime" else .78), vary(rng, n, (82, 116, 56) if kind == "lime" else (96, 130, 64), .16), 0, .3)
    k = min(ns, int(9 + 20 * min(1, w / 1.3)))
    for j in range(k):
        c, d = top[j], nrm(v[j] + UP * .9)
        if kind == "lime":
            m, hl, rl = 230, rng.uniform(.17, .25) * min(1, .45 + h / 2.4), .062
            t = rng.uniform(0, 1, m)
            rr = rl * (1 - t) ** .75 * rng.uniform(.75, 1.05, m) + .006
        else:
            m, hl, rl = 260, .0, rng.uniform(.085, .12) * min(1, .4 + h)
            t = np.zeros(m)
        ph = rng.uniform(0, 6.283, m)
        ref = nrm(np.cross(d, [.3, .5, .1]))
        bi = np.cross(d, ref)
        if kind == "lime":
            off = (np.cos(ph)[:, None] * ref + np.sin(ph)[:, None] * bi)
            P = c + d * (t * hl)[:, None] + off * rr[:, None]
            N = off + d * .35
            base = np.where(t[:, None] < .45, srgb((246, 246, 228))[None], srgb((216, 228, 158))[None])
        else:
            q = nrm(rng.normal(size=(m, 3)))
            P = c + q * rl * [1, 1, .82] + d * rl * .5
            N = q
            base = np.repeat(srgb((248, 248, 240))[None], m, 0)
        if win:
            base = np.repeat(srgb((170, 138, 98))[None], m, 0)
            sn = (N[:, 2] > .4) & (rng.uniform(size=m) < .55)
            base[sn] = srgb((240, 244, 250))
        g.florets(P, N + rng.normal(size=(m, 3)) * .35, .0125 if kind == "lime" else .0135, base * np.clip(1 + .10 * rng.normal(size=(m, 1)), .7, 1.15), 2)
    return g.mesh(name, mats)


def shrub(name, mats, seed, h, w, season, rgb, leaf, n, z0=0.0, fruit=None, keep=0.0, nf=90, stem=(110, 88, 70)):
    """Krzew liściasty: lilak, borówka, malina; z0 > 0 — korona na pniu."""
    rng = np.random.default_rng(seed)
    g = Geo()
    if z0:
        g.tubes([(0, 0, 0)], [(0, 0, z0 + .1)], .016, .014, srgb(stem), 7, 1)
    ns = 30
    v = nrm(rng.normal(size=(ns, 3)))
    v[:, 2] = np.abs(v[:, 2]) if not z0 else v[:, 2] * .8
    hc = h - z0
    cen = np.array([0, 0, z0 + (hc * .5 if z0 else 0)])
    sc = np.array([w / 2, w / 2, hc * (.5 if z0 else .95)])
    g.tubes(np.repeat(cen[None], ns, 0) * [1, 1, 1 if z0 else 0], cen + v * sc * .92, .006, .002, srgb(stem), 3, 3)
    if season == "zima":
        k = 260
        q = nrm(rng.normal(size=(k, 3)))
        q[:, 2] = np.abs(q[:, 2]) if not z0 else q[:, 2]
        g.tubes(cen + q * sc * .5, cen + (q + rng.normal(size=(k, 3)) * .25) * sc * .95, .002, .001, srgb(stem), 3, 3)
        n = int(n * keep)
    if n:
        u = nrm(rng.normal(size=(n, 3)))
        if not z0:
            u[:, 2] = np.abs(u[:, 2])
        P = cen + u * rng.uniform(.5, 1.0, (n, 1)) * sc * (1 + .08 * np.sin(u[:, :1] * 7 + seed))
        L = leaf * rng.uniform(.7, 1.2, n)
        g.leaves(P, nrm(u * .7 + rng.normal(size=(n, 3)) * .7), nrm(u * .5 + UP * .8 + rng.normal(size=(n, 3)) * .4), L, L * .6, vary(rng, n, rgb, .18), 0)
    if fruit and season != "zima":
        q = nrm(rng.normal(size=(nf, 3)))
        q[:, 2] = np.abs(q[:, 2])
        P = cen + q * sc * .98
        for _ in range(5):
            g.florets(P + rng.normal(size=(nf, 3)) * .012, rng.normal(size=(nf, 3)), .009, vary(rng, nf, fruit, .12), 2)
    return g.mesh(name, mats)


def strawberry(name, mats, seed, h, w, season):
    rng = np.random.default_rng(seed)
    g = Geo()
    n = 60
    a = rng.uniform(0, 6.283, n)
    r = w / 2 * np.sqrt(rng.uniform(.05, 1, n))
    P = np.stack([r * np.cos(a), r * np.sin(a), h * rng.uniform(.45, 1, n)], 1)
    g.tubes(np.zeros((n, 3)), P, .0016, .0012, srgb((130, 150, 80)), 3, 3)
    for k in (-.7, 0, .7):
        D = np.stack([np.cos(a + k), np.sin(a + k), np.full(n, .05)], 1)
        g.leaves(P, D, np.repeat(UP[None], n, 0) + rng.normal(size=(n, 3)) * .2, .075, .06, vary(rng, n, (74, 118, 52) if season != "zima" else (120, 96, 66), .15), 0)
    if season != "zima":
        m = 9
        b = rng.uniform(0, 6.283, m)
        q = np.stack([w * .5 * np.cos(b), w * .5 * np.sin(b), np.full(m, h * .28)], 1)
        for _ in range(26):
            s = nrm(rng.normal(size=(m, 3)))
            g.florets(q + s * [.013, .013, .018], s, .008, vary(rng, m, (200, 30, 34), .1), 2)
    return g.mesh(name, mats)


def veg_plant(name, mats, seed, kind):
    rng = np.random.default_rng(seed)
    g = Geo()
    if kind == 0:                                       # sałata
        mound(g, rng, 90, .28, .16, .11, (142, 176, 84), wl=.8)
    elif kind == 1:                                     # marchew / koper
        tuft(g, rng, 60, .34, .012, .03, .3, .8, (84, 130, 58), (116, 160, 78), 3)
    elif kind == 2:                                     # pomidor na paliku
        g.tubes([(0, 0, 0)], [(0, 0, 1.3)], .008, .008, srgb((150, 120, 84)), 5, 1)
        n = 420
        z = rng.uniform(.1, 1.25, n)
        a = rng.uniform(0, 6.283, n)
        g.leaves(np.stack([.16 * np.cos(a) * rng.uniform(.2, 1, n), .16 * np.sin(a) * rng.uniform(.2, 1, n), z], 1), rng.normal(size=(n, 3)), UP[None] + rng.normal(size=(n, 3)) * .5, .085, .05, vary(rng, n, (72, 112, 52), .18), 0)
        m = 16
        q = np.stack([.14 * np.cos(rng.uniform(0, 6.28, m)), .14 * np.sin(rng.uniform(0, 6.28, m)), rng.uniform(.25, 1.0, m)], 1)
        for _ in range(40):
            s = nrm(rng.normal(size=(m, 3)))
            g.florets(q + s * .026, s, .013, vary(rng, m, (204, 48, 34), .1), 2)
    else:                                               # kapusta / jarmuż
        mound(g, rng, 60, .42, .26, .17, (110, 142, 122), wl=.75)
    return g.mesh(name, mats)


def turf(name, mats, seed, s, n, hh, rgb0=(66, 92, 40), rgb1=(120, 148, 68)):
    """Kafel trawnika s × s [m]: n źdźbeł."""
    rng = np.random.default_rng(seed)
    g = Geo()
    B = np.stack([rng.uniform(-s / 2, s / 2, n), rng.uniform(-s / 2, s / 2, n), np.zeros(n)], 1)
    g.blades(B, rng.uniform(0, 6.283, n), hh * rng.uniform(.6, 1.2, n), .0042, .35 * rng.uniform(0, 1.4, n), .7 * rng.uniform(0, 1.3, n), vary(rng, n, rgb0, .2), vary(rng, n, rgb1, .2), 2)
    return g.mesh(name, mats)


def far_tree(name, mats, seed, h, w, season, conifer=False):
    rng = np.random.default_rng(seed)
    g = Geo()
    g.tubes([(0, 0, 0)], [(0, 0, h * .5)], .16, .1, srgb((96, 84, 74)), 6, 1)
    n = 5200
    if conifer:
        z = rng.uniform(.08, 1, n)
        a = rng.uniform(0, 6.283, n)
        r = w / 2 * (1 - z) ** .85 * np.sqrt(rng.uniform(.4, 1, n))
        P = np.stack([r * np.cos(a), r * np.sin(a), z * h], 1)
        rgb = (46, 66, 46)
    else:
        cl = nrm(rng.normal(size=(26, 3))) * rng.uniform(.3, 1, (26, 1)) * [w * .36, w * .36, h * .30] + [0, 0, h * .62]
        i = rng.integers(0, 26, n)
        P = cl[i] + nrm(rng.normal(size=(n, 3))) * rng.uniform(.5, 1, (n, 1)) * w * .20
        rgb = (86, 110, 58)
    if season == "zima" and not conifer:
        n = 1500
        P = P[:n]
        rgb = (98, 86, 78)
    g.leaves(P, rng.normal(size=(n, 3)), UP[None] + rng.normal(size=(n, 3)) * .6, .42 if season != "zima" or conifer else .30, .30 if season != "zima" or conifer else .03, vary(rng, n, rgb, .22), 0)
    return g.mesh(name, mats)
