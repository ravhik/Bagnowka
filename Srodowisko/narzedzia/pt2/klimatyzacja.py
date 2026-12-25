# -*- coding: utf-8 -*-
"""Klimatyzacja domu: zyski ciepła, długości rur i kontrola kolizji. Dane: 01_Baza_Domu/instalacje/klimatyzacja.yaml."""
import json
import math
import re
from functools import lru_cache

from shapely.geometry import LineString, Point, box

import cad_instalacje_dom as C

PD = C.PD
D = C.Y("klimatyzacja.yaml")
AC, J, T = D["jednostka_zewn"], D["jednostki"], D["trasy"]
POKOJE = {"W2": ["1.07"], "W3": ["1.09", "1.10", "1.11"], "W17": ["2.06"]}
SLONCE = {"S": 450, "W": 600, "E": 600, "N": 120}        # W/m² na pionową szybę w lipcu, założenie
G_SZYBY, ZALUZJA = .5, .15
CHLOD_PODLOGI = 20                                          # W/m², PW IS podaje 16–23


def obrys(k):
    """Rzut jednostki wewnętrznej od lica ściany."""
    (x, y), (w, g, _) = J[k]["xy"], J[k]["wym"]
    return box(x - w / 2, y - g, x + w / 2, y) if J[k]["kier"] == "S" else box(x - g, y - w / 2, x, y + w / 2)


def szyby(poms):
    """[(okno, strona, m² szyby)]; rama 110 mm z każdej strony. O9 liczone jako trapez."""
    out = []
    for kond in {int(p[0]) - 1 for p in poms}:
        for n, o in C.otwory(kond).items():
            if o.get("pom") in poms and o.get("typ") in ("okno", "przeszklenie"):
                x0, y0, x1, y1 = o["rect"]
                b = max(x1 - x0, y1 - y0) / 1000 - .22
                h = (sum(o["trapez"]) / 2 if "trapez" in o else o["z"][1] - o["z"][0]) / 1000 - .22
                out.append((n, o["strona"], b * h))
    return out


@lru_cache(None)
def zyski(k):
    """Zyski jawne w upalne popołudnie [W], szacunek do doboru. Zwraca wiersze i sumy z żaluzjami opuszczonymi oraz podniesionymi."""
    A = sum(PD.model(int(p[0]) - 1).pomieszczenia()[p].area for p in POKOJE[k]) / 1e6
    q = sum(a * SLONCE[s] * G_SZYBY for _, s, a in szyby(POKOJE[k]))
    w = {"W2": [("2 osoby", 150), ("telewizor i drobny sprzęt", 150), ("przegrody", 5 * A), ("powietrze wentylacyjne", 15)],
         "W3": [("5 osób", 375), ("gotowanie z okapem", 800), ("lodówka, TV, sprzęt", 350), ("światło", 100), ("przegrody", 5 * A), ("powietrze wentylacyjne", 40)],
         "W17": [("2 osoby ćwiczące", 400), ("bieżnia", 600), ("telewizor", 80), ("światło", 100), ("dach i ściany", 15 * A), ("okno dachowe O10d z roletą", 1.39 * .7 * 700 * G_SZYBY * .3), ("powietrze wentylacyjne", 15)]}[k]
    s = sum(v for _, v in w)
    podl = CHLOD_PODLOGI * A
    return dict(A=A, wiersze=w, slonce_zal=q * ZALUZJA, slonce=q, razem=s + q * ZALUZJA, bez_zal=s + q, podloga=podl)


def dlugosc(k):
    """Rura w jedną stronę [m]: bruzda, podłoga, elewacja, podejścia po 0,5 m przy jednostkach."""
    t = T[k]
    pion = abs(t["bruzda"]["z"][1] - t["bruzda"]["z"][0]) + (3060 - 2800 if "strop" in t else 0)
    el = D["elewacja"]
    return (pion + LineString(t["podloga"]).length + (el["x"] - t["podloga"][-1][0]) + el["z"][1] - el["z"][0] + 1000) / 1000


def halas():
    """Poziom dźwięku przy pełnej mocy: L = LwA − 11 + 6 (ściana i grunt) − 20 log r."""
    import sys
    sys.path.insert(0, str(PD.ROOT / "Srodowisko/narzedzia/ogrod"))
    import e6
    x0, y0, x1, y1 = AC["box"]
    y, z = (y0 + y1) / 2, sum(AC["z"]) / 2
    L = lambda r: AC["LwA"] - 5 - 20 * math.log10(r)
    r_gr = (e6.xE(y) - x1) / 1000
    r_ok = math.dist((x1, y, z), (17930, -9485, 4500)) / 1000
    return dict(r_granica=r_gr, L_granica=L(r_gr), r_okno=r_ok, L_okno=L(r_ok))


