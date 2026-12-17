# -*- coding: utf-8 -*-
"""E6 — ogród nocą: wizualizacja poglądowa liczona z tych samych opraw i scen co arkusz E6-06 (e6_osw.py).
Prosty ray-casting płaszczyzn + punkty liści/traw z buforem głębokości. Natężenie: punkty o rozkładzie gaussowskim (wiązka), linie lamberta.
Bez cieni i odbić wtórnych. Widoki: taras → ogród (Kolacja), wejście i garaż (Zmierzch), plan z góry (Przyjęcie)."""
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import e6 as G
import e6_osw as O
import src

OUT = src.GEN / "out"
WARM = np.array([1.0, 0.76, 0.46])
AMB = np.array([0.22, 0.32, 0.62])
MM = 1000.0


# ---------------------------------------------------------------- światła sceny
def lights(scene):
    d = next(s[2] for s in O.SCENES if s[0].startswith(scene))
    pts, lines = [], []
    grp = {"OG1": "DOJ", "OG4": "DOJ", "OG6": "DOJ", "EL": "EL", "ELW": "ELW", "PG2": "PG2", "OG2": "TRA", "OG5": "TRA"}
    for l in O.PTS:
        g = grp.get(l["grp"]) or ("DRF" if l["tree"][0] in "FA" else "DRO")
        k = d.get(g, 0) / 100
        if k > 0:
            pts.append((l, k))
    for lid, segs, h, lmm, wm, desc, c in O.LINES:
        k = d.get(lid, 0) / 100
        if k > 0:
            lines.append((lid, segs, h / MM, lmm * k))
    return pts, lines


class Light:
    def __init__(self, scene):
        self.p, self.l = [], []
        pts, lines = lights(scene)
        for l, k in pts:
            pos = np.array([l["xy"][0] / MM, l["xy"][1] / MM, max(l["h"], 60) / MM])
            if l["beam"]:
                az, el = math.radians(l["az"]), math.radians(l["el"])
                ax = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
                half = math.radians(l["beam"] / 2)
                I0 = l["lm"] * k * 0.75 / (2 * math.pi * (1 - math.cos(half)))
                self.p.append((pos, ax, half, I0, False))
            else:
                r = 2.2 if l["grp"] in ("OG1", "OG5", "OG6") else (0.5 if l["grp"] == "OG4" else 2.5)
                self.p.append((pos, None, r, l["lm"] * k * 0.6, l["grp"]))
        for lid, segs, h, lmm in lines:
            for sg in segs:
                for a, b in zip(sg[:-1], sg[1:]):
                    L = math.dist(a, b) / MM
                    n = max(6, int(L * 3))
                    for i in range(n):
                        t = (i + .5) / n
                        self.l.append((np.array([(a[0] + (b[0] - a[0]) * t) / MM, (a[1] + (b[1] - a[1]) * t) / MM, h]), lmm * L / n, lid))

    def E(self, P, N=None, leaf=False):
        """Natężenie [lx] w punktach P (n,3) na powierzchni o normalnej N (3,) lub na liściach (bez normalnej)."""
        e = np.zeros(len(P), np.float32)
        for pos, ax, half, I0, grp in self.p:
            d = P - pos
            r2 = (d * d).sum(1) + 1e-4
            r = np.sqrt(r2)
            if ax is not None:
                c = np.clip((d @ ax) / r, -1, 1)
                th = np.arccos(c)
                I = I0 * np.exp(-0.69 * (th / half) ** 2)
                w = 0.6 if N is None else np.clip(-(d @ N) / r, 0, 1)
                e += I * w / np.maximum(r2, 0.6)
            else:
                rh = np.hypot(d[:, 0], d[:, 1])
                R = half
                base = I0 / (math.pi * R * R) * 2.2 * np.exp(-2.2 * (rh / R) ** 2)
                below = np.clip((pos[2] + 0.05 - P[:, 2]) / 0.15, 0, 1)
                e += base * below * (1.0 if N is None or N[2] > 0.5 else 0.45)
        for pos, fl, lid in self.l:
            d = P - pos
            r2 = (d * d).sum(1) + 0.03
            r = np.sqrt(r2)
            if lid in ("SZK", "GIR"):
                I = fl / (4 * math.pi)
            else:
                I = fl / math.pi * np.clip(-d[:, 2] / r, 0, 1)
            w = 0.6 if N is None else np.clip(-(d @ N) / r, 0, 1)
            e += I * w / r2
        return e


# ---------------------------------------------------------------- kamera i bufory
def tone(C, k=0.72, white=5.0):
    """Odwzorowanie jasności: kompresja zakresu jak przy adaptacji oka, z zachowaniem barwy."""
    L = C @ np.array([0.30, 0.59, 0.11]) + 1e-6
    Lc = 0.18 * (L / 0.18) ** k
    Ld = Lc * (1 + Lc / white ** 2) / (1 + Lc)
    out = C * (Ld / L)[..., None]
    g = np.clip(Ld, 0, 1)[..., None]
    w = 0.10 + 0.45 * g ** 3
    out = out * (1 - w) + w * (Ld[..., None] * np.array([1.06, 1.0, 0.90]))
    return np.clip(out, 0, 1)


