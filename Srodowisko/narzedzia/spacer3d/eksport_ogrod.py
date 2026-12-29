# -*- coding: utf-8 -*-
"""Ogród E6 → siatki, rośliny i instalacje terenu dla spaceru 3D. Geometria wyłącznie z modelu narzedzia/ogrod/e6*.py (kształt mebli i ogrodzeń jak w e6_viz.py)."""
import math
import random
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from wspolne import ROOT, Zapis

sys.path.insert(0, str(ROOT / "Srodowisko/narzedzia/ogrod"))
import e6 as G  # noqa: E402
import e6_naw as N  # noqa: E402
import e6_osw as O  # noqa: E402
import e6_ros as RO  # noqa: E402

MM = 1000
Z = Zapis("ogrod")
b = lambda g: [v / MM for v in g.bounds]
el = lambda n, m, L: Z.skrzynki("ogrod", 9, "ogród", n, m, L)
pl = lambda n, m, g, z, h=0.0: Z.wielokat("ogrod", 9, "ogród", n, m, g, z, h)
ZT = -.02
KOL = []                                                       # przeszkody dla spaceru: wielokąty w mm


def teren():
    hard, beds, _, lawn = G.surfaces()
    W, E, S, NN = -150000, 170000, -170000, G.YN + 150000
    ulica = box(W, G.YN + 1500, E, G.YN + 7000)
    zb = lambda *g: unary_union(g)
    dziury = zb(G.BLD.buffer(-200), Point(G.ZD_C).buffer(10))
    pole_ = box(W, S, E, NN).difference(zb(G.PLOT.buffer(5), ulica, box(W, G.YN, E, G.YN + 1500)))
    szum = lambda x, y, d: np.sin(x / d + 1.3) * np.sin(y / d * 1.21 + .4) * .6 + np.sin(x / d * 2.3 + y / d * 1.1) * .25 + np.sin(y / d * 2.9 - x / d * 1.7 + 2) * .15
    zanik = lambda gr, x, y, d: np.clip(shapely.distance(gr, shapely.points(x, y)) / d, 0, 1) ** 1.5
    # pofalowanie jest tylko wizualne: do ±15 mm na trawniku i ±0,45 m na polach poza działką; rzędne projektowe na krawędziach bez zmian
    Z.teren("Teren sąsiedni", "laka", pole_, -.58, 7000, lambda x, y: .45 * szum(x, y, 11000) * zanik(zb(G.PLOT, ulica), x, y, 22000))
    pl("Pobocze", "zwir", box(W, G.YN + 5, E, G.YN + 1500), -.33)
    pl("Ulica", "asfalt", ulica, -.36)
    pl("Pas przy ogrodzeniu", "zwir", G.PLOT.difference(zb(lawn, beds, G.BLD, *hard.values())), -.10)
    Z.teren("Trawnik", "trawnik", lawn, -.09, 900, lambda x, y: .015 * szum(x, y, 1500) * zanik(lawn.boundary, x, y, 700))
    grys = zb(G.DRY, G.KBED)
    cut = zb(grys, *G.RAISED, G.STRAW)
    for nm, g in G.BEDS.items():
        pl(f"Rabata {G.BED_NAMES[nm]}", "kora", g.intersection(beds).difference(cut), -.07)
    pl("Rabata żwirowa z lawendą i ziołami", "grys", grys.difference(G.BLD), -.066)
    pl("Podjazd i plac gospodarczy, kostka betonowa grafit", "kostka", zb(G.DRIVE, G.PASS, G.YARD).intersection(G.PLOT), -.06, .1)
    pl("Dojście i podest wejściowy, płyty 120 × 60", "plyty", zb(G.FPATH, G.LAND, G.BENCH_PAD).intersection(G.PLOT).difference(G.BLD), -.045, .1)
    pl("Chodnik wzdłuż garażu", "plyty", G.WPATH.difference(G.BLD), -.03, .1)
    pl("Tarasy, gres 2 cm na wspornikach", "taras", G.TERR.difference(G.BLD), ZT, .08)
    pl("Opaska żwirowa 0,5 m", "zwir", G.opaska(), -.095)
    pl("Ścieżki żwirowe warzywnika i pas techniczny", "zwir", zb(G.VEG, G.TECH, G.VEG2).difference(G.FRUIT), -.085)
    pl("Plac zabaw, kora placowa", "koraplac", G.PLAY, -.075)
    return lawn


