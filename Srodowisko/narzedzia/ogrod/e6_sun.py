# -*- coding: utf-8 -*-
"""E6 — słońce i prywatność (rev. G). Bryła domu wg PB A03/A07/A08: garaż +3,53, parter z attyką +3,53, dach główny 30° z kalenicą +7,18 w osi E,
skrzydło płd. z dachem dwuspadowym i kalenicą +6,88 (w rev. F przyjęte błędnie jako płaskie +4,28), pergola, pełne ogrodzenie frontowe 1,60,
żywopłot i drzewa w wybranym roku. Korony drzew nieprzezroczyste; brzozy dodatkowo osobno jako lekki cień. Bez zabudowy sąsiadów, niebo bezchmurne,
czas słoneczny, słońce > 3° nad horyzontem, północ = +y (odchyłka osi budynku od północy wg PB do ok. 8° pominięta)."""
import math

import numpy as np

import e6 as G
import e6_ros as RO

LAT = math.radians(53.13)
DAYS = [("1 V", 121), ("21 VI", 172), ("1 VIII", 213), ("21 IX", 264)]
DT = 1 / 6.0                      # krok czasu [h]


def sun(doy, h):
    dec = math.radians(23.45 * math.sin(math.radians(360 / 365 * (284 + doy))))
    H = math.radians(15 * (h - 12))
    al = math.asin(math.sin(LAT) * math.sin(dec) + math.cos(LAT) * math.cos(dec) * math.cos(H))
    az = math.atan2(-math.cos(dec) * math.sin(H), math.sin(dec) * math.cos(LAT) - math.cos(dec) * math.sin(LAT) * math.cos(H))
    return al, az


def roof(x, y):
    """Wysokość bryły domu [m] (tablice numpy)."""
    h = np.zeros_like(x)
    h = np.where((x >= -.42) & (x <= 8.04) & (y >= -9.87) & (y <= .38), 3.53, h)
    h = np.where((x >= 2.13) & (x <= 18.2) & (y >= -13.79) & (y <= -3.33), np.maximum(h, 3.53), h)
    h = np.where((x >= 8.04) & (x <= 13.43) & (y >= -4.44) & (y <= -3.33), np.maximum(h, 3.53), h)
    h = np.where((x >= 8.83) & (x <= 18.2) & (y >= -17.9) & (y <= -13.79), np.maximum(h, 3.53), h)
    h = np.where((x >= 2.28) & (x <= 17.92) & (np.abs(y + 8.44) <= 5.02), np.maximum(h, 7.18 - 0.577 * np.abs(y + 8.44)), h)
    h = np.where((y >= -17.63) & (y <= -9.0) & (np.abs(x - 13.42) <= 4.5), np.maximum(h, 6.88 - 0.577 * np.abs(x - 13.42)), h)
    return h


def _trees(year):
    out = []
    if year is None:
        return out
    for c, p, t in G.TREES:
        H, S = RO.size(c, year)
        zb = {"D1": min(2.2, .35 * H), "D6": min(1.4, .3 * H)}.get(c, .2)
        out.append((c, p[0] / 1000, p[1] / 1000, (zb + H) / 2, S / 2, (H - zb) / 2))
    return out