class Cam:
    """Projekcja Panini: pionowe linie proste, brzegi szerokiego kadru bez rozciągnięcia. shift — przesunięcie horyzontu [ułamek wysokości]."""

    def __init__(self, pos, yaw, shift, hfov, W, H, expo):
        self.pos = np.array(pos, float)
        y = math.radians(yaw)
        self.f = np.array([math.cos(y), math.sin(y), 0.0])
        self.r = np.array([math.sin(y), -math.cos(y), 0.0])
        self.u = np.array([0.0, 0.0, 1.0])
        self.W, self.H = W, H
        self.F = W / 2 / (2 * math.tan(math.radians(hfov) / 4))
        self.hy = H * (0.5 + shift)
        X, Y = np.meshgrid((np.arange(W) + .5 - W / 2) / self.F, (self.hy - np.arange(H) - .5) / self.F)
        th = 2 * np.arctan(X / 2)
        Sx = 2 / (1 + np.cos(th))
        self.D = (np.cos(th)[..., None] * self.f + np.sin(th)[..., None] * self.r + (Y / Sx)[..., None] * self.u).astype(np.float32)
        self.Z = np.full((H, W), 1e9, np.float32)
        self.C = np.zeros((H, W, 3), np.float32)
        self.expo = expo

    def project(self, P):
        d = P - self.pos
        a, b = d @ self.f, d @ self.r
        rh = np.hypot(a, b) + 1e-9
        th = np.arctan2(b, a)
        ok = np.abs(th) < math.radians(80)
        Sx = 2 / (1 + np.cos(th))
        x = np.where(ok, self.W / 2 + self.F * Sx * np.sin(th), np.nan)
        y = np.where(ok, self.hy - self.F * Sx * d[:, 2] / rh, np.nan)
        return x, y, rh

    def rect(self, o, u, v, color, L, emit=None, amb=1.0, tex=None, gmap=None, mask=None):
        """Prostokąt o + s·u + t·v; kolor = odbicie × (światło + otoczenie) lub emit."""
        o, u, v = (np.array(q, float) for q in (o, u, v))
        n = np.cross(u, v)
        n /= np.linalg.norm(n)
        den = self.D @ n
        with np.errstate(divide="ignore", invalid="ignore"):
            t = ((o - self.pos) @ n) / den
        ok = (t > 0.02) & (t < self.Z) & np.isfinite(t)
        if not ok.any():
            return
        idx = np.nonzero(ok)
        P = self.pos + self.D[idx] * t[idx][:, None]
        q = P - o
        s = (q @ u) / (u @ u)
        w = (q @ v) / (v @ v)
        m = (s >= 0) & (s <= 1) & (w >= 0) & (w <= 1)
        if mask is not None:
            m = m & mask(P)
        if not m.any():
            return
        ii = (idx[0][m], idx[1][m])
        P, s, w = P[m], s[m], w[m]
        self.Z[ii] = t[ii]
        if emit is not None:
            self.C[ii] = np.array(emit)
            return
        if n @ (self.pos - o) < 0:
            n = -n
        base = np.array(color, np.float32) / 255.0
        alb = np.repeat(base[None], len(P), 0)
        if gmap is not None:
            alb = gmap(P)
        if tex is not None:
            alb = alb * tex(P, s, w)[:, None]
        e = L.E(P, n)
        self.C[ii] = alb * (e[:, None] * WARM + self.ambient * amb) * self.expo

    ambient = AMB * 0.42

    def box(self, x0, y0, z0, x1, y1, z1, color, L, **kw):
        self.rect((x0, y0, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), color, L, **kw)
        self.rect((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), color, L, **kw)
        self.rect((x0, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0), color, L, **kw)
        self.rect((x1, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0), color, L, **kw)
        self.rect((x0, y0, z1), (x1 - x0, 0, 0), (0, y1 - y0, 0), color, L, **kw)
        self.rect((x0, y0, z0), (x1 - x0, 0, 0), (0, y1 - y0, 0), color, L, **kw)

    def splat(self, P, size, rgb, L, jitter=0.25, seed=0, amb=1.0, emit=None):
        """Punkty-liście o promieniu size [m] z testem głębokości."""
        if len(P) == 0:
            return
        x, y, z = self.project(P)
        ok = np.isfinite(x) & (x > -20) & (x < self.W + 20) & (y > -20) & (y < self.H + 20)
        P, x, y, z = P[ok], x[ok], y[ok], z[ok]
        if not len(P):
            return
        rnd = np.random.default_rng(seed)
        if emit is None:
            e = L.E(P)
            col = (np.array(rgb, np.float32) / 255)[None] * (e[:, None] * WARM + self.ambient * amb) * self.expo
            col = col * (1 + jitter * rnd.normal(size=(len(P), 1))).clip(0.3, 1.9)
        else:
            col = np.repeat(np.array(emit, np.float32)[None], len(P), 0)
        size = np.broadcast_to(size, (len(ok),))[ok] if np.ndim(size) else np.full(len(P), size)
        order = np.argsort(-z)
        for i in order:
            R = max(0.5, size[i] / z[i] * self.F)
            x0, x1 = int(max(0, x[i] - R)), int(min(self.W, x[i] + R + 1))
            y0, y1 = int(max(0, y[i] - R)), int(min(self.H, y[i] + R + 1))
            if x1 <= x0 or y1 <= y0:
                continue
            Zs = self.Z[y0:y1, x0:x1]
            m = Zs > z[i]
            if R > 1.6:
                yy, xx = np.ogrid[y0:y1, x0:x1]
                m = m & ((xx + .5 - x[i]) ** 2 + (yy + .5 - y[i]) ** 2 <= R * R)
            if m.any():
                self.C[y0:y1, x0:x1][m] = col[i]
                Zs[m] = z[i]

    def line3(self, pts, r, rgb, L, emit=None, step=0.02, seed=1):
        out = []
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            n = max(2, int(np.linalg.norm(b - a) / step))
            t = (np.arange(n) + .5) / n
            out.append(a + (b - a) * t[:, None])
        P = np.concatenate(out)
        self.splat(P, r, rgb, L, jitter=0.06, seed=seed, emit=emit)

    def image(self, bloom=0.5):
        return finish(self.C, bloom)


def finish(C, bloom=0.5):
    c = tone(C)
    im = np.clip(c, 0, 1) ** (1 / 2.1) * 255
    L = C @ np.array([0.30, 0.59, 0.11])
    hot = np.clip((L - 2.6) / 9.0, 0, 1)[..., None] * np.array([1.0, 0.80, 0.52]) * 255
    hi = Image.fromarray(hot.astype(np.uint8))
    for rad, k in ((3, 0.30), (12, 0.30), (36, 0.28)):
        im = im + np.asarray(hi.filter(ImageFilter.GaussianBlur(rad)), np.float32) * k * bloom * 2
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))


def sky(cam, top=(0.004, 0.009, 0.030), hor=(0.028, 0.040, 0.084), seed=3, hills=(1.6, 4.4)):
    az = np.degrees(np.arctan2(cam.D[..., 1], cam.D[..., 0]))
    tel = cam.D[..., 2] / np.hypot(cam.D[..., 0], cam.D[..., 1])
    el = np.degrees(np.arctan(tel))
    k = np.clip(el / 35.0, 0, 1)[..., None] ** 0.6
    m = cam.Z > 1e8
    c = np.array(hor) * (1 - k) + np.array(top) * k
    r = np.random.default_rng(seed)
    g = np.arange(-181, 182, 0.5)
    n = np.convolve(r.normal(size=len(g) + 40), np.hanning(21) / 5.0, "same")[20:20 + len(g)] + 0.5 * np.convolve(r.normal(size=len(g) + 40), np.hanning(5) / 2.0, "same")[20:20 + len(g)]
    h = hills[0] + (hills[1] - hills[0]) * np.clip(0.5 + 0.35 * n, 0, 1)
    c = np.where((el < np.interp(az, g, h))[..., None], np.array([0.004, 0.006, 0.009]), c)
    cam.C[m] = c[m]
    rnd = random.Random(seed)
    for _ in range(420):
        x, y = rnd.randrange(cam.W), rnd.randrange(cam.H)
        if cam.Z[y, x] > 1e8 and el[y, x] > 7:
            cam.C[y, x] = rnd.uniform(0.03, 0.16)


