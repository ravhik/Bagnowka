# -*- coding: utf-8 -*-
"""Zawartość szuflad pokazywana w stanie otwartym (rendery, rysunek wnętrz szafek). Układ: środek szerokości x = 0, front y = 0, tył y = gł., dno z = 0."""
import math
import random

from shapely.geometry import Point, box

from .ksztalt import obroc, pudlo, rura, toczony, walec, wyciag


def _przegrody(w, d, h, podz, mat="DAB_LITY"):
    """Rama z przegrodami: podz — lista udziałów szerokości."""
    g = box(-w / 2, 0, w / 2, d)
    x, kom = -w / 2 + 8, []
    s = (w - 8 - 8 * len(podz)) / sum(podz)
    for p in podz:
        kom.append((x, 8, x + p * s, d - 8))
        x += p * s + 8
    for a in kom:
        g = g.difference(box(*a))
    return [wyciag(g, 0, h, mat, nazwa="organizer"), pudlo(-w / 2 + 2, w / 2 - 2, 2, d - 2, 0, 4, mat, nazwa="organizer")], kom


def _sztuciec(x, y, dl, rodz):
    c = [rura([(x, y, 12), (x, y + dl * .62, 10)], 3.5, "STAL", n=8, nazwa="sztuciec")]
    k = {"lyzka": 19, "widelec": 12, "noz": 9, "lyzeczka": 13}[rodz]
    return c + [toczony(x, y + dl * .62 + k, [(.1, 8), (k, 10), (k * .9, 13), (.1, 14)], "STAL", n=14, nazwa="sztuciec")]


def garnek(x, y, r, h, pokr=True):
    c = [toczony(x, y, [(r - 6, 0), (r, 6), (r, h), (r - 3, h), (r - 4, 8), (.1, 8)], "STAL", n=40, nazwa="garnek")]
    if pokr:
        c += [toczony(x, y, [(r + 1, h), (r + 1, h + 4), (r * .5, h + 16), (.1, h + 18)], "STAL", n=40, nazwa="pokrywka"), walec(x, y, h + 16, h + 34, 13, "CZARNY", faza=3, nazwa="uchwyt")]
    for s in (-1, 1):
        c.append(rura([(x + s * r, y - 28, h - 24), (x + s * (r + 26), y - 22, h - 20), (x + s * (r + 26), y + 22, h - 20), (x + s * r, y + 28, h - 24)], 5, "STAL", gladz=4, nazwa="uchwyt"))
    return c


def patelnia(x, y, r, z=0):
    return [toczony(x, y, [(r * .78, z), (r, z + 42), (r - 3, z + 42), (r * .76, z + 4), (.1, z + 4)], "CZARNY", n=40, nazwa="patelnia"), pudlo(x - 11, x + 11, y + r - 4, y + r + 130, z + 32, z + 46, "CZARNY", r=5, nazwa="rączka")]


def talerz(x, y, r, n, z0=0, gr=7):
    return [toczony(x, y, [(r * .55, z0 + i * gr), (r, z0 + i * gr + 15), (r - 2, z0 + i * gr + 17), (r * .55, z0 + i * gr + 4), (.1, z0 + i * gr + 4)], "CERAM", n=40, nazwa="talerz") for i in range(n)]


def miska(x, y, r, h, z=0, mat="CERAM"):
    return toczony(x, y, [(r * .42, z), (r * .8, z + h * .4), (r, z + h), (r - 4, z + h), (r * .76, z + h * .42), (r * .36, z + 5), (.1, z + 5)], mat, n=40, nazwa="miska")


def szklanka(x, y, r=36, h=110, z=0):
    return toczony(x, y, [(r * .84, z), (r, z + h), (r - 2, z + h), (r * .8, z + 8), (.1, z + 8)], "SZKLO", n=24, nazwa="szklanka")


def pojemnik(x0, y0, x1, y1, h, pokr="BIEL", tresc=None):
    c = [wyciag(box(x0, y0, x1, y1).difference(box(x0 + 3, y0 + 3, x1 - 3, y1 - 3)), 0, h, "SZKLO", nazwa="pojemnik"), pudlo(x0 - 1, x1 + 1, y0 - 1, y1 + 1, h, h + 14, pokr, r=4, nazwa="pokrywka")]
    if tresc:
        c.append(pudlo(x0 + 4, x1 - 4, y0 + 4, y1 - 4, 2, h * .7, tresc, nazwa="zawartość"))
    return c