def trace(pts, z, doy, year=None, hedge=True):
    """Dla punktów [(x, y) mm] zwraca (godziny pełnego słońca, godziny tylko za koroną brzozy)."""
    P = np.array(pts, float) / 1000
    ts = [(al, az) for al, az in (sun(doy, k * DT) for k in range(int(3.5 / DT), int(21 / DT))) if al > math.radians(3)]
    T = np.arange(.12, 32, .16)
    tr = _trees(year)
    hh = RO.size("Z1", year)[0] - .12 if year is not None else None
    hx = [(LS.coords[0], LS.coords[1], LS.coords[2]) for LS in G.HEDGES.values()]
    full, birch = np.zeros(len(P)), np.zeros(len(P))
    for al, az in ts:
        X = P[:, :1] + math.sin(az) * T[None]
        Y = P[:, 1:] + math.cos(az) * T[None]
        Z = z + math.tan(al) * T[None]
        B = (roof(X, Y) > Z) | ((np.abs(Y - 7.37) < .1) & (Z < 1.6)) | ((X >= -1.42) & (X <= 8.83) & (Y >= -17.9) & (Y <= -13.79) & (Z > 2.55) & (Z < 2.8))
        if hh is not None and hedge:
            w = RO.size("Z1", year)[1] / 2
            for a, b, c in hx:
                B |= (np.abs(X - b[0] / 1000) < w) & (Y > b[1] / 1000 - w) & (Y < a[1] / 1000) & (Z < hh)
                B |= (np.abs(Y - b[1] / 1000) < w) & (X > b[0] / 1000 - w) & (X < c[0] / 1000) & (Z < hh)
        br = np.zeros(len(P), bool)
        hard = B.any(1)
        for c, x, y, zc, r, hz in tr:
            e = (((X - x) / r) ** 2 + ((Y - y) / r) ** 2 + ((Z - zc) / hz) ** 2 < 1).any(1)
            if c == "D1":
                br |= e
            else:
                hard |= e
        full += (~hard & ~br) * DT
        birch += (~hard & br) * DT
    return full, birch


def season(pts, z=0.5, year=10):
    """(min, maks) godzin pełnego słońca od maja do sierpnia i (min, maks) 21 IX."""
    a = np.concatenate([trace(pts, z, d, year)[0] for nm, d in DAYS[:3]])
    b = trace(pts, z, DAYS[3][1], year)[0]
    return float(a.min()), float(a.max()), float(b.min()), float(b.max())


def mean_hours(pts, z, year, days=(121, 172, 213)):
    """Średnia po punktach i dniach: (pełne słońce, lekki cień brzóz)."""
    f = [trace(pts, z, d, year) for d in days]
    return float(np.mean([q[0].mean() for q in f])), float(np.mean([q[1].mean() for q in f]))


def grid(g, s=400):
    from shapely.geometry import Point
    x0, y0, x1, y1 = g.bounds
    return [(x, y) for x in np.arange(x0 + s / 2, x1, s) for y in np.arange(y0 + s / 2, y1, s) if g.contains(Point(x, y))]


def veg_check():
    """Zacienienie warzywnika i placu: średnie godziny słońca V–VIII bez nasadzeń i w latach 5, 10, 20; (miejsce, bez, 5, 10, 20, wymagane, OK)."""
    from shapely.ops import unary_union
    place = [("skrzynie warzywne (3)", unary_union(G.RAISED), .7, 6.0), ("szklarnia", G.GREENH, 1.0, 6.0), ("truskawki", G.STRAW, .6, 6.0),
             ("borówki", G.BOR, .8, 6.0), ("winorośl (strefa gron)", G.VINE_STRIP, .9, 7.0), ("plac zabaw (cień pożądany)", G.PLAY, .3, None)]
    out = []
    for nm, g, z, req in place:
        ps = grid(g, 600)
        v = [mean_hours(ps, z, y) for y in (None, 5, 10, 20)]
        out.append((nm, [a for a, b in v], [b for a, b in v], req, req is None or min(a for a, b in v) >= req))
    return out


# ---------------------------------------------------------------- prywatność
def privacy_west(year, trees=None, target=None, z_eye=1.6):
    """Udział zasłoniętych linii wzroku od sąsiada zach. (stoi 1–8 m za granicą, y −8…−26) do celu; kolumny jako koła o średnicy 0,85 S na wys. oczu."""
    trees = trees or [p for c, p, t in G.TREES if t.startswith("G")]
    target = target or G.TUB_C
    r = RO.size("D3", year)[1] / 2 * .85 * 1000
    n = hit = 0
    for dx in (1000, 2500, 4000, 6000, 8000):
        for y in range(-26000, -7999, 250):
            e = np.array([G.xW(y) - dx, y], float)
            t = np.array(target, float)
            d = t - e
            L = np.hypot(*d)
            for p in trees:
                q = np.array(p) - e
                k = (q @ d) / L ** 2
                if 0 < k < 1 and np.hypot(*(q - k * d)) < r:
                    hit += 1
                    break
            n += 1
    return hit / n