# ---------------------------------------------------------------- mapa podłoża (kolor odbicia)
S_PX = 25          # px/m


def ground_map():
    hard, beds, hedges, lawn = G.surfaces()
    x0, y0, x1, y1 = -8000, -42000, 25000, 14000
    W, H = int((x1 - x0) / MM * S_PX), int((y1 - y0) / MM * S_PX)
    im = Image.new("RGB", (W, H), (46, 56, 34))
    dr = ImageDraw.Draw(im)
    T = lambda c: [((p[0] - x0) / MM * S_PX, (y1 - p[1]) / MM * S_PX) for p in c]

    def fill(g, rgb):
        for P in (g.geoms if hasattr(g, "geoms") else [g]):
            if P.geom_type == "Polygon" and not P.is_empty:
                dr.polygon(T(P.exterior.coords), fill=rgb)
                for i in P.interiors:
                    dr.polygon(T(i.coords), fill=(46, 56, 34))
    from shapely.geometry import box
    fill(box(x0, G.YN, x1, y1), (92, 92, 94))
    fill(G.PLOT, (150, 146, 134))
    fill(lawn, (74, 104, 44))
    fill(beds, (74, 56, 42))
    from shapely.ops import unary_union as uu
    fill(uu([G.DRIVE, G.PASS, G.YARD]), (112, 113, 118))
    fill(uu([G.FPATH, G.LAND, G.WPATH, G.BENCH_PAD]), (176, 176, 172))
    fill(G.TERR, (198, 188, 172))
    fill(G.PLAY, (140, 100, 66))
    a = np.asarray(im, np.float32) / 255
    rnd = np.random.default_rng(2)
    a = a * (1 + 0.10 * rnd.normal(size=a.shape[:2] + (1,))).clip(0.6, 1.4)

    def f(P):
        j = np.clip(((P[:, 0] * MM - x0) / MM * S_PX).astype(int), 0, W - 1)
        i = np.clip(((y1 - P[:, 1] * MM) / MM * S_PX).astype(int), 0, H - 1)
        c = a[i, j]
        xm, ym = P[:, 0], P[:, 1]
        # fugi: taras 1,2 × 0,6; chodniki 0,6 × 0,6
        ter = (ym > -19.4) & (ym < -13.79) & (xm > -1.42) & (xm < 8.83) | (ym > -19.4) & (ym < -17.9) & (xm >= 8.83) & (xm < 18.7)
        jf = (np.abs((xm / 1.2) % 1) < 0.012) | (np.abs((ym / 0.6) % 1) < 0.02)
        c = np.where((ter & jf)[:, None], c * 0.6, c)
        # dojście 1,80: płyty 120 × 60 w poprzek, półwiązanie; podest i stojak: 120 × 60
        fp = (xm > 9.775) & (xm < 11.575) & (ym > -2.14)
        xj = 9.775 + np.where(np.floor(ym / 0.6) % 2 == 0, 1.2, 0.6)
        jf2 = (np.abs((ym / 0.6) % 1) < 0.03) | (np.abs(xm - xj) < 0.02)
        lp = (xm > 8.04) & (xm < 13.43) & (ym > -4.44) & (ym <= -2.14) | (xm >= 11.575) & (xm < 13.43) & (ym > -2.14) & (ym < -0.45)
        jf3 = (np.abs((ym / 0.6) % 1) < 0.03) | (np.abs(((xm - 8.04) / 1.2) % 1) < 0.015)
        return np.where((fp & jf2 | lp & jf3)[:, None], c * 0.65, c)
    return f


# ---------------------------------------------------------------- rośliny
def birch(cam, L, x, y, h, seed, det=1.0):
    rnd = random.Random(seed)
    stems = []
    for k in range(rnd.choice([3, 4])):
        a = rnd.uniform(0, 2 * math.pi)
        lean = rnd.uniform(0.10, 0.20)
        pts = [(x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), 0.0)]
        hh = h * rnd.uniform(0.82, 1.0)
        for i in range(1, 8):
            z = hh * i / 7
            pts.append((x + (0.10 + lean * z) * math.cos(a) + rnd.uniform(-.05, .05), y + (0.10 + lean * z) * math.sin(a) + rnd.uniform(-.05, .05), z))
        stems.append(pts)
        for i in range(7):
            r = 0.055 * (1 - i / 8.5)
            cam.line3(pts[i:i + 2], r, (246, 243, 236), L, step=0.03, seed=seed + i)
        # przetchlinki
        n = 26
        Q = np.array([[pts[j][0] + rnd.uniform(-.03, .03), pts[j][1] + rnd.uniform(-.03, .03), pts[j][2] + rnd.uniform(0, hh / 7)] for j in [rnd.randrange(0, 5) for _ in range(n)]])
        Q = Q + (cam.pos - Q) / np.linalg.norm(cam.pos - Q, axis=1)[:, None] * 0.07
        cam.splat(Q, 0.014, (70, 62, 58), L, seed=seed)
    n = int(6500 * det)
    r = np.random.default_rng(seed)
    z = h * (0.36 + 0.70 * r.beta(1.4, 1.7, n))
    R = 2.0 * np.sqrt(np.clip(1 - ((z / h - 0.62) / 0.46) ** 2, 0.02, 1)) * (h / 6.5)
    th = r.uniform(0, 2 * math.pi, n)
    rr = R * np.sqrt(r.uniform(0.02, 1, n))
    # skupiska liści
    cl = r.normal(size=(46, 3)) * [0.38, 0.38, 0.42]
    j = (r.beta(0.8, 0.8, n) * 45.99).astype(int)
    rr = rr * (0.55 + 0.45 * r.uniform(0, 1, n))
    P = np.stack([x + rr * np.cos(th) + cl[j, 0], y + rr * np.sin(th) + cl[j, 1], z + cl[j, 2]], 1)
    cam.splat(P, r.uniform(0.018, 0.034, n), (116, 140, 62), L, jitter=0.45, seed=seed)


