# -*- coding: utf-8 -*-
"""Kinematyka kuchni i zabudowy schodów: każdy front, szuflada, drzwi i moduł wysuwny otwierany osobno w czterech położeniach;
kolizje z bryłami stałymi, wolne przejście przy pełnym otwarciu, wzajemne blokowanie się skrzydeł (pary) i dostęp do przycisków przy otwartych drzwiach."""
import math

import numpy as np
from shapely.geometry import Point, box
from shapely.ops import unary_union

from .ksztalt import obroc
from .model import swiat
from .zabudowa import PRZESUW

TOL = 2.5
KAT_LOD = 105                  # sprawdzany kąt drzwi lodówki [°]; oś zawiasu przyjęta w narożu korpusu
GLOWNE = [("KB-2", 0), ("K-LOD", "drzwi"), ("K-LOD", "szuflada górna"), ("K-PIEK", "drzwi"), ("KB-4", 1), ("KD-1", 2), ("KA-6", 0), ("KA-5", 0), ("KC-1", 2), ("KC-3", 2), ("ZS-1", 0), ("ZS-2", 0), ("ZS-3", 0), ("ZS-4", 0)]


def _stale(m):
    out = []
    for e in m.elementy:
        if (e.grupa in ("zabudowa", "wyposazenie", "stolarka") and e.pom in ("1.11", "1.10", "1.13") or e.id == "KOMINEK") and not e.id.startswith(("K-O6", "J-", "SKRZ", "P-", "Z-")) and not (e.typ or "").startswith(("DEK-", "MEB-HOKER", "MEB-KRZ")):
            out += [(e.id, c) for c in e.czesci]
    return out


def ruchy(m):
    """[(id, nr, rodzaj, opis, funkcja(t) → [części])] — fronty zabudów z atrybutem `ruch` i drzwi urządzeń."""
    out = []
    for k, c in m.ciagi.items():
        if c.c["pom"] not in ("1.11", "1.10"):
            continue
        d = c.c
        opis = {q["id"]: q for q in d["moduly"]}
        for mid, cz in c.czesci.items():
            for n in sorted({q.ruch[1] for q in cz if getattr(q, "ruch", None)}):
                G = [q for q in cz if getattr(q, "ruch", None) and q.ruch[1] == n]
                r = next(q.ruch for q in G if q.nazwa.startswith(("front", "skrzydło", "ramiak", "szyba przesuwna")))
                u = opis[mid]
                sw = lambda cz_, d=d: swiat(cz_, (*d["pocz"], 0), d["rot"])
                if r[0] in ("szuflada", "wysuw"):
                    q = u.get("wysuw", min(PRZESUW, d.get("nl", 500) - 50))
                    f = lambda t, G=G, q=q, sw=sw: sw([x.T(None, (0, -q * t, 0)) for x in G])
                elif r[0] == "przesuw":
                    q = (u["szer"] / 2 - 25) * (1 if n == 0 else -1)
                    f = lambda t, G=G, q=q, sw=sw: sw([x.T(None, (q * t, 0, 0)) for x in G])
                elif r[0] == "drzwi":
                    kat = u.get("drzwi", {}).get("kat", 90)
                    f = lambda t, G=G, r=r, kat=kat, sw=sw: sw(obroc(G, "z", kat * t * r[3], (*r[2], 0)))
                else:
                    zm = u["uklad"] == "ZM"
                    f = lambda t, G=G, r=r, zm=zm, sw=sw: sw(obroc(G, "x", (90 if zm else -88) * t, (0, *r[2])))
                out.append((mid, n, r[0], u["opis"], f))
    from . import obiekty
    e = m.el("K-LOD")
    zl = e.meta.get("par", {}).get("zawias", "P") == "L"
    L = obiekty.zbuduj(e.typ, **e.meta.get("par", {})).czesci
    D = [q for q in L if q.nazwa in ("drzwi", "panel") or q.nazwa == "pochwyt" and q.bbox()[0][2] > 840]
    out.append(("K-LOD", "drzwi", "drzwi", "Lodówka — drzwi chłodziarki", lambda t: swiat(obroc(D, "z", (-KAT_LOD if zl else KAT_LOD) * t, (-346 if zl else 346, -612, 0)), e.xyz, e.rot)))
    for n, a, b in (("szuflada górna", 436, 832), ("szuflada dolna", 28, 432)):
        G = [q for q in L if q.nazwa in ("szuflada", "pochwyt") and a < q.bbox()[0][2] and q.bbox()[1][2] < b]
        out.append(("K-LOD", n, "szuflada", "Lodówka — szuflady zamrażarki", lambda t, G=G: swiat([q.T(None, (0, -480 * t, 0)) for q in G], e.xyz, e.rot)))
    p = m.el("K-PIEK")
    P = [q for q in obiekty.zbuduj(p.typ).czesci if q.nazwa in ("front", "uchwyt")]
    if p.typ == "AGD-PIEK-SH":                                                # drzwi chowane: najpierw pełny obrót (ostrożnie — jak zwykła klapa), potem wsunięcie pod komorę
        out.append(("K-PIEK", "drzwi", "chowane", "Piekarnik — drzwi chowane pod komorę", lambda t: swiat([q.T(None, (0, 500 * max(0, 2 * t - 1), 0)) for q in obroc(P, "x", 90 * min(1, 2 * t), (0, -548, 20))], p.xyz, p.rot)))
    else:
        out.append(("K-PIEK", "drzwi", "klapa", "Piekarnik — drzwi", lambda t: swiat(obroc(P, "x", 90 * t, (0, -548, 20)), p.xyz, p.rot)))
    if "ZS" in m.ciagi:                                                       # stacja robota na płycie — ruch serwisowy przy otwartym froncie ZS-3
        st, pl = m.el("Z-STACJA"), m.el("ZS-PL")
        out.append(("Z-STACJA", "serwis", "wysuw", "Stacja robota na płycie — wysuw serwisowy 75 cm", lambda t: [q.T(None, (0, -750 * t, 0)) for q in st.czesci + pl.czesci]))
    return out