def kontrole():
    out = []
    a = lambda n, ok, w: out.append((n, bool(ok), w))
    lim = AC["limity"]
    L = {k: dlugosc(k) for k in J}
    a("Długość rur razem", sum(L.values()) <= lim["razem_m"], f"{sum(L.values()):.1f} m z {lim['razem_m']} m")
    a("Najdłuższa rura", max(L.values()) <= lim["jednostka_m"], f"{max(L.values()):.1f} m z {lim['jednostka_m']} m")
    dz = 3230 + J["W17"]["h"] - AC["z"][0]
    a("Różnica wysokości", dz <= lim["wysokosc_m"] * 1000, f"{dz / 1000:.1f} m z {lim['wysokosc_m']} m")
    for k in J:
        z = zyski(k)
        a(f"Moc {k} w upał, żaluzje opuszczone", J[k]["kW"] * 1000 >= z["razem"], f"{z['razem']:.0f} W, jednostka {J[k]['kW'] * 1000:.0f} W")
    s = sum(zyski(k)["razem"] for k in J)
    a("Moc jednostki zewnętrznej", AC["chlod_kW"] * 1000 >= s, f"{s:.0f} W, jednostka {AC['chlod_kW'] * 1000:.0f} W")
    a("Podział mocy przy pracy trzech naraz", all(v * 1000 >= zyski(k)["razem"] for k, v in AC["podzial_kW"].items()),
      ", ".join(f"{k} {v:.2f} kW" for k, v in AC["podzial_kW"].items()))
    amin = (AC["R32_kg"] / (2.5 * .307 ** 1.25 * 1.8)) ** 2        # PN-EN IEC 60335-2-40, jednostka ścienna h0 = 1,8 m
    pow_ = min(PD.model(j["kond"]).pomieszczenia()[j["pom"]].area for j in J.values()) / 1e6
    a("Najmniejszy pokój a ilość R32", pow_ >= amin, f"{pow_:.1f} m², potrzeba {amin:.1f} m²")
    sk = PD.BUD["dach"]
    x17 = J["W17"]["xy"][0] + 399
    luz = sk["kalenica_skrzydla"]["z"] - abs(x17 - sk["kalenica_skrzydla"]["x"]) * sk["spadek"] - sk["grubosc_pion"] - 3230 - J["W17"]["h"] - 149.5
    a("W17: do skosu dachu", luz >= 61, f"{luz:.0f} mm, wymagane 61")
    # jednostki wewnętrzne: meble wysokie, drzwi, sufit
    for k, j in J.items():
        g, wys = obrys(k), {}
        for n, m in C.meble(j["kond"]).items():
            if n in ("B01",):                              # szafa do +2780
                wys[n] = m.distance(g)
        if wys:
            a(f"{k}: odstęp od szafy", min(wys.values()) >= 106, f"{min(wys.values()):.0f} mm, wymagane 106")
        if j["kond"] == 0:
            a(f"{k}: do sufitu", 2800 - j["h"] - j["wym"][2] / 2 >= 61, f"{2800 - j['h'] - j['wym'][2] / 2:.0f} mm, wymagane 61")
    a("W2: nad drzwiami D-1.07", J["W2"]["h"] - 150 >= 2080 + 90, f"spód +{J['W2']['h'] - 150}, otwór drzwi +2080")
    # trasy w podłodze poddasza
    P = {k: LineString(t["podloga"]) for k, t in T.items()}
    b = D["rury"]["wiazka"]
    n = list(P)
    d = min(P[u].distance(P[v]) for i, u in enumerate(n) for v in n[i + 1:])
    a("Wiązki się nie krzyżują", d >= b, f"najmniej {d:.0f} mm między osiami")
    kan = [(k, q.buffer(66, cap_style=2, join_style=2)) for k, l in C.kanaly().items() for q in l]
    trzy, krz = [], set()
    for k, g in P.items():
        g = g.buffer(b / 2, cap_style=2, join_style=2)
        w = [(m, q.intersection(g)) for m, q in kan if q.intersection(g).area > 50]
        krz |= {f"{k} × {m}" for m, _ in w}
        trzy += [f"{k} × {m} × {o}" for i, (m, q) in enumerate(w) for o, r in w[i + 1:] if q.intersection(r).area > 400]
    a("Nad kanałem rekuperacji mieści się wiązka", not trzy and 51 + 32 + 10 <= 140, "razem 93 z 140 mm; " + (", ".join(sorted(krz)) or "bez skrzyżowań"))
    otw = {k: Point(t["strop"]["xy"]).buffer(t["strop"]["d"] / 2) for k, t in T.items() if "strop" in t}
    zle = [f"{k} × {m}" for k, g in otw.items() for m, q in kan if q.intersects(g)]
    zle += [f"{k} × {m}" for k, g in otw.items() for m, v in PD.BUD["belki"].items() if box(*v["rect"]).distance(g) < 50]
    pt = json.loads((C.BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    zle += [f"{k} × {i}" for k, g in otw.items() for i, v in pt.items() if v[4] >= 2750 and g.distance(Point(v[2:4])) < 60]
    a("Otwory w stropie poza belkami, kanałami i puszkami", not zle, ", ".join(zle) or "2 otwory Ø100")
    # rury ogrzewania leżą wyżej, w jastrychu; przecina je tylko zejście W17 w ścianie SP07 i pion skroplin W2
    R1, R0 = PD.model(1).rury(), PD.model(0).rury()
    m = min(q.distance(Point(T["W17"]["podloga"][0])) for q in R1.values())
    a("Zejście W17 z dala od rur CO poddasza", m >= 60, f"{m:.0f} mm")
    x, y, _ = D["skropliny"]["W2"]["syfon"]
    m = min(q.distance(Point(x, y)) for q in R0.values())
    a("Skropliny W2 z dala od rur CO parteru", m >= 60, f"{m:.0f} mm")
    st = [v for v in PD.model(1).D["przejscia"] if "słup" in v[4] or "nadciąg" in v[4]]
    m = min(box(*v[:4]).distance(g) for v in st for g in P.values()) - b / 2
    a("Trasy poza słupami i nadciągiem", m >= 50, f"najmniej {m:.0f} mm")
    # ściany nośne tylko w zapisanych otworach
    prz = []
    for s, g in C.sciany(1):
        if s["klasa"] == "nosna":
            for k, q in P.items():
                c = q.intersection(g)
                if c.length > 1 and not any(c.distance(Point(o["xy"])) < 60 for o in D["otwory"].values()):
                    prz.append(k)
    a("Ściany nośne tylko w uzgadnianych otworach", not prz, ", ".join(prz) or "SP06 i PZ6")
    tr = [v for r in PD.BUD["trzpienie"]["pietro"].values() for v in (r if isinstance(r[0], list) else [r])]
    m = min(box(*v).distance(Point(o["xy"])) - o["d"] / 2 for v in tr for o in D["otwory"].values())
    a("Otwory poza trzpieniami", m >= 50, f"najmniej {m:.0f} mm")
    # skropliny
    s17 = D["skropliny"]["W17"]
    i = 100 * (s17["z"][0] - s17["z"][1]) / LineString(s17["pkt"]).length
    a("Spadek skroplin W17 w podłodze", i >= 1, f"{i:.1f} %, długość {LineString(s17['pkt']).length / 1000:.1f} m")
    x0, y0, x1, y1 = AC["box"]
    ok = min(max(y0 - o[3], o[1] - y1) for o in ([17640, -9169, 17880, -8329], [17640, -12639, 17880, -11839]))
    a("AC-Z między oknami parteru", ok >= 300, f"najmniej {ok:.0f} mm; za jednostką 100 mm")
    return [(n, ok, re.sub(r"(?<![-\d])(\d+)\.(\d)", r"\1,\2", w)) for n, ok, w in out]


def warunki():
    """Sprawdzenia, których geometria nie rozstrzyga: spełnione tylko przy podanym warunku."""
    h = halas()
    return [("Hałas przy granicy działki, pełna moc", f"ok. {h['L_granica']:.0f} dB(A) w odległości {C.L2(h['r_granica'])} m; w dzień do 50, w nocy do 40", "w nocy tryb cichy, pomiar po montażu"),
            ("Hałas przy oknie pokoju 2.05, pełna moc", f"ok. {h['L_okno']:.0f} dB(A) na zewnątrz, {C.L2(h['r_okno'])} m", "wibroizolatory, w nocy tryb cichy")]


if __name__ == "__main__":
    for k in J:
        z = zyski(k)
        print(k, {a: round(v) for a, v in z.items() if a != "wiersze"}, "L", round(dlugosc(k), 1), [(n, s, round(a, 1)) for n, s, a in szyby(POKOJE[k])])
    print(halas())
    for q in kontrole():
        print("OK " if q[1] else "NIE", *q[::2], sep=" | ")