def column(cam, L, x, y, h, w, rgb, seed, n=4200, z0=0.25, leaf=0.055):
    r = np.random.default_rng(seed)
    z = z0 + (h - z0) * r.uniform(0, 1, n)
    t = (z - z0) / (h - z0)
    R = w / 2 * np.clip(np.minimum(0.6 + t * 4, np.sqrt(np.clip((1.02 - t) * 4.5, 0, 1))), 0.05, 1)
    th = r.uniform(0, 2 * math.pi, n)
    rr = R * (0.75 + 0.25 * r.uniform(0, 1, n))
    P = np.stack([x + rr * np.cos(th), y + rr * np.sin(th), z], 1)
    cam.splat(P, leaf, rgb, L, jitter=0.35, seed=seed)


def grass(cam, L, x, y, h, w, rgb, seed, blades=46, plume=True):
    rnd = random.Random(seed)
    pts = []
    tips = []
    for _ in range(blades):
        a = rnd.uniform(0, 2 * math.pi)
        s = rnd.uniform(0.2, 1.0) * w / 2
        hh = h * rnd.uniform(0.6, 1.0)
        for i in range(14):
            t = i / 13
            pts.append((x + s * t ** 1.8 * math.cos(a) + rnd.uniform(-.01, .01), y + s * t ** 1.8 * math.sin(a), hh * (t - 0.25 * t ** 3)))
        if rnd.random() < 0.4:
            tips.append((x + s * 1.02 * math.cos(a), y + s * 1.02 * math.sin(a), hh * 0.82))
    cam.splat(np.array(pts), 0.016, rgb, L, seed=seed)
    if plume and tips:
        T = np.array(tips)
        Q = np.concatenate([T + np.random.default_rng(seed).normal(size=T.shape) * [0.04, 0.04, 0.09] for _ in range(7)])
        cam.splat(Q, 0.022, (226, 206, 168), L, seed=seed + 1)


def ball(cam, L, x, y, h, w, rgb, seed, flowers=None, zb=0.0):
    r = np.random.default_rng(seed)
    near = math.hypot(cam.pos[0] - x, cam.pos[1] - y) < 9.0           # blisko kamery: drobniejsze liście
    n = 9000 if near else 2600
    v = r.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    P = np.stack([x + v[:, 0] * w / 2, y + v[:, 1] * w / 2, zb + h * 0.5 + v[:, 2] * h * 0.5], 1)
    P = P * [1, 1, 1] + r.normal(size=P.shape) * 0.02
    cam.splat(P[P[:, 2] > 0.05], 0.016 if near else 0.030, rgb, L, jitter=0.35, seed=seed)
    if flowers:
        m = r.integers(0, n, 34)
        F = P[m]
        F = F[F[:, 2] > zb + h * 0.35]
        Q = np.concatenate([F + r.normal(size=F.shape) * 0.05 for _ in range(30)])
        cam.splat(Q, 0.020, flowers, L, jitter=0.12, seed=seed + 2)


def lamarck(cam, L, x, y, h, w, seed):
    """Świdośliwa Lamarcka: 5 pni rozchodzących się od ziemi, parasolowata ażurowa korona."""
    r = np.random.default_rng(seed)
    for a in np.linspace(0.3, 5.6, 5):
        cam.line3([(x + .08 * math.cos(a), y + .08 * math.sin(a), 0), (x + .35 * math.cos(a), y + .35 * math.sin(a), 1.3), (x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), 2.9)], .035, (104, 92, 82), L)
    n = 9000
    v = r.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    q = r.uniform(0.55, 1, n)[:, None] * v
    z = h * 0.66 + q[:, 2] * h * 0.33
    cl = r.normal(size=(60, 3)) * [0.28, 0.28, 0.18]
    j = r.integers(0, 60, n)
    P = np.stack([x + q[:, 0] * w / 2 + cl[j, 0], y + q[:, 1] * w / 2 + cl[j, 1], z + cl[j, 2]], 1)
    cam.splat(P, r.uniform(0.02, 0.036, n), (116, 138, 72), L, jitter=0.45, seed=seed)


def garden_plants(cam, L, det=1.0, front=False):
    k = 0
    for code, p, bed in G.plantings():
        k += 1
        x, y = p[0] / MM, p[1] / MM
        if front != (y > -6.0):
            continue
        if np.linalg.norm(cam.pos[:2] - [x, y]) > 34:
            continue
        if code == "T2":
            grass(cam, L, x, y, 1.45, 1.1, (168, 160, 104), k)
        elif code == "T1":
            grass(cam, L, x, y, 1.4, 0.5, (186, 168, 112), k, blades=30)
        elif code in ("T5", "T4"):
            grass(cam, L, x, y, 0.6, 0.6, (150, 150, 92), k, blades=20)
        elif code in ("B1", "B2", "B3"):
            ball(cam, L, x, y, 0.4, 0.5, (84, 106, 60), k, flowers=(150, 140, 205))
        elif code in ("KR2", "KR1"):
            s = 1.2 if code == "KR2" else 1.5
            ball(cam, L, x, y, s, s, (86, 112, 58), k, flowers=(250, 250, 238))
        elif code == "H1":
            ball(cam, L, x, y, 0.35, 0.42, (104, 130, 84), k)
        elif code == "L1":
            ball(cam, L, x, y, 0.4, 0.38, (112, 122, 104), k, flowers=(150, 124, 216))
        elif code == "K3":
            ball(cam, L, x, y, 0.75, 1.05, (52, 84, 56), k)
        elif code == "KR3":
            ball(cam, L, x, y, 1.25, 1.15, (84, 112, 66), k)
        elif code == "KR4":
            cam.line3([(x, y, 0), (x, y, 1.0)], .025, (110, 92, 74), L)
            ball(cam, L, x, y, 0.95, 1.0, (84, 112, 66), k, zb=0.95)
        elif code == "D6":
            lamarck(cam, L, x, y, 4.6, 3.8, k)
        elif code in ("O1", "O2"):
            ball(cam, L, x, y, 1.2, 0.55, (78, 104, 58), k)
        elif code == "D4":
            column(cam, L, x, y, 4.2, 1.6, (104, 134, 66), k, n=12000, z0=0.5, leaf=0.022)
            for a in (0.4, 2.5, 4.6):
                cam.line3([(x + .08 * math.cos(a), y + .08 * math.sin(a), 0), (x + .35 * math.cos(a), y + .35 * math.sin(a), 2.2)], .03, (96, 86, 78), L)
        elif code == "D3":
            column(cam, L, x, y, 5.2, 1.5, (96, 124, 56), k, n=7000, leaf=.034)
        elif code == "D1":
            birch(cam, L, x, y, 6.6, k, det)
        elif code == "D5":
            column(cam, L, x, y, 4.4, 1.35, (96, 124, 56), k, n=7000, z0=0.15, leaf=.034)


