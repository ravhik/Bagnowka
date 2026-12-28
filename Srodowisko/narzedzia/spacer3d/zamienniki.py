# -*- coding: utf-8 -*-
"""Elementy, które w IFC są jednym prostopadłościanem w kolorze zastępczym: uproszczone bryły w tym samym gabarycie (lo…hi z IFC, bez zmiany położenia)."""
import numpy as np


def _bryla(Z, w, pok, n, m, dol, gora, z0, z1):
    """Ostrosłup ścięty: prostokąty (x0, y0, x1, y1) na wysokości z0 i z1."""
    r = lambda q, z: [(q[0], q[1], z), (q[2], q[1], z), (q[2], q[3], z), (q[0], q[3], z)]
    Z.dodaj(w, 0, pok, n, m, r(dol, z0) + r(gora, z1), [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])


def _kolo(Z, pok, n, m, c, r, sz, os_=0, k=28):
    """Walec poziomy o osi x (0) lub y (1)."""
    a, V, F = np.linspace(0, 2 * np.pi, k, endpoint=False), [], []
    for s in (-sz / 2, sz / 2):
        for t in a:
            p = [s, r * np.cos(t), r * np.sin(t)] if os_ == 0 else [r * np.cos(t), s, r * np.sin(t)]
            V.append([c[i] + p[i] for i in range(3)])
    V += [[c[0] + (s if os_ == 0 else 0), c[1] + (s if os_ else 0), c[2]] for s in (-sz / 2, sz / 2)]
    for i in range(k):
        j = (i + 1) % k
        F += [(i, j, k + j), (i, k + j, k + i), (2 * k, j, i), (2 * k + 1, k + i, k + j)]
    Z.dodaj("wyposazenie", 0, pok, n, m, V, F)


