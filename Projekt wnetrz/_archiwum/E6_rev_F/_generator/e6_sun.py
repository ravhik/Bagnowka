# -*- coding: utf-8 -*-
"""E6 — godziny bezpośredniego słońca w wybranych miejscach ogrodu (rev. F). Bryła domu wg PB (garaż i wnęka +3,68 / +4,28, dach 30°, kalenica
ok. +7,18 w osi E), pełne ogrodzenie frontowe 1,60, pergola. Bez drzew i zabudowy sąsiadów, niebo bezchmurne, czas słoneczny, słońce > 3° nad horyzontem."""
import math

LAT = math.radians(53.13)
DAYS = [("1 V", 121), ("21 VI", 172), ("1 VIII", 213), ("21 IX", 264)]


def sun(doy, h):
    dec = math.radians(23.45 * math.sin(math.radians(360 / 365 * (284 + doy))))
    H = math.radians(15 * (h - 12))
    al = math.asin(math.sin(LAT) * math.sin(dec) + math.cos(LAT) * math.cos(dec) * math.cos(H))
    az = math.atan2(-math.cos(dec) * math.sin(H), math.sin(dec) * math.cos(LAT) - math.cos(dec) * math.sin(LAT) * math.cos(H))
    return al, az


def roof(x, y):
    h = 0.0
    if -0.42 <= x <= 8.04 and -9.87 <= y <= 0.38:
        h = 3.68
    if 2.13 <= x <= 18.2 and -13.79 <= y <= -3.33:
        h = max(h, 4.28 + 2.9 * (1 - abs(y + 8.44) / 5.1))
    if 8.83 <= x <= 18.2 and -17.9 <= y <= -13.79 or 8.04 <= x <= 13.43 and -4.44 <= y <= -3.33:
        h = max(h, 4.28)
    return h


def lit(x, y, z, al, az):
    dx, dy, ta, t = math.sin(az), math.cos(az), math.tan(al), 0.15
    while t < 30:
        X, Y, Z = x + dx * t, y + dy * t, z + ta * t
        if Z > 7.4:
            return True
        if roof(X, Y) > Z or (abs(Y - 7.37) < 0.08 and Z < 1.6) or (-1.42 <= X <= 8.83 and -17.9 <= Y <= -13.79 and 2.55 < Z < 2.8):
            return False
        t += 0.12
    return True


def hours(xy, z, doy):
    n = 0
    for k in range(4 * 12, 22 * 12):
        al, az = sun(doy, k / 12)
        if al > math.radians(3) and lit(xy[0] / 1000, xy[1] / 1000, z, al, az):
            n += 1
    return n / 12


def season(pts, z=0.5):
    """(min, maks) godzin słońca od maja do sierpnia i (min, maks) 21 IX dla listy punktów."""
    a = [hours(p, z, d) for p in pts for nm, d in DAYS[:3]]
    b = [hours(p, z, DAYS[3][1]) for p in pts]
    return min(a), max(a), min(b), max(b)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    import e6 as G
    for c in ("D5", "K3", "KR1", "KR2", "KR3", "KR4", "L1", "D6", "D4", "T5"):
        for bed in sorted({b for k, p, b in G.plantings() if k == c}):
            ps = [p for k, p, b in G.plantings() if k == c and b == bed]
            print(c, bed, len(ps), [round(v, 1) for v in season(ps[:: max(1, len(ps) // 5)])])
