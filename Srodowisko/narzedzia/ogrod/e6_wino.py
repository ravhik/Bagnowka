# -*- coding: utf-8 -*-
"""E6 — winorośl (rev. H): porównanie lokalizacji na podstawie obliczeń słońca (21 V, VI, VII, VIII, IX), cienia na warzywniku, miejsca i dostępu; klimat (SAT);
szpaler na stalowej konstrukcji, prowadzenie Guyota; plon.

Model słońca: ten sam co w e6_sun.py (dom wg PB, pergola, żywopłot i drzewa po 20 latach), dodatkowo szklarnia (szyba przepuszcza słońce z osłabieniem — liczone
osobno), skrzynie, borówki i warianty przyszłych domów sąsiadów: 4 m od granicy, 13 × 10 m, okap +4,2, kalenica +8,0 nad terenem sąsiada, na wprost badanego miejsca
(wariant ostrożny, rzeczywista zabudowa nieznana). Niebo bezchmurne, słońce > 3° nad horyzontem, krok 10 minut."""
import math

import numpy as np

import e6 as G
import e6_ros as RO
import e6_sun as SUN

DAYS = [("21 V", 141), ("21 VI", 172), ("21 VII", 202), ("21 VIII", 233), ("21 IX", 264)]
DT = 1 / 6.0
YEAR = 20
T_GLASS = .75                          # przepuszczalność szkła szklarni dla promieniowania bezpośredniego (z ramą i zabrudzeniem)
H_VINE, W_VINE = 1.95, .50             # ściana liści: od 0,60 do 1,95 m, grubość 0,5 m
CAND = {  # id: (nazwa, odcinek osi szpaleru [m], kierunek, z czego wynika miejsce)
    "A": ("wschodnie ogrodzenie, dawna rabata borówek", ((G.xE(-24400) / 1000 - .45, -24.40), (G.xE(-17200) / 1000 - .45, -17.20)), "N–S", "od warzywnika do końca grup krzewów; od strony trawnika 1,2 m na niskie rośliny i dostęp"),
    "B": ("wschodni bok szklarni", ((22.15, -29.20), (22.15, -26.70)), "N–S", "między szklarnią a ogrodzeniem jest 0,79 m do granicy, 0,64 m światła"),
    "C": ("północna strona szklarni", ((18.00, -26.45), (21.80, -26.45)), "E–W", "pas 0,5 m między szklarnią a rabatą borówek"),
    "D": ("południowa krawędź warzywnika", ((16.90, G.yS(19000) / 1000 + .30), (22.20, G.yS(19000) / 1000 + .30)), "E–W", "za skrzyniami zostaje 0,40 m do granicy"),
    "E1": ("zachodnia krawędź, pas techniczny", ((15.35, -26.60), (15.35, -24.90)), "N–S", "na płd. od y −26,8 leży zbiornik deszczówki"),
    "E2": ("zachodnia krawędź przy truskawkach", ((13.38, -32.20), (13.38, -28.90)), "N–S", "0,4 m żwiru między rabatą płd. a skrzynią"),
}


# ---------------------------------------------------------------- przeszkody
def _gable(X, Y, x0, y0, x1, y1, eave, ridge, along):
    """Wysokość domu dwuspadowego; along = 'x' albo 'y' — kierunek kalenicy."""
    inn = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
    if along == "y":
        c, h = (x0 + x1) / 2, (x1 - x0) / 2
        z = ridge - (ridge - eave) * np.abs(X - c) / h
    else:
        c, h = (y0 + y1) / 2, (y1 - y0) / 2
        z = ridge - (ridge - eave) * np.abs(Y - c) / h
    return np.where(inn, z, -9.0)


def neighbours(which, at):
    """Domy sąsiadów [m]: 'E' na wprost y = at[1], 'S' na wprost x = at[0]; teren sąsiada −0,60."""
    out = []
    if "E" in which:
        xe = G.xE(at[1] * 1000) / 1000 + 4.0
        out.append((xe, at[1] - 6.5, xe + 10, at[1] + 6.5, 3.6, 7.4, "y"))
    if "S" in which:
        ys = G.yS(at[0] * 1000) / 1000 - 4.0
        out.append((at[0] - 6.5, ys - 10, at[0] + 6.5, ys, 3.6, 7.4, "x"))
    return out


def is_ns(seg):
    """Czy szpaler biegnie (w przybliżeniu) północ–południe; granica działki jest lekko skośna."""
    return abs(seg[0][0] - seg[1][0]) < abs(seg[0][1] - seg[1][1])