def zamien(Z, r):
    """True, gdy element narysowano zamiennikiem."""
    n, pok = r["name"], r["cont"]
    (x0, y0, z0), (x1, y1, z1) = r["v"].min(0), r["v"].max(0)
    kod, xm, ym = n.split()[0], (x0 + x1) / 2, (y0 + y1) / 2
    s = lambda m, *L: Z.skrzynki("wyposazenie", 0, pok, n, m, L)
    b = lambda m, d, g, a, c: _bryla(Z, "wyposazenie", pok, n, m, d, g, a, c)
    if kod in ("L04", "W02"):                             # miska podwieszana; ściana od wsch. (L04) lub zach. (W02)
        e = kod == "L04"
        q = lambda a, c, i=0: (x1 - c, y0 + i, x1 - a, y1 - i) if e else (x0 + a, y0 + i, x0 + c, y1 - i)
        b("#f4f4f0", q(0, .36, .06), q(0, .46, .01), .12, .30)
        b("#f4f4f0", q(0, .46, .01), q(0, .49, .005), .30, .39)
        cx = x1 - .30 if e else x0 + .30
        Z.walec("wyposazenie", 0, pok, n, "#f7f7f4", cx, ym, .385, .42, (y1 - y0) / 2, n=36)
        s("#f7f7f4", (q(0, .30)[0:2] + (.39,), q(0, .30)[2:] + (.42,)))
    elif kod == "L02":                                    # kabina: brodzik w posadzce, szkło od pokoju, deszczownica
        s("#c9c4ba", ((x0, y0, .002), (x1, y1, .012)))
        Z.skrzynki("wyposazenie", 0, pok, n, "szklo", [((x0, y1 - .008, .01), (x1, y1, z1))])
        s("#b9bcbe", ((x0, y1 - .02, z1), (x1, y1 + .01, z1 + .025)), ((x0 + .62, y1 - .012, .02), (x0 + .635, y1 + .006, z1)), ((x1 - .42, ym - .012, 2.2), (x1, ym + .012, 2.22)), ((x1 - .55, ym - .14, 2.18), (x1 - .27, ym + .14, 2.2)))
    elif kod in ("L03", "W01"):
        s("#d9d3c8", ((x0, y0, 0), (x1, y1, 1.21)))       # przedścianka okładana jak posadzka
        Z.dodaj("wyposazenie", 0, pok, n, "#d9d3c8", r["v"], r["f"])
    elif kod == "L05":
        s("#c39c6e", ((x0, y0, 1.62), (x0 + .02, y1, 1.70)))
        s("#b9bcbe", *[((x0 + .02, y0 + .05 + i * .085, 1.63), (x0 + .06, y0 + .065 + i * .085, 1.65)) for i in range(4)])
    elif kod == "O02":                                    # fotel przodem do biurka (płn.)
        s("#3a3c3f", ((x0 + .1, y0 + .12, .44), (x1 - .1, y1 - .08, .52)), ((x0 + .13, y0 + .08, .56), (x1 - .13, y0 + .13, 1.08)), ((x0 + .2, y0 + .06, 1.12), (x1 - .2, y0 + .11, 1.27)))
        s("#26282a", ((x0 + .06, y0 + .2, .66), (x0 + .13, y1 - .2, .69)), ((x1 - .13, y0 + .2, .66), (x1 - .06, y1 - .2, .69)), ((xm - .03, ym - .03, .08), (xm + .03, ym + .03, .44)), ((x0 + .04, ym - .03, .05), (x1 - .04, ym + .03, .09)), ((xm - .03, y0 + .04, .05), (xm + .03, y1 - .04, .09)), ((xm - .03, y0 + .1, .5), (xm + .03, y0 + .13, 1.2)))
    elif kod == "O03":                                    # kanapa tyłem do ściany płd.
        s("#8f8d86", ((x0, y0, .08), (x1, y1, .26)), ((x0, y0, .26), (x0 + .16, y1, .60)), ((x1 - .16, y0, .26), (x1, y1, .60)), ((x0 + .16, y0, .26), (x1 - .16, y0 + .22, z1)))
        d = (x1 - x0 - .34) / 3
        s("#a19f97", *[((x0 + .17 + i * d + .005, y0 + .22, .26), (x0 + .17 + (i + 1) * d - .005, y1 - .01, .45)) for i in range(3)])
        s("#c7b79a", ((x0 + .22, y0 + .22, .45), (x0 + .66, y0 + .36, .83)))
    elif kod == "O08":
        Z.walec("wyposazenie", 0, pok, n, "#d8cdb8", xm, ym, z1 - .03, z1, .2)
        Z.walec("wyposazenie", 0, pok, n, "#262626", xm, ym, .015, z1 - .03, .02, n=10)
        Z.walec("wyposazenie", 0, pok, n, "#262626", xm, ym, 0, .015, .15)
    elif kod in ("O09", "B08"):
        s("#d9d1c1", ((x0, y0, .001), (x1, y1, .012)))
    elif kod == "O01":
        s("#d3b48a", ((x0, y0, .72), (x1, y1, .75)))
        s("#262626", *[((x, ym - .04, .03), (x + .07, ym + .04, .72)) for x in (x0 + .25, x1 - .32)], *[((x, y0 + .06, 0), (x + .07, y1 - .06, .03)) for x in (x0 + .25, x1 - .32)])
        s("#0a0b0d", ((xm - .36, y1 - .2, .88), (xm + .36, y1 - .17, 1.3)), ((xm - .03, y1 - .17, .75), (xm + .03, y1 - .14, 1.05)), ((xm - .12, y1 - .26, .75), (xm + .12, y1 - .08, .762)))
    elif kod == "B05":
        s("#0a0b0d", ((x0, y0, 1.24), (x1, y1, z1)))
        s("#262626", ((x0, ym - .55, .78), (x0 + .09, ym + .55, .85)))
    elif kod == "BESS":
        s("#eceae5", ((x0, y0, .06), (x1, y1, z1)))
        s("#55575a", *[((x0 - .002, y0 - .002, .06 + i * .233), (x1 + .002, y1 + .002, .066 + i * .233)) for i in range(1, 6)], ((x0, y0, 0), (x1, y1, .06)))
    elif kod in ("AUTO-A", "AUTO-B"):                     # przód do bramy (płn.); szerokość bez lusterek
        van, L = kod == "AUTO-A", y1 - y0
        k = "#8d959b" if van else "#7b1f22"
        a, c = x0 + .11, x1 - .11
        y = lambda f: y1 - f * L                          # f = 0 przód
        zb, zd = (.98, z1 - .04) if van else (.90, z1)
        b(k, (a, y(1), c, y(0)), (a + .03, y(.99), c - .03, y(.015)), .24, .62)
        b(k, (a + .03, y(.99), c - .03, y(.015)), (a + .06, y(.985 if van else .97), c - .06, y(.20 if van else .24)), .62, zb)
        f0, f1, f2, f3 = (.21, .97, .36, .90) if van else (.26, .86, .42, .74)
        b("#15191c", (a + .07, y(f1), c - .07, y(f0)), (a + .22, y(f3), c - .22, y(f2)), zb, zd - .03)
        b(k, (a + .205, y(f3 + .005), c - .205, y(f2 - .005)), (a + .24, y(f3 - .01), c - .24, y(f2 + .02)), zd - .035, zd)
        if van:
            s("#262626", *[((x, y(.86), zd), (x + .03, y(.42), zd + .04)) for x in (a + .27, c - .30)])
        for f in (.19, .80):
            for x in (a + .08, c - .08):
                _kolo(Z, pok, n, "#1c1d1f", (x, y(f), .31), .31, .2)
                _kolo(Z, pok, n, "#a9adb0", (x, y(f), .31), .2, .215)
        s("#f2f1ea", *[((x, y(.04), .56), (x + .32, y(.006), .66)) for x in (a + .08, c - .40)])
        s("#a01f1f", *[((x, y(.992), .62), (x + .16, y(.96), .80)) for x in (a + .05, c - .21)])
        s("#26282a", ((x0, y(.31), zb), (a + .06, y(.27), zb + .14)), ((c - .06, y(.31), zb), (x1, y(.27), zb + .14)))
    elif kod.startswith("ROWER"):                         # rower ustawiony ukosem w obrysie
        A, B = np.array([x0 + .12, y0 + .3]), np.array([x1 - .12, y1 - .3])
        d = (B - A) / np.linalg.norm(B - A)
        g = (np.linalg.norm(B - A) - .98) / 2
        A, B = A + d * g, B - d * g
        p = lambda t, z: (*(A + (B - A) * t), z)
        kr = {"1": "#2f5d8a", "2": "#8a3030", "3": "#3f7a4a", "4": "#c07a2a"}[kod[-1]]
        t = np.linspace(0, 2 * np.pi, 29)
        for f in (0, 1):
            K = [(*(np.array(p(f, 0))[:2] + d * .33 * np.cos(a)), .34 + .33 * np.sin(a)) for a in t]
            Z.rury("wyposazenie", 0, pok, n, "#1c1d1f", list(zip(K[:-1], K[1:])), .02, 6)
            Z.rury("wyposazenie", 0, pok, n, "#a9adb0", [(p(f, .34), K[i]) for i in range(0, 28, 2)], .002, 3)
        Z.rury("wyposazenie", 0, pok, n, kr, [(p(0, .34), p(.42, .30)), (p(0, .34), p(.32, .74)), (p(.42, .30), p(.30, .80)), (p(.42, .30), p(.86, .70)), (p(.32, .74), p(.84, .80)), (p(1, .34), p(.83, .88))], .018, 8)
        q = np.array([-d[1], d[0]]) * .27
        k = np.array(p(.83, .94))
        Z.rury("wyposazenie", 0, pok, n, "#262626", [((k[0] - q[0], k[1] - q[1], .95), (k[0] + q[0], k[1] + q[1], .95)), (p(.27, .86), p(.38, .88))], .022, 8)
    elif kod == "KOSIARKA":
        b("#3f7a4a", (x0 + .1, y0 + .02, x1 - .1, y1 - .02), (x0 + .2, y0 + .1, x1 - .25, y1 - .1), .1, .34)
        for x in (x0 + .16, x1 - .16):
            for y in (y0 + .03, y1 - .03):
                _kolo(Z, pok, n, "#1c1d1f", (x, y, .1), .1, .05, 1, 18)
        Z.rury("wyposazenie", 0, pok, n, "#262626", [((x1 - .1, y, .3), (x0 + .2, y, .5)) for y in (y0 + .06, y1 - .06)] + [((x0 + .2, y0 + .06, .5), (x0 + .2, y1 - .06, .5))], .012, 6)
    else:
        return False
    return True
