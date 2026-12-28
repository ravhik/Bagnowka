# -*- coding: utf-8 -*-
"""Dobór położeń zraszaczy (P-312): zraszacze tylko na krawędzi trawnika, bez wody na dom, taras i za ogrodzenie.
e6_zraszacze_opt.py A|B liczba ziarno sekundy → JSON; potem szlif A|B|C ziarno sekundy [zmiany] (C = cały trawnik naraz). A = pas zachodni i ogród (S1, S2), B = pas wschodni i front (S7).
Wynik wybrany do e6_naw.build()."""
import json
import math
import sys
import time

import numpy as np
import shapely
from shapely.geometry import box
from shapely.ops import unary_union

import e6 as G
import e6_naw as N

X_S = 9200                                              # granica S1 / S2


def zadanie(kt):
    lawn = G.surfaces()[3]
    obszar = box(-6000, -33000, 23000, -19400).union(box(-6000, -19400, 0, 2000)) if kt == "A" else box(13000, -19400, 23000, 7000)
    L = lawn.intersection(obszar)
    brzeg = lawn.buffer(-60, join_style=2).exterior.intersection(obszar.buffer(-1))
    linie = [g for g in getattr(shapely.line_merge(brzeg), "geoms", [shapely.line_merge(brzeg)]) if g.length > 500]
    return lawn, L, linie


def strefy(kt, X, Y):
    if kt == "B":
        return [(Y <= -2840), (Y > -2840)], [(0, 1)]
    return [(Y > -19400), (Y <= -19400) & (X < X_S), (Y <= -19400) & (X >= X_S)], [(0, 1)]


