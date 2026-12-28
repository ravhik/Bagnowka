# -*- coding: utf-8 -*-
"""E6 — nawadnianie rev. P: 6 sekcji (3 trawnikowe w zamkniętych pętlach, rabaty wschodnie i frontowe, rabaty zachodnie i południowe z żywopłotem, uprawy jadalne), zraszacze z dyszami rotacyjnymi (wartości katalogowe Hunter MP Rotator przy 2,8 bar / 40 psi,
karta HUN-58-0014), symulacja opadu na siatce 0,2 m (równomierność CU, DU), hydraulika i czas pracy. Układ osi 1/A [mm]."""
import math

import numpy as np
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import nearest_points, unary_union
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
    """Rev. P (P-314) — 46 zraszaczy w narożach i na krawędziach trawnika, łuki tylko 90, 180 i 270°, położenia co 10 cm i zasięgi co 0,1 m z e6_zraszacze_opt.py.
    Zasięg żadnego nie zachodzi na dom, nawierzchnię, plac zabaw, żwir ani za ogrodzenie (poza_dozwolonym). W wąskich pasach drugi rząd stoi tuż za krawędzią trawnika, w rabacie
    (15 cm od zachodu, ok. 35 cm od wschodu): dysza ma najmniej 2,5 m, a pas 2,2–2,4 m. Każda sekcja poniżej 1,5 m³/h, czyli założonej wydajności studni.
    S1 — pas zachodni + zachodnia połowa ogrodu; S2 — wschodnia połowa ogrodu; S5 — pas przy sypialni + trawnik frontowy."""
    hs = [
        H("S1", 3810, -30170, 45, 90, 8), H("S1", 3810, -24720, 45, 270, 5.2), H("S1", -900, -24720, 90, 180, 4.3),
        H("S1", -2690, -24720, 45, 90, 3.8), H("S1", -3950, -19500, 0, 180, 2.5), H("S1", -3950, -16050, 0, 180, 2.5),
        H("S1", -3950, -12650, 0, 180, 2.5), H("S1", -3950, -9100, 0, 180, 2.5), H("S1", -3950, -5800, 0, 180, 2.5),
        H("S1", -3950, -2600, 0, 180, 2.5), H("S1", -3950, 280, -45, 90, 2.5), H("S1", -1480, 280, -135, 90, 2.7),
        H("S1", -1480, -2800, 180, 180, 2.9), H("S1", -1480, -5940, 180, 180, 3.1), H("S1", -1480, -9190, 180, 180, 3.2),
        H("S1", -1480, -12530, 180, 180, 3.4), H("S1", -1480, -16070, 180, 180, 3.3), H("S1", -1480, -19460, -135, 270, 3.3),
        H("S1", 1500, -19460, -90, 180, 4.7), H("S1", 8300, -19460, -90, 180, 7),
        H("S2", 15140, -28790, 135, 90, 8), H("S2", 13140, -29390, 135, 90, 8), H("S2", 9200, -29390, 90, 180, 4),
        H("S2", 10300, -19460, -90, 180, 7.2), H("S2", 16100, -19460, -90, 180, 4.8), H("S2", 21100, -21200, 180, 180, 3),
        H("S2", 20890, -24720, 135, 90, 3.6), H("S2", 18200, -24720, 90, 180, 4.1), H("S2", 15140, -24720, 135, 270, 4.1),
        H("S5", 18760, -19460, -45, 270, 3.7), H("S5", 18710, -16400, 0, 180, 2.8), H("S5", 18710, -13580, 0, 180, 3.2),
        H("S5", 18710, -10330, 0, 180, 3.7), H("S5", 18710, -6590, 0, 180, 3.7), H("S5", 18710, -2750, 45, 270, 3.6),
        H("S5", 13500, -2750, 45, 90, 8), H("S5", 13500, 1900, 0, 180, 4.7), H("S5", 13500, 5340, -45, 90, 2.5),
        H("S5", 16800, 5340, -90, 180, 2.5), H("S5", 20760, 5340, -135, 90, 7.8), H("S5", 20780, 1700, 180, 180, 5),
        H("S5", 21230, -3900, 180, 180, 2.5), H("S5", 21230, -7060, 180, 180, 2.6), H("S5", 21230, -10700, 180, 180, 2.6),
        H("S5", 21230, -14340, 180, 180, 2.5), H("S5", 21230, -17500, 180, 180, 2.5),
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


_ZAKAZ = {}


def zakazane():
    """Wszystko, na co nie wolno lać: dom, nawierzchnie, opaska, plac zabaw, żwir warzywnika, budowle (pełna lista hard z e6.surfaces) i teren za ogrodzeniem."""
    if not _ZAKAZ:
        hard = G.surfaces()[0]
        _ZAKAZ["g"] = unary_union([g.buffer(0) for g in hard.values()] + [G.BLD]).buffer(-5, join_style=2)
        _ZAKAZ["dzialka"] = G.PLOT.buffer(-100, join_style=2)
        _ZAKAZ["p"] = prep(_ZAKAZ["g"])
    return _ZAKAZ


def poza_dozwolonym(h):
    """Powierzchnia zasięgu [m²] na nawierzchni lub budynku oraz za ogrodzeniem. Ma być zero."""
    z, g = zakazane(), sector(h, 60)
    return (g.intersection(z["g"]).area + g.difference(z["dzialka"]).area) / 1e6


def allowed(h):
    return poza_dozwolonym(h) < 1e-4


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
    hd = (P * mask(X, Y, unary_union([G.TERR, G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.WPATH, G.PLAY, *G.surfaces()[0].values()]))).sum() * cell
    return out, dict(total=total, lawn=ol, beds=(P * mask(X, Y, beds)).sum() * cell, building=bld, hard=hd), (X, Y, P, M)


# ---------------------------------------------------------------- linie kroplujące, drzewa, hydraulika
Q_M = {"S3": 1.6 / 0.4, "S4": 1.6 / 0.4, "S6": 2.3 / 0.33}      # l/h na 1 m linii z kompensacją ciśnienia: rabaty 1,6 l/h co 40 cm, jadalne 2,3 l/h co 33 cm
PUMP_Q, PUMP_H = 1.8, 4.5           # wymagany punkt pracy pompy DZ-P: m³/h przy bar (na tłoczeniu); rev. O: 2,5 → 1,8 m³/h po podziale S2; zapas ≥ 20 % przepływu i ≥ 0,5 bar
WELL_Q = 1.5                        # m³/h — założona wydajność studni; żadna sekcja nie bierze więcej (P-312)
PUMP_MIN = 0.4                      # m³/h — poniżej tego przepływu pompa z presostatem zaczyna taktować: dla S6 naczynie przeponowe 24 l
ET_LAWN, ET_BED = 3.6, 3.0          # mm/d — szczyt lata, Białystok (ET0 ok. 4,2 × Kc)
DRY_BEDS = ("GAJ", "GAJ2", "RS", "RW2", "RW")
DRYC = ("K3", "K4", "KR4", "T7", "B1", "B2", "H1")       # rośliny sucholubne: rura bez emiterów, na dwa pierwsze sezony kroplowniki wpinane; lawenda przy podjeździe bez podlewania
D_EDGE, D_ROW = 200, 500             # linia 20 cm od krawędzi rabaty, rzędy nie rzadziej niż co 50 cm
RING = 250                           # pętla trawnika 25 cm od jego krawędzi; zraszacz łączy z nią przegub
X_S12 = 9150                         # granica sekcji S1 / S2 na trawniku ogrodowym
PASS_OK = {"dojście": (("S3",), G.FPATH), "chodnik przy garażu": (("S4",), G.WPATH)}      # jedyne nawierzchnie, pod którymi wolno przejść, w rurze osłonowej


def _wiel(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e4]


def _lin(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "LineString" and q.length > 1]


def _suche():
    """Plamy roślin sucholubnych w rabatach: tu linia idzie bez emiterów."""
    return unary_union([Point(p).buffer(max(260, G.PLANTS[c][6] * 560)) for c, p, b in G.plantings() if c in DRYC and b in DRY_BEDS]).buffer(80).buffer(-80)


def ruszt(sec, nazwa, pole, os_, d=D_EDGE, s=D_ROW, suche=None, r_drz=600):
    """Zamknięty ruszt kroplujący: linia obwodowa d mm od krawędzi pola i równoległe rzędy co najwyżej s mm wpięte w nią z obu stron. Przy pniu rząd rozchodzi się w pętlę o promieniu r_drz."""
    drz = [(p, r_drz) for _, p, _ in G.TREES if pole.buffer(100).contains(Point(p))]
    rab = unary_union(list(G.BEDS.values())).buffer(-60, join_style=2)                # pętla przy pniu nie wychodzi z rabaty
    petle = [Point(p).buffer(r, 32).intersection(rab) for p, r in drz]
    tarcze = unary_union(petle) if drz else Polygon()
    linie, obwody = [], []
    for w in _wiel(pole.buffer(-d, join_style=2)):
        w = w.simplify(2)
        obw = LineString(w.exterior.coords)
        obwody.append(obw)
        x0, y0, x1, y1 = w.bounds
        a, b = (x0, x1) if os_ == "y" else (y0, y1)
        n = max(1, math.ceil((b - a) / s - .02))
        rz = []
        for i in range(1, n):
            v = a + (b - a) * i / n
            l = LineString([(v, y0 - 10), (v, y1 + 10)] if os_ == "y" else [(x0 - 10, v), (x1 + 10, v)]).intersection(w)
            rz += [q for q in _lin(l) if q.length > 500 and obw.distance(q.interpolate(.5, normalized=True)) > 150]
        for l in [obw] + rz:
            linie += _lin(l.difference(tarcze))
    kola = [LineString(g.exterior.coords) for g in petle]
    linie += kola
    sl = []
    if suche is not None:
        sl = [q for l in linie if l not in kola for q in _lin(l.intersection(suche)) if q.length > 250]
        if sl:
            m = unary_union([q.buffer(5) for q in sl])
            linie = [q for l in linie for q in _lin(l.difference(m))]
    return dict(sec=sec, nazwa=nazwa, linie=linie, slepe=sl, obwody=obwody, drzewa=drz, pole=pole)


_KROP = []


def kroplowanie():
    """Wszystkie ruszty z rzeczywistą geometrią: S3 — rabaty wschodnie i frontowe, S4 — zachodnie, południowe, żywopłot i rabata przy kuchni, S6 — uprawy jadalne."""
    if _KROP:
        return _KROP
    B = G.BEDS
    hed = G.HEDGE_POLY.buffer(60, join_style=2)
    su = _suche()
    hard = unary_union([g.buffer(0) for g in G.surfaces()[0].values()])
    out = [ruszt("S3", "RE", B["RE"].intersection(box(21250, -33000, 23000, 5400)), "y", s=450),
           ruszt("S3", "RF1", B["RF1"], "x"), ruszt("S3", "RF2", B["RF2"], "y"),
           ruszt("S3", "RISL", B["RISL"].difference(G.DRY).difference(hard), "y"), ruszt("S3", "RISL2", B["RISL2"].difference(hard), "y"),
           ruszt("S4", "RW", unary_union([B["RW"], B["RW2"]]).intersection(box(-6000, -24780, -4150, 400)).union(B["RW2"]).buffer(1, join_style=2).difference(G.ROBOT.buffer(20, join_style=2)), "y", suche=su, r_drz=450),
           ruszt("S4", "GAJ", B["GAJ"].difference(hed), "y", suche=su, r_drz=550),
           ruszt("S4", "GAJ2", B["GAJ2"].difference(hed), "x", suche=su, r_drz=550), ruszt("S4", "RS", B["RS"].difference(hed), "x", suche=su),
           ruszt("S4", "KBED", B["KBED"].difference(hard), "y")]
    zy = LineString(G.HEDGES["Ż1"].buffer(200, cap_style=2, join_style=2).exterior.coords)
    out.append(dict(sec="S4", nazwa="Ż1", linie=[zy], slepe=[], obwody=[zy], drzewa=[], pole=G.HEDGE_POLY))
    out += [ruszt("S6", f"skrzynia {i + 1}", g, "y", s=420) for i, g in enumerate(G.RAISED)] + [ruszt("S6", "truskawki", G.STRAW, "y")]
    gx0, gy0, gx1, gy1 = G.GREENH.bounds
    out += [ruszt("S6", "szklarnia płn.", box(gx0 + 100, gy1 - 900, gx1 - 100, gy1 - 100), "x"), ruszt("S6", "szklarnia płd.", box(gx0 + 100, gy0 + 100, gx1 - 100, gy0 + 900), "x"),
            ruszt("S6", "borówki", G.BOR, "x", d=450, s=600)]
    _KROP.extend(out)
    return _KROP


def dl_kropl(sec=None, slepe=False):
    """Długość linii kroplujących [m] z narysowanej geometrii."""
    return sum(l.length for r in kroplowanie() if sec in (None, r["sec"]) for l in r["slepe" if slepe else "linie"]) / 1000


def _obwod(g, start=None):
    """Zamknięty pierścień; start — punkt, od którego się zaczyna (wpięcie rury z komory)."""
    q = list(g.simplify(1).exterior.coords)[:-1]
    if start is not None:
        l = LineString([*q, q[0]])
        s = l.project(Point(start))
        p = l.interpolate(s)
        k = next(i for i in range(len(q)) if LineString([q[i], (*q, q[0])[i + 1]]).distance(p) < 1)
        q = [(p.x, p.y)] + q[k + 1:] + q[:k + 1]
    q = [(float(round(x)), float(round(y))) for x, y in q]
    return [*q, q[0]]


def _xe(y, d=0):
    return 20822 + (5400 - y) * 130 / 30180 - d                       # krawędź trawnika przy rabacie wschodniej, d mm w głąb trawnika


def mains():
    """Rury sekcji od komory NAW, gł. 0,3 m. Rev. P (P-314). Trawnik: [dojście, zamknięta pętla] 25 cm od krawędzi. Rabaty: przewód zasilający w tym samym wykopie, 12 cm od krawędzi trawnika;
    ruszty kroplujące (kroplowanie()) są zamknięte i wpięte w niego odcinkami z wpiecia(). Pod podjazdem, placem, tarasem i placem zabaw nic nie idzie."""
    lawn = G.surfaces()[3].buffer(-RING, join_style=2)
    x0, y0, x1, y1 = G.NAW_BOX.bounds
    reg = lambda *b: max(_wiel(lawn.intersection(box(*b))), key=lambda q: q.area)
    L1, L2, L5 = reg(-6000, -33000, X_S12 - 80, 2000), reg(X_S12 + 80, -33000, 23000, -19480), reg(13000, -19320, 23000, 7000)
    zach = lambda y, d: [(x0, y), (15200 - d, y), (15200 - d, -28850 + d), (13200 - d, -28850 + d), (13200 - d, -29450 + d)]      # wspólny wykop na zachód, d od krawędzi trawnika
    a1 = [*zach(-25600, 390), (X_S12 - 80, -29450 + 390)]
    a5 = [(x0 + 120, y1), (x0 + 120, -24780 + 390), (_xe(-24390, 390), -24390), (_xe(-19320, 390), -19320)]
    s3 = [(x0 + 280, y1), (x0 + 280, -24660), (_xe(-24660, 120), -24660), (_xe(5280, 120), 5280), (13560, 5280), (13560, -250), (9500, -250)]
    s4 = [*zach(-25900, 120), (5480, -29330), (5480, -30110), (3870, -30110), (3870, -31180), (-4150, -31180), (-4150, -24500)]
    s6 = [(x1, -25490), (21900, -25490), (21900, -29500), (17650, -29500), (17650, -26550), (16500, -26550), (16500, -25490)]
    r1, r2, r5 = _obwod(L1, a1[-1]), _obwod(L2, (14950, -25750)), _obwod(L5, a5[-1])
    a1[-1], a5[-1] = r1[0], r5[0]                                     # dojście kończy się dokładnie w trójniku pętli
    return {"S1": [a1, r1], "S2": [[(x0, -25750), r2[0]], r2],
            "S3": [s3, [(13560, 2150), (9500, 2150)]], "S4": [s4, [(-4150, -11210), (-140, -11210)]],
            "S5": [a5, r5], "S6": [s6, [(16500, -26550), (14500, -26550), (14500, -29050), (14200, -29050), (14200, -29400)]]}


WPIECIA = {"RE": [(20900, -24000), (20900, -9500), (20800, 4900)], "RF1": [(14900, 5280), (20300, 5280)], "RF2": [(13560, 4800), (13560, 800)], "RISL": [(9500, 2150)], "RISL2": [(9500, -250)],
           "RS": [(12600, -29330), (5480, -29900)], "GAJ2": [(3400, -31180), (-2300, -31180)], "GAJ": [(-4150, -29000), (-4150, -25500)], "RW": [(-4150, -24500)],
           "Ż1": [(3870, -31180), (-4150, -31180)], "KBED": [(-140, -11210)], "truskawki": [(14200, -29400)], "borówki": [(16500, -25490), (21900, -25490)],
           "skrzynia 1": [(17850, -29500)], "skrzynia 2": [(19300, -29500)], "skrzynia 3": [(21100, -29500)], "szklarnia płn.": [(21900, -27300)], "szklarnia płd.": [(21900, -28600)]}


def wpiecia():
    """[(sekcja, ruszt, odcinek PE 20)] — trójnik na przewodzie sekcji → najbliższy punkt rusztu."""
    out = []
    for r in kroplowanie():
        M_ = unary_union([LineString(p) for p in mains()[r["sec"]]])
        g = unary_union(r["linie"] + r["slepe"])
        for p in WPIECIA[r["nazwa"]]:
            a = M_.interpolate(M_.project(Point(p))) if M_.geom_type == "LineString" else min((q.interpolate(q.project(Point(p))) for q in M_.geoms), key=lambda v: v.distance(Point(p)))
            b = nearest_points(g, a)[0]
            out.append((r["sec"], r["nazwa"], LineString([a, b]) if a.distance(b) > 1 else None))
    return out


def przeguby(hs=None):
    """{zraszacz: odcinek od pętli do zraszacza (rura elastyczna z dwoma kolankami)}"""
    M_ = mains()
    out = {}
    for h in hs or build():
        g = LineString(M_[h["sec"]][1])
        p = Point(h["xy"])
        out[h["id"]] = LineString([g.interpolate(g.project(p)), p])
    return out


def przejscia():
    """[(sekcja, nawierzchnia, x, y, długość m)] — wszystkie miejsca, gdzie rura idzie pod dojściem albo chodnikiem."""
    out = []
    for s, ps in mains().items():
        for p in ps:
            for nm, (_, g) in PASS_OK.items():
                c = LineString(p).intersection(g)
                out += [(s, nm, round(q.centroid.x), round(q.centroid.y), q.length / 1000) for q in getattr(c, "geoms", [c]) if q.length > 50]
    return out


def strefy_zabaw():
    return unary_union([z for *_, z in G.EQUIP])


def kontrola_rur():
    """Błędy tras: rura pod podjazdem, placem, tarasem, placem zabaw lub domem; za płytko odsunięta od pnia; poza działką; pętla niezamknięta; zraszacz obok pętli."""
    err = []
    zak = {"podjazd": G.DRIVE, "plac przy śmietniku": G.YARD, "przejście przy garażu": G.PASS, "taras": G.TERR, "podest": G.LAND, "plac zabaw": G.PLAY, "dom": G.BLD,
           "śmietnik i drewutnia": G.ZG, "stacja robota": G.ROBOT, "żywopłot": G.HEDGE_POLY}
    wew = G.PLOT.buffer(-200)
    for s, ps in mains().items():
        for p in ps:
            g = LineString(p)
            err += [f"{s} pod: {n}" for n, z in zak.items() if g.intersection(z.buffer(-20)).length > 10]
            err += [f"{s} pod: {n}" for n, (ok, z) in PASS_OK.items() if s not in ok and g.intersection(z).length > 50]
            err += [f"{s} {g.distance(Point(q)):.0f} mm od pnia {t}" for _, q, t in G.TREES if g.distance(Point(q)) < 480]
            if not wew.covers(g):
                err.append(f"{s} za blisko ogrodzenia")
        if s in ("S1", "S2", "S5") and ps[1][0] != ps[1][-1]:
            err.append(f"{s} pętla niezamknięta")
    err += [f"{k} przegub {g.length:.0f} mm" for k, g in przeguby().items() if g.length > 700]
    err += [f"{r['nazwa']} ruszt otwarty" for r in kroplowanie() if not r["obwody"] or any(o.coords[0] != o.coords[-1] for o in r["obwody"])]
    err += [f"{n} wpięcie {g.length:.0f} mm" for _, n, g in wpiecia() if g is not None and g.length > 1400]
    zr = [Point(h["xy"]) for h in build()]
    sz = strefy_zabaw()
    err += [f"{h['id']} w strefie bezpieczeństwa zabawek" for h in build() if sz.buffer(100).contains(Point(h["xy"]))]
    err += [f"{h['id']} łuk {h['arc']}°" for h in build() if h["arc"] not in (90, 180, 270)]
    err += [f"{h['id']} {Point(h['xy']).distance(Point(q)) / 1000:.2f} m od pnia {t}" for h in build() for _, q, t in G.TREES if Point(h["xy"]).distance(Point(q)) < 600]
    for r in kroplowanie():
        g = unary_union(r["linie"] + r["slepe"])
        err += [f"{r['nazwa']} linia pod: {n}" for n, z in zak.items() if n != "żywopłot" and g.intersection(z.buffer(-20)).length > 10]
        err += [f"{r['nazwa']} linia poza rabatą"] if not r["pole"].buffer(700 if r["drzewa"] else 20).covers(g) else []
        err += [f"{r['nazwa']} linia {g.distance(Point(q)):.0f} mm od pnia {t}" for _, q, t in G.TREES if g.distance(Point(q)) < 200]
        err += [f"{r['nazwa']} linia na zraszaczu"] if any(g.distance(p) < 100 for p in zr) else []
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
                if p in joints and seg.distance(p) < 1 or p not in joints and seg.distance(p) < 700:
                    s.add(round(o + seg.project(p), 1))
        s = sorted(s)
        s = [v for i, v in enumerate(s) if i == 0 or v - s[i - 1] > 1]
        c = [L.interpolate(v) for v in s]
        edges += [(nid(a.x, a.y), nid(b.x, b.y), (w - v) / 1000) for a, b, v, w in zip(c[:-1], c[1:], s[:-1], s[1:])]
    xy = np.array(list(nodes), float)
    for k, p in pts.items():
        i = int(np.argmin(np.hypot(xy[:, 0] - p.x, xy[:, 1] - p.y)))
        d = math.dist(xy[i], (p.x, p.y))
        if d > 750:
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


EVERY = {"co 2. dzień": 0.5, "codziennie": 1.0}


def sections(hs=None):
    hs = hs or build()
    ev, w, _ = evaluate(hs)
    pr = {r[0]: r for r in ev}
    M = mains()
    zn = {"S1": ("pas zachodni przy garażu", "trawnik ogrodowy — część zach."),
          "S2": ("trawnik ogrodowy — część wsch.",), "S5": ("pas wschodni", "trawnik frontowy")}
    nm = {"S1": "trawnik: pas przy garażu i zachodnia połowa ogrodu", "S2": "trawnik: wschodnia połowa ogrodu", "S5": "trawnik: front i pas przy sypialni"}
    kr = {"S3": "rabaty wschodnie i frontowe", "S4": "rabaty zachodnie, południowe i przy kuchni, żywopłot", "S6": "skrzynie, szklarnia, truskawki, borówki (osobny zawór ręczny)"}
    out = []
    for s in ("S1", "S2", "S3", "S4", "S5", "S6"):
        if s in zn:
            q = sum(h["q"] for h in hs if h["sec"] == s)
            a = sum(pr[k][1] for k in zn[s])
            rate = sum(pr[k][1] * pr[k][2] for k in zn[s]) / a
            out.append(dict(sec=s, name=nm[s], kind=f"{sum(h['sec'] == s for h in hs)} zraszaczy", area=f"{a:.0f} m²", q=q, rate=rate,
                            minutes=2 * ET_LAWN / rate * 60 / 0.9, every="co 2. dzień", L=plen(M[s]), straty=siec(s, hs)[0]))
        else:
            q, a = dl_kropl(s) * Q_M[s] / 1000, sum(r["pole"].area for r in kroplowanie() if r["sec"] == s) / 1e6
            nd = sum(len(r["drzewa"]) for r in kroplowanie() if r["sec"] == s)
            out.append(dict(sec=s, name=kr[s] + (f", {nd} drzew" if nd > 4 else f", {nd} drzewa" if nd else ""), kind="linia kroplująca", area=f"{dl_kropl(s):.0f} m linii", q=q, rate=q * 1000 / a,
                            minutes=20 if s == "S6" else 2 * ET_BED / (q * 1000 / a) * 60, every="codziennie" if s == "S6" else "co 2. dzień", L=plen(M[s])))
    for r in out:
        # zraszacze: najgorszy punkt policzonej pętli; rabaty: cały przepływ na całej długości przewodu (z zapasem, bo po drodze ubywa wody)
        r["loss"] = max(r["straty"].values()) if "straty" in r else hw_loss(r["q"] * .6, r["L"], 26.0 if r["sec"] != "S6" else 20.4)
        r["rozrzut"] = max(r["straty"].values()) - min(r["straty"].values()) if "straty" in r else None
        head = 2.8 if "straty" in r else 1.5
        r["need"] = head + (0.35 if head > 2 else 0.2) + r["loss"] + 0.2 + 0.3 + 0.25      # dysza + regulator + rura + zawór + filtr + podnoszenie
        r["ok"] = r["q"] <= min(PUMP_Q / 1.2, WELL_Q) and r["need"] <= PUMP_H - 0.5
        r["day"] = r["q"] * r["minutes"] / 60 * EVERY[r["every"]]
    return out, ev, w


# dni pracy na zmianę; uprawy jadalne codziennie
def dzien(d):
    return (["S1", "S3"] if d % 2 == 0 else ["S2", "S4", "S5"]) + ["S6"]


DOLEWKA = dict(start=2.5, stop=2.8, pilny=1.0, godz=5.0, m3=4.0)       # m³, m³, m³, h na dobę, m³ na dobę


def bilans_zrodla(secs, q_st, dni=21, v0=2.5):
    """Zbiornik minuta po minucie w suszy bez kropli deszczu: podlewanie od 3:30, dolewka ze studni o wydajności q_st. Zwraca minimum [m³], największy dobowy pobór podlewania [m³]
    i największy dobowy czas pracy pompy studni [h]."""
    R = {r["sec"]: r for r in secs}
    v, vmin, dmax, hmax, leje = v0, v0, 0, 0, False
    for d in range(dni):
        plan = []
        for s in dzien(d):
            plan += [R[s]["q"]] * round(R[s]["minutes"])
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
    for s in ("S1", "S2", "S5"):
        q = [h for h in hs if h["sec"] == s]
        print(s, len(q), "szt.", round(sum(h["q"] for h in q), 2), "m³/h")
    secs, _, _ = sections(hs)
    for r in secs:
        print(r["sec"], r["name"], r["kind"], r["area"], "q %.2f" % r["q"], "min %.0f" % r["minutes"], r["every"], "L %.0f" % r["L"], "strata %.2f" % r["loss"], "potrzeba %.2f bar" % r["need"], r["ok"], "%.2f m³/d" % r["day"])
    print("doba m³, dni z ZD, min/dobę", [round(v, 2) for v in water_day(secs)])
    for q in (0.5, 0.6, 0.8, 1.0, 1.5):
        print("studnia %.1f m³/h: najniżej w zbiorniku %.2f m³, najwięcej na dobę %.2f m³, pompa studni do %.1f h" % (q, *bilans_zrodla(secs, q)))
    for s in ("S1", "S2", "S5"):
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
        fig, ax = plt.subplots(figsize=(20, 28))
        pm = ax.pcolormesh(X, Y, np.where(M, P, np.nan), vmin=0, vmax=25, cmap="turbo_r")
        plt.colorbar(pm)
        bx, by = G.BLD.exterior.xy
        ax.plot(bx, by, "k")
        for g in G.surfaces()[0].values():
            for q in _wiel(g):
                ax.fill(*q.exterior.xy, color="#ddd", zorder=0)
        kol = dict(S1="green", S2="teal", S3="blue", S4="darkorange", S5="olive", S6="purple")
        for s, ps in mains().items():
            for q in ps:
                ax.plot(*zip(*q), color=kol[s], lw=1.8)
        for k in kroplowanie():
            for l in k["linie"]:
                ax.plot(*l.xy, color=kol[k["sec"]], lw=.6)
            for l in k["slepe"]:
                ax.plot(*l.xy, color="red", lw=.6)
        for s, n, l in wpiecia():
            if l is not None:
                ax.plot(*l.xy, color="k", lw=1.2)
        for l in przeguby(hs).values():
            ax.plot(*l.xy, color="k", lw=.8)
        for h in hs:
            sx, sy = sector(h).exterior.xy
            ax.plot(sx, sy, lw=0.4, color="gray")
            ax.plot(*h["xy"], "r.")
            ax.text(*h["xy"], h["id"], fontsize=6)
        ax.set_aspect("equal")
        fig.savefig(sys.argv[1], dpi=80, bbox_inches="tight")
