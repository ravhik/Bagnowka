# -*- coding: utf-8 -*-
"""E6 — dobór położeń i zasięgów zraszaczy trawnika (P-314). Układ jest regularny: zraszacze tylko w narożach i na krawędziach trawnika, łuki wyłącznie 90, 180 i 270°, równoległe do krawędzi.
Twardy zakaz: zasięg nie może zachodzić na dom, opaskę, chodnik, dojście, podjazd, taras, plac zabaw, żwir warzywnika ani za ogrodzenie (e6_naw.poza_dozwolonym). Woda może sięgać trawnika i rabat.
Program zmienia tylko położenie wzdłuż krawędzi (co 10 cm) i zasięg (co 0,1 m), tak żeby opad był jak najrówniejszy. Użycie: e6_zraszacze_opt.py ziarno sekundy [liczby] → JSON."""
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

XH, XB, XO, XP = -1480, -3950, 18710, 21230       # pas zachodni: przy chodniku / w rabacie; pas wschodni: przy opasce / w rabacie
RMAX = 8.0                                         # m; dysza sięga 9,1 m, zapas na wiatr i spadek ciśnienia


def szkic(nw=6, ne=5, bw=6, be=5, gora=4):
    """[sekcja, x, y, kierunek, łuk, zasięg, oś ruchu ('x' | 'y' | ''), od, do] — układ startowy."""
    k = []
    a = k.append
    # pas zachodni przy garażu: przy chodniku, na zmianę z rabatą
    a(["S1", XH, 280, -135, 90, 3.0, "", 0, 0])
    a(["S1", XB, 280, -45, 90, 2.5, "", 0, 0])
    for i in range(1, nw):                            # przy podjeździe półkole nie zmieści się bliżej niż jego zasięg
        a(["S1", XH, -2400 - (19460 - 2400) / nw * (i - 1) - 300, 180, 180, 2.8, "y", -18600, -2300])
    for y in {6: (-2800, -5900, -9200, -12950, -16350, -19700), 5: (-2800, -7200, -11250, -16350, -19700), 7: (-2500, -5300, -8000, -11250, -14650, -18050, -19700)}[bw]:
        a(["S1", XB, y, 0, 180, 2.5, "y", -20000, -2200])      # między pniami grabów
    a(["S1", XH, -19460, -135, 270, 3.7, "", 0, 0])
    # trawnik ogrodowy
    a(["S1", -2690, -24720, 45, 90, 5.2, "", 0, 0])
    a(["S1", 3810, -24720, 45, 270, 5.2, "", 0, 0])
    a(["S1", 3810, -30170, 45, 90, 5.4, "", 0, 0])
    for x in ((1700, 5700) if gora == 4 else (3000,)):
        a(["S1", x, -19460, -90, 180, 5.2, "x", 300, 8800])
    a(["S1", 600, -24720, 90, 180, 5.0, "x", -1500, 2500])
    a(["S2", 9800, -29390, 90, 180, 5.5, "x", 9200, 12000])
    for x in ((9900, 14100) if gora == 4 else (9200, 14100)):
        a(["S2", x, -19460, -90, 180, 6.0, "x", 9200, 17500])
    a(["S2", 13140, -29390, 135, 90, 4.5, "", 0, 0])
    a(["S2", 15140, -28790, 135, 90, 4.5, "", 0, 0])
    a(["S2", 15140, -24720, 135, 270, 5.2, "", 0, 0])
    a(["S2", 18000, -24720, 90, 180, 4.5, "x", 16700, 19500])
    a(["S2", 20890, -24720, 135, 90, 5.0, "", 0, 0])
    a(["S2", 21100, -21500, 180, 180, 2.6, "y", -23500, -20500])
    # pas wschodni przy opasce domu
    a(["S5", 18760, -19460, -45, 270, 3.3, "", 0, 0])
    p = (19460 - 2750) / ne
    for i in range(1, ne):
        a(["S5", XO, -2750 - p * i, 0, 180, 2.9, "y", -17700, -4000])
    for i in range(be):
        a(["S5", XP, -2750 - 16700 / be * (i + .5), 180, 180, 2.5, "y", -19300, -3300])
    # trawnik frontowy
    a(["S5", XO, -2750, 45, 270, 5.0, "", 0, 0])
    a(["S5", 13500, -2750, 45, 90, 5.0, "", 0, 0])
    a(["S5", 13500, 5340, -45, 90, 5.0, "", 0, 0])
    a(["S5", 20760, 5340, -135, 90, 5.0, "", 0, 0])
    a(["S5", 13500, 1300, 0, 180, 4.0, "y", -500, 3500])
    a(["S5", 20780, 1300, 180, 180, 4.5, "y", -1000, 3500])
    a(["S5", 17100, 5340, -90, 180, 5.0, "x", 15000, 19500])
    return k