def ogrodzenie():
    p = [(x / MM, y / MM) for x, y in G.PLOT_PTS]
    AB, sl = [], []
    for a, c in ((p[1], p[2]), (p[2], p[3]), (p[3], p[0])):
        n = round(math.dist(a, c) / 2.5)
        q = lambda t: (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t)
        for i in range(n + 1):
            x, y = q(i / n)
            sl.append(((x - .03, y - .03, -.1), (x + .03, y + .03, 1.5)))
        for i in range(n * 50):
            AB.append(((*q(i / n / 50), -.04), (*q(i / n / 50), 1.47)))
        AB += [((*a, z), (*c, z)) for z in (.02, .42, .82, 1.22, 1.45)]
    Z.rury("ogrod", 9, "ogród", "Ogrodzenie panelowe 3D, h 1,53", "ciemny", AB, .004, 3)
    el("Ogrodzenie panelowe, słupki", "ciemny", sl)
    pl("Podmurówka oporowa", "beton", G.PLOT.difference(G.PLOT.buffer(-120, join_style=2)).difference(box(-9e4, G.YN - 300, 9e4, G.YN + 900)), -.05, .6)
    ciecia = unary_union([box(k[0], G.YN - 500, k[1], G.YN + 500) for k in (G.GATE, G.WICKET)])
    y, posts, lam = G.YN / MM, [], []
    for s in LineString([G.NW, G.NE]).difference(ciecia).geoms:
        x0, x1 = sorted((s.coords[0][0] / MM, s.coords[-1][0] / MM))
        n = max(1, round((x1 - x0) / 2.4))
        posts += [((x0 + (x1 - x0) * i / n - .15, y - .15, -.4), (x0 + (x1 - x0) * i / n + .15, y + .15, 1.38)) for i in range(n + 1)]
        lam += [((x0, y - .02, -.26 + i * .108), (x1, y + .02, -.165 + i * .108)) for i in range(15)]
    el("Ogrodzenie frontowe, słupki z bloczków", "bloczek", posts)
    el("Ogrodzenie frontowe, lamele aluminiowe", "ciemny", lam)
    for (a, c), n in ((G.GATE, "Brama wjazdowa przesuwna 4,00 m"), (G.WICKET, "Furtka 1,00 m")):
        el(n, "ciemny", [((a / MM + .02, y - .02, -.26 + i * .108), (c / MM - .02, y + .02, -.165 + i * .108)) for i in range(15)])
    KOL.append(box(-60000, -90000, 80000, 60000).difference(G.PLOT.buffer(-170, join_style=2)))


