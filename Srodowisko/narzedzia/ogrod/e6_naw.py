# -*- coding: utf-8 -*-
"""E6 — nawadnianie rev. O: 7 sekcji w zamkniętych pętlach (3 trawnikowe, rośliny wilgociolubne, sucholubne, drzewa z żywopłotem, uprawy jadalne), zraszacze z dyszami rotacyjnymi (wartości katalogowe Hunter MP Rotator przy 2,8 bar / 40 psi,
karta HUN-58-0014), symulacja opadu na siatce 0,2 m (równomierność CU, DU), hydraulika i czas pracy. Układ osi 1/A [mm]."""
import math

import numpy as np
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

import e6 as G

GPM = 0.2271            # m³/h na 1 gpm
FT = 0.3048
# model: zakres promienia [m], promień nominalny przy 2,8 bar [m], przepływ [gpm] dla łuków 90/180/210/270/360
MP = {"MP1000": ((2.44, 4.57), 14 * FT, {90: .21, 180: .42, 210: .49, 270: .63, 360: .84}),
      "MP2000": ((3.96, 6.40), 19 * FT, {90: .43, 180: .77, 210: .86, 270: 1.10, 360: 1.48}),
      "MP3000": ((6.71, 9.14), 30 * FT, {90: .86, 180: 1.82, 210: 2.12, 270: 2.73, 360: 3.64})}


def flow(model, arc, R):
    """Przepływ [m³/h]; po zmniejszeniu promienia opad zostaje ten sam, więc q ~ R² (dysze o stałym opadzie)."""
    (rmin, rmax), rn, q = MP[model]
    g = np.interp(arc, list(q), list(q.values()))
    return float(g) * GPM * (R / rn) ** 2


def H(sec, x, y, face, arc, R, model=None):
    """Zraszacz: sekcja, położenie [mm], azymut środka łuku [°, 0 = wschód], łuk [°], promień [m]."""
    if model is None:
        model = "MP1000" if R <= 4.5 else ("MP2000" if R <= 6.4 else "MP3000")
    return dict(sec=sec, xy=(float(x), float(y)), face=face, arc=arc, R=R, model=model)


def build():
    """Rev. O (P-312) — 36 zraszaczy na krawędzi, co najmniej 1 m od siebie trawnika, położenia, łuki i promienie z e6_zraszacze_opt.py (twardy zakaz wody na taras, ściany
    i za ogrodzenie, najsłabsze miejsce co najmniej połowa średniej). Trzy sekcje, każda poniżej 1,5 m³/h, czyli założonej wydajności studni.
    S1 — pas zachodni + zachodnia połowa ogrodu; S2 — wschodnia połowa ogrodu; S7 — pas przy sypialni + trawnik frontowy."""
    hs = [
        H("S1", -1630, 280, -135, 90, 3.3), H("S1", -3770, -2110, -10, 200, 3.2), H("S1", -1480, -4490, -180, 185, 3.3),
        H("S1", -3760, -6940, 0, 205, 3.3), H("S1", -1480, -9410, -180, 175, 3.4), H("S1", -3740, -12010, 0, 240, 3.4),
        H("S1", -1480, -14290, -180, 175, 3.1), H("S1", -3730, -16460, 0, 175, 2.6), H("S1", -1480, -18520, 175, 175, 3.7),
        H("S1", -2660, -24720, 55, 110, 5.9), H("S1", 660, -19460, -95, 195, 6), H("S1", 3810, -25940, 35, 250, 6.4),
        H("S1", 7300, -19460, -90, 180, 7),
        H("S2", 13780, -19460, -90, 180, 8.6), H("S2", 17630, -19460, -85, 195, 2.9), H("S2", 20870, -20070, -100, 90, 2.7),
        H("S2", 9220, -29390, 95, 195, 7.7), H("S2", 15140, -28790, 155, 195, 2.5), H("S2", 15140, -26470, 115, 235, 7.4),
        H("S2", 16340, -24720, -70, 110, 4.8), H("S2", 20890, -23720, -180, 220, 4.8),
        H("S7", 18710, -4320, -10, 170, 3.7), H("S7", 18660, -7490, -5, 170, 3.8), H("S7", 20830, -10320, 175, 205, 2.7),
        H("S7", 18710, -12560, 0, 175, 2.9), H("S7", 20850, -14650, 165, 230, 2.6), H("S7", 18710, -16940, 5, 185, 3),
        H("S7", 20870, -18890, 160, 220, 2.5), H("S7", 13500, 1750, 10, 200, 5), H("S7", 13500, 3340, 95, 95, 2.5),
        H("S7", 16610, -2750, 80, 200, 5.3), H("S7", 17500, 5340, -90, 220, 4.9), H("S7", 18640, 5340, 10, 90, 2.5),
        H("S7", 20760, 4800, 95, 90, 2.5), H("S7", 20780, 1060, -180, 185, 5),
    ]
    cnt = {}
    for h in hs:
        cnt[h["sec"]] = cnt.get(h["sec"], 0) + 1
        h["id"] = f"{h['sec'][1]}.{cnt[h['sec']]:02d}"
        h["q"] = flow(h["model"], h["arc"], h["R"])
    return hs