def wklad(rodz, w, d, h):
    """Wkład szuflady o świetle w × d i wysokości użytkowej h."""
    rnd = random.Random(int(w) + len(rodz))
    L = -w / 2
    if rodz == "sztucce":
        o, kom = _przegrody(w, d, min(52, h), [1, 1, 1, .8, 1.5] if w < 650 else [1, 1, 1, .8, 1.6, 1.6])
        for (x0, y0, x1, y1), r in zip(kom, ("widelec", "noz", "lyzka", "lyzeczka")):
            n = max(2, int((x1 - x0) / 34))
            for i in range(n):
                o += _sztuciec(x0 + (i + .5) * (x1 - x0) / n, y0 + 120, 205 if r != "lyzeczka" else 150, r)
        for x0, y0, x1, y1 in kom[4:]:
            for i in range(3):
                y = y0 + 60 + i * 95
                o += [pudlo(x0 + 14, x0 + 100, y, y + 24, 8, 26, "DAB_LITY", r=6, nazwa="rączka noża"), pudlo(x0 + 100, min(x1 - 8, x0 + 100 + 150), y + 3, y + 21, 15, 18, "STAL", nazwa="ostrze")]
        return o
    if rodz == "garnki":
        if w < 650:
            return garnek(L + 128, 118, 92, min(150, h - 40)) + garnek(L + 382, 122, 96, min(120, h - 40)) + garnek(L + 122, 348, 84, min(110, h - 40)) + garnek(L + 378, 352, 78, min(95, h - 40))
        return garnek(L + 150, 150, 125, 140) + garnek(L + 430, 150, 110, 110)
    if rodz == "patelnie":
        o = [pudlo(L + 4 + i * 92, L + 8 + i * 92, 10, d - 10, 0, min(140, h - 10), "DAB_LITY", nazwa="przegroda") for i in range(1, int(w / 92))]
        for i in range(int(w / 92)):
            r = 118 - 8 * (i % 3)
            g = obroc(patelnia(0, 0, r), "y", 90, (0, 0, 0))
            o += [c.T(None, (L + 22 + i * 92, 150, r + 4)) for c in g]
        return o
    if rodz == "przyprawy":
        o, kom = _przegrody(w, d, min(44, h), [1.5, 1])
        x0, y0, x1, y1 = kom[0]
        n = int((x1 - x0) / 52)
        for j in range(4):
            for i in range(n):
                x, y = x0 + 26 + i * 52, y0 + 8 + j * 108
                kol = ("OGIEN2", "LISC", "KORA", "DAB_LITY")[(i + j) % 4]
                o += [rura([(x, y + 4, 25), (x, y + 72, 25)], 20, "SZKLO", n=14, nazwa="słoik"), rura([(x, y + 8, 24), (x, y + 60, 24)], 17, kol if kol != "OGIEN2" else "T3", n=12, nazwa="przyprawa"), rura([(x, y + 72, 25), (x, y + 92, 25)], 21, "CZARNY", n=14, nazwa="nakrętka")]
        x0, y0, x1, y1 = kom[1]
        for i in range(3):
            x = x0 + 30 + i * 58
            if x < x1 - 20:
                o += [rura([(x, y0 + 20, 22), (x, y0 + 290, 22)], 7, "DAB_LITY", nazwa="łyżka drewniana"), toczony(x, y0 + 320, [(.1, 12), (26, 18), (22, 28), (.1, 30)], "DAB_LITY", n=16, nazwa="łyżka drewniana")]
        return o
    if rodz == "talerze":
        o = [walec(x, y, 0, 150, 7, "DAB_LITY", nazwa="kołek") for x in (L + 30, L + 300, L + 330, L + 590) for y in (40, 310)]
        return o + talerz(L + 160, 175, 128, 10) + talerz(L + 415, 160, 110, 12) + [miska(L + w - 92, 110, 80, 60, i * 14) for i in range(5)] + talerz(L + w - 100, 335, 92, 8)
    if rodz == "miski":
        o = []
        x = L + 120
        while x < w / 2 - 70:
            o += [miska(x, 130, 108, 92, i * 22) for i in range(4)] + [miska(x, 350, 92, 74, i * 20, "STAL" if x < 0 else "CERAM") for i in range(3)]
            x += 235
        return o
    if rodz == "szklanki":
        return [szklanka(L + 48 + i * 84, 50 + j * 84, 36, 110 + 25 * (j > 2)) for i in range(int((w - 20) / 84)) for j in range(int((d - 20) / 84))]
    if rodz == "pojemniki":
        o, n = [], max(3, int(w / 150))
        s = (w - 10) / n
        for i in range(n):
            for j in range(2):
                o += pojemnik(L + 5 + i * s + 4, 10 + j * 225, L + 5 + (i + 1) * s - 4, 225 + j * 225, min(170, h - 30) * (1 if j else .85), "BIEL", ("DAB_LITY", "CERAM", "KORA", "T3")[(i + j * 2) % 4])
        return o
    if rodz == "pudelka":
        o, n = [], max(2, int(w / 190))
        s = (w - 10) / n
        for i in range(n):
            for j in range(2):
                a = box(L + 5 + i * s + 4, 10 + j * 225, L + 5 + (i + 1) * s - 4, 222 + j * 225)
                o += [wyciag(a.difference(a.buffer(-6)), 0, min(95, h - 10), "DAB_LITY", nazwa="pudełko"), wyciag(a.buffer(-4), 0, 6, "DAB_LITY", nazwa="dno")]
                for k in range(rnd.randint(1, 3)):
                    x, y = a.centroid.x - 40 + k * 42, a.centroid.y
                    o.append(pudlo(x - 18, x + 18, y - 55, y + 55, 8, 60 + 18 * k, ("BIEL", "T3", "T2")[k], r=6, nazwa="zawartość"))
        return o
    if rodz == "blachy":
        return [wyciag(box(-w / 2 + 12, 20, w / 2 - 12, d - 30).difference(box(-w / 2 + 18, 26, w / 2 - 18, d - 36)), 4 + i * 26, 26 + i * 26, "GRAFIT", nazwa="blacha") for i in range(4)] + [pudlo(-w / 2 + 12, w / 2 - 12, 20, d - 30, 82, 85, "GRAFIT", nazwa="blacha")]
    if rodz == "naczynia":
        o = []
        for i, (x, y, a, b) in enumerate(((L + 150, 120, 125, 85), (L + w - 160, 130, 135, 95), (L + 160, 340, 130, 80), (L + w - 160, 345, 120, 80))):
            g = box(x - a, y - b, x + a, y + b).buffer(-20).buffer(20)
            o += [wyciag(g.difference(g.buffer(-7)), 4, 70 + 10 * (i % 2), "CERAM" if i % 2 else "SZKLO", nazwa="naczynie"), wyciag(g, 0, 6, "CERAM" if i % 2 else "SZKLO", nazwa="naczynie")]
        return o
    return []
