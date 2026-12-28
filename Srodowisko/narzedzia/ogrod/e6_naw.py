# -*- coding: utf-8 -*-
"""E6 — nawadnianie rev. N: 6 sekcji w zamkniętych pętlach (2 trawnikowe, rośliny wilgociolubne, sucholubne, drzewa z żywopłotem, uprawy jadalne), zraszacze z dyszami rotacyjnymi (wartości katalogowe Hunter MP Rotator przy 2,8 bar / 40 psi,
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
    """Rev. G — trawnik po zmianie rabat: zraszacze tylko na krawędziach i w narożnikach (położenia, łuki i promienie po optymalizacji
    z twardym zakazem wody na taras, ściany i za ogrodzenie). Wąskie pasy 2,2–2,4 m: dwa rzędy na mijankę.
    S1 — pas zachodni + zachodnia część trawnika ogrodowego; S2 — wschodnia część, pas wschodni, trawnik frontowy."""
    hs = [
        H("S1", -1480, 320, -140, 100, 2.8), H("S1", -1480, -2810, -175, 170, 3.3), H("S1", -1480, -8380, -170, 190, 3.9),
        H("S1", -1480, -14470, 160, 230, 3.4), H("S1", -1480, -18100, -175, 190, 2.5), H("S1", -3720, 320, -55, 120, 3.2),
        H("S1", -3760, -5460, -5, 200, 3.0), H("S1", -3750, -11480, 0, 240, 3.1), H("S1", -3730, -16550, -15, 230, 2.6),
        H("S1", -1480, -19460, -50, 100, 8.5), H("S1", 7310, -19460, -90, 180, 8.6), H("S1", -3450, -20340, -5, 250, 2.7),
        H("S1", -2740, -24480, -5, 210, 5.2), H("S1", 3810, -24720, 45, 270, 3.5), H("S1", 4180, -30170, 70, 130, 4.3),
        H("S2", 13130, -19460, -90, 180, 9.1), H("S2", 18310, -19460, -70, 230, 3.5), H("S2", 15200, -26330, 125, 230, 7.1),
        H("S2", 20890, -24660, 170, 160, 6.1), H("S2", 14980, -28810, 150, 170, 3.6), H("S2", 9150, -29390, 90, 220, 7.8),
        H("S2", 18760, -17700, -5, 180, 3.2), H("S2", 18760, -13060, -5, 190, 3.1), H("S2", 18760, -8270, 0, 190, 3.6),
        H("S2", 18760, -2840, -40, 90, 3.4), H("S2", 20850, -15280, -170, 230, 2.5), H("S2", 20830, -10970, -180, 200, 2.5),
        H("S2", 20820, -5520, -175, 210, 2.5), H("S2", 15120, 5340, -90, 170, 6.2), H("S2", 20760, 5190, -130, 100, 8.3),
        H("S2", 13490, -2770, 50, 100, 8.4), H("S2", 20760, -3220, 130, 90, 7.0),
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
PUMP_Q, PUMP_H = 2.5, 4.5           # wymagany punkt pracy pompy DZ-P: m³/h przy bar (na tłoczeniu); rev. M (P-306): 4,2 → 4,8; rev. N: 4,5, bo pierścienie zmniejszyły straty; zapas ≥ 0,5 bar nad S2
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


def _ring(*p):
    return [*p, p[0]]


def mains():
    """Rury sekcji od komory NAW (gł. 0,3 m). Rev. N: każda sekcja jest zamkniętą pętlą — woda dochodzi do każdego punktu z dwóch stron.
    Pierwsza ścieżka to dojście z komory, następne to pierścienie i ich połączenia. S4 i truskawki: rura tam i z powrotem w jednym wykopie."""
    nx, ny = G.NAW
    yN, yR = -19460, G.Y_ROOM + 60
    xw = lambda y: G.xW(y) + 1650 + 60
    xe = lambda y: G.xE(y) - 1650 - 60
    yH = yR + 300
    ySB, ySN = G.Y_SB + 60, G.Y_SN + 60
    yd = 900                                       # przejście pod podjazdem w rurze osłonowej Ø 75
    wr, er = lambda y: xw(y) - 700, lambda y: xe(y) + 700
    return {
        "S1": [[G.NAW, (15140, ny)],
               _ring((15140, ny), (15140, -28790), (13140, -28790), (13140, ySB), (G.X_BAY - 60, ySB), (G.X_BAY - 60, ySN), (3810, ySN), (3810, yR), (-2690, yR), (-2690, -20340),
                     (-3740, -20340), (-3740, 320), (-1480, 320), (-1480, yN), (15140, yN))],
        "S2": [[G.NAW, (15190, ny)],
               _ring((15190, ny), (15190, -28850), (13200, -28850), (13200, -29390), (9150, -29390), (9150, -19520), (18760, -19520), (18760, -2770), (13490, -2770), (13490, 5340),
                     (20760, 5190), (20760, -3220), (20830, -5520), (20850, -15280), (20890, -24660), (20890, yH), (15190, yH)),
               [(18760, -19520), (20867, -19520)]],
        "S3": [[G.NAW, (15080, ny)],
               _ring((15080, ny), (15080, -28900), (13300, -28900), (13300, -30900), (-4050, -30900), (-4050, -24900), (wr(-20300), -20300), (wr(0), 0), (wr(0), yd), (9100, yd), (9100, 4400),
                     (12900, 4400), (12900, 5600), (er(5200), 5200), (er(-19200), yH), (15080, yH)),
               [(11700, 4400), (11700, -1800), (9000, -1800), (9000, yd)]],
        "S4": [[G.NAW, (15040, ny)],
               [(15040, ny), (15040, -28940), (13260, -28940), (13260, -29700), (-2400, -29950), (-3950, -29950), (-3950, -21000), (-3750, -21000), (-3750, -29750), (-2400, -29750),
                (13060, -29500), (13060, -28740), (14840, -28740), (14840, ny), (15040, ny)]],
        "S5": [[G.NAW, (15000, ny)],
               _ring((15000, ny), (15000, -28980), (13220, -28980), (13220, -31450), (-4250, -31450), (-4250, yd + 100), (7950, yd + 100), (7950, 5600), (er(5200) + 200, 5600), (er(-19200) + 200, yH + 60), (15000, yH + 60))],
        "S6": [[G.NAW, (16500, -25490)],
               _ring((16500, -25490), (21900, -25490), (21900, -29500), (17650, -29500), (17650, -26550), (16500, -26550)),
               [(16500, -26550), (14900, -26550), (14900, -29000), (14000, -29000), (14000, -29100), (14800, -29100), (14800, -26450), (16500, -26450)]],
    }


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
          "S2": ("trawnik ogrodowy — część wsch.", "pas wschodni", "trawnik frontowy")}
    nm = {"S1": "trawnik zachodni: pas przy garażu i zachodnia połowa trawnika ogrodowego",
          "S2": "trawnik wschodni: wschodnia połowa ogrodu, pas przy sypialni, trawnik frontowy"}
    out = []
    for s in ("S1", "S2"):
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
        r["loss"] = max(r["straty"].values()) if "straty" in r else hw_loss(r["q"] / 2, r["L"] / 2)
        r["rozrzut"] = max(r["straty"].values()) - min(r["straty"].values()) if "straty" in r else None
        head = 2.8 if r["sec"] in ("S1", "S2") else 1.5
        r["need"] = head + (0.35 if head > 2 else 0.2) + r["loss"] + 0.2 + 0.3 + 0.25      # dysza + regulator + rura + zawór + filtr + podnoszenie
        r["ok"] = r["q"] <= PUMP_Q and r["need"] <= PUMP_H - 0.5
        r["day"] = r["q"] * r["minutes"] / 60 * EVERY[r["every"]]
    return out, ev, w


def one_drip():
    """Wariant odrzucony: jedna sekcja kroplująca (jak w rev. F) — przepływ i skutek dla roślin sucholubnych."""
    z = drip_zones()
    q = ((z["wet"] + z["dry"]) * Q_DRIP + z["hedge"] * Q_HEDGE + z["trees"] * Q_TREE) / 1000
    return q, 2 * ET_BED * 7 / 2, 90 / 60 * Q_DRY          # m³/h; mm/tydzień, które dostałaby szałwia i preriowiec; ile dostają w S4


def water_day(secs):
    d = sum(r["day"] for r in secs)
    return d, G.ZD_V / d, sum(r["minutes"] * EVERY[r["every"]] for r in secs)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    hs = build()
    ev, w, (X, Y, P, M) = evaluate(hs)
    for s in ("S1", "S2"):
        q = [h for h in hs if h["sec"] == s]
        print(s, len(q), "szt.", round(sum(h["q"] for h in q), 2), "m³/h")
    secs, _, _ = sections(hs)
    for r in secs:
        print(r["sec"], r["name"], r["kind"], r["area"], "q %.2f" % r["q"], "min %.0f" % r["minutes"], r["every"], "L %.0f" % r["L"], "strata %.2f" % r["loss"], "potrzeba %.2f bar" % r["need"], r["ok"], "%.2f m³/d" % r["day"])
    print("doba m³, dni z ZD, min/dobę", [round(v, 2) for v in water_day(secs)])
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
