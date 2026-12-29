# -*- coding: utf-8 -*-
"""Osie 3D przewodów klimatyzacji do modelu IFC (P-323). Liczy je klimatyzacja.py: te same trasy, łuki i wysokości co na IS-K1…K6. Wynik: JSON na stdout."""
import json
import math
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import klimatyzacja as K  # noqa: E402
from shapely.geometry import Point  # noqa: E402


def z_gazu(P, s):
    i = min(max(bisect_right(P, (s, 1e9)) - 1, 0), len(P) - 2)
    (a, za), (b, zb) = P[i], P[i + 1]
    return za + (zb - za) * min(max((s - a) / max(b - a, 1e-6), 0), 1)


def uprosc(P, tol=.4):
    """Usuwa punkty współliniowe w 3D."""
    w = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = w[-1], P[i], P[i + 1]
        ab, ac = [b[n] - a[n] for n in range(3)], [c[n] - a[n] for n in range(3)]
        l = math.hypot(*ac)
        if l and math.hypot(ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0]) / l > tol:
            w.append(b)
    return w + [P[-1]]


def obrot(k, g, z0):
    """Wiązka w przejściu przez strop obraca się jako całość (odstępy z ODS_BR i ODS są te same), z układu w bruździe do układu w podłodze."""
    u, b = K.T[k]["bruzda"]["xy"], K.bruzda(k).coords[-1][0]
    e0 = (0, 1) if k == "W3" else (-1, 0)
    s0 = (u[0], b) if k == "W3" else (b, u[1])
    (x0, y0), (x1, y1) = g.coords[:2]
    l = math.hypot(x1 - x0, y1 - y0)
    n = (-(y1 - y0) / l, (x1 - x0) / l)
    a0, a1 = math.atan2(e0[1], e0[0]), math.atan2(-n[1], -n[0])        # w bruździe „lewo” to kabel, w podłodze gaz
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    cb, cp = K.ODS_BR["ciecz"], K.ODS["ciecz"]
    A, B = [s0[q] + e0[q] * cb for q in (0, 1)], [(x0, y0)[q] + n[q] * cp for q in (0, 1)]
    w = {i: [] for i in K.ODS_BR}
    for t in range(13):
        t /= 12
        for i, c in K.ODS_BR.items():
            a, d = a0 + da * t, c - cb
            w[i].append((A[0] + (B[0] - A[0]) * t + math.cos(a) * d, A[1] + (B[1] - A[1]) * t + math.sin(a) * d, z0 + (2990 - z0) * t))
    return w


def osie():
    w, D = [], K.D
    rg = K.EL[0]["d"] / 2
    for k in K.T:
        P, g = K.profil(k), K.os_podlogi(k)
        kz, v = K.ZEWN[k], K.Z[K.ZEWN[k]]
        ye = K.T[k]["podloga"][-1][1]
        for e in K.EL:
            i, r = e["id"], e["d"] / 2
            l = K.przewod(k, i).segmentize(100)
            pkt = [(x, y, z_gazu(P, g.project(Point(x, y))) - rg + r) for x, y in l.coords]
            if i in K.ODS_BR:                                       # bruzda i przejście przez strop
                c, b, u = K.ODS_BR[i], K.bruzda(k).coords, K.T[k]["bruzda"]["xy"]
                # w W3 bruzda skręca, więc odstęp liczy się prostopadle do osi; pozostałe są pionowe
                br = [(u[0], a, z) for a, z in K.bruzda(k).offset_curve(-c).coords] if k == "W3" else [(a - c, u[1], z) for a, z in b]
                pkt = br + (obrot(k, g, br[-1][2])[i] if "strop" in K.T[k] else [(*br[-1][:2], pkt[0][2])]) + (pkt if "strop" in K.T[k] else [q for q in pkt if math.dist(q[:2], br[-1][:2]) > 60])
            z0 = D["petla"]["wyjscie_z"] + (35 if i == "ciecz" else 0)   # ciecz nad gazem, bo przy zwoju się mijają
            pkt.append((D["elewacja"]["x"], ye + K.ODS[i], z0))
            if i in ("gaz", "ciecz"):                               # do zaworu, bez zwoju
                q = -13 if i == "gaz" else 13
                yz, x = v["box"][3] - v["zawory"] / 2, v["box"][0] + D["zawory"]["od_tylu"]
                a = math.radians(D["zawory"]["kat_" + i])
                zv = v["z"][0] + D["zawory"][i]
                pkt += [(D["petla"]["x"] + q, ye + K.ODS[i], z0), (D["petla"]["x"] + q, yz + q, z0), (x - 95 * math.cos(a), yz + q, zv + 95 * math.sin(a)), (x, yz + q, zv)]
            w.append(dict(id=f"KL-{k}-{i}", dla=k, rodzaj=i, d=e["d"], opis=e["opis"], pkt=uprosc(pkt)))
        s = D["skropliny"][k]
        p, (za, zb) = s["pkt"], s["z"]
        L = [0]
        for a, b in zip(p, p[1:]):
            L.append(L[-1] + math.dist(a, b))
        w.append(dict(id=f"KL-{k}-skropliny", dla=k, rodzaj="skropliny", d=32, opis="skropliny " + s["rura"], pkt=[(*q, za + (zb - za) * t / L[-1]) for q, t in zip(p, L)] + ([(*s["syfon"][:2], s["syfon"][2])] if "syfon" in s else [])))
    return w


if __name__ == "__main__":
    print("OSIE" + json.dumps(osie()))