def sector(h, n=24):
    x, y = h["xy"]
    R = h["R"] * 1000
    if h["arc"] >= 359:
        return Point(x, y).buffer(R, 32)
    a0 = math.radians(h["face"] - h["arc"] / 2)
    a = [a0 + math.radians(h["arc"]) * i / n for i in range(n + 1)]
    return Polygon([(x, y)] + [(x + R * math.cos(t), y + R * math.sin(t)) for t in a])


def allowed(h):
    """Zakaz: woda za ogrodzeniem (granica − 0,10 m) i na tarasie (tolerancja 0,30 m od krawędzi) oraz na ścianach domu."""
    g = sector(h)
    return (g.difference(G.PLOT.buffer(-100)).area < 2e4 and g.intersection(G.TERR.buffer(-300, join_style=2)).area < 1e4
            and g.intersection(G.BLD.buffer(50)).area < 1e4)


ZONES = {  # strefy oceny równomierności
    "pas zachodni przy garażu": box(-6000, -19400, -1400, 1000), "trawnik ogrodowy — część zach.": box(-6000, -33000, 9200, -19400),
    "trawnik ogrodowy — część wsch.": box(9200, -33000, 23000, -19400), "pas wschodni": box(G.X_E2, -19400, 23000, -2840),
    "trawnik frontowy": box(12000, -2840, 23000, 7000)}


def simulate(hs, step=200):
    """Opad [mm/h] na siatce; profil dyszy trójkątny (maksimum przy zraszaczu, zero na końcu promienia) — ostrożniej niż w katalogu."""
    x0, y0, x1, y1 = G.PLOT.bounds
    xs, ys = np.arange(x0, x1, step), np.arange(y0, y1, step)
    X, Y = np.meshgrid(xs, ys)
    P = np.zeros_like(X)
    for h in hs:
        dx, dy = (X - h["xy"][0]) / 1000, (Y - h["xy"][1]) / 1000
        r = np.hypot(dx, dy)
        d = (np.degrees(np.arctan2(dy, dx)) - h["face"] + 180) % 360 - 180
        m = (r < h["R"]) & (np.abs(d) <= h["arc"] / 2 + 1e-6)
        p0 = 6 * h["q"] / (math.radians(h["arc"]) * h["R"] ** 2)          # m/h
        P += np.where(m, p0 * (1 - r / h["R"]), 0) * 1000
    return X, Y, P


def mask(X, Y, g):
    g = prep(g)
    return np.array([[g.contains(Point(x, y)) for x, y in zip(rx, ry)] for rx, ry in zip(X, Y)])