def _kolizja(a, b):
    """Głębokość przenikania dwóch części [mm] (0 — brak)."""
    (l1, h1), (l2, h2) = a.bbox(), b.bbox()
    if (l1 + TOL > h2).any() or (l2 + TOL > h1).any():
        return 0
    g = a.sylwetka("z").intersection(b.sylwetka("z"))
    if g.area < 60:
        return 0
    x0, y0, x1, y1 = g.bounds
    return max(0, min(min(h1[2], h2[2]) - max(l1[2], l2[2]), x1 - x0, y1 - y0))


CEL = {"KA": ("B-KC", "półwyspu"), "KC": ("B-KA", "blatu zach."), "KB": ("B-KC", "półwyspu"), "KD": ("B-KC", "półwyspu"), "ZS": ("J-KRZ1", "krzesła przy stole"), "KS": ("J-STOL", "stołu"), "K-LOD": ("B-KC", "półwyspu"), "K-PIEK": ("B-KC", "półwyspu"), "Z-STACJA": ("J-KRZ1", "krzesła przy stole")}


def sprawdz(m):
    """Lista wyników: dict(id, nr, ruch, opis, kolizje, przejscie_cm, do, obrys)."""
    st = [(i, c, tuple(np.round(np.concatenate(c.bbox()), 1))) for i, c in _stale(m)]
    prz = m.obrys_scian(1100)
    ba = box(2635, -13185, 3261, -9455)
    wyn = []
    for mid, n, rodz, opis, f in ruchy(m):
        c0 = {tuple(np.round(np.concatenate(c.bbox()), 1)) for c in f(0)}
        kol = {}
        for t in (.25, .5, .75, 1.0):
            for c in f(t):
                lo, hi = c.bbox()
                if hi[2] > 2801:
                    kol["strop"] = max(kol.get("strop", 0), hi[2] - 2800)
                for i, q, b in st:
                    if b in c0 or i == mid or {i, mid} <= {"K-ZMYW", "KA-5"} or {i, mid} == {"K-PIEK", "KB-4"} or mid == "K-PIEK" and i == "GN21" or i == "K-SORT" and mid == "KA-4" or mid == "Z-STACJA" and i in ("ZS-3", "ZS-COK"):
                        continue
                    x = _kolizja(c, q)
                    if x > TOL:
                        kol[i] = max(kol.get(i, 0), x)
                a = c.sylwetka("z").intersection(prz).area
                if a > 300 and lo[2] < 2300 and rodz != "drzwi":
                    kol["ściana"] = max(kol.get("ściana", 0), a ** .5)
        F = f(1.0)
        g = unary_union([c.sylwetka("z") for c in F])
        cg = mid if mid in CEL else mid.split("-")[0]
        d = None
        if cg in CEL and min(c.bbox()[0][2] for c in F) < 1200:
            cel = ba if CEL[cg][0] == "B-KA" else m.el(CEL[cg][0]).ob.obrys("z")
            d = g.distance(cel) / 10
        wyn.append(dict(id=mid, nr=n, ruch=rodz, opis=opis, kolizje={k: round(float(v)) for k, v in kol.items()}, przejscie=None if d is None else round(d, 1), do=CEL[cg][1] if d is not None else "", obrys=g))
    return wyn