def architektura():
    for g, h, n in ((G.ZG_BINS, 1.45, "Wiata na pojemniki"), (G.ZG_WOOD, 2.2, "Drewutnia"), (G.ZG_TOOLS, 2.2, "Domek gospodarczy")):
        x0, y0, x1, y1 = b(g)
        el(n, "antracyt", [((x0, y0, -.06), (x1, y1, h - .1)), ((x0 - .04, y0 - .04, h - .1), (x1 + .06, y1 + .04, h))])
        el(n + ", dach zielony", "rozchodnik", [((x0, y0, h), (x1, y1, h + .05))])
        KOL.append(g)
    x0, y0, x1, y1 = b(G.ZG_WOOD)
    Z.rury("ogrod", 9, "ogród", "Drewno kominkowe", "drewno2", [((x1 - .2, y0 + .12 + i * .165, .1 + j * .165), (x1 + .03, y0 + .12 + i * .165, .1 + j * .165)) for i in range(13) for j in range(12)], .075, 8)
    # pergola
    X0, Y0, X1, Y1 = b(G.PERGOLA)
    z0, z1 = (v / MM for v in G.PERG_H)
    L = [((p[0] / MM - .06, p[1] / MM - .06, ZT), (p[0] / MM + .06, p[1] / MM + .06, z0)) for p in G.PERG_POSTS]
    L += [((X0, Y0, z0), (X1, Y0 + .14, z1)), ((X0, Y1 - .14, z0), (X1, Y1, z1)), ((X0, Y0 + .14, z0), (X0 + .14, Y1 - .14, z1)), ((X1 - .1, Y0 + .14, z0), (X1, Y1 - .14, z1))]
    L += [((x - .07, Y0 + .14, z0), (x + .07, Y1 - .14, z1)) for x in (2.5, 5.7)]
    el("Pergola bioklimatyczna 10,2 × 4,1 m, h 2,80", "antracyt", L)
    V, F, c, s, zc = [], [], .09 * math.cos(.66), .09 * math.sin(.66), (z0 + z1) / 2
    for y in np.arange(Y0 + .24, Y1 - .2, .2):
        for xa, xb in ((X0 + .15, 2.42), (2.58, 5.62), (5.78, X1 - .11)):
            n = len(V)
            V += [(xa, y - c, zc - s), (xb, y - c, zc - s), (xb, y + c, zc + s), (xa, y + c, zc + s), (xa, y - c, zc - s + .015), (xb, y - c, zc - s + .015), (xb, y + c, zc + s + .015), (xa, y + c, zc + s + .015)]
            F += [[n + i for i in t] for t in ((0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6))]
    Z.dodaj("ogrod", 9, "ogród", "Lamele dachu pergoli, uchylne", "antracyt2", V, F)
    KOL.extend(Point(p).buffer(80) for p in G.PERG_POSTS)
    # taras
    x0, y0, x1, y1 = b(G.TABLE)
    el("Stół tarasowy 200 × 100", "drewno", [((x0, y0, .70), (x1, y1, .74))])
    el("Stół tarasowy, nogi", "ciemny", [((x, y, ZT), (x + .07, y + .07, .70)) for x in (x0 + .08, x1 - .15) for y in (y0 + .08, y1 - .15)])
    kr, nogi = [], []
    for k in range(3):
        x = x0 + .125 + k * .65
        for y, s in ((y1 + .08, 1), (y0 - .52, -1)):
            yb = y + .41 if s > 0 else y
            kr += [((x, y, .42), (x + .45, y + .44, .46)), ((x, yb, .46), (x + .45, yb + .03, .84))]
            nogi += [((x + a, y + q, ZT), (x + a + .025, y + q + .025, .42)) for a in (.01, .41) for q in (.01, .40)]
    el("Krzesła tarasowe", "tkanina", kr)
    el("Krzesła tarasowe, nogi", "ciemny", nogi)
    for q in [G.SOFA, *G.ARMCH]:
        x0, y0, x1, y1 = b(q)
        n = "Kanapa tarasowa" if q is G.SOFA else "Fotel tarasowy"
        el(n, "drewno", [((x0, y0, .06), (x1, y1, .26))])
        op = ((x1 - .2, y0 + .03, .44), (x1 - .02, y1 - .03, .80)) if q is G.SOFA else ((x0 + .03, y1 - .18, .44), (x1 - .03, y1 - .02, .76)) if y1 > -16.6 else ((x0 + .03, y0 + .02, .44), (x1 - .03, y0 + .18, .76))
        el(n + ", siedzisko", "tkanina", [((x0 + .03, y0 + .03, .26), (x1 - .03, y1 - .03, .44)), op])
    x0, y0, x1, y1 = b(G.COFFEE)
    el("Stolik tarasowy", "drewno", [((x0, y0, .32), (x1, y1, .36)), *[((x, y, ZT), (x + .04, y + .04, .32)) for x in (x0 + .05, x1 - .09) for y in (y0 + .05, y1 - .09)]])
    for q, t in G.BAND_SEATS:
        x0, y0, x1, y1 = b(q)
        el("Krzesło na tarasiku", "tkanina", [((x0, y0, .34), (x1, y1, .42)), ((x0, y1 - .06, .42), (x1, y1, .84)), *[((x, y, ZT), (x + .03, y + .03, .34)) for x in (x0, x1 - .03) for y in (y0, y1 - .03)]])
        Z.walec("ogrod", 9, "ogród", "Stolik na tarasiku", "drewno", t[0] / MM, t[1] / MM, .45, .47, .25)
        Z.walec("ogrod", 9, "ogród", "Stolik na tarasiku, noga", "ciemny", t[0] / MM, t[1] / MM, ZT, .45, .02, n=8)
        KOL.append(q)
    x0, y0, x1, y1 = b(G.STORE)
    el("Skrzynia-siedzisko na poduchy", "drewno2", [((x0, y0, ZT), (x1, y1, .45))])
    x0, y0, x1, y1 = b(G.GRILL)
    hx0, _, hx1, _ = b(G.GRILL_HOT)
    el("Grill gazowy", "antracyt", [((hx0, y0, .05), (hx1, y1, .84))])
    el("Grill gazowy, pokrywa i półki", "stal", [((x0, y0, .84), (x1, y1, .88)), ((hx0, y0 + .04, .88), (hx1, y1, 1.16))])
    cx, cy = (v / MM for v in G.TUB_C)
    prof, n = [(1.0, ZT), (1.03, .18), (1.03, .48), (.98, .65), (.90, .68), (.82, .65), (.80, .56), (.80, .03)], 48
    V = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r, z in prof]
    m = len(prof)
    F = [t for i in range(n) for j in range(m - 1) for t in ([i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + j + 1], [i * m + j, (i + 1) % n * m + j + 1, i * m + j + 1])]
    Z.dodaj("ogrod", 9, "ogród", "Jacuzzi dmuchane Ø 2,0 m", "tkanina", V, F)
    Z.walec("ogrod", 9, "ogród", "Jacuzzi, woda", "woda", cx, cy, .54, .56, .81, n=40)
    KOL.extend([G.TUB, G.TABLE.buffer(100), G.SOFA, *G.ARMCH, G.COFFEE, G.STORE, G.GRILL])
    # plac zabaw
    x0, y0, x1, y1 = b(G.EQUIP[0][1])
    P = [((x, y, -.1), (x + .09, y + .09, 2.5)) for x in (x0, x1 - .09) for y in (y0, y1 - .09)] + [((x0, y0, 1.14), (x1, y1, 1.2))]
    for z in (1.45, 1.70, 1.92):
        P += [((x0, y0 + .02, z), (x1, y0 + .06, z + .06)), ((x0 + .02, y0, z), (x0 + .06, y1, z + .06))]
    P += [((x1 - .06, y0 + .1, .08 + k * .2), (x1 - .02, y1 - .1, .25 + k * .2)) for k in range(6)]
    el("Wieża placu zabaw ze ścianką wspinaczkową", "drewno", P)
    el("Piaskownica pod podestem", "piasek", [((x0 + .05, y0 + .05, -.08), (x1 - .05, y1 - .05, .10))])
    xm = (x0 + x1) / 2
    V = [(xm + s * q, y, z) for s in (-1, 1) for q, z in ((0, 3.05), (.78, 2.45)) for y in (y0 - .15, y1 + .15)]
    Z.dodaj("ogrod", 9, "ogród", "Daszek wieży", "zjezdzalnia", V, [[0, 1, 3], [0, 3, 2], [4, 7, 5], [4, 6, 7]])
    sx0, _, sx1, _ = b(G.EQUIP[1][1])
    pr = [(y1, 1.2), (y1 + .25, 1.12), (y1 + 1.6, .26), (y1 + 2.0, .22)]
    V, F = [], []
    for (ya, za), (yb, zb_) in zip(pr[:-1], pr[1:]):
        for q in ([(sx0, ya, za), (sx1, ya, za), (sx1, yb, zb_), (sx0, yb, zb_)], *[[(x, ya, za), (x, yb, zb_), (x, yb, zb_ + .16), (x, ya, za + .16)] for x in (sx0, sx1)]):
            F += [[len(V), len(V) + 1, len(V) + 2], [len(V), len(V) + 2, len(V) + 3]]
            V += q
    Z.dodaj("ogrod", 9, "ogród", "Zjeżdżalnia", "zjezdzalnia", V, F)
    sx, (ya, yb), h = G.SWING_X / MM, [v / MM for v in G.SWING_Y], G.SWING_H / MM
    cy = (ya + yb) / 2
    Z.rury("ogrod", 9, "ogród", "Huśtawka, belka i podpora", "drewno", [((sx, ya, h), (sx, yb + .1, h)), ((sx - .9, ya + .05, -.1), (sx, ya + .05, h)), ((sx + .9, ya + .05, -.1), (sx, ya + .05, h))], .05, 10)
    R = [(sx + .5 * math.cos(a), cy + .5 * math.sin(a), .4) for a in np.linspace(0, 2 * math.pi, 25)]
    Z.rury("ogrod", 9, "ogród", "Huśtawka, bocianie gniazdo Ø 1,0", "tkanina", list(zip(R[:-1], R[1:])) + [((sx + t, cy - math.sqrt(.25 - t * t), .39), (sx + t, cy + math.sqrt(.25 - t * t), .39)) for t in np.linspace(-.42, .42, 8)], .022, 6)
    Z.rury("ogrod", 9, "ogród", "Huśtawka, liny", "tkanina", [((sx + .5 * math.cos(t), cy + .5 * math.sin(t), .4), (sx, cy + (.45 if math.sin(t) > 0 else -.45), h)) for t in np.radians((45, 135, 225, 315))], .008, 4)
    for p in G.LOGS:
        Z.walec("ogrod", 9, "ogród", "Pień do skakania", "drewno2", p[0] / MM, p[1] / MM, -.1, .28, .17, n=16)
    KOL.extend([G.EQUIP[0][1], G.EQUIP[1][1], Point(sx * MM, cy * MM).buffer(500), *[Point(p).buffer(170) for p in G.LOGS]])
    # ławka, donice, robot, klimatyzator, słupki
    x0, y0, x1, y1 = b(G.BENCH)
    el("Ławka przy wejściu 1,6 m", "drewno", [((x0, y0 + k * .09, .37), (x1, y0 + k * .09 + .075, .41)) for k in range(5)] + [((x0, y1 - .035, .52 + k * .11), (x1, y1 - .01, .61 + k * .11)) for k in range(3)])
    el("Ławka przy wejściu, stelaż", "ciemny", [((x, y0 + .03, -.05), (x + .05, y0 + .08, .37)) for x in (x0 + .1, x1 - .15)] + [((x, y1 - .06, -.05), (x + .05, y1 - .01, .85)) for x in (x0 + .1, x1 - .15)])
    for x, y in G.POTS:
        el("Donica 50 × 50 × 60", "donica", [((x / MM - .25, y / MM - .25, ZT), (x / MM + .25, y / MM + .25, .58))])
        KOL.append(Point(x, y).buffer(260))
    x0, y0, x1, y1 = b(G.ROBOT)
    el("Stacja robota koszącego", "antracyt", [((x0 + .1, y0 + .12, -.07), (x1 - .05, y1 - .12, .18))])
    x0, y0, x1, y1 = b(G.ACZ_PAD)
    el("Płyta pod jednostki klimatyzacji", "beton", [((x0, y0, -.13), (x1, y1, .02))])
    for k, g in G.ACZ.items():
        x0, y0, x1, y1 = b(g)
        z0, z1 = (v / MM for v in G.ACZ_Z[k])
        el(f"{k} jednostka zewnętrzna klimatyzacji {G._KL['jednostki_zewn'][k]['model']}", "bialy", [((x0, y0, z0), (x1, y1, z1))])
    for k, v in G.SLUPKI.items():
        x, y = v["xy"][0] / MM, v["xy"][1] / MM
        el(f"{k} słupek ogrodowy {v['name']}: {v['sock']}" + (f", kran {v['tap']} ({v['water']})" if v["tap"] else ""), "antracyt", [((x - .06, y - .06, -.1), (x + .06, y + .06, .52))])
        KOL.append(Point(v["xy"]).buffer(80))
    KOL.extend([G.BENCH, G.ACZ_PAD, G.HEDGE_POLY])
    # warzywnik
    for r in [*G.RAISED, G.STRAW]:
        x0, y0, x1, y1 = b(r)
        h, n = (.62, "Skrzynia na truskawki") if r is G.STRAW else (.70, "Skrzynia warzywna, corten")
        el(n, "corten", [((x0, y0, -.1), (x0 + .03, y1, h)), ((x1 - .03, y0, -.1), (x1, y1, h)), ((x0 + .03, y0, -.1), (x1 - .03, y0 + .03, h)), ((x0 + .03, y1 - .03, -.1), (x1 - .03, y1, h))])
        el(n + ", ziemia", "ziemia", [((x0 + .03, y0 + .03, .1), (x1 - .03, y1 - .03, h - .08))])
        KOL.append(r)
    x0, y0, x1, y1 = b(G.GREENH)
    ym, ze, zr = (y0 + y1) / 2, 1.75, 2.45
    el("Szklarnia, cokół", "beton", [((x0, y0, -.1), (x1, y0 + .06, .12)), ((x0, y1 - .06, -.1), (x1, y1, .12)), ((x0, y0 + .06, -.1), (x0 + .06, y1 - .06, .12)), ((x1 - .06, y0 + .06, -.1), (x1, y1 - .06, .12))])
    AB = []
    for i in range(7):
        x = x0 + (x1 - x0) * i / 6
        for y in (y0, y1):
            AB += [((x, y, .1), (x, y, ze)), ((x, y, ze), (x, ym, zr))]
    AB += [((x0, y, z), (x1, y, z)) for y, z in ((y0, ze), (y1, ze), (ym, zr), (y0, .12), (y1, .12), (y0, .95), (y1, .95))]
    for x in (x0, x1):
        AB += [((x, y0 + (y1 - y0) * k / 4, .1), (x, y0 + (y1 - y0) * k / 4, ze + (zr - ze) * (1 - abs(k - 2) / 2))) for k in (1, 2, 3)] + [((x, y0, z), (x, y1, z)) for z in (ze, .95)]
    Z.rury("ogrod", 9, "ogród", "Szklarnia 3,8 × 2,5 m, rama", "ciemny", AB, .018, 4)
    V, F = [], []
    for q in ([(x0, y0, .12), (x1, y0, .12), (x1, y0, ze), (x0, y0, ze)], [(x0, y1, .12), (x1, y1, .12), (x1, y1, ze), (x0, y1, ze)], [(x0, y0, ze), (x1, y0, ze), (x1, ym, zr), (x0, ym, zr)], [(x0, y1, ze), (x1, y1, ze), (x1, ym, zr), (x0, ym, zr)],
              *[[(x, y0, .12), (x, y1, .12), (x, y1, ze), (x, ym, zr), (x, y0, ze)] for x in (x0, x1)]):
        F += [[len(V), len(V) + i, len(V) + i + 1] for i in range(1, len(q) - 1)]
        V += q
    Z.dodaj("ogrod", 9, "ogród", "Szklarnia, szkło hartowane 4 mm", "szklo", V, F)
    el("Szklarnia, grządki", "drewno2", [((x0 + .3, y - .25, -.05), (x1 - .2, y + .25, .22)) for y in (y0 + .4, y1 - .4)])
    x0, y0, x1, y1 = b(G.COMPOST)
    L = []
    for z in np.arange(0, .85, .16):
        L += [((x0, y0, z), (x1, y0 + .025, z + .12)), ((x0, y1 - .025, z), (x1, y1, z + .12)), ((x0, y0 + .025, z), (x0 + .025, y1 - .025, z + .12)), ((x1 - .025, y0 + .025, z), (x1, y1 - .025, z + .12)), ((x0 + .025, ym := (y0 + y1) / 2, z), (x1 - .025, ym + .025, z + .12))]
    el("Kompostownik 2-komorowy", "drewno2", L)
    el("Kompost", "ziemia", [((x0 + .05, y0 + .05, -.05), (x1 - .05, y1 - .05, .6))])
    KOL.extend([G.GREENH, G.COMPOST])