def main(seed, czas, *n):
    rng = np.random.default_rng(seed)
    K = szkic(*n)
    lawn = G.surfaces()[3]
    x0, y0, x1, y1 = G.PLOT.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, 200), np.arange(y0, y1, 200))
    m = shapely.contains_xy(lawn.buffer(-120, join_style=2), gx, gy)
    X, Y = gx[m], gy[m]
    cx, cy = np.meshgrid(np.arange(x0, x1, 200), np.arange(y0, y1, 200))
    SF = [shapely.contains_xy(z, X, Y) for z in N.ZONES.values()]
    kaf = [(np.floor(X / 1000) * 1000 + np.floor(Y / 1000))]
    _, kid = np.unique(kaf[0], return_inverse=True)
    kn = np.bincount(kid)
    pamiec = {}

    def rozm(R):                                      # dysze nie mają zasięgów 4,6–4,6 ani 6,5–6,6 m
        return 6.4 if 6.4 < R < 6.55 else (6.7 if 6.4 < R < 6.7 else R)

    pnie = [p for _, p, _ in G.TREES]

    def odstep(h, i, H):                              # co najmniej 2 m od innego zraszacza na tej samej krawędzi (0,9 m w ogóle) i 0,6 m od pnia
        return (all(math.dist(h["xy"], g["xy"]) >= (2000 if g["face"] == h["face"] else 900) for j, g in enumerate(H) if j != i)
                and all(math.dist(h["xy"], p) >= 600 for p in pnie))

    def ok(h):
        k = (h["xy"], h["face"], h["arc"], h["R"])
        if k not in pamiec:
            pamiec[k] = N.allowed(h)
        return pamiec[k]

    def opad(h):
        dx, dy = (X - h["xy"][0]) / 1000, (Y - h["xy"][1]) / 1000
        r = np.hypot(dx, dy)
        d = (np.degrees(np.arctan2(dy, dx)) - h["face"] + 180) % 360 - 180
        return np.where((r < h["R"]) & (np.abs(d) <= h["arc"] / 2 + 1e-6), 6 * N.flow(h["model"], h["arc"], h["R"]) / (math.radians(h["arc"]) * h["R"] ** 2) * (1 - r / h["R"]) * 1000, 0.0)

    def ocen(P, H):
        J, sr = 0, []
        for s in SF:
            v = np.sort(P[s])
            a = v.mean()
            sr.append(a)
            J += (len(v) / len(X)) ** .5 * (1.5 * (1 - v[: len(v) // 4].mean() / a) + np.abs(v - a).mean() / a + 1.2 * max(0, .5 - v[len(v) // 50] / a) + .8 * max(0, .45 - v[0] / a))
        w = np.bincount(kid, P) / kn                  # średnia w kratkach 1 × 1 m: korzenie wyrównują drobne różnice
        J += 2 * max(0, .7 - w[kn > 8].min() / w[kn > 8].mean())
        J += 2 * max(0, abs(sr[0] / sr[1] - 1) - .06) + 2 * max(0, abs(sr[3] / sr[4] - 1) - .06)
        return J + sum(4 * max(0, sum(N.flow(h["model"], h["arc"], h["R"]) for h in H if h["sec"] == s) - 1.44) for s in ("S1", "S2", "S5"))

    H = []
    for s, x, y, f, a, R, *_ in K:
        h = N.H(s, round(x, -1), round(y, -1), f, a, R)
        while not ok(h) and h["R"] > 2.5:
            h = N.H(s, *h["xy"], f, a, rozm(round(h["R"] - .1, 1)) if h["R"] != 6.7 else 6.4)
        if not ok(h):
            raise ValueError(f"nie mieści się: {s} {x:.0f} {y:.0f}")
        H.append(h)
    D = [opad(h) for h in H]
    P = sum(D)
    J = ocen(P, H)
    naj = (J, list(H))
    t0 = time.time()
    while (u := (time.time() - t0) / czas) < 1:
        i = int(rng.integers(len(H)))
        h, (*_, os_, od, do) = H[i], K[i]
        x, y = h["xy"]
        if os_ and rng.random() < .6:
            dl = 100 * int(rng.integers(-4, 5)) if u < .7 else 100 * int(rng.integers(-1, 2))
            x, y = (float(np.clip(x + dl, od, do)), y) if os_ == "x" else (x, float(np.clip(y + dl, od, do)))
        R = h["R"]
        if rng.random() < .6:
            R = round(float(np.clip(R + .1 * int(rng.integers(-4, 5)), 2.5, RMAX)), 1)
            R = (6.7 if R > h["R"] else 6.4) if 6.4 < R < 6.7 else R
        g = N.H(h["sec"], x, y, h["face"], h["arc"], R)
        if not ok(g) or not odstep(g, i, H):
            continue
        d = opad(g)
        H2 = H[:i] + [g] + H[i + 1:]
        J2 = ocen(P - D[i] + d, H2)
        if J2 < J or rng.random() < math.exp((J - J2) / (.03 * (1 - u) ** 2 + 1e-6)):
            P, H, J, D[i] = P - D[i] + d, H2, J2, d
            if J < naj[0]:
                naj = (J, list(H))
    return dict(J=naj[0], n=len(H), H=[[h["sec"], *h["xy"], h["face"], h["arc"], h["R"]] for h in naj[1]])


if __name__ == "__main__":
    a = sys.argv
    print(json.dumps(main(int(a[1]), float(a[2]), *map(int, a[3:])), default=float))