def privacy_south(year):
    """Żywopłot płd.: wysokość linii wzroku nad osią żywopłotu dla sąsiada na parterze (oczy 1,6 m nad jego terenem −0,60) i na piętrze (+4,4), 4–12 m za granicą.
    Zwraca listę (cel, widz, odległość, wysokość linii nad ogrodem [m], zasłonięte)."""
    h = RO.size("Z1", year)[0]
    g0 = -.12
    out = []
    for nm, (tx, ty), tz in (("stół pod pergolą", (4.1, -16.5), 1.1), ("jacuzzi", (-.1, -16.76), .9), ("salon 1 m za szybą", (11.5, -16.9), 1.2), ("plac zabaw", (.5, -27.0), 1.0)):
        for vn, ez in (("parter", 1.0), ("piętro", 3.8)):
            for dist in (4, 8, 12):
                yb = G.yS(tx * 1000) / 1000
                ey, hy = yb - dist, yb + .675
                z = ez + (tz - ez) * (hy - ey) / (ty - ey)
                out.append((nm, vn, dist, z - g0, z - g0 < h))
    return out


def play_view(year=10):
    """Widoczność dzieci na placu (cel 0,7 m nad korą) z domu i tarasu: udział punktów siatki 0,5 m widocznych bez przeszkód. Przeszkody: słupy pergoli, donice,
    wieża z zabudowaną ścianką (0–1,2 m), pnie brzóz Ø 0,35 m, krzewy poszerzonej rabaty zach. w danym roku."""
    from shapely.geometry import Point, LineString
    ob = [(Point(p).buffer(70), 2.6) for p in G.PERG_POSTS] + [(Point(p).buffer(G.POT / 2, cap_style=3), 1.05) for p in G.POTS]
    ob += [(Point(p).buffer(175), 3.0) for c, p, t in G.TREES if c == "D1"] + [(G.EQUIP[0][1], 1.2)]
    ob += [(Point(p).buffer(RO.size(c, year)[1] * 450), RO.size(c, year)[0] - .07) for c, p, b in G.plantings() if b == "RW2" and c in ("KR2", "T2", "K3")]
    ps = [p for p in grid(G.PLAY, 500) if not G.EQUIP[0][1].buffer(150).contains(Point(p))]
    out = []
    for nm, (x, y), z in (("stół pod pergolą (siedząc)", (4100, -15600), 1.2), ("kanapa", (8300, -16550), 1.1), ("jacuzzi", G.TUB_C, .95), ("salon, 1 m za szybą", (11480, -16900), 1.6), ("drzwi kuchni", (3840, -13900), 1.6), ("sypialnia", (15210, -17000), 1.6)):
        n = 0
        for q in ps:
            L = LineString([(x, y), q])
            ok = not L.intersects(G.BLD.buffer(-60)) or "salon" in nm or "sypialnia" in nm
            for g, h in ob:
                if ok and L.intersects(g):
                    d = Point(x, y).distance(g.centroid) / L.length
                    if z + (.7 - z) * d < h:
                        ok = False
            n += ok
        out.append((nm, n / len(ps)))
    return out


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    from collections import defaultdict
    gr = defaultdict(list)
    for k, p, b in G.plantings():
        gr[(b, k)].append(p)
    for (b, k), ps in sorted(gr.items()):
        if b in ("ZYW", "OWOC", "TRUS", "drzewa"):
            continue
        z = min(.35, G.PLANTS[k][4] * .6) if k[0] in "TBLH" and k != "T2" else G.PLANTS[k][4] * .6
        v = [mean_hours(ps[:: max(1, len(ps) // 8)], z, y) for y in (0, 10, 20)]
        print(f"{b:6s}{k:4s}{len(ps):4d}  " + "  ".join(f"{a:4.1f}+{c:3.1f}" for a, c in v))
    for r in veg_check():
        print(r[0], [round(x, 1) for x in r[1]], [round(x, 1) for x in r[2]], r[3], r[4])
    for y in RO.YEARS:
        print("prywatność zach.", y, "jacuzzi 6 grabów %.0f %%, 5 grabów %.0f %%" % (100 * privacy_west(y), 100 * privacy_west(y, [p for c, p, t in G.TREES if t in ("G1", "G2", "G3", "G4", "G5")])))
    for r in privacy_south(10):
        print(r)