def elewacja():
    """Lamele elewacji parteru i szczytu płd. jak w e6_viz.house; nie ma ich w IFC. Rąbki dachu."""
    la = []
    sl = [v[0] / MM for v in G.SIDELIGHT]
    Yw, Yk, Ys, Xe = G.Y_WN / MM, G.Y_JS / MM, G.Y_S2 / MM, G.X_E2 / MM
    for x0, x1, y, d in ((8.10, 10.10, Yw, 1), (11.27, 12.62, Yw, 1), (4.38, 5.80, Yk, -1), (12.90, 14.24, Ys, -1), (16.2, 16.9, Ys, -1)):
        for x in np.arange(x0, x1, .085):
            if not (y == Yw and sl[0] - .06 < x < sl[1] + .01):
                la.append(((x, min(y, y + d * .04), 0), (x + .05, max(y, y + d * .04), 2.30)))
    for y0, y1 in ((-8.31, -5.69), (-11.82, -9.19)):
        for y in np.arange(y0, y1, .085):
            if not any(o[1][0] / MM > 17 and o[2][1] / MM - .06 < y < o[1][1] / MM + .06 or o[1][0] / MM > 17 and o[1][1] / MM - .06 < y < o[2][1] / MM + .06 for o in G.OPENINGS):
                la.append(((Xe, y, 0), (Xe + .04, y + .05, 2.30)))
    wy = -17.68
    for x in np.arange(12.95, 16.72, .085):
        la.append(((x, wy - .04, 3.58), (x + .05, wy, 6.88 - .577 * abs(x + .025 - 13.42) - .72)))
    Z.skrzynki("sciany", 0, "elewacja", "Lamele drewniane elewacji (układ jak w wizualizacjach E6)", "lamele", la)
    kal, r = -8.48, []
    zn = lambda y: 7.20 - .577 * abs(y - kal)
    zw = lambda x: 6.90 - .577 * abs(x - 13.45)
    for x in np.arange(2.55, 17.9, .55):
        r.append(((x, -3.50, zn(-3.50)), (x, kal, zn(kal))))
        ys = -13.47
        if x > 8.95:                                           # od połaci skrzydła płd. rąbek kończy się w koszu
            ys = kal - (7.20 - zw(x)) / .577
        r.append(((x, kal, zn(kal)), (x, ys, zn(ys))))
    for y in np.arange(-17.45, -9.1, .55):
        for s in (-1, 1):
            xk = 13.45 + s * 4.46
            if y > -13.5:                                      # kosz: tam, gdzie połać skrzydła schodzi pod dach główny
                xk = 13.45 + s * max(0, min(4.46, (6.90 - zn(y)) / .577))
            r.append(((13.45, y, zw(13.45)), (xk, y, zw(xk))))
    Z.rury("dach", 2, "dach", "Rąbki blachy", "blacha", [q for q in r if math.dist(*q) > .1], .014, 4)


