# -*- coding: utf-8 -*-
"""Warstwa izolacji podłogi poddasza (EPS 140 mm): co leży na czym (P-248). Rury pętli są wyżej, w jastrychu.
Każde miejsce, w którym nakładają się przewody różnych instalacji, musi zmieścić się w 140 mm. warstwa_podlogi.py wypisuje wynik."""
import itertools
import sys
from functools import lru_cache

import cad_instalacje_dom as C
import technika_t2 as T2
from shapely.geometry import LineString, box
from shapely.ops import unary_union

EPS = 140
# szerokość i wysokość przewodu z otuliną, mm
WYM = {"kanał 51 × 132": (132, 51), "CO 26 × 3": (58, 46), "ZW 25": (52, 38), "CWU 20": (60, 40), "CYR 16": (48, 36), "DN50": (60, 50), "klimatyzacja": (100, 42), "skropliny DN32": (40, 32), "kable": (120, 25)}


def _l(p):
    return LineString([(q[0], -abs(q[1])) for q in p])


@lru_cache(None)
def przewody():
    """[(grupa, nazwa, rodzaj, linia)]"""
    P, Q, K = C.Y("poddasze_co_PD11.yaml"), C.Y("poddasze.yaml"), C.Y("klimatyzacja.yaml")
    o = [("kanał " + k, f"{k}.{i + 1}", "kanał 51 × 132", g) for k, v in C.kanaly().items() for i, g in enumerate(v)]
    strych = box(P["magistrala_natynkowa"]["od_x"], -13035, 9290, -10947)
    o += [("magistrala CO", "CO-" + k, "CO 26 × 3", _l(v).difference(strych)) for k, v in P["magistrale_co"].items()]
    for k, v in P["woda"].items():
        g = _l(v)
        o.append(("woda", "ZW " + k, "ZW 25", g))
        if k != "WC3":
            o.append(("woda", "CWU " + k, "CWU 20", g.offset_curve(70)))
        if k == "magistrala":
            o.append(("woda", "CYR", "CYR 16", g.offset_curve(140)))
    o += [("odpływ", k, "DN50", _l(v)) for k, v in Q["odpływy"].items()]
    o += [("klimatyzacja", k, "klimatyzacja", _l(v["podloga"])) for k, v in K["trasy"].items() if "podloga" in v]
    return o


def nalozenia():
    """[(grubość mm, nazwy, x, y)] dla par i trójek przewodów; złącza jednej instalacji i pola pod skrzynkami pomijamy."""
    pod = unary_union(C.SKRZYNKI)
    e = [(g, n, WYM[r][1], l.buffer(WYM[r][0] / 2, cap_style=2, join_style=2)) for g, n, r, l in przewody()]
    out = []
    pary = [(a, b, a[3].intersection(b[3])) for a, b in itertools.combinations(e, 2)
            if a[3].intersects(b[3]) and not (a[0] == b[0] and a[0] != "woda") and not (a[0].startswith("kanał") and b[0] == a[0])]
    for a, b, x in pary:
        x = x.difference(pod)
        if x.area < 100:
            continue
        c = x.representative_point()
        out.append((a[2] + b[2], (a[1], b[1]), round(c.x), round(c.y)))
        for d in e:
            if d[1] in (a[1], b[1]) or d[0] in (a[0], b[0]):
                continue
            y = x.intersection(d[3])
            if y.area > 100:
                c = y.representative_point()
                out.append((a[2] + b[2] + d[2], tuple(sorted((a[1], b[1], d[1]))), round(c.x), round(c.y)))
    return sorted(set(out), reverse=True)


def kontrole():
    n = nalozenia()
    P = C.Y("poddasze_co_PD11.yaml")
    zle = [q for q in n if q[0] > EPS]
    out = [("W izolacji 140 mm mieszczą się wszystkie skrzyżowania", not zle, f"najwięcej {n[0][0]} mm: {' + '.join(n[0][1])}", zle)]
    m = [_l(v) for v in P["magistrale_co"].values()]
    s = [box(*r) for k, v in T2.BUD["sciany"].items() if v["kond"] == 1 and v["klasa"] != "gk" for r in v["rdzen"]]
    dr = unary_union([box(*v["rect"]) for v in T2.BUD["otwory"].values() if v["kond"] == 1])
    prz = sum(g.buffer(29).intersection(q).difference(dr).area for g in m for q in s)
    out.append(("Magistrala CO tylko drzwiami", prz < 1, f"{prz:.0f} mm²", []))
    rp = T2.T["RP1"]["box"]
    out.append(("Magistrala na ścianie przechodzi pod RP1", rp[2] - max(P["magistrala_natynkowa"]["h"]) >= 400, f"{rp[2] - max(P['magistrala_natynkowa']['h'])} mm od szafy", []))
    return out


if __name__ == "__main__":
    for q in kontrole():
        print("OK  " if q[1] else "BŁĄD", q[0], "•", q[2], q[3][:12])
    print(len(nalozenia()), "skrzyżowań")
    sys.exit(any(not q[1] for q in kontrole()))
