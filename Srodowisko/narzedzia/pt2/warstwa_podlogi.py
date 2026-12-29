# -*- coding: utf-8 -*-
"""Warstwa izolacji podłogi poddasza (EPS 140 mm): co leży na czym (P-248). Rury pętli są wyżej, w jastrychu.
Kable parteru leżą na stropie, na samym spodzie. Każde miejsce, w którym nakładają się przewody różnych instalacji, musi zmieścić się w 140 mm. warstwa_podlogi.py wypisuje wynik."""
import itertools
import sys
from functools import lru_cache

import cad_instalacje_dom as C
import technika_t2 as T2
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

EPS = 140
# szerokość i wysokość przewodu z otuliną, mm
WYM = {"kanał Flat 51": (138, 51), "CO 26 × 3": (58, 46), "ZW 25": (52, 38), "CWU 20": (60, 40), "CYR 16": (48, 36), "DN50": (60, 50), "klimatyzacja": (100, 30), "skropliny DN32": (40, 32), "kable": (120, 25)}


def _l(p):
    return LineString([(q[0], -abs(q[1])) for q in p])


@lru_cache(None)
def przewody():
    """[(grupa, nazwa, rodzaj, linia)]"""
    P, Q, K = C.Y("poddasze_co_PD11.yaml"), C.Y("poddasze.yaml"), C.Y("klimatyzacja.yaml")
    o = [("kanał " + k, f"{k}.{i + 1}", "kanał Flat 51", g) for k, v in C.kanaly().items() for i, g in enumerate(v)]
    o += [("magistrala CO", "CO-" + k, "CO 26 × 3", _l(v)) for k, v in P["magistrale_co"].items()]
    for k, v in P["woda"].items():
        if k in P["woda_nad_posadzka"]:
            continue
        g = _l(v)
        o.append(("woda", "ZW " + k, "ZW 25", g))
        if k != "WC3":
            o.append(("woda", "CWU " + k, "CWU 20", g.offset_curve(70)))
        if k == "magistrala":
            o.append(("woda", "CYR", "CYR 16", g.offset_curve(140)))
    o += [("odpływ", k, "DN50", _l(v)) for k, v in Q["odpływy"].items() if k not in P["nad_posadzka"]]
    o += [("kable parteru", "kable " + k, "kable", LineString(q)) for k, v in C.WIAZKI.items() if k != "1.15" for q in [v[0]] + C.ODNOGI.get(k, [])]
    o += [("klimatyzacja", k, "klimatyzacja", _l(v["podloga"])) for k, v in K["trasy"].items() if "podloga" in v]
    return o


def dokladaj(out, e, q, x):
    """Trzecia i dalsze warstwy w tym samym miejscu."""
    for d in e:
        if d[0] in [a[0] for a in q]:
            continue
        y = x.intersection(d[3])
        if y.area > 100:
            c = y.representative_point()
            out.append((sum(a[2] for a in q) + d[2], tuple(sorted([a[1] for a in q] + [d[1]])), round(c.x), round(c.y)))
            if len(q) < 4:
                dokladaj(out, e, (*q, d), y)


def odplywy():
    """[(odpływ, co krzyżuje, wolne pod rurą, potrzebne)]: rura ze spadkiem 2 %, reszta przewodów musi zmieścić się pod nią albo nad nią."""
    P = C.Y("poddasze_co_PD11.yaml")
    o = []
    w = przewody()
    for g, n, r, l in w:
        if g != "odpływ":
            continue
        poz = lambda s: P["os_odplywu"][n] - .02 * s
        o.append((n, "strop", round(230 + poz(l.length) - 25), 15))
        o.append((n, "spód jastrychu", round(-90 - poz(0) - 25), 0))
        for g2, n2, r2, m in w:
            x = l.intersection(m.buffer(WYM[r2][0] / 2 + 25, cap_style=2))
            if g2 != "odpływ" and x.length > 1:
                s = max(l.project(Point(c)) for q in getattr(x, "geoms", [x]) for c in q.coords)
                o.append((n, n2, round(230 + poz(s) - 25), WYM[r2][1]))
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
        dokladaj(out, e, (a, b), x)
    return sorted(set(out), reverse=True)


def kontrole():
    n = nalozenia()
    P = C.Y("poddasze_co_PD11.yaml")
    zle = [q for q in n if q[0] > EPS]
    out = [("W izolacji 140 mm mieszczą się wszystkie skrzyżowania", not zle, f"najwięcej {n[0][0]} mm: {' + '.join(n[0][1])}", zle)]
    od = odplywy()
    zle = [q for q in od if q[2] < q[3]]
    out.append(("Odpływy ze spadkiem 2 %: miejsce nad stropem, pod jastrychem i na rury pod spodem", not zle, f"{len(od)} miejsc", zle))
    m = [_l(v) for v in P["magistrale_co"].values()]
    s = [box(*r) for k, v in T2.BUD["sciany"].items() if v["kond"] == 1 and v["klasa"] != "gk" for r in v["rdzen"]]
    tx = P["przejscie_SP08"]["x"]
    dr = unary_union([box(*v["rect"]) for v in T2.BUD["otwory"].values() if v["kond"] == 1] + [box(tx[0], -10935, tx[1], -10809)])
    prz = sum(g.buffer(29).intersection(q).difference(dr).area for g in m for q in s)
    out.append(("Magistrala CO tylko drzwiami i tuleją w ścianie działowej SP08", prz < 1, f"{prz:.0f} mm²", []))
    # P-325: poza ścianą-szafą kanał nie krzyżuje się z niczym oprócz cienkich kabli parteru, które leżą na stropie
    zle = [q for q in n if any(a[:2] in ("N-", "W-") for a in q[1]) and not any(a.startswith("kable") for a in q[1])]
    out.append(("Kanały nie krzyżują się z rurami, odpływami i klimatyzacją", not zle, f"{len(zle)} miejsc", zle))
    return out


if __name__ == "__main__":
    for q in kontrole():
        print("OK  " if q[1] else "BŁĄD", q[0], "•", q[2], q[3][:12])
    print(len(nalozenia()), "skrzyżowań")
    sys.exit(any(not q[1] for q in kontrole()))