def ray(pts, z, al, az, *, year=YEAR, nb=(), walls=(), berries=True, glass=True, hedge=True):
    """Dla punktów [(x, y) m] na wysokości z: 0 = cień, 1 = pełne słońce, T_GLASS = przez szklarnię, 0,35 = przez koronę brzozy."""
    P = np.asarray(pts, float)
    T = np.arange(.15, 34, .15)
    X = P[:, :1] + math.sin(az) * T[None]
    Y = P[:, 1:] + math.cos(az) * T[None]
    Z = z + math.tan(al) * T[None]
    B = (SUN.roof(X, Y) > Z) | ((np.abs(Y - 7.37) < .1) & (Z < 1.6)) | ((X >= -1.42) & (X <= 8.83) & (Y >= -17.9) & (Y <= -13.79) & (Z > 2.55) & (Z < 2.8))
    for g in G.RAISED + [G.STRAW]:
        x0, y0, x1, y1 = [v / 1000 for v in g.bounds]
        B |= (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (Z < (.60 if g is G.STRAW else .70))
    if berries:
        for p in BERRIES:
            B |= ((X - p[0]) ** 2 + (Y - p[1]) ** 2 < .6 ** 2) & (Z < 1.55)
    if hedge:
        hh, w = RO.size("Z1", year)[0] - .12, RO.size("Z1", year)[1] / 2
        for ls in G.HEDGES.values():
            a, b, c = [np.array(q) / 1000 for q in ls.coords]
            B |= (np.abs(X - b[0]) < w) & (Y > b[1] - w) & (Y < a[1]) & (Z < hh)
            B |= (np.abs(Y - b[1]) < w) & (X > b[0] - w) & (X < c[0]) & (Z < hh)
    for (a, b) in walls:                                   # ściana winorośli
        if is_ns((a, b)):
            xa = a[0] + (Y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            B |= (np.abs(X - xa) < W_VINE / 2) & (Y > min(a[1], b[1])) & (Y < max(a[1], b[1])) & (Z < H_VINE) & (Z > .55)
        else:
            B |= (np.abs(Y - a[1]) < W_VINE / 2) & (X > min(a[0], b[0])) & (X < max(a[0], b[0])) & (Z < H_VINE) & (Z > .55)
    for q in nb:
        B |= _gable(X, Y, *q) > Z
    v = np.where(B.any(1), 0.0, 1.0)
    if glass:
        x0, y0, x1, y1 = [t / 1000 for t in G.GREENH.bounds]
        gz = _gable(X, Y, x0, y0, x1, y1, 1.75, 2.45, "x")
        own = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)
        v = np.where((gz > Z).any(1) & (v > 0), v * T_GLASS, v)
    for c, x, y, zc, r, hz in SUN._trees(year):
        e = (((X - x) / r) ** 2 + ((Y - y) / r) ** 2 + ((Z - zc) / hz) ** 2 < 1).any(1)
        v = np.where(e, v * (.35 if c == "D1" else 0.0), v)
    return v


def suns(doy):
    return [(al, az) for al, az in (SUN.sun(doy, k * DT) for k in range(int(3.5 / DT), int(21 / DT))) if al > math.radians(3)]


def dni(al):
    """Promieniowanie bezpośrednie przy czystym niebie [W/m²] (Meinel)."""
    am = 1 / max(.05, math.sin(al))
    return 1353 * .7 ** (am ** .678)


def row_points(seg, n=7):
    a, b = np.array(seg[0]), np.array(seg[1])
    return [tuple(a + (b - a) * (i + .5) / n) for i in range(n)]


def hours_row(seg, doy, z=.9, **kw):
    """(średnie godziny pełnego słońca, min na odcinku, godziny przez szkło, energia bezpośrednia na ścianie liści z obu stron [kWh/m²])."""
    ps = row_points(seg)
    ns = is_ns(seg)
    full, part, en = np.zeros(len(ps)), np.zeros(len(ps)), np.zeros(len(ps))
    for al, az in suns(doy):
        v = ray(ps, z, al, az, **kw)
        full += (v > .99) * DT
        part += ((v > 0) & (v <= .99)) * DT
        en += v * dni(al) / 1000 * abs(math.cos(al) * (math.sin(az) if ns else math.cos(az))) * DT
    return float(full.mean()), float(full.min()), float(part.mean()), float(en.mean())


def area_hours(g, doy, z, step=600, **kw):
    ps = [(x / 1000, y / 1000) for x, y in SUN.grid(g, step)]
    s = np.zeros(len(ps))
    for al, az in suns(doy):
        s += ray(ps, z, al, az, **kw) * DT
    return float(s.mean())


# ---------------------------------------------------------------- klimat
T_MON = {4: 7.9, 5: 13.0, 6: 16.2, 7: 18.4, 8: 17.6, 9: 12.9, 10: 7.6}     # Białystok 1991–2020, średnie miesięczne [°C]; X — wartość przyjęta


def sat(base=10.0):
    """Suma temperatur aktywnych [°C]: średnie dobowe ≥ 10 °C z interpolacji między środkami miesięcy."""
    mid = {4: 105, 5: 135, 6: 166, 7: 196, 8: 227, 9: 258, 10: 288}
    t = np.interp(np.arange(91, 305), list(mid.values()), [T_MON[m] for m in mid])
    return float(t[t >= base].sum()), int((t >= base).sum())


VARIETIES = [  # odmiana, barwa, SAT, mróz, uwagi, wynik
    ("'Solaris'", "biała", "2200–2350 °C", "ok. −24…−25 °C", "bardzo wczesna, odporna na mączniaki (PIWI); dużo cukru, owoce lubią osy", "WYBRANA: jedyna, dla której ciepła wystarcza w przeciętnym roku"),
    ("'Rondo'", "czerwona", "2450–2550 °C", "−20…−25 °C", "wcześnie rusza, wrażliwa na wiosenne przymrozki", "na granicy: dojrzeje tylko w cieplejsze lata"),
    ("'Léon Millot'", "czerwona", "brak danych w źródłach", "−28…−35 °C", "bardzo odporny, małe grona, średnio wczesny", "rezerwa, jeśli wolisz czerwone; osobna, mała partia"),
    ("'Regent', 'Johanniter'", "czerwona / biała", "brak liczby; uchodzą za późniejsze", "ok. −20 °C", "popularne w cieplejszej Polsce", "odrzucone: za mało ciepła"),
]
# ---------------------------------------------------------------- szpaler
POSTS = [-24.40, -20.80, -17.20]                   # y słupków [m]; wszystkie ≥ 4,0 m od sondy SG3
VINES = [v / 1000 for v in G.VINE_Y]                # y krzewów, co 1,20 m; łoza 1,0 m na płd.
OFF = .45                                          # oś szpaleru od granicy
WIRES = [(.70, "1 drut nośny Ø 3,0 — łoza owocująca"), (1.00, "para drutów Ø 2,2"), (1.35, "para drutów Ø 2,2"), (1.70, "para drutów Ø 2,2")]
POST_H = 1.95
KG = (1.5, 2.5)                                    # kg z krzewu od 4. roku (doświadczenie polowe: 'Solaris' 2,0 kg, w tym 1,9 kg handlowego)
KG_L = (1.6, 2.5)                                  # kg owoców na 1 l wina (górna wartość z praktyki domowej dla 'Solarisa')


def crop():
    n = len(VINES)
    a, b = n * KG[0], n * KG[1]
    return n, a, b, a / KG_L[1], b / KG_L[0]


def capacity():
    """Ile krzewów mieści się w każdym miejscu: rozstaw 1,20 m (Guyot pojedynczy na żyznej ziemi), 0,60 m od końca; wolny pas do pracy z jednej strony ≥ 0,60 m."""
    out = {}
    free = {"A": 1.20, "B": .10, "C": .25, "D": .10, "E1": 1.2, "E2": .15}
    for k, (nm, seg, o, why) in CAND.items():
        L = math.dist(*seg)
        out[k] = (int((L - .0) / 1.2 + 1e-6), L, free[k])
    return out


BERRIES = [(17.30 + 1.10 * k, -25.49) for k in range(5)]         # borówki po przeniesieniu na miejsce malin


def analysis():
    """Wszystkie obliczenia do arkusza E6-14: {id: dict}."""
    res = {}
    cap = capacity()
    base = {}
    plc = [("skrzynie warzywne", G.RAISED, .75), ("szklarnia", [G.GREENH], 1.0), ("truskawki", [G.STRAW], .75), ("borówki", [__import__("shapely.geometry", fromlist=["box"]).box(16700, -26100, 22300, -24880)], 1.0)]
    from shapely.ops import unary_union

    def veg(walls):
        o = {}
        for nm, g, z in plc:
            o[nm] = np.mean([area_hours(unary_union(g), d, z, walls=walls, berries=nm != "borówki", glass=nm != "szklarnia") for _, d in DAYS])
        return o
    base = veg(())
    for k, (nm, seg, o, why) in CAND.items():
        mid = ((seg[0][0] + seg[1][0]) / 2, (seg[0][1] + seg[1][1]) / 2)
        r = dict(name=nm, dir=o, why=why, n=cap[k][0], L=cap[k][1], free=cap[k][2])
        r["h"] = [hours_row(seg, d) for _, d in DAYS]
        for s in ("E", "S", "ES"):
            r["nb" + s] = [hours_row(seg, d, nb=neighbours(s, mid)) for _, d in DAYS]
        w = veg((seg,))
        r["veg"] = {q: base[q] - w[q] for q in base}
        res[k] = r
    return res, base


# ---------------------------------------------------------------- wyniki w pamięci podręcznej, arkusz E6-14
def results():
    """Wyniki analizy z pliku out/wino.json (liczone od nowa, gdy zmieni się e6.py albo ten plik)."""
    import json
    import src
    f = src.OUT / "wino.json"
    st = [int((src.GEN / n).stat().st_mtime) for n in ("e6.py", "e6_wino.py", "e6_sun.py", "e6_ros.py")]
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        if d["st"] == st:
            return d["R"], d["base"]
    R, base = analysis()
    f.write_text(json.dumps(dict(st=st, R=R, base=base), default=float, ensure_ascii=False), encoding="utf-8")
    d = json.loads(f.read_text(encoding="utf-8"))
    return d["R"], d["base"]


ripe = lambda h: (h[3][0] + h[4][0]) / 2                                # średnia 21 VIII i 21 IX — dojrzewanie
WHY = {"A": "WYBRANE: słońce z zapasem, 6 krzewów, dostęp od trawnika, nie zabiera światła warzywom",
       "B": "odrzucone: 0,79 m do granicy, brak przejścia; szklarnia traci 2,1 h słońca",
       "C": "odrzucone: od VIII do końca dojrzewania prawie cały dzień za szybą szklarni; zabiera borówkom 2,9 h",
       "D": "odrzucone mimo słońca: zabiera skrzyniom 3,4 h na dobę, brak dostępu od granicy; dom od płd. wyższy o 1 m skraca słońce we IX do ok. 4,5 h",
       "E1": "odrzucone: miejsce na 1 krzew przed studzienką NAW i zbiornikiem",
       "E2": "odrzucone: 0,4 m żwiru, truskawki tracą 2,9 h; 2 krzewy"}


def heat(h):
    return (134, 190, 120) if h >= 9 else (190, 216, 140) if h >= 7 else (246, 214, 130) if h >= 5 else (236, 160, 130)


def sheet_14():
    from shapely.geometry import Point, box
    from shapely.ops import unary_union
    import e6_plan as PL
    import e6_syl as Y
    import src
    import wlib as L
    from e6_fwar import Mini
    from e6_rab import lab
    S = 50.0
    fz, tc = Y.fz, Y.tc
    R, base = results()
    n, a, b, la, lb = crop()
    doc, msp, sh = Y.sheet("E6-14", "Winorośl: wybór miejsca i szpaler", "Rev. H • słońce policzone dla 5 dni od maja do września w 6 miejscach, z domem, szklarnią, żywopłotem, dojrzałymi drzewami i możliwymi domami sąsiadów • plany 1:100 i 1:50, widok 1:40, przekrój 1:25",
                           S, box(0, 0, 1000, 1000), 24, 384, "1:25–1:100")
    # ---- gdzie mogłaby rosnąć 1:100
    win = box(12700, -32900, 22900, -16600)
    m = Mini(msp, sh, 24, 384, win, 100)
    hard, beds, hedges, lawn = G.surfaces()
    m.fill(win, (236, 236, 232))
    m.fill(G.PLOT, PL.C["gravel"])
    m.fill(lawn, (200, 221, 168))
    m.fill(beds, (186, 168, 146))
    m.fill(G.BLD, PL.C["bld"])
    m.fill(G.TERR, PL.C["terr"])
    m.fill(G.HEDGE_POLY, (96, 132, 96))
    for r in G.RAISED + [G.STRAW]:
        m.fill(r, PL.C["corten"])
        m.fill(r.buffer(-60, join_style=2), (124, 168, 92))
    m.fill(G.GREENH, PL.C["glass"])
    m.out(G.GREENH, "W-OGR-MALA")
    m.fill(G.COMPOST, (140, 105, 70))
    for p in BERRIES:
        m.fill(Point(p[0] * 1000, p[1] * 1000).buffer(600), (134, 160, 112))
    m.out(Point(G.ZD_C).buffer(G.ZD_R, 32), "W_OGR_FAKT", linetype="DASHED", ltscale=S * .2)
    m.out(G.PLOT.exterior, "W-OGR-OGRODZ", lineweight=50)
    from shapely.geometry import LineString
    P = L.Placer(bounds=(*sh.m(24, 221), *sh.m(126, 384)), cell=400.0)
    for k, (nm, seg, o, w) in CAND.items():
        ls = LineString([(q[0] * 1000, q[1] * 1000) for q in seg])
        good = k == "A"
        m.out(ls, "W-OGR-MALA", lineweight=100 if good else 70, true_color=tc((40, 130, 50) if good else (200, 40, 40)))
        c = ls.interpolate(.5, normalized=True)
        dx, dy = {"A": (-520, 0), "B": (0, -1600), "C": (-900, -330), "D": (0, 360), "E1": (-430, 0), "E2": (-380, 0)}[k]
        q = m.T((c.x + dx, c.y + dy))
        PL.disc(msp, q, k, r=2.3 * S, h=(2.0 if len(k) == 1 else 1.7) * S)
    for t, xy in (("szklarnia", (20200, -27950)), ("borówki", (19500, -25490)), ("kompostownik", (15900, -31200)), ("truskawki", (14000, -30300)), ("1", (17500, -30900)), ("2", (19300, -30900)), ("3", (21100, -30900)), ("trawnik", (17000, -21500)), ("zbiornik", (15900, -28250))):
        L.text(msp, t, m.T(xy), 1.6 * S, "W-OGR-OPIS", "OPIS", "MIDDLE_CENTER")
    L.rect(msp, *m.T(win.bounds[:2]), *m.T(win.bounds[2:]), "W-OGR-NUM")
    sh.t("SZEŚĆ SPRAWDZONYCH MIEJSC 1:100", 24, 387, 2.4, "S-OPISY", "OPIS-B")
    # ---- plan szpaleru 1:50
    wz = box(18600, -25000, 22900, -16700)
    o = sh.m(136, 384)
    z = Y.Zone(msp, wz, o[0] - wz.bounds[0], o[1] - wz.bounds[3])
    z.base()
    z.plants(year=10)
    z.frame()
    T = z.T
    P = Y.placer(msp, sh, 136, 218, 222, 384, cell=500.0)
    xq = G.xE(-21000) - 3150
    for u, v in zip(G.VINE_POSTS[:-1], G.VINE_POSTS[1:]):
        PL.dim(msp, P, T((xq, u)), T((xq, v)), 0, h=1.6)
    xq2 = xq - 450
    vs = sorted(G.VINE_Y)
    for u, v in zip(vs[:-1], vs[1:]):
        PL.dim(msp, P, T((xq2, u)), T((xq2, v)), 0, h=1.5)
    for t, xy, pr in (("słupek końcowy z zastrzałem", (G.xE(-17200) - 450, -17200), [(-1, 1), (-1, 0)]), ("'Solaris'", (G.xE(-17800) - 450, -17800), [(-1, 0), (-1, -1)]), ("kocimiętka", (G.xE(-19200) - 1200, -19200), [(0, 0)]),
                      ("płyta 60 × 40", (G.xE(-20800) - 1000, -20800), [(0, 0), (-1, 0)]), ("szałwia", (G.xE(-22000) - 1200, -22000), [(0, 0)]), ("'Mops'", (G.xE(-23900) - 1180, -23900), [(0, 0)]),
                      ("OG2.6", next(l["xy"] for l in __import__("e6_osw").PTS if l["id"] == "OG2.6"), [(-1, 1), (-1, 0)])):
        lab(msp, P, S, [(t, 1.5, "OPIS-W")], T(xy), prefer=pr)
    sh.t("SZPALER W RABACIE WSCH. 1:50", 136, 387, 2.4, "S-OPISY", "OPIS-B")
    # ---- tabela słońca
    x = 232
    cw = [106] + [24] * 5 + [30, 30, 42, 20]
    hd = ["Miejsce (oś szpaleru)"] + [d for d, _ in DAYS] + ["VIII–IX śr.", "z domami *", "zabiera [h/dobę]", "krzewy"]
    sh.t("BEZPOŚREDNIE SŁOŃCE W STREFIE GRON (0,9 m nad ziemią) [h na dobę], drzewa po 20 latach", x, 385, 2.4, "S-OPISY", "OPIS-B")
    y = 382.5
    sh.rc(x, y - 5, x + sum(cw), y, "S-TABELA")
    xx = x
    for t, w in zip(hd, cw):
        sh.t(t, xx + 1, y - 3.7, 1.9, "S-OPISY", "OPIS-B")
        xx += w
    y -= 5
    for k in CAND:
        r = R[k]
        rh = 9.6
        hit = max(r["veg"].items(), key=lambda q: q[1])
        cells = [None] + [fz(h[0], 1) for h in r["h"]] + [fz(ripe(r["h"]), 1), fz(ripe(r["nbES"]), 1), "nic" if hit[1] < .25 else f"{hit[0].split()[0]} {fz(hit[1], 1)}", str(r["n"])]
        vals = [None] + [h[0] for h in r["h"]] + [ripe(r["h"]), ripe(r["nbES"]), None, None]
        xx = x
        for i, (c, v, w) in enumerate(zip(cells, vals, cw)):
            if v is not None:
                p, q = sh.m(xx, y - rh), sh.m(xx + w, y)
                PL.fill(msp, box(*p, *q), heat(v), layer="S-TABELA", raw=True)
            sh.rc(xx, y - rh, xx + w, y, "S-TABELA")
            if i == 0:
                sh.t(f"{k}  {r['name']}", xx + 1, y - 4.0, 2.2, "S-OPISY", "OPIS-B")
                sh.t(f"{r['dir']}, {fz(r['L'], 1)} m, wolny pas do pracy {fz(r['free'], 2)} m", xx + 1, y - 8.0, 1.9, "S-OPISY", "OPIS")
            else:
                sh.t(c, xx + w / 2, y - rh / 2, 2.5 if v is not None else 2.1, "S-OPISY", "OPIS-B" if v is not None else "OPIS", "MIDDLE_CENTER")
            xx += w
        y -= rh
    y = sh.para("* Najgorszy przypadek: domy na obu działkach obok naraz, 4 m od granicy, 13 × 10 m, kalenica +8,0 m nad terenem sąsiada, dokładnie na wprost szpaleru. Liczone tylko pełne słońce; światło przez szybę szklarni nie jest wliczone. Niebo bezchmurne, "
                "krok 10 minut, słońce powyżej 3°. Zielone pola: co najmniej 7 h.", x, y - 1.2, 1.95, sum(cw), "S-OPISY") - 1.5
    y = PL.table(sh, x, y, [("", 8), ("Ocena miejsca", 340)], [(k, WHY[k]) for k in CAND], h=2.0)
    yt = y
    # ---- widok szpaleru 1:25 (od trawnika, płn. po lewej)
    q = Y.Sec(sh, msp, 40, 146, 40)
    px = lambda yy: (max(G.VINE_POSTS) - yy) / 1000
    z0 = -.07
    q.ground([(-.6, z0), (7.6, z0)], 1.0, .30)
    for i, p in enumerate(sorted(G.VINE_POSTS, reverse=True)):
        u = px(p)
        q.rect(u - .03, z0 - .80, u + .03, POST_H, (62, 66, 70), "W-OGR-MALA")
    for u, s in ((0, 1), (7.2, -1)):
        q.line((u, 1.55), (u + s * .9, z0 - .35), "W-OGR-MALA", lineweight=60, true_color=tc((62, 66, 70)))
    for h, t in WIRES:
        q.line((0, h), (7.2, h), "W_OGR_FAKT", true_color=tc((90, 90, 90)), lineweight=25)
        q.txt(fz(h), 7.45, h - .03, 1.6, align="LEFT")
        q.line((7.2, h), (7.42, h), "W-OGR-WYM")
    import random
    rnd = random.Random(4)
    for i, yy in enumerate(sorted(G.VINE_Y, reverse=True)):
        u = px(yy)
        br = tc((110, 84, 62))
        q.line((u, z0), (u, .62), "W_OGR_ROSL", lineweight=80, true_color=br)
        q.line((u, .60), (u + .12, .70), "W_OGR_ROSL", lineweight=60, true_color=br)
        q.line((u + .12, .70), (u + 1.0, .70), "W_OGR_ROSL", lineweight=60, true_color=br)
        q.line((u, .62), (u - .05, .76), "W_OGR_ROSL", lineweight=50, true_color=br)       # czopek zastępczy na 2 oczka
        eyes = [u + .14 + .10 * j for j in range(9)]
        if i < 2:
            for e in eyes:
                q.disc(e, .715, .013, (130, 96, 70))
            continue
        for e in eyes:
            top = 1.80 if i < 4 else 1.95
            q.line((e, .70), (e + rnd.uniform(-.03, .03), top if i > 3 else 1.55), "W_OGR_ROSL", true_color=tc((112, 136, 70)))
            for j in range(9 if i > 3 else 6):
                zz = .92 + j * .12
                du = rnd.choice((-1, 1)) * rnd.uniform(.03, .09)
                q.poly([(e + du - .05, zz), (e + du, zz + .055), (e + du + .05, zz), (e + du, zz - .06)], (150, 176, 100), "W_OGR_ROSL", true_color=tc((96, 124, 60)))
            if i > 3 and eyes.index(e) % 2 == 0:
                q.poly([(e - .04, .88), (e + .04, .88), (e + .005, .72), (e - .005, .72)], (206, 206, 124), "W_OGR_FAKT", true_color=tc((140, 140, 70)))
    for u0, u1, t in ((.0, 2.3, "III: po cięciu, 1 łoza i czopek"), (2.4, 4.8, "VI: pędy między parami drutów"), (4.8, 7.2, "IX: ogłowione, grona odsłonięte")):
        q.txt(t, (u0 + u1) / 2, 2.10, 1.9, style="OPIS-B")
    q.hdim(0, 3.6, -1.22, "3,60")
    q.hdim(3.6, 7.2, -1.22, "3,60")
    q.hdim(1.3, 2.5, .12, "1,20", 1.5)
    q.vdim(-.28, z0 - .80, z0, "0,80")
    q.vdim(-.28, z0, POST_H, "2,00")
    sh.t("WIDOK OD TRAWNIKA 1:40 — ten sam szpaler w trzech porach roku; północ po lewej", 24, 211, 2.4, "S-OPISY", "OPIS-B")
    # ---- przekrój 1:25
    s = Y.Sec(sh, msp, 352, 162, 25, 0.0)
    s.poly([(0, -.60), (.5, -.60), (.5, -1.15), (0, -1.15)], (196, 180, 150), None)
    s.ground([(-2.6, -.09), (-.12, -.07)], 1.05, .30)
    s.rect(-.12, -1.15, 0, -.04, (196, 196, 196), "W-OGR-MALA")
    s.rect(-.70, -1.15, 0, -1.02, (196, 196, 196), "W-OGR-MALA")
    s.rect(-.09, -.04, -.03, 1.48, (50, 52, 54), None)
    s.rect(-.76, -.10, -.15, -.05, (206, 204, 198), None)
    s.rect(-1.30, -.10, -.70, -.04, (196, 196, 192), "W-OGR-MALA")
    s.rect(-OFF - .02, -.87, -OFF + .02, POST_H, (62, 66, 70), "W-OGR-MALA")
    s.plant("V1", -OFF, 10, -.07, 1, size=(2.02, .5)) if "size" in Y.Sec.plant.__code__.co_varnames else s.plant("V1", -OFF, 10, -.07, 1)
    s.plant("T6", -1.46, 10, -.08, 2)
    s.rect(-1.653, -.22, -1.647, -.07, (50, 52, 56), "W-OGR-MALA")
    s.disc(-.25, -.03, .012, (150, 30, 130))
    s.hdim(-OFF, 0, -1.36, fz(OFF))
    s.hdim(-1.65, -OFF, -1.36, "1,20")
    s.vdim(-2.45, -.87, -.07, "0,80")
    Pq = Y.placer(msp, sh, 238, 96, 386, 262)
    for t, u, zz, pr in (("podmurówka oporowa; stopa −0,95 m", -.55, -1.08, [(-1, 0), (-1, -1)]), ("słupek 60 × 40 × 3 wbijany 0,80 m, bez betonu", -OFF, -.6, [(-1, 0), (-1, 1)]), ("pas grysu 0,61 m pod krzewami", -.40, -.06, [(1, 1), (1, 0)]), ("płyta 60 × 40: stąd cięcie i zbiór", -1.0, -.05, [(-1, 1), (-1, 0)]),
                         ("linia rozruchowa z zaworem (S6)", -.25, -.03, [(1, 1), (1, 0)]), ("grona 0,75–0,95 m", -OFF - .1, .85, [(-1, 0), (-1, 1)]), ("panel 3D h 1,53", -.06, 1.3, [(1, 0), (1, 1)]), ("teren sąsiada", .35, -.60, [(1, 1), (1, 0)]), ("trawnik", -2.2, -.09, [(0, 1), (-1, 1)])):
        lab(msp, Pq, S, [(t, 1.6, "OPIS-W")], s.p(u, zz), prefer=pr)
    sh.t("PRZEKRÓJ PRZEZ RABATĘ 1:25", 246, 262, 2.4, "S-OPISY", "OPIS-B")
    # ---- prawa strona: odmiany, plon, konstrukcja, prace
    x = 396
    y = yt - 5
    s_, nd = sat()
    y = PL.table(sh, x, y, [("Odmiana", 25), ("wino", 16), ("suma temp. akt.", 27), ("mróz", 22), ("uwagi", 48), ("wynik", 46)], VARIETIES, h=1.85, title=f"ODMIANA — W BIAŁYMSTOKU SUMA TEMPERATUR OK. {round(s_, -1):.0f} °C")
    y = PL.table(sh, x, y - 3, [("Ile krzewów i ile wina", 184)], [
        (f"Maksymalnie {n} krzewów co 1,20 m w jednym rzędzie 7,2 m. Rząd ograniczają: od płn. grupa hortensji przy sypialni, od płd. borówki, od zach. sonda SG3 (słupki ≥ 4,0 m, jest 4,06).",),
        (f"Plon od 4. roku: {fz(KG[0], 1)}–{fz(KG[1], 1)} kg z krzewu, razem ok. {a:.0f}–{b:.0f} kg, czyli ok. {la:.0f}–{lb:.0f} l wina rocznie. W 1. i 2. roku zero, w 3. ok. połowy. To szacunek, nie obietnica: zimny rok albo przymrozek w maju może zabrać większość.",)], h=1.9, title="POJEMNOŚĆ I PLON")
    y = PL.table(sh, x, y - 3, [("Element", 36), ("Wykonanie", 148)], [
        ("3 słupki 60 × 40 × 3", "stal ocynkowana i malowana RAL 7024, długość 2,85 m, wbijane 0,80 m. Nie głębiej: na −0,95 m leży stopa podmurówki"),
        ("2 zastrzały końcowe", "pręt Ø 25 od wysokości 1,55 m do płytki kotwiącej 0,9 m od słupka; przejmują naciąg drutów"),
        ("7 drutów", "1 × Ø 3,0 na 0,70 m (niesie łozę) i 3 pary Ø 2,2 na 1,00 / 1,35 / 1,70 m; napinacze na południowym słupku")], h=1.9, title="KONSTRUKCJA")
    print("E6-14: dolna krawędź prawej kolumny", round(y, 1))
    y = sh.para("PIES: winogrona i rodzynki są dla psów trujące. Grona wiszą na 0,75–0,95 m. Od VIII siatka ma sięgać do ziemi, a opadłe owoce trzeba zbierać codziennie.", x, y - 3, 2.2, 184, "S-OPISY", "OPIS-B") - 1
    y = PL.table(sh, 24, 106, [("Kiedy", 22), ("Prace przy winorośli", 186)], [
        ("III", "cięcie Guyota: zostaje jedna łoza na 8–10 oczek i czopek na 2 oczka; przywiązanie łozy do drutu 0,70 m"), ("V–VI", "wyłamanie zbędnych pędów, wpuszczanie pozostałych między pary drutów; w razie przymrozku okrycie włókniną"),
        ("VII", "usunięcie liści przy gronach od wschodu, ogłowienie na 1,95 m"), ("VIII–IX", "siatka na osy i ptaki do ziemi; zbiór zwykle w drugiej połowie IX, po pomiarze cukru"), ("XI", "kopczyk 20 cm na miejscu szczepienia przez pierwsze 3 zimy")], h=2.0, title="KALENDARZ PRAC")
    y = PL.table(sh, 240, 92, [("Co uwzględniają obliczenia", 150)], [
        ("Dom z dachami wg PB, pergola, ogrodzenie, żywopłot 2,1 m, korony drzew po 20 latach, skrzynie, borówki, szklarnia, sam szpaler.",), ("Nie uwzględniają: chmur, siatki na owoce, lat wyjątkowo zimnych. Rzeczywista zabudowa sąsiadów jest nieznana.",),
        ("Próg 7–8 h ze zlecenia spełnia miejsce A: 10,8 h bez sąsiadów i 7,8 h w najgorszym przypadku (sam 21 IX: 9,5 i 6,7 h).",)], h=2.0, title="ZAŁOŻENIA")
    PL.S = 100.0
    path = src.OUT / "E6-14.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("SAT", sat(), "plon", crop())
    R, base = analysis()
    print("warzywnik bez winorośli", {k: round(v, 1) for k, v in base.items()})
    for k, r in R.items():
        print(f"{k:3s}{r['name'][:44]:45s} {r['dir']} n={r['n']} L={r['L']:.1f} wolne {r['free']}")
        for s in ("h", "nbE", "nbS", "nbES"):
            print("    ", s.ljust(5), "  ".join(f"{a:4.1f} (min {b:4.1f}) szkło {c:3.1f} E {e:3.1f}" for a, b, c, e in r[s]), " | VIII–IX śr. %.1f h" % np.mean([q[0] for q in r[s][3:]]))
        print("      zabiera warzywnikowi h/d:", {q: round(v, 1) for q, v in r["veg"].items()})