# ---------------------------------------------------------------- widok 1: z jadalni na taras i ogród
def view_terrace(path, scene="Kolacja", W=2200, H=1080):
    L = Light(scene)
    cam = Cam((2.55, -14.25, 1.66), 269.0, -0.06, 112.0, W, H, expo=0.12)
    gm = ground_map()
    cam.rect((-40, -70, 0), (90, 0, 0), (0, 100, 0), (0, 0, 0), L, gmap=gm)
    # ogrodzenie
    fs = lambda P, s, w: np.where((np.abs((P[:, 0] / 2.5) % 1) < 0.03) | (np.abs((P[:, 2] / 0.2) % 1) < 0.16), 1.0, 0.55)
    cam.rect((-5.4, -32.42, 0), (28, 0, 0), (0, 0, 1.6), (40, 42, 44), L, tex=fs)
    cam.rect((-5.42, -32.4, 0), (0, 34, 0), (0, 0, 1.6), (40, 42, 44), L)
    cam.rect((22.5, -32.4, 0), (0, 34, 0), (0, 0, 1.6), (40, 42, 44), L)
    # ściana salonu (lewa), naroże; tarasik
    cam.rect((8.83, -17.9, 0), (0, 4.11, 0), (0, 0, 3.53), (238, 236, 230), L)
    # plac zabaw: wieża, zjeżdżalnia
    wood = (150, 112, 74)
    a0, b0, a1, b1 = [v / MM for v in G.EQUIP[0][1].bounds]
    for (x, y) in ((a0 + .05, b0 + .05), (a1 - .14, b0 + .05), (a0 + .05, b1 - .14), (a1 - .14, b1 - .14)):
        cam.box(x, y, 0, x + .09, y + .09, 2.5, wood, L)
    cam.box(a0, b0, 1.15, a1, b1, 1.22, wood, L)
    cam.box(a0, b0, 1.22, a1, b0 + .05, 1.9, wood, L)
    cam.box(a0, b0, 1.22, a0 + .05, b1, 1.9, wood, L)
    cam.rect((a0 - .15, b0 - .15, 2.45), (a1 - a0 + .3, 0, 0), (0, (b1 - b0) / 2 + .15, .55), (96, 100, 104), L)
    cam.rect((a0 - .15, b1 + .15, 2.45), (a1 - a0 + .3, 0, 0), (0, -(b1 - b0) / 2 - .15, .55), (96, 100, 104), L)
    s0, _, s1, _ = [v / MM for v in G.EQUIP[1][1].bounds]
    cam.rect((s0, b1, 1.2), (s1 - s0, 0, 0), (0, 2.0, -.95), (120, 150, 172), L)
    sx, (sy0, sy1), sh_ = G.SWING_X / MM, [v / MM for v in G.SWING_Y], G.SWING_H / MM          # huśtawka: belka, podpora A, gniazdo na linach
    cam.box(sx - .05, sy0, sh_ - .05, sx + .05, sy1, sh_ + .05, wood, L)
    for dx in (-.9, .9):
        cam.line3([(sx + dx, sy0 + .05, 0), (sx, sy0 + .05, sh_)], .05, wood, L)
    cy_ = (sy0 + sy1) / 2
    cam.line3([(sx + .5 * math.cos(t), cy_ + .5 * math.sin(t), .42) for t in np.linspace(0, 2 * math.pi, 25)], .035, (190, 160, 96), L)
    for t in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        cam.line3([(sx + .5 * math.cos(t), cy_ + .5 * math.sin(t), .42), (sx, cy_ + .42 * (1 if math.sin(t) > 0 else -1), sh_ - .05)], .012, (200, 190, 170), L)
    for i, p in enumerate(G.POTS):                            # donice: kosodrzewina i lawenda
        x, y = p[0] / MM, p[1] / MM
        cam.box(x - .25, y - .25, 0, x + .25, y + .25, .6, (96, 98, 102), L)
        ball(cam, L, x, y, 0.45, 0.5, (52, 84, 56), 900 + i, zb=.55)
        for dx in (-.16, .16):
            for dy in (-.16, .16):
                ball(cam, L, x + dx, y + dy, 0.32, 0.22, (112, 122, 104), 910 + i, flowers=(150, 124, 216), zb=.55)
    for p in G.LOGS:
        cam.box(p[0] / MM - .17, p[1] / MM - .17, 0, p[0] / MM + .17, p[1] / MM + .17, .32, (186, 150, 108), L)
    # szklarnia-lampion
    gx0, gy0, gx1, gy1 = [v / MM for v in G.GREENH.bounds]
    pw = next(s[2] for s in O.SCENES if s[0].startswith(scene)).get("SZK", 0) / 100
    em = np.array([1.0, 0.72, 0.38]) * (0.10 + 1.0 * pw)
    for o, u in (((gx0, gy1, 0), (gx1 - gx0, 0, 0)), ((gx0, gy0, 0), (0, gy1 - gy0, 0))):
        cam.rect(o, u, (0, 0, 1.75), (0, 0, 0), L, emit=tuple(em))
    cam.rect((gx0, gy1, 1.75), (gx1 - gx0, 0, 0), (0, -1.25, .6), (0, 0, 0), L, emit=tuple(em * 0.75))
    fr = (60, 62, 66)
    for i in range(7):
        x = gx0 + (gx1 - gx0) * i / 6
        cam.box(x - .02, gy1 - .0, 0, x + .02, gy1 + .03, 1.75, fr, L)
        cam.line3([(x, gy1 + .02, 1.75), (x, gy1 - 1.25, 2.36)], .018, fr, L)
    for z in (0.02, 0.9, 1.75):
        cam.box(gx0, gy1, z, gx1, gy1 + .03, z + .04, fr, L)
    for i in range(5):
        y = gy0 + (gy1 - gy0) * i / 4
        cam.box(gx0 - .03, y - .02, 0, gx0, y + .02, 1.75, fr, L)
    # warzywnik i kompostownik
    for q in G.RAISED:
        b = [v / MM for v in q.bounds]
        cam.box(b[0], b[1], 0, b[2], b[3], .7, (132, 84, 52), L)
    b = [v / MM for v in G.COMPOST.bounds]
    cam.box(b[0], b[1], 0, b[2], b[3], .9, (110, 82, 56), L)
    for k, v in G.SLUPKI.items():
        x, y = v["xy"][0] / MM, v["xy"][1] / MM
        cam.box(x - .06, y - .06, 0, x + .06, y + .06, .6, (70, 72, 76), L)
    garden_plants(cam, L)
    # oprawy: grzybki
    for l, kk in lights(scene)[0]:
        if l["grp"] == "OG5":
            x, y = l["xy"][0] / MM, l["xy"][1] / MM
            cam.box(x - .015, y - .015, 0, x + .015, y + .015, .46, (60, 60, 62), L)
            cam.box(x - .08, y - .08, .48, x + .08, y + .08, .51, (60, 60, 62), L)
            cam.box(x - .05, y - .05, .45, x + .05, y + .05, .478, (0, 0, 0), L, emit=(1.6, 1.15, .6))
    # meble i jacuzzi
    tx0, ty0, tx1, ty1 = [v / MM for v in G.TABLE.bounds]
    cam.box(tx0, ty0, .70, tx1, ty1, .75, (164, 122, 82), L)
    for x in (tx0 + .1, tx1 - .18):
        for y in (ty0 + .1, ty1 - .18):
            cam.box(x, y, 0, x + .08, y + .08, .7, (70, 70, 72), L)
    for i in range(3):
        x = tx0 + .125 + i * .65
        for (ya, yb, back) in ((ty1 + .05, ty1 + .52, ty1 + .50), (ty0 - .52, ty0 - .05, ty0 - .52)):
            cam.box(x, ya, .43, x + .45, yb, .47, (88, 90, 94), L)
            cam.box(x, back, .47, x + .45, back + .03, .86, (88, 90, 94), L)
            for xx in (x + .02, x + .40):
                cam.box(xx, ya + .02, 0, xx + .03, ya + .05, .43, (60, 60, 62), L)
                cam.box(xx, yb - .05, 0, xx + .03, yb - .02, .43, (60, 60, 62), L)
    rn = np.random.default_rng(1)
    for x in (tx0 + .45, tx0 + 1.0, tx0 + 1.5):                # szkło, świece
        cam.box(x - .035, (ty0 + ty1) / 2 - .035, .755, x + .035, (ty0 + ty1) / 2 + .035, .86, (0, 0, 0), L, emit=(1.6, 1.0, .42))
    for y in (ty0 + .2, ty1 - .2):
        for i in range(3):
            x = tx0 + .35 + i * .65
            cam.box(x - .13, y - .1, .75, x + .13, y + .1, .765, (236, 234, 228), L)
    cx, cy, R = G.TUB_C[0] / MM, G.TUB_C[1] / MM, 1.0
    for i in range(28):
        a0, a1 = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28
        p0, p1 = (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))
        cam.rect((p0[0], p0[1], 0), (p1[0] - p0[0], p1[1] - p0[1], 0), (0, 0, .7), (226, 224, 218), L)
    rad = lambda P: np.hypot(P[:, 0] - cx, P[:, 1] - cy)
    cam.rect((cx - R, cy - R, .70), (2 * R, 0, 0), (0, 2 * R, 0), (226, 224, 218), L, mask=lambda P: (rad(P) < R) & (rad(P) > .8))
    cam.rect((cx - R, cy - R, .60), (2 * R, 0, 0), (0, 2 * R, 0), (86, 190, 214), L, amb=2.0, mask=lambda P: rad(P) < .8)
    for i in range(24):
        a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
        cam.rect((cx + .8 * math.cos(a0), cy + .8 * math.sin(a0), .55), (.8 * (math.cos(a1) - math.cos(a0)), .8 * (math.sin(a1) - math.sin(a0)), 0), (0, 0, .15), (200, 206, 206), L)
    for b in [G.SOFA] + G.ARMCH:
        x0, y0, x1, y1 = [v / MM for v in b.bounds]
        cam.box(x0, y0, .12, x1, y1, .42, (176, 172, 162), L)
        if b is G.SOFA:
            cam.box(x1 - .2, y0, .42, x1, y1, .78, (176, 172, 162), L)
    x0, y0, x1, y1 = [v / MM for v in G.COFFEE.bounds]
    cam.box(x0, y0, .34, x1, y1, .38, (164, 122, 82), L)
    # pergola
    al = (84, 86, 90)
    X0, Y0, X1, Y1 = [v / MM for v in G.PERGOLA.bounds]
    z0, z1 = G.PERG_H[0] / MM, G.PERG_H[1] / MM
    for p in G.PERG_POSTS:
        x, y = p[0] / MM, p[1] / MM
        cam.box(x - .06, y - .06, 0, x + .06, y + .06, z0, al, L, amb=1.4)
    cam.box(X0, Y0, z0, X1, Y0 + .12, z1, al, L, amb=1.4)
    cam.box(X0, Y0, z0, X0 + .12, Y1, z1, al, L, amb=1.4)
    for x in (2.5, 5.7):
        cam.box(x - .06, Y0, z0, x + .06, Y1, z1, al, L, amb=1.4)
    y = Y0 + .3
    while y < Y1 - .2:
        cam.rect((X0 + .12, y, z0 + .10), (X1 - X0 - .12, 0, 0), (0, .15, .10), (120, 122, 126), L, amb=1.2)
        y += .26
    d = next(s[2] for s in O.SCENES if s[0].startswith(scene))
    if d.get("PG1"):
        g = 0.5 + 1.2 * d["PG1"] / 100
        cam.box(X0 + .16, Y0 + .125, z0 + .015, X1 - .05, Y0 + .135, z0 + .04, (0, 0, 0), L, emit=tuple(np.array([1.5, 1.08, .58]) * g))
    for l, kk in lights(scene)[0]:
        if l["grp"] == "PG2":
            x, y = l["xy"][0] / MM, l["xy"][1] / MM
            cam.box(x - .04, y - .04, z0 - .12, x + .04, y + .04, z0, (40, 40, 42), L)
    if d.get("GIR"):
        for lid, segs, h, *_ in [q for q in O.LINES if q[0] == "GIR"]:
            for a, b in zip(segs[0][:-1], segs[0][1:]):
                Q = np.array([[(a[0] + (b[0] - a[0]) * t) / MM, (a[1] + (b[1] - a[1]) * t) / MM, 2.5 - .9 * t * (1 - t)] for t in np.linspace(0, 1, 9)])
                cam.splat(Q, .035, (0, 0, 0), L, emit=(2.4, 1.6, .75))
    sky(cam)
    im = cam.image()
    im.save(path, quality=92)
    return im