def uniformity(v):
    v = np.sort(v)
    m = v.mean()
    return m, 1 - np.abs(v - m).mean() / m, v[:max(1, len(v) // 4)].mean() / m, v.min()


def evaluate(hs):
    hard, beds, hedges, lawn = G.surfaces()
    X, Y, P = simulate(hs)
    M = mask(X, Y, lawn.buffer(-120, join_style=2))
    out = []
    for nm, z in ZONES.items():
        mz = M & mask(X, Y, z)
        v = P[mz]
        m, cu, du, mn = uniformity(v)
        out.append((nm, mz.sum() * 0.04, m, cu, du, mn))
    cell = 0.04
    total = P.sum() * cell
    ol = (P * M).sum() * cell
    bld = (P * mask(X, Y, G.BLD.buffer(50))).sum() * cell
    hd = (P * mask(X, Y, unary_union([G.TERR, G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.WPATH]))).sum() * cell
    return out, dict(total=total, lawn=ol, beds=(P * mask(X, Y, beds)).sum() * cell, building=bld, hard=hd), (X, Y, P, M)


# ---------------------------------------------------------------- linie kroplujące, drzewa, hydraulika
Q_DRIP = 8.0            # l/h/m² — rabaty wilgociolubne (S3): linia z kompensacją ciśnienia 1,6 l/h co 40 cm, rzędy co 50 cm
Q_DRY = 5.0             # l/h/m² — rabaty sucholubne (S4): 1,0 l/h co 40 cm, rzędy co 50 cm
Q_HEDGE = 8.0           # l/h na 1 m żywopłotu (S5): 2 linie 1,6 l/h co 40 cm po obu stronach pni
Q_TREE = 24.0           # l/h na drzewo (S5): pętla 15 emiterów 1,6 l/h wokół bryły korzeniowej Ø 1,2–1,5 m
Q_VEG = 17.0            # l/h/m² — skrzynie i szklarnia (S6): 2,3 l/h co 33 cm, rzędy co 40 cm
Q_FRUIT = 8.0           # l/h na 1 m rzędu borówek i truskawek (S6): 2,3 l/h co 30 cm
PUMP_Q, PUMP_H = 1.8, 4.5           # wymagany punkt pracy pompy DZ-P: m³/h przy bar (na tłoczeniu); rev. O: 2,5 → 1,8 m³/h po podziale S2; zapas ≥ 20 % przepływu i ≥ 0,5 bar
WELL_Q = 1.5                        # m³/h — założona wydajność studni; żadna sekcja nie bierze więcej (P-312)
PUMP_MIN = 0.4                      # m³/h — poniżej tego przepływu pompa z presostatem zaczyna taktować: S4 idzie razem z S5, dla S6 naczynie przeponowe 24 l
ET_LAWN, ET_BED = 3.6, 3.0          # mm/d — szczyt lata, Białystok (ET0 ok. 4,2 × Kc)
WET = ("KR1", "KR2", "KR3", "T2", "T5", "T6")            # S3
DRY_BEDS = ("GAJ", "GAJ2", "RS", "RW2", "RW")             # tu jest osobna linia S4; kosodrzewina i zioła w pozostałych rabatach są na S3 z co drugim emiterem zaślepionym
DRYC = ("K3", "K4", "KR4", "T7", "B1", "B2", "H1")       # S4; lawenda przy podjeździe bez podlewania


def drip_zones(cv=None):
    """Powierzchnie stref kroplowania z rastra nasadzeń (e6.cover): m² roślin wilgociolubnych i sucholubnych, mb żywopłotu, liczba drzew, mb rzędów owocowych."""
    cv = cv or G.cover()
    sm = lambda cs, bs=None, out=False: sum(r.get(c, 0) for b, r in cv.items() for c in cs if bs is None or ((b in bs) != out))
    return dict(wet=sm(WET) + sm(DRYC, DRY_BEDS, True), dry=sm(DRYC, DRY_BEDS), hedge=G.HEDGES["Ż1"].length / 1000, trees=len(G.TREES),
                veg=sum(r.area for r in G.RAISED) / 1e6 + G.GREENH.area / 1e6 * .5, fruit=5.5 + 2 * 2.7)


X_S12 = 9200                         # granica sekcji S1 / S2 na trawniku ogrodowym
PASS_OK = {"dojście": (("S3", "S5"), G.FPATH), "chodnik przy garażu": (("S3",), G.WPATH)}      # jedyne nawierzchnie, pod którymi wolno przejść, w rurze osłonowej


def _ring(*p):
    return [*p, p[0]]


def _tam_i_z_powrotem(*linie, d=40):
    """Zamknięta pętla z dwóch rur w jednym wykopie (odstęp 2 d) wzdłuż linii i jej odnóg."""
    g = unary_union([LineString(p) for p in linie]).buffer(d, cap_style=2, join_style=2)
    return [tuple(round(v, 1) for v in q) for q in g.exterior.coords]


def _obwod(g):
    g = g.simplify(1)
    return [tuple(round(v, 1) for v in q) for q in g.exterior.coords]


def mains():
    """Rury sekcji od komory NAW (gł. 0,3 m). Rev. O (P-312): pętle trawnika S1, S2, S7 idą krawędzią trawnika przez wszystkie zraszacze.
    Rabaty S3 i drzewa S5 mają po dwie pętle, zachodnią i wschodnią, dlatego żadna rura nie idzie pod podjazdem, placem, tarasem ani placem zabaw.
    Pod dojściem do drzwi i chodnikiem przy garażu: rury osłonowe (przejscia()). Kolejność: dojście, pętla, [dojście, pętla], połączenia."""
    lawn = G.surfaces()[3].buffer(-60, join_style=2)
    x, y = G.NAW
    xe = lambda v: 20822 + (5400 - v) * 130 / 30180                       # krawędź trawnika przy rabacie wschodniej
    L1 = lawn.intersection(box(-6000, -33000, X_S12 - 100, 2000))
    L2 = lawn.intersection(box(X_S12, -33000, 23000, -19460))
    L7 = lawn.intersection(box(13000, -19360, 23000, 7000))
    L1, L2, L7 = (max(getattr(g, "geoms", [g]), key=lambda q: q.area) for g in (L1, L2, L7))
    zach = lambda k: [(x, y), (15140 - 80 * k, y), (15140 - 80 * k, -28790 + 80 * k), (13140 - 80 * k, -28790 + 80 * k)]      # wspólny wykop na zachód
    wsch = lambda k: [(x - 120 + 80 * k, y), (x - 120 + 80 * k, -24720 + 80 * k)]                                                # wspólny wykop na wschód
    F, Rr = 200, 1250                                                     # nitki S3 w rabacie wschodniej, od krawędzi trawnika
    s3w = _ring((12980, -29560), (5700, -29560), (5700, -30800), (-3700, -30800), (-3700, -24600), (-4780, -24600), (-4780, -1400), (-4860, -1400), (-4860, -24690),
                (-3780, -24690), (-3780, -30880), (12980, -30880))
    s3e = _ring((xe(-24500) + F, -24500), (xe(5650) + F, 5650), (13250, 5650), (13250, -400), (9650, -400), (9650, -2000), (8250, -2000), (8250, -250), (11750, -250),
                (11750, 2050), (8100, 2050), (8100, 5400), (9650, 5400), (9650, 2250), (11750, 2250), (11750, 6950), (xe(6950) + Rr, 6950), (xe(-24500) + Rr, -24500))
    s5w = _tam_i_z_powrotem([(12820, -31160), (-4060, -31160), (-4060, -24460), (-4980, -24460), (-4980, -10000)])
    s5e = _tam_i_z_powrotem([(xe(-24300) + 1060, -24300), (xe(6780) + 1060, 6780), (11900, 6780), (11900, -130), (8950, -130)], [(11900, 2380), (9500, 2380), (9500, 5700)])
    s4 = _tam_i_z_powrotem([(12900, -31000), (-3900, -31000), (-3900, -21000)])
    s6a = _ring((16500, -25490), (21900, -25490), (21900, -29500), (17650, -29500), (17650, -26550), (16500, -26550))
    return {
        "S1": [[*zach(1), (13060, -29310), (X_S12 - 100, -29310)], _obwod(L1)],
        "S2": [[(x, y), (15140, y)], _obwod(L2)],
        "S3": [[*zach(2), (12980, -29560)], s3w, [*wsch(1), (xe(-24500) + F, -24640), (xe(-24500) + F, -24500)], s3e,
               [(-4780, -11210), (1500, -11210), (1500, -13200), (-200, -13200), (-200, -11290), (-4780, -11290)]],
        "S4": [[*zach(3), (12900, -30960)], s4],
        "S5": [[*zach(4), (12820, -31120)], s5w, [*wsch(2), (xe(-24300) + 1020, -24560), (xe(-24300) + 1020, -24300)], s5e],
        "S6": [[(x, y), (16500, -25490)], s6a, _tam_i_z_powrotem([(16500, -26500), (14600, -26500), (14600, -29050), (14000, -29050), (14000, -29300)])],
        "S7": [[*wsch(0), (xe(-24720) - 160, -24720), (xe(-19360) - 160, -19360)], _obwod(L7)],
    }


def przejscia():
    """[(sekcja, nawierzchnia, x, y, długość m)] — wszystkie miejsca, gdzie rura idzie pod dojściem albo chodnikiem."""
    out = []
    for s, ps in mains().items():
        for p in ps:
            for nm, (_, g) in PASS_OK.items():
                c = LineString(p).intersection(g)
                out += [(s, nm, round(q.centroid.x), round(q.centroid.y), q.length / 1000) for q in getattr(c, "geoms", [c]) if q.length > 50]
    return out


def kontrola_rur():
    """Błędy tras: rura pod podjazdem, placem, tarasem, placem zabaw lub domem; za płytko odsunięta od pnia; poza działką; pętla niezamknięta; zraszacz obok pętli."""
    err = []
    zak = {"podjazd": G.DRIVE, "plac przy śmietniku": G.YARD, "przejście przy garażu": G.PASS, "taras": G.TERR, "podest": G.LAND, "plac zabaw": G.PLAY, "dom": G.BLD,
           "śmietnik i drewutnia": G.ZG, "żywopłot": G.HEDGE_POLY}
    wew = G.PLOT.buffer(-200)
    for s, ps in mains().items():
        for p in ps:
            g = LineString(p)
            err += [f"{s} pod: {n}" for n, z in zak.items() if g.intersection(z.buffer(-20)).length > 10]
            err += [f"{s} pod: {n}" for n, (ok, z) in PASS_OK.items() if s not in ok and g.intersection(z).length > 50]
            err += [f"{s} {g.distance(Point(q)):.0f} mm od pnia {t}" for _, q, t in G.TREES if g.distance(Point(q)) < 480]
            if not wew.covers(g):
                err.append(f"{s} za blisko ogrodzenia")
        if not any(p[0] == p[-1] for p in ps) or ps[1][0] != ps[1][-1]:
            err.append(f"{s} pętla niezamknięta")
    M = {s: unary_union([LineString(p) for p in ps[1:]]) for s, ps in mains().items()}
    err += [f"{h['id']} poza pętlą" for h in build() if M[h["sec"]].distance(Point(h["xy"])) > 30]
    return sorted(set(err))


def siec(sec, hs, otwarta=False):
    """Ciśnienie w pierścieniu [bar straty od komory do każdego zraszacza]. Węzły: załamania rur i zraszacze; Hazen–Williams, metoda Newtona.
    otwarta=True: ta sama rura zasilana tylko z jednej strony (porównanie z układem gałęziowym)."""
    paths = mains()[sec]
    pts = {h["id"]: Point(h["xy"]) for h in hs if h["sec"] == sec}
    q = {h["id"]: h["q"] for h in hs if h["sec"] == sec}
    joints = [Point(p) for path in paths for p in path]
    nodes, edges, pob = {}, [], {}
    def nid(x, y):
        return nodes.setdefault((round(x), round(y)), len(nodes))
    for path in paths:
        L = LineString(path)
        s = {0.0, L.length}
        for a, b in zip(path[:-1], path[1:]):
            seg, o = LineString([a, b]), sum(LineString([u, v]).length for u, v in zip(path[:-1], path[1:]) if LineString([path[0], u]).length >= 0 and path.index(u) < path.index(a))
            for p in [Point(a), Point(b)] + joints + [p for p in pts.values()]:
                if seg.distance(p) < 300 and (p in joints and seg.distance(p) < 1 or p not in joints):
                    s.add(round(o + seg.project(p), 1))
        s = sorted(s)
        s = [v for i, v in enumerate(s) if i == 0 or v - s[i - 1] > 1]
        c = [L.interpolate(v) for v in s]
        edges += [(nid(a.x, a.y), nid(b.x, b.y), (w - v) / 1000) for a, b, v, w in zip(c[:-1], c[1:], s[:-1], s[1:])]
    xy = np.array(list(nodes), float)
    for k, p in pts.items():
        i = int(np.argmin(np.hypot(xy[:, 0] - p.x, xy[:, 1] - p.y)))
        d = math.dist(xy[i], (p.x, p.y))
        if d > 400:
            raise ValueError(f"{k} poza pierścieniem {d:.0f} mm")
        pob[k] = i
    n, src_ = len(nodes), nid(*paths[0][0])
    def licz(ed, zyje=None):
        A = np.zeros(n)
        for k, i in pob.items():
            A[i] += q[k]
        h = np.zeros(n)
        R = np.array([hw_loss(1.0, l) for *_, l in ed])
        Q = np.full(len(ed), 0.3)
        for _ in range(200):
            M, b = np.zeros((n, n)), -A
            g = 1 / (R * np.maximum(np.abs(Q), 1e-4) ** 0.852)
            for (i, j, _l), c in zip(ed, g):
                M[i, i] += c; M[j, j] += c; M[i, j] -= c; M[j, i] -= c
            M[src_], b[src_] = 0, 0
            M[src_, src_] = 1
            for i in set(range(n)) - (zyje or set(range(n))):      # węzły usuniętych połączeń
                M[i, i] = 1
            h = np.linalg.solve(M, b)
            Qn = np.array([(h[i] - h[j]) * c for (i, j, _l), c in zip(ed, g)])
            if np.abs(Qn - Q).max() < 1e-6:
                break
            Q = (Q + Qn) / 2
        return h, Q
    h, Q = licz(edges)
    if otwarta:                                     # to samo bez połączeń i z pierścieniem zasilanym tylko z jednej strony
        lacza = [LineString(p) for p in paths[2:]]
        ed = [e for e in edges if not any(LineString([xy[e[0]], xy[e[1]]]).interpolate(0.5, normalized=True).distance(g) < 2 for g in lacza)]
        w = nid(*paths[1][0])
        przy = sorted((abs(Q[edges.index(e)]), e) for e in ed if w in e[:2] and src_ not in e[:2])
        ed.remove(przy[0][1])
        zyje = {i for e in ed for i in e[:2]}
        h, _ = licz(ed, zyje)
    return {k: -h[i] for k, i in pob.items()}, sum(e[2] for e in edges)


def plen(paths):
    return sum(LineString(p).length for p in paths) / 1000


def hw_loss(q, L, d=26.0):
    """Strata [bar] w rurze PE (Hazen–Williams, C = 145); q m³/h, L m, d mm (PE 32 × 3,0)."""
    qs = q / 3600
    return 10.67 * L * qs ** 1.852 / (145 ** 1.852 * (d / 1000) ** 4.87) * 0.0981


EVERY = {"co 2. dzień": 0.5, "2 × w tygodniu": 2 / 7, "1 × w tygodniu": 1 / 7, "codziennie": 1.0}


def sections(hs=None):
    hs = hs or build()
    ev, w, _ = evaluate(hs)
    pr = {r[0]: r for r in ev}
    z = drip_zones()
    M = mains()
    zn = {"S1": ("pas zachodni przy garażu", "trawnik ogrodowy — część zach."),
          "S2": ("trawnik ogrodowy — część wsch.",), "S7": ("pas wschodni", "trawnik frontowy")}
    nm = {"S1": "trawnik zachodni: pas przy garażu i zachodnia połowa trawnika ogrodowego",
          "S2": "trawnik ogrodowy, połowa wschodnia", "S7": "trawnik frontowy i pas przy sypialni"}
    out = []
    for s in ("S1", "S2", "S7"):
        q = sum(h["q"] for h in hs if h["sec"] == s)
        a = sum(pr[k][1] for k in zn[s])
        rate = sum(pr[k][1] * pr[k][2] for k in zn[s]) / a
        out.append(dict(sec=s, name=nm[s], kind=f"{sum(h['sec'] == s for h in hs)} zraszaczy", area=f"{a:.0f} m²", q=q, rate=rate,
                        minutes=2 * ET_LAWN / rate * 60 / 0.9, every="co 2. dzień", L=plen(M[s]), straty=siec(s, hs)[0]))
    drip = "linia kroplująca"
    out.append(dict(sec="S3", name="rabaty: hortensje, lilaki, śmiałek, miskant, sesleria (kuchnia z zaworkiem ręcznym)", kind=drip, area=f"{z['wet']:.0f} m²", q=z["wet"] * Q_DRIP / 1000, rate=Q_DRIP,
                    minutes=2 * ET_BED / Q_DRIP * 60, every="co 2. dzień", L=plen(M["S3"])))
    out.append(dict(sec="S4", name="sucholubne w gaju, rabacie płd. i zach.: preriowiec, szałwia, kosodrzewina", kind=drip, area=f"{z['dry']:.0f} m²", q=z["dry"] * Q_DRY / 1000, rate=Q_DRY,
                    minutes=90, every="1 × w tygodniu", L=plen(M["S4"])))
    out.append(dict(sec="S5", name=f"drzewa ({z['trees']} szt.) i żywopłot ({z['hedge']:.0f} m)", kind="pętle i 2 linie kroplujące", area=f"{z['hedge']:.0f} m + {z['trees']} szt.",
                    q=(z["hedge"] * Q_HEDGE + z["trees"] * Q_TREE) / 1000, rate=0.0, minutes=100, every="2 × w tygodniu", L=plen(M["S5"])))
    out.append(dict(sec="S6", name="jadalne: 3 skrzynie, szklarnia, truskawki, borówki (osobny zawór ręczny)", kind=drip, area=f"{z['veg']:.0f} m² + {z['fruit']:.0f} m rzędów",
                    q=(z["veg"] * Q_VEG + z["fruit"] * Q_FRUIT) / 1000, rate=Q_VEG, minutes=20, every="codziennie", L=plen(M["S6"])))
    for r in out:
        # zraszacze: najgorszy punkt policzonego pierścienia; linie kroplujące: połowa przepływu na połowie pierścienia
        r["loss"] = max(r["straty"].values()) if "straty" in r else hw_loss(r["q"] / 2, r["L"] / 2, 26.0 if r["sec"] == "S3" else 20.4)      # S4–S6: PE 25
        r["rozrzut"] = max(r["straty"].values()) - min(r["straty"].values()) if "straty" in r else None
        head = 2.8 if r["sec"] in ("S1", "S2", "S7") else 1.5
        r["need"] = head + (0.35 if head > 2 else 0.2) + r["loss"] + 0.2 + 0.3 + 0.25      # dysza + regulator + rura + zawór + filtr + podnoszenie
        r["ok"] = r["q"] <= min(PUMP_Q / 1.2, WELL_Q) and r["need"] <= PUMP_H - 0.5
        r["day"] = r["q"] * r["minutes"] / 60 * EVERY[r["every"]]
    return out, ev, w


def one_drip():
    """Wariant odrzucony: jedna sekcja kroplująca (jak w rev. F) — przepływ i skutek dla roślin sucholubnych."""
    z = drip_zones()
    q = ((z["wet"] + z["dry"]) * Q_DRIP + z["hedge"] * Q_HEDGE + z["trees"] * Q_TREE) / 1000
    return q, 2 * ET_BED * 7 / 2, 90 / 60 * Q_DRY          # m³/h; mm/tydzień, które dostałaby szałwia i preriowiec; ile dostają w S4


# dni pracy w tygodniu szczytu (0 = poniedziałek): trawnik zachodni i rabaty na zmianę z resztą trawnika, drzewa dwa razy, sucholubne raz razem z drzewami
def dzien(d):
    s = ["S1", "S3"] if d % 2 == 0 else ["S2", "S7"]
    return s + (["S5"] if d % 7 in (1, 4) else []) + (["S4"] if d % 7 == 1 else []) + ["S6"]


DOLEWKA = dict(start=2.5, stop=2.8, pilny=1.0, godz=5.0, m3=4.0)       # m³, m³, m³, h na dobę, m³ na dobę


def bilans_zrodla(secs, q_st, dni=21, v0=2.5):
    """Zbiornik minuta po minucie w suszy bez kropli deszczu: podlewanie od 3:30, dolewka ze studni o wydajności q_st. Zwraca minimum [m³], największy dobowy pobór podlewania [m³]
    i największy dobowy czas pracy pompy studni [h]."""
    R = {r["sec"]: r for r in secs}
    v, vmin, dmax, hmax, leje = v0, v0, 0, 0, False
    for d in range(dni):
        plan = []
        for s in dzien(d):
            if s != "S4":                                              # S4 idzie razem z S5
                plan += [R[s]["q"] + (R["S4"]["q"] if s == "S5" and "S4" in dzien(d) else 0)] * round(R[s]["minutes"])
        zuz, czas = 0, 0
        for m in range(1440):
            q = plan[m - 210] if 210 <= m < 210 + len(plan) else 0
            leje = (leje or v < DOLEWKA["start"]) and v < DOLEWKA["stop"] and czas < DOLEWKA["godz"] * 60 and czas * q_st / 60 < DOLEWKA["m3"]
            v += (q_st * leje - q) / 60
            czas += leje
            zuz += q / 60
            vmin = min(vmin, v)
        dmax, hmax = max(dmax, zuz), max(hmax, czas / 60)
    return vmin, dmax, hmax


def water_day(secs):
    d = sum(r["day"] for r in secs)
    return d, G.ZD_V / d, sum(r["minutes"] * EVERY[r["every"]] for r in secs)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    hs = build()
    ev, w, (X, Y, P, M) = evaluate(hs)
    print("trasy:", kontrola_rur() or "OK")
    for q in przejscia():
        print("  przejście", q)
    for s in ("S1", "S2", "S7"):
        q = [h for h in hs if h["sec"] == s]
        print(s, len(q), "szt.", round(sum(h["q"] for h in q), 2), "m³/h")
    secs, _, _ = sections(hs)
    for r in secs:
        print(r["sec"], r["name"], r["kind"], r["area"], "q %.2f" % r["q"], "min %.0f" % r["minutes"], r["every"], "L %.0f" % r["L"], "strata %.2f" % r["loss"], "potrzeba %.2f bar" % r["need"], r["ok"], "%.2f m³/d" % r["day"])
    print("doba m³, dni z ZD, min/dobę", [round(v, 2) for v in water_day(secs)])
    for q in (0.5, 0.6, 0.8, 1.0, 1.5):
        print("studnia %.1f m³/h: najniżej w zbiorniku %.2f m³, najwięcej na dobę %.2f m³, pompa studni do %.1f h" % (q, *bilans_zrodla(secs, q)))
    for s in ("S1", "S2", "S7"):
        a, b = (siec(s, hs, o)[0] for o in (False, True))
        print(s, "różnica ciśnienia: pętla %.3f, jedna strona %.3f bar" % (max(a.values()) - min(a.values()), max(b.values()) - min(b.values())))
    print("niedozwolone:", [h["id"] for h in hs if not allowed(h)])
    for r in ev:
        print("%-32s %6.1f m²  śr %.1f mm/h  CU %.0f %%  DU %.0f %%  min %.1f" % (r[0], r[1], r[2], r[3] * 100, r[4] * 100, r[5]))
    print({k: round(v / w["total"] * 100, 1) for k, v in w.items()}, round(w["total"] / 1000, 2))
    if len(sys.argv) > 1:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(11, 15))
        pm = ax.pcolormesh(X, Y, np.where(M, P, np.nan), vmin=0, vmax=25, cmap="turbo_r")
        plt.colorbar(pm)
        bx, by = G.BLD.exterior.xy
        ax.plot(bx, by, "k")
        for h in hs:
            sx, sy = sector(h).exterior.xy
            ax.plot(sx, sy, lw=0.4, color="gray")
            ax.plot(*h["xy"], "r.")
            ax.text(*h["xy"], h["id"], fontsize=6)
        ax.set_aspect("equal")
        fig.savefig(sys.argv[1], dpi=80, bbox_inches="tight")