def instalacje():
    m = lambda p, z: [[x / MM, y / MM, z] for x, y in p]
    I = []
    d = lambda w, t, n, sr, *P: I.extend(dict(w=w, t=t, n=n, d=sr, p=p) for p in P)
    for p in G.BRINE:
        d("pc", "solanka", "Solanka PE 40, gł. 1,2–1,4 m", .05, m(p, -1.3))
    for k, q in G.PROBES.items():
        x, y = q[0] / MM, q[1] / MM
        d("pc", "sonda", f"{k} sonda gruntowa 100 m (pokazane 12 m)", .14, [[x, y, -1.3], [x, y, -13.3]])
    for p in [G.RAIN_A, G.RAIN_B, *G.RAIN_BR]:
        d("deszcz", "deszcz", "Kanalizacja deszczowa Ø110", .11, m(p, -.8))
    d("deszcz", "deszcz", "Przelew ZD do drenażu RZ", .11, m(G.RAIN_OVER, -1.0))
    for k, q in G.RS_PTS.items():
        x, y = q[0] / MM, q[1] / MM
        d("deszcz", "deszcz", f"{k} rura spustowa", .09, [[x, y, -.8], [x, y, 3.3]])
    for p in G.GARDEN_LINES:
        d("naw", "woda", "Linia ogrodowa z wodociągu PE 32, gł. ok. 0,8 m", .032, m(p, -.8))
    for p in G.WELL_LINES:
        d("naw", "woda", "Woda ze studni: zbiornik deszczówki i kran przy szklarni", .032, m(p, -.8))
    Z.walec("naw", 9, "ogród", "ST studnia, pompa głębinowa (pokazane 12 m)", "niebieski", G.ST[0] / MM, G.ST[1] / MM, -12, -.08, .08)
    d("kan", "kan", "Przykanalik Ø160 do zbiornika szczelnego", .16, [[x / MM, y / MM, -1.05 - .02 * i] for i, (x, y) in enumerate(G.SEWER)])
    for k, L in N.mains().items():
        for p in L:
            d("naw", k, f"{k} rura PE nawadniania, gł. 0,3 m", .032, m(p, -.3 - .012 * int(k[1])))
    for r in N.kroplowanie():
        for l in r["linie"] + r["slepe"]:
            d("naw", r["sec"], f"{r['sec']} linia kroplująca 16 mm na ziemi", .016, m(list(l.coords), -.02))
    for k, p in G.CABLES.items():
        d("elogr", "230", f"{k} trasa kablowa w rurze DVK, gł. 0,7–0,8 m", .05, m(p, -.72))
    # bryły pod ziemią
    x, y = (v / MM for v in G.ZD_C)
    Z.walec("deszcz", 9, "ogród", "ZD zbiornik deszczówki 5 m³ (Ø 2,2 m)", "zbiornik", x, y, -2.6, -1.0, 1.1, n=36)
    Z.walec("deszcz", 9, "ogród", "ZD komin z włazem", "zbiornik", x, y, -1.0, -.1, .3)
    Z.walec("ogrod", 9, "ogród", "Właz zbiornika deszczówki", "ciemny", x, y, -.1, -.07, .3)
    x0, y0, x1, y1 = b(G.CRATES)
    Z.skrzynki("deszcz", 9, "ogród", "RZ płaski drenaż rozsączający 5,2 × 2,0 m, dno P152,81", "drenaz", [((x0, y0, -1.19), (x1, y1, -.89))])
    x0, y0, x1, y1 = b(G.SZ_TANK)
    Z.skrzynki("kan", 9, "ogród", "Zbiornik szczelny na ścieki", "szambo", [((x0, y0, -2.9), (x1, y1, -1.0))])
    Z.walec("ogrod", 9, "ogród", "Właz zbiornika szczelnego", "ciemny", (x0 + x1) / 2, (y0 + y1) / 2, -.1, -.066, .3)
    Z.skrzynki("naw", 9, "ogród", "NAW komora zaworów i filtrów, 6 sekcji", "niebieski", [((G.NAW[0] / MM - .4, G.NAW[1] / MM - .6, -.9), (G.NAW[0] / MM + .4, G.NAW[1] / MM + .6, -.08))])
    zr = [dict(x=h["xy"][0] / MM, y=h["xy"][1] / MM, a=h["face"], l=h["arc"], r=h["R"], s=h["sec"], n=f"{h['id']} zraszacz {h['model']}, łuk {h['arc']}°, R {h['R']} m, {h['q']:.2f} m³/h".replace(".", ",")) for h in N.build()]
    osw = [dict(id=l["id"], g=l["grp"], x=l["xy"][0] / MM, y=l["xy"][1] / MM, z=max(l["h"], 60) / MM - .07, lm=l["lm"], beam=l["beam"], az=l["az"], el=l["el"], n=f"{l['id']} {l['kind']}: {l['note']}") for l in O.PTS]
    lin = [dict(id=q[0], n=q[5], z=q[2] / MM, lm=q[3], p=[[[x / MM, y / MM] for x, y in s] for s in q[1]]) for q in O.LINES]
    pt = [dict(id=q[0], x=q[1][0] / MM, y=q[1][1] / MM, z={"GN-W1": .4, "GN-W2": .4, "GN-K1": .45, "GN-K2": .45, "GN-T": 1.1, "W19": 2.5}.get(q[0], .1), n=q[2]) for q in G.EPTS]
    for l in O.PTS:                                            # korpusy opraw
        x, y, h = l["xy"][0] / MM, l["xy"][1] / MM, l["h"] / MM
        if l["grp"] in ("OG1", "OG5", "OG6"):
            Z.walec("ogrod", 9, "ogród", f"{l['id']} {l['kind']}", "ciemny", x, y, -.08, h - .08, .014, n=8)
            Z.walec("ogrod", 9, "ogród", f"{l['id']} {l['kind']}", "ciemny", x, y, h - .06, h - .04, .075, n=20)
        elif l["grp"] in ("OG2", "OG3"):
            Z.walec("ogrod", 9, "ogród", f"{l['id']} {l['kind']}", "ciemny", x, y, -.08, .06, .035, n=10)
        elif l["grp"] in ("EL", "ELW"):
            Z.walec("ogrod", 9, "elewacja", f"{l['id']} {l['kind']}", "ciemny", x + (.07 if x > 18 else 0), y - (0 if x > 18 else .07), h - .08, h + .08, .04, n=16)
    return I, zr, osw, lin, pt