# ---------------------------------------------------------------- widok 2: front — garaż, wnęka, dojście
def view_front(path, scene="Zmierzch", W=2200, H=1080):
    L = Light(scene)
    # o zmierzchu kamera adaptuje się do ciemniejszej sceny
    cam = Cam((10.675, 6.55, 1.66), 270.0, 0.04, 92.0, W, H, expo=0.20)    # od furtki w osi dojścia na drzwi
    cam.ambient = AMB * 0.75
    gm = ground_map()
    cam.rect((-40, -70, 0), (90, 0, 0), (0, 100, 0), (0, 0, 0), L, gmap=gm)
    white = (238, 237, 232)
    wood = (172, 126, 82)
    lam = lambda P, s, w: np.where((np.abs(((P[:, 0] + P[:, 1]) / 0.09) % 1) < 0.28), 0.42, 1.0)
    pan = lambda P, s, w: np.where(np.abs((P[:, 2] / 0.575) % 1) < 0.02, 0.45, 1.0)
    # garaż: ściana frontowa z bramą w podcięciu 12 cm
    cam.rect((-.42, .38, 0), (.9, 0, 0), (0, 0, 3.53), white, L)
    cam.rect((5.98, .38, 0), (2.06, 0, 0), (0, 0, 3.53), white, L)
    cam.rect((.48, .38, 2.3), (5.5, 0, 0), (0, 0, 1.23), white, L)
    cam.rect((.48, .20, 0), (5.5, 0, 0), (0, 0, 2.3), wood, L, tex=pan)
    cam.box(-.46, .36, 3.50, 8.08, .42, 3.60, (70, 74, 78), L)
    cam.rect((8.04, -4.44, 0), (0, 4.82, 0), (0, 0, 3.53), white, L)
    # wnęka: lamele, drzwi z doświetlem, okno; podsufitka; pas tynku
    cam.rect((8.04, -4.44, 0), (5.39, 0, 0), (0, 0, 2.3), wood, L, tex=lam)
    cam.rect((10.158, -4.42, 0), (1.034, 0, 0), (0, 0, 2.28), (128, 92, 62), L)
    sl = G.SIDELIGHT
    cam.rect((sl[0][0] / MM, -4.41, 0), ((sl[1][0] - sl[0][0]) / MM, 0, 0), (0, 0, 2.28), (0, 0, 0), L, emit=(.42, .30, .16))
    cam.rect((12.63, -4.41, 0), (.77, 0, 0), (0, 0, 2.28), (0, 0, 0), L, emit=(.20, .15, .09))
    cam.box(11.02, -4.40, .95, 11.06, -4.36, 1.35, (200, 200, 204), L)
    cam.rect((8.04, -4.44, 2.3), (5.39, 0, 0), (0, 1.11, 0), white, L)
    cam.rect((8.04, -3.33, 2.3), (10.16, 0, 0), (0, 0, 1.23), white, L)
    cam.rect((13.43, -4.44, 0), (0, 1.11, 0), (0, 0, 2.3), white, L)
    cam.rect((13.43, -3.33, 0), (4.77, 0, 0), (0, 0, 2.3), white, L)
    cam.rect((14.6, -3.31, 0), (1.1, 0, 0), (0, 0, 2.28), (0, 0, 0), L, emit=(.10, .08, .06))
    # linia LED w podsufitce
    d = next(s[2] for s in O.SCENES if s[0].startswith(scene))
    if d.get("LW"):
        cam.box(8.1, -4.34, 2.285, 13.37, -4.31, 2.299, (0, 0, 0), L, emit=(1.9, 1.4, .8))
    if d.get("LB"):
        cam.box(.50, .30, 2.285, 5.96, .33, 2.299, (0, 0, 0), L, emit=(1.5, 1.1, .62))
    # piętro: pas blachy i dach
    roof = (74, 78, 82)
    rt = lambda P, s, w: np.where(np.abs((P[:, 0] / 0.55) % 1) < 0.05, 1.35, 1.0)
    cam.rect((2.13, -3.40, 3.53), (16.1, 0, 0), (0, 0, .75), roof, L, tex=rt, amb=1.5)
    cam.rect((2.13, -3.40, 4.28), (16.1, 0, 0), (0, -5.03, 2.9), roof, L, tex=rt, amb=1.5)
    for x in (13.3, 9.5, 7.4):
        cam.rect((x, -4.55, 4.28 + .68), (.8, 0, 0), (0, -.82, .473), (0, 0, 0), L, emit=(.05, .06, .09))
    # słupki oświetleniowe przy dojściu, słupek furtki, gniazda
    for l, kk in lights(scene)[0]:
        x, y = l["xy"][0] / MM, l["xy"][1] / MM
        if l["grp"] == "OG1":
            cam.box(x - .03, y - .03, 0, x + .03, y + .03, .53, (58, 60, 64), L)
            cam.box(x - .07, y - .07, .57, x + .07, y + .07, .60, (58, 60, 64), L)
            cam.box(x - .05, y - .05, .535, x + .05, y + .05, .565, (0, 0, 0), L, emit=(1.9, 1.35, .72))
        if l["grp"] == "OG4":
            cam.box(x - .03, y - .03, 0, x + .03, y + .03, .02, (0, 0, 0), L, emit=(1.4, 1.0, .5))
    for k, xy, _ in G.GN[:2]:
        if abs(xy[0] - 8040) < 5:
            cam.box(8.04, xy[1] / MM - .06, .36, 8.07, xy[1] / MM + .06, .46, (60, 62, 66), L)
        else:
            cam.box(13.40, xy[1] / MM - .06, .36, 13.43, xy[1] / MM + .06, .46, (60, 62, 66), L)
    bx0, by0, bx1, by1 = [v / MM for v in G.BENCH.bounds]       # ławka przed lilakami: siedzisko, oparcie, nogi
    cam.box(bx0, by0, .41, bx1, by1, .45, wood, L)
    cam.box(bx0, by1 - .04, .55, bx1, by1, .85, wood, L)
    for x in (bx0 + .1, bx1 - .15):
        cam.box(x, by0 + .03, 0, x + .05, by0 + .08, .41, (46, 46, 48), L)
        cam.box(x, by1 - .05, 0, x + .05, by1, .85, (46, 46, 48), L)
    garden_plants(cam, L, front=True)
    sky(cam, hor=(0.085, 0.110, 0.200), top=(0.012, 0.022, 0.065), hills=(0.6, 2.2))
    im = cam.image().crop((0, 0, W - 70, H))
    im.save(path, quality=92)
    return im