def pary(m):
    """Skrzydła i szuflady, których nie da się otworzyć jednocześnie: [(a, b, opis)] — pełne otwarcie obu naraz."""
    R = {(i, n): f for i, n, _r, _o, f in ruchy(m)}
    F = {k: R[k](1.0) for k in GLOWNE if k in R}
    k = list(F)
    out = []
    for i, a in enumerate(k):
        for b in k[i + 1:]:
            if a[0] == b[0]:
                continue
            x = max((_kolizja(p, q) for p in F[a] for q in F[b]), default=0)
            if x > TOL:
                out.append((a, b, round(float(x))))
    return out


def przejscia(m):
    """Najwęższe miejsce wejścia do kuchni między półwyspem a zabudową wysoką w kolejnych stanach drzwi [cm]."""
    R = {(i, n): f for i, n, _r, _o, f in ruchy(m)}
    pw = m.el("B-KC").ob.obrys("z")
    kat = next(q for q in m.zb["ciagi"]["KB"]["moduly"] if q["id"] == "KB-2")["drzwi"]["kat"]
    out = []
    for nz, klucz, t in (("wszystko zamknięte", None, 0), ("drzwi spiżarni otwarte 90°", ("KB-2", 0), 90 / kat), *([(f"drzwi spiżarni odstawione {kat}°", ("KB-2", 0), 1.0)] if kat != 90 else []), ("piekarnik otwarty", ("K-PIEK", "drzwi"), 1.0), ("drzwi lodówki otwarte 90°", ("K-LOD", "drzwi"), 90 / KAT_LOD)):
        g = unary_union([box(3780, -9615, 8000, -9000)] + ([c.sylwetka("z") for c in R[klucz](t)] if klucz else []))
        out.append((nz, round(g.distance(pw) / 10, 1)))
    return out


def przyciski(m):
    """Dostęp do stacji przycisków i tabletu, gdy drzwi spiżarni i lodówki są otwarte."""
    R = {(i, n): f for i, n, _r, _o, f in ruchy(m)}
    g = unary_union([c.sylwetka("z") for k in (("KB-2", 0), ("K-LOD", "drzwi"), ("ZS-1", 0)) if k in R and k[0] != "ZS-1" for c in R[k](1.0)])
    out = []
    for p in m.inst["punkty"]:
        if p["id"] in ("KL25", "KL26", "HA1"):
            a = math.radians(p["rot"])
            n, t = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
            s = unary_union([Point(p["xy"][0] + n[0] * d + t[0] * q, p["xy"][1] + n[1] * d + t[1] * q) for d in (5, 500) for q in (-60, 60)]).convex_hull
            out.append((p["id"], round(s.intersection(g).area / s.area * 100)))
    return out