def main(kt, n, seed, czas):
    rng = np.random.default_rng(seed)
    lawn, L, linie = zadanie(kt)
    x0, y0, x1, y1 = L.buffer(9000).bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, 250), np.arange(y0, y1, 250))
    X, Y = gx.ravel(), gy.ravel()
    wn = lambda g: shapely.contains_xy(g, X, Y)
    tr = wn(L.buffer(-120, join_style=2))
    zle = ~wn(G.PLOT.buffer(-100)) | wn(G.TERR.buffer(-250, join_style=2)) | wn(G.BLD.buffer(50))
    twarde = wn(unary_union([G.TERR, G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.WPATH, G.PLAY]))
    keep = tr | zle | twarde
    keep &= wn(L.buffer(9500))
    X, Y, tr, zle, twarde = X[keep], Y[keep], tr[keep], zle[keep], twarde[keep]
    sf, pary = strefy(kt, X, Y)
    sf = [m & tr for m in sf]
    dl = [l.length for l in linie]
    tot = sum(dl)

    def pkt(s):
        s %= tot
        for l, d in zip(linie, dl):
            if s <= d:
                p = l.interpolate(s)
                return p.x, p.y
            s -= d

    def opad(h):
        x, y, face, arc, R, m = h
        dx, dy = (X - x) / 1000, (Y - y) / 1000
        r = np.hypot(dx, dy)
        d = (np.degrees(np.arctan2(dy, dx)) - face + 180) % 360 - 180
        q = N.flow(m, arc, R)
        return np.where((r < R) & (np.abs(d) <= arc / 2), 6 * q / (math.radians(arc) * R * R) * (1 - r / R) * 1000, 0.0)

    def mod(R):
        return "MP1000" if R <= 4.5 else "MP2000" if R <= 6.4 else "MP3000"

    def ocen(P, H):
        J, sr = 0, []
        for m in sf:
            v = np.sort(P[m])
            a = v.mean() + 1e-6
            k = len(v)
            sr.append(a)
            J += (k / tr.sum()) ** .5 * (1.2 * (1 - v[: k // 4].mean() / a) + np.abs(v - a).mean() / a + 1.2 * max(0, .5 - v[0] / a) + 1.2 * max(0, .5 - v[max(1, k // 50)] / a))
        for a, b in pary:
            J += 2.5 * max(0, abs(sr[a] / sr[b] - 1) - .04)
        J += P[zle].sum() / P[tr].sum() * 25 + P[twarde].sum() / P[tr].sum() * 2
        if kt == "A":
            for w in (True, False):
                q = sum(N.flow(h[5], h[3], h[4]) for h in H if (h[0] < X_S) == w)
                J += 4 * max(0, q - 1.42)
        return J

    def losowy(s):
        x, y = pkt(s)
        w = lambda a, r: L.buffer(5).contains(shapely.Point(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))))
        k = [a for a in range(0, 360, 10) if w(a, 700)]
        if not k:
            k = [0]
        z = sum(np.exp(1j * np.radians(k)))
        waski = kt == "A" and y > -19000 or kt == "B" and y < -3000
        R = 2.8 if waski else rng.uniform(4, 8)
        return [x, y, float(np.degrees(np.angle(z))), float(np.clip(len(k) * 10, 90, 270)), R, mod(R)]
    s = [(i + rng.uniform(-.2, .2)) * tot / n for i in range(n)]
    H = [losowy(v) for v in s]
    D = [opad(h) for h in H]
    P = sum(D)
    J = ocen(P, H)
    naj = (J, [list(h) for h in H])
    t0 = time.time()
    it = 0
    while (u := (time.time() - t0) / czas) < 1:
        it += 1
        T = .05 * (1 - u) ** 2 + 1e-5
        i = rng.integers(n)
        h, sn = list(H[i]), s[i]
        sk = .25 + (1 - u)
        c = rng.random()
        if c < .02:
            sn = rng.uniform(0, tot)
            h = losowy(sn)
        else:
            if c < .4:
                sn = s[i] + rng.normal(0, 700 * sk)
                h[0], h[1] = pkt(sn)
            if c > .3:
                h[2] += rng.normal(0, 12 * sk)
            if c > .5:
                h[3] = float(np.clip(h[3] + rng.normal(0, 18 * sk), 90, 270))
            if c > .35:
                h[4] = float(np.clip(h[4] + rng.normal(0, .6 * sk), 2.5, 9.1))
                if 6.4 < h[4] < 6.71:
                    h[4] = 6.4 if rng.random() < .5 else 6.72
                h[5] = mod(h[4])
        d = opad(h)
        P2 = P - D[i] + d
        H2 = H[:i] + [h] + H[i + 1:]
        J2 = ocen(P2, H2)
        if J2 < J or rng.random() < math.exp((J - J2) / T):
            H, P, J, D[i], s[i] = H2, P2, J2, d, sn
            if J < naj[0]:
                naj = (J, [list(q) for q in H])
    P = sum(opad(h) for h in naj[1])
    w = []
    for m in sf:
        v = np.sort(P[m])
        a = v.mean()
        w.append([round(float(q), 2) for q in (a, 1 - np.abs(v - a).mean() / a, v[: len(v) // 4].mean() / a, v[0] / a)])
    return dict(zad=kt, n=n, seed=seed, J=naj[0], it=it, strefy=w, twarde=float(P[twarde].sum() / P[tr].sum()), zle=float(P[zle].sum() / P[tr].sum()),
                q=[sum(N.flow(h[5], h[3], h[4]) for h in naj[1] if (h[0] < X_S) == k) for k in (True, False)], H=naj[1])


def szlif(kt, seed, czas, zmiany=()):
    """Drugi etap: układ z e6_naw.build(), wartości zaokrąglone do nastaw (1 cm, 5°, 0,1 m), każdy ruch musi spełniać e6_naw.allowed(); siatka jak w evaluate()."""
    rng = np.random.default_rng(seed)
    lawn = G.surfaces()[3]
    czesci = [zadanie(k) for k in (kt if kt != "C" else "AB")]
    L, linie = (lawn if kt == "C" else czesci[0][1]), [q for c in czesci for q in c[2]]
    sek = {"A": ("S1", "S2"), "B": ("S7",), "C": ("S1", "S2", "S7")}[kt]
    bez = [z for z in zmiany if "=" not in z]                 # „2.06” usuwa zraszacz, „S7=x,y,kierunek,łuk,R” dodaje
    dodaj = [(z[:2], *map(float, z[3:].split(","))) for z in zmiany if "=" in z]
    H = [N.H(h["sec"], *h["xy"], h["face"], h["arc"], h["R"]) for h in N.build() if h["sec"] in sek and h["id"] not in bez] + [N.H(*z) for z in dodaj]
    x0, y0, x1, y1 = G.PLOT.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, 200), np.arange(y0, y1, 200))
    m = shapely.contains_xy(L.buffer(-120, join_style=2), gx, gy)
    tw = shapely.contains_xy(unary_union([G.TERR, G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.WPATH, G.PLAY]), gx, gy)
    X, Y, tr = gx[m | tw], gy[m | tw], m[m | tw]
    if kt == "C":
        pary = [(0, 1), (3, 4)]
        wsch, front = (X > 18000) & (Y > -19400) & (Y <= -2840), (Y > -2840) & (X > 12000)
        ogr = Y <= -19400
        sf = [(Y > -19400) & (X < 0), ogr & (X < X_S), ogr & (X >= X_S), wsch, front]
    else:
        sf, pary = strefy(kt, X, Y)
    sf = [a & tr for a in sf]
    linia = shapely.MultiLineString(linie)

    def opad(h):
        dx, dy = (X - h["xy"][0]) / 1000, (Y - h["xy"][1]) / 1000
        r = np.hypot(dx, dy)
        d = (np.degrees(np.arctan2(dy, dx)) - h["face"] + 180) % 360 - 180
        return np.where((r < h["R"]) & (np.abs(d) <= h["arc"] / 2 + 1e-6), 6 * N.flow(h["model"], h["arc"], h["R"]) / (math.radians(h["arc"]) * h["R"] ** 2) * (1 - r / h["R"]) * 1000, 0.0)

    def ocen(P, H):
        J, sr = 0, []
        for a_ in sf:
            v = np.sort(P[a_])
            a = v.mean()
            k = len(v)
            sr.append(a)
            J += (k / tr.sum()) ** .5 * (1.2 * (1 - v[: k // 4].mean() / a) + np.abs(v - a).mean() / a + 1.5 * max(0, .5 - v[0] / a) + 1.2 * max(0, .5 - v[k // 50] / a))
        J += sum(2.5 * max(0, abs(sr[a] / sr[b] - 1) - .04) for a, b in pary) + P[~tr].sum() / P[tr].sum() * 2
        return J + sum(4 * max(0, sum(N.flow(h["model"], h["arc"], h["R"]) for h in H if h["sec"] == s) - 1.44) for s in sek)

    def ruch(h, k):
        x, y = h["xy"]
        if rng.random() < .5:
            q = linia.interpolate(linia.project(shapely.Point(x + rng.normal(0, 300 * k), y + rng.normal(0, 300 * k))))
            x, y = round(q.x, -1), round(q.y, -1)
            if h["sec"] == "S1" and x > X_S - 120 or h["sec"] == "S2" and x < X_S + 20 or h["sec"] == "S2" and y > -19460 or h["sec"] == "S7" and (y < -19360 or x < 13000):
                return h
        w = lambda v, s: v + 5 * int(rng.integers(-s, s + 1))
        c = 2 if k > .5 else 1
        R = float(np.clip(round(h["R"] + .1 * int(rng.integers(-3 * c, 3 * c + 1)), 1), 2.5, 9.1))
        return N.H(h["sec"], x, y, w(h["face"], 2 * c), int(np.clip(w(h["arc"], 3 * c), 90, 270)), 6.4 if 6.4 < R < 6.8 else R)
    for i, h in enumerate(H):                              # najpierw doprowadzić każdy zraszacz do stanu dozwolonego
        k = 0
        while not N.allowed(H[i]):
            k += 1
            c = ruch(h, 1 if k > 100 else .5)
            if k < 400 and c["R"] < h["R"] - .8:
                continue
            H[i] = c
    D = [opad(h) for h in H]
    P = sum(D) + sum(opad(h) for h in N.build() if h["sec"] not in sek)      # opad sąsiedniej grupy w tle
    J = ocen(P, H)
    naj = (J, list(H))
    t0 = time.time()
    while (u := (time.time() - t0) / czas) < 1:
        i = int(rng.integers(len(H)))
        h = ruch(H[i], 1 - u + .1)
        if any(math.dist(h["xy"], g["xy"]) < 1000 for j, g in enumerate(H) if j != i):      # dwa zraszacze w jednym miejscu to zbędny zraszacz
            continue
        d = opad(h)
        H2 = H[:i] + [h] + H[i + 1:]
        J2 = ocen(P - D[i] + d, H2)
        if (J2 < J or rng.random() < math.exp((J - J2) / (.006 * (1 - u) ** 2 + 1e-6))) and N.allowed(h):
            P, H, J, D[i] = P - D[i] + d, H2, J2, d
            if J < naj[0]:
                naj = (J, list(H))
    return dict(J=naj[0], n=len(H), H=[[h["sec"], *h["xy"], h["face"], h["arc"], h["R"]] for h in naj[1]])


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "szlif":                                 # szlif A|B ziarno sekundy
        print(json.dumps(szlif(a[2], int(a[3]), float(a[4]), a[5:]), default=float))
        sys.exit()
    print(json.dumps(main(a[1], int(a[2]), int(a[3]), float(a[4]))))