# ---------------------------------------------------------------- plan nocny z góry
def view_top(path, scene="Przyjęcie", ppm=44):
    L = Light(scene)
    x0, y0, x1, y1 = -5.6, -32.6, 22.8, 8.4
    W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm)
    X, Y = np.meshgrid(x0 + (np.arange(W) + .5) / ppm, y1 - (np.arange(H) + .5) / ppm)
    P = np.stack([X.ravel(), Y.ravel(), np.zeros(W * H)], 1)
    gm = ground_map()
    alb = gm(P)
    e = np.concatenate([L.E(q, np.array([0, 0, 1.0])) for q in np.array_split(P, 12)])
    # korony nad gruntem: świecą od dołu
    C = alb * (np.minimum(e, 140)[:, None] * WARM + AMB * 0.9) * 0.045
    C = C.reshape(H, W, 3)
    from shapely.geometry import Point
    from shapely.prepared import prep

    def disc(x, y, r, rgb, k, soft=True):
        i0, i1 = int((y1 - y - r) * ppm), int((y1 - y + r) * ppm) + 1
        j0, j1 = int((x - r - x0) * ppm), int((x + r - x0) * ppm) + 1
        i0, j0 = max(0, i0), max(0, j0)
        yy, xx = np.ogrid[i0:min(H, i1), j0:min(W, j1)]
        d = np.hypot((xx + .5) / ppm + x0 - x, y1 - (yy + .5) / ppm - y) / r
        rnd = np.random.default_rng(int(abs(x * 100 + y * 7)))
        tx = (1 + 0.35 * rnd.normal(size=d.shape)).clip(.3, 1.8)
        m = d < 1
        a = np.array(rgb) / 255
        sub = C[i0:min(H, i1), j0:min(W, j1)]
        lit = k * np.exp(-2.4 * d ** 2) if soft else np.full(d.shape, k)
        col = a[None, None] * (lit[..., None] * WARM * 0.42 + AMB * 0.05) * tx[..., None]
        sub[m] = sub[m] * 0.25 + col[m]
    lit = {l["tree"]: kk for l, kk in lights(scene)[0] if l["grp"] == "OG3"}
    ids = {tuple(p): t for _, p, t in G.TREES}
    for code, p, bed in G.plantings():
        x, y = p[0] / MM, p[1] / MM
        sp = G.PLANTS[code]
        near = float(L.E(np.array([[x, y, .5]]))[0])
        if code[0] == "D":
            continue
        disc(x, y, min(sp[6], sp[5]) / 2 * .95, (150, 160, 96) if code[0] == "T" else ((70, 104, 76) if code == "K3" else ((210, 214, 190) if code[0] == "K" else (120, 140, 120))), min(near, 40) * .05, soft=False)
    for code, p, bed in G.plantings():
        if code[0] == "D":
            t = ids.get(tuple(p))
            k = lit.get(t, 0)
            r = {"D1": 2.3, "D3": 1.0, "D5": .8, "D4": .9, "D6": 2.1}[code]
            disc(p[0] / MM, p[1] / MM, r, (190, 200, 120), 2.4 * k + .04)
            if code == "D1":
                disc(p[0] / MM, p[1] / MM, .22, (255, 250, 240), 5 * k + .2, soft=False)
    from PIL import ImageDraw as ID
    im = finish(C, 0.35)
    dr = ID.Draw(im)
    T = lambda g: [((q[0] / MM - x0) * ppm, (y1 - q[1] / MM) * ppm) for q in g]
    dr.polygon(T(G.BLD.exterior.coords), fill=(24, 27, 36), outline=(70, 76, 92))
    dr.line(T(G.PLOT.exterior.coords), fill=(60, 66, 84), width=3)
    gh = G.GREENH.bounds
    pw = next(s[2] for s in O.SCENES if s[0].startswith(scene)).get("SZK", 0) / 100
    dr.rectangle([T([(gh[0], gh[3])])[0], T([(gh[2], gh[1])])[0]], fill=(int(90 + 150 * pw), int(66 + 112 * pw), int(34 + 60 * pw)), outline=(40, 40, 44))
    for i in range(1, 6):
        xx = gh[0] + (gh[2] - gh[0]) * i / 6
        dr.line(T([(xx, gh[1]), (xx, gh[3])]), fill=(60, 56, 50), width=2)
    for g, f in ((G.TABLE, (150, 112, 72)), (G.STORE, (120, 90, 60)), (G.SOFA, (150, 146, 136)), *[(a, (150, 146, 136)) for a in G.ARMCH], (G.COFFEE, (130, 96, 62)),
                 (G.GRILL, (120, 122, 128)), (G.ZG, (30, 38, 28)), *[(q, (60, 42, 30)) for q in G.RAISED], (G.COMPOST, (40, 32, 24)), (G.EQUIP[0][1], (84, 66, 46)), (G.EQUIP[1][1], (60, 74, 88)), (G.BENCH, (120, 90, 60)), *[(Point(p).buffer(G.POT / 2, cap_style=3), (70, 72, 76)) for p in G.POTS]):
        dr.polygon(T(g.exterior.coords), fill=f, outline=(20, 20, 24))
    q = G.TUB.bounds
    dr.ellipse([T([(q[0], q[3])])[0], T([(q[2], q[1])])[0]], fill=(150, 148, 142))
    q = G.TUB.buffer(-200).bounds
    dr.ellipse([T([(q[0], q[3])])[0], T([(q[2], q[1])])[0]], fill=(46, 112, 130))
    dr.polygon(T(G.PERGOLA.exterior.coords), outline=(120, 120, 126))
    org = (255, 206, 120)
    for lid, segs, h, *_ in O.LINES:
        for sg in segs:
            if lid == "GIR":
                for a, b in zip(sg[:-1], sg[1:]):
                    for t in np.linspace(0, 1, 9):
                        u = T([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)])[0]
                        dr.ellipse([u[0] - 3, u[1] - 3, u[0] + 3, u[1] + 3], fill=org)
            else:
                dr.line(T(sg), fill=org, width=3)
    for l, kk in lights(scene)[0]:
        u = T([l["xy"]])[0]
        dr.ellipse([u[0] - 3, u[1] - 3, u[0] + 3, u[1] + 3], fill=org)
    hot = im.point(lambda v: max(0, v - 185) * 3)
    a = np.asarray(im, np.float32)
    for rad, k in ((4, .25), (16, .16)):
        a += np.asarray(hot.filter(ImageFilter.GaussianBlur(rad)), np.float32) * k
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im.save(path, quality=92)
    return im


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    which = sys.argv[1:] or ["top", "front", "terrace"]
    if "top" in which:
        print("plan", view_top(OUT / "E6_noc_plan.jpg").size)
    if "front" in which:
        print("front", view_front(OUT / "E6_noc_front.jpg").size)
    if "terrace" in which:
        print("taras", view_terrace(OUT / "E6_noc_taras.jpg").size)