if __name__ == "__main__":
    LAWN = teren()
    ogrodzenie()
    architektura(), elewacja()
    I, zr, osw, lin, pt = instalacje()
    kody = sorted({c for c, _, _ in G.plantings()})
    ros = {c: [] for c in kody}
    for c, p, bed in G.plantings():
        if c == "Z1":
            continue
        z = .54 if bed == "TRUS" else -.07
        ros[c].append([round(p[0] / MM, 3), round(p[1] / MM, 3), z])
    for x, y in G.POTS:
        ros["K4"].append([x / MM, y / MM, .52])
        ros["L1"] += [[x / MM + dx, y / MM + dy, .52] for dx in (-.16, .16) for dy in (-.16, .16)]
    KOL.extend(Point(p).buffer(130) for c, p, _ in G.TREES)
    # poza planem nasadzeń: [x, y, z, obrót, skala wzdłuż]; żywopłot jak w e6_viz.hedge, warzywa poglądowe, pas drzew na horyzoncie bez udawania zabudowy sąsiadów
    los, dod = random.Random(8), dict(ZM=[[p[0] / MM, p[1] / MM, -.07] for c, p, _ in G.plantings() if c == "Z1"], ZS=[], ZK=[], W0=[], W1=[], W2=[], W3=[], FL=[], FI=[], FK=[])
    A, B_, C = [np.array(q) / MM for q in G.HEDGES["Ż1"].coords]
    w = RO.size("Z1", 10)[1]
    for p, q, ext in ((A, B_, w / 2), (B_, C, 0)):
        d = (q - p) / np.linalg.norm(q - p)
        q = q + d * ext
        n = round(np.linalg.norm(q - p) / .5)
        for i in range(n):
            m = p + (q - p) * (i + .5) / n
            dod["ZS"].append([*m, -.07, math.atan2(d[1], d[0]) + (math.pi if los.random() < .5 else 0), np.linalg.norm(q - p) / n / .5])
    dod["ZK"] = [[*p, -.07, math.atan2(*(p - B_)[::-1])] for p in (A, C)]
    for k, r in enumerate(G.RAISED):                                            # rzędy co 30 cm: sałata i marchew, kapusta, sałata i kapusta
        x0, y0, x1, y1 = b(r)
        for i, y in enumerate(np.arange(y0 + .2, y1 - .12, .3)):
            g = (("W0", "W1"), ("W3", "W3"), ("W1", "W0"))[k][i % 2]
            for x in np.arange(x0 + (.24 if g == "W3" else .17), x1 - .12, .42 if g == "W3" else .28 if g == "W0" else .12):
                dod[g].append([x + los.uniform(-.02, .02), y + los.uniform(-.02, .02), .62, los.uniform(0, 6.28)])
    mm = lambda g: [round(v, 1) for v in g.bounds]
    fr = LineString([G.NW, G.NE]).difference(unary_union([box(k[0], G.YN - 500, k[1], G.YN + 500) for k in (G.GATE, G.WICKET)]))
    x0, y0, x1, y1 = G.SZ_TANK.bounds
    bryly = dict(front_y=G.YN, front=[sorted((s.coords[0][0], s.coords[-1][0])) for s in fr.geoms], brama=G.GATE, furtka=G.WICKET, pojemniki=mm(G.ZG_BINS), drewutnia=mm(G.ZG_WOOD), domek=mm(G.ZG_TOOLS), wieza=mm(G.EQUIP[0][1]), zjezdzalnia=mm(G.EQUIP[1][1]),
                 hustawka=[G.SWING_X, *G.SWING_Y, G.SWING_H], pnie=G.LOGS, skrzynie=[mm(r) for r in G.RAISED], truskawki=mm(G.STRAW), kompostownik=mm(G.COMPOST), szklarnia=mm(G.GREENH), lawka=mm(G.BENCH), robot=mm(G.ROBOT), ac_plyta=mm(G.ACZ_PAD),
                 ac={k: dict(b=mm(g), z=G.ACZ_Z[k], n=f"{k} jednostka zewnętrzna klimatyzacji {G._KL['jednostki_zewn'][k]['model']}") for k, g in G.ACZ.items()},
                 slupki={k: dict(xy=v["xy"], kran=bool(v["tap"]), n=f"{k} słupek ogrodowy {v['name']}: {v['sock']}" + (f", kran {v['tap']} ({v['water']})" if v["tap"] else "")) for k, v in G.SLUPKI.items()},
                 wlazy=[[*G.ZD_C, "Właz zbiornika deszczówki"], [(x0 + x1) / 2, (y0 + y1) / 2, "Właz zbiornika szczelnego"], [*G.ST, "Właz studni"]])
    x0, y0, x1, y1 = b(G.GREENH)
    dod["W2"] = [[x, y, .22, los.uniform(0, 6.28)] for y in (y0 + .4, y1 - .4) for x in np.arange(x0 + .55, x1 - .3, .5)]
    for _ in range(330):
        a = los.uniform(0, 2 * math.pi)
        r = los.uniform(104, 122) + 14 * math.sin(3 * a)
        dod["FK"].append([8.5 + r * math.cos(a), -12 + r * math.sin(a), -1.0, los.uniform(0, 6.28), los.uniform(.7, 1.3)])
    for k in range(480):
        a = los.uniform(0, 2 * math.pi)
        r = los.uniform(112, 150) + 14 * math.sin(3 * a)
        dod["FI" if k % 3 == 0 else "FL"].append([8.5 + r * math.cos(a), -12 + r * math.sin(a), -.9, los.uniform(0, 6.28), los.uniform(.75, 1.5)])
    Z.zapisz(rury=I, zraszacze=zr, oprawy=osw, linie=lin, punkty=pt, rosliny=ros, bryly=bryly,
             dodatki={k: [[round(float(t), 3) for t in p] for p in L] for k, L in dod.items()}, wym={"ZS": RO.size("Z1", 10), "ZK": RO.size("Z1", 10), "ZM": RO.size("Z1", 0)},
             gat={c: dict(lac=G.PLANTS[c][0], pl=G.PLANTS[c][1], w=G.PLANTS[c][2], rgb=G.PLANTS[c][-1], wzrost={y: RO.size(c, y) for y in RO.YEARS}) for c in kody},
             trawnik=[[[round(x / MM, 2), round(y / MM, 2)] for x, y in r.coords] for P in getattr(LAWN, 'geoms', [LAWN]) for r in [P.exterior, *P.interiors]],
             zwir=[[[round(x / MM, 2), round(y / MM, 2)] for x, y in r.coords] for P in getattr(G.opaska(), 'geoms', [G.opaska()]) for r in [P.exterior, *P.interiors]],
             zywoplot=[[x / MM, y / MM] for x, y in G.HEDGES["Ż1"].coords], sceny=[[s[0], s[2]] for s in O.SCENES],
             kolizje=[[[round(x / MM, 3), round(y / MM, 3)] for x, y in r.coords] for g in KOL for P in getattr(g, "geoms", [g]) for r in [P.exterior]][1:],
             dzialka=[[x / MM, y / MM] for x, y in G.PLOT.buffer(-170, join_style=2).exterior.coords],
             taras=[[[x / MM, y / MM] for x, y in P.exterior.coords] for P in getattr(G.TERR.difference(G.BLD), "geoms", [G.TERR.difference(G.BLD)])],
             warzywa=[b(r) for r in G.RAISED], truskawki=b(G.STRAW), szklarnia=b(G.GREENH))
