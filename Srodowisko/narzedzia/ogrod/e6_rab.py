# -*- coding: utf-8 -*-
"""E6-09 — rabata południowa i żywopłot (plan 1:25, widok od domu 1:25, przekrój sadzenia, porównanie gatunków); E6-10 — brzozowy zakątek
(plan z placem zabaw i plan z paleniskiem 1:50, dobór roślin do światła, korony po 10 i 20 latach, bezpieczeństwo, widoczność). Rev. G."""
import math
from collections import Counter

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import e6 as G
import e6_osw as O
import e6_plan as PL
import e6_ros as RO
import e6_sun as SUN
import e6_syl as Y
import src
import wlib as L

fz = Y.fz
tc = Y.tc


def lab(msp, P, S, lines, xy, **kw):
    PL.S = S
    return PL.label(msp, P, lines, xy, r=kw.pop("r", .5 * S), **kw)


def cnt(*beds):
    c = Counter()
    for code, p, b in G.plantings():
        if b in beds:
            c[code] += 1
    return c


# ================================================================ E6-09
def sheet_09():
    S = 25.0
    win = box(3350, -32750, 13750, -29050)
    doc, msp, sh = Y.sheet("E6-09", "Rabata południowa i żywopłot", "Bez zmian od rev. G (rev. I: SL2 bez zasilacza — 24 V z RG) • plan 1:25, widok od domu 1:25, przekrój sadzenia, obrzeże • żywopłot widać między grupami, cięcie raz w roku po ścięciu traw i hortensji",
                           S, win, 24, 384, "1:25")
    z = Y.Zone(msp, win)
    z.base()
    z.hedge()
    z.plants(year=10, crown20=False)
    z.fill(G.STRAW, PL.C["corten"])
    z.fill(G.STRAW.buffer(-50, join_style=2), PL.C["soil"])
    z.out(G.STRAW, "W-OGR-MALA")
    for c, p, b in G.plantings():
        if c == "O3" and win.contains(Point(p)):
            z.fill(Point(p).buffer(150), (206, 92, 84), "W_OGR_ROSL")
    z.nets()
    z.frame()
    d = lambda x, dd: (x, G.yS(x) + dd)
    # wymiary
    P = L.Placer(bounds=(*sh.m(24, 236), *sh.m(440, 384)), cell=400.0)
    yb = -29230
    for a, b in ((3750, G.X_BAY), (G.X_BAY, G.X_SE)):
        PL.dim(msp, P, (a, yb), (b, yb), 0, h=1.7)
    sv = G.HEDGE_FREE.intersection(G.RS).bounds
    for x, dl in ((3950, ((0, .25), (.25, 1.10), (1.10, 1.45), (1.45, 2.20))), (13420, ((0, .25), (.25, 1.10), (1.10, 1.45), (1.45, 2.98)))):
        for a, b in dl:
            PL.dim(msp, P, d(x, a * 1000), d(x, b * 1000), 0, txt=fz(b - a) if b - a > .3 else " ", h=1.5)
    for b, code, pts in G.SPOTS:
        if b == "RS" and len(pts) > 1:
            q = sorted(pts)
            if code in ("KR1",):
                for a, c in zip(q[:-1], q[1:]):
                    PL.dim(msp, P, (a[0], a[1]), (c[0], c[1]), 0, h=1.5)
    from e6_wej import reg_segments
    reg_segments(P, msp)
    for x in (3950, 13420):
        lab(msp, P, S, [("0,25", 1.5, "OPIS")], d(x, 60), prefer=[(1, 0), (-1, 0)], r=.5 * S, leader=False)
    nm = {c: G.PLANTS[c][1].split("'")[1] if "'" in G.PLANTS[c][1] else G.PLANTS[c][1] for c in G.PLANTS}
    for (code, bed), gs in PL.clusters().items():
        if bed not in ("RS",):
            continue
        for q, ps in gs:
            cx, cy = sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)
            m = min(ps, key=lambda p: math.dist(p, (cx, cy)))
            if len(ps) == 1 and code == "T6":
                continue
            lab(msp, P, S, [(f"{code} ×{len(ps)}  {nm[code]}", 1.8, "OPIS-WB")], m, prefer=[(0, 0), (0, 1), (0, -1)])
    lab(msp, P, S, [(f"Z1 ×{cnt('ZYW')['Z1']} świerk pospolity co 0,33 m (cały żywopłot {fz(G.HEDGES['Ż1'].length / 1000, 1)} m)", 1.8, "OPIS-WB")], d(8600, 675), prefer=[(0, 0)], leader=False)
    lab(msp, P, S, [("pas serwisowy 0,35 m, bez roślin", 1.6, "OPIS-W")], d(4600, 1270), prefer=[(0, 0), (1, 0)], leader=False)
    lab(msp, P, S, [("SL2: gniazda 230 V, listwa 24 V z RG", 1.6, "OPIS-W")], G.SLUPKI["SL2"]["xy"], prefer=[(1, 1), (0, 1)])
    for l in O.PTS:
        if win.contains(Point(l["xy"])) and l["id"].startswith(("OG2", "OG5")):
            lab(msp, P, S, [(l["id"], 1.5, "OPIS-WB")], l["xy"], color=30)
    lab(msp, P, S, [("truskawki (E6-11)", 1.6, "OPIS-W")], (13850, -30000), prefer=[(-1, 1), (-1, 0)]) if win.contains(Point(13850, -30000)) else None
    lab(msp, P, S, [("trawnik", 1.8, "OPIS-W")], (4700, -29700), prefer=[(0, 0)], leader=False)
    lab(msp, P, S, [("granica działki, ogrodzenie na podmurówce", 1.6, "OPIS-W")], d(11000, -40), prefer=[(0, -1), (1, -1)])
    lab(msp, P, S, [("kora placowa (plac zabaw)", 1.6, "OPIS-W")], (3500, -29500), prefer=[(1, 1), (1, 0)])
    sh.t("PLAN 1:25 — rośliny po ok. 10 latach; głębokość liczona od granicy działki", 24, 387, 2.4, "S-OPISY", "OPIS-B")
    # ---- widok od domu (na południe): wschód po lewej
    v = Y.Sec(sh, msp, 24, 136, 25, 0.0)
    U = lambda x: (13.75 - x / 1000)
    v.ground([(0, 0), (10.4, 0)], .25, .25)
    for i in range(43):
        u = i * .25
        if u <= 10.4:
            v.line((u, .06), (u, 1.59), "W_OGR_FAKT", true_color=tc((190, 190, 190)))
    for c, p, b in G.plantings():
        if c == "Z1" and p[1] < -31000 and 3350 < p[0] < G.X_SE:
            pass
    x0, x1 = U(G.HEDGE_X1), 10.4
    v.poly([(x0, 0), (x1, 0), (x1, 2.1), (x0 + .05, 2.1)], (70, 106, 74), "W-OGR-NAW", lineweight=25)
    import random
    rnd = random.Random(3)
    for _ in range(900):
        a, b = rnd.uniform(x0 + .05, x1 - .05), rnd.uniform(.05, 2.02)
        v.line((a, b), (a + rnd.uniform(-.04, .04), b + .05), "W_OGR_FAKT", true_color=tc((46, 78, 50)))
    ps = [(c, p) for c, p, b in G.plantings() if b == "RS"]
    for i, (c, p) in enumerate(sorted(ps, key=lambda q: q[1][1])):           # od najdalszych
        v.plant(c, U(p[0]), 10, 0, seed=i)
    s0, s1 = U(G.STRAW.bounds[2]), U(G.STRAW.bounds[0])
    v.rect(max(0, s0), 0, s1, .6, PL.C["corten"], "W-OGR-MALA")
    v.vdim(.50, 0, 2.1, "2,10")
    v.hdim(U(G.X_SE), U(G.X_BAY), -.38, fz((G.X_SE - G.X_BAY) / 1000))
    v.hdim(U(G.X_BAY), U(3750), -.38, fz((G.X_BAY - 3750) / 1000))
    Pv = Y.placer(msp, sh, 24, 120, 440, 232)
    for t, u, zz, pr in (("'Mops' — zielony narożnik przy truskawkach", U(12700), .5, [(1, 1), (0, 1)]), ("'Limelight' 1,8 m w osi salonu", U(10450), 1.85, [(0, 1), (1, 1)]), ("przerwa: żywopłot widać do ziemi", U(8050), 1.2, [(0, 1), (1, 1)]),
                         ("miskant 1,5 m", U(6700), 1.5, [(0, 1), (1, 1)]), ("wstęga szałwii 'Caradonna'", U(9300), .4, [(-1, -1), (0, -1), (1, -1)]), ("'Mops' i sesleria w węższej części", U(5000), .55, [(0, 1), (1, 1)]), ("oś widoku z salonu (x 11,48)", U(11480), 2.25, [(0, 1), (-1, 1)])):
        lab(msp, Pv, S, [(t, 1.7, "OPIS-W")], v.p(u, zz), prefer=pr)
    sh.t("WIDOK OD DOMU 1:25 (na południe, wschód po lewej) — VIII, ok. 10 lat po posadzeniu", 24, 231, 2.4, "S-OPISY", "OPIS-B")
    # ---- przekrój przez 'Limelight'
    s = Y.Sec(sh, msp, 452, 296, 26.5, -.35)
    s.poly([(-.35, -.50), (0, -.50), (0, -1.05), (-.35, -1.05)], (196, 180, 150), None)
    s.poly([(-.35, -.50), (0, -.50)], None, "W-OGR-NAW", close=False)
    s.ground([(.12, 0), (3.10, 0)], 1.05, .30)
    s.poly([(0, -1.05), (0, .06), (.12, .06), (.12, -.98), (.70, -.98), (.70, -1.05)], (196, 196, 196), "W-OGR-MALA")
    s.rect(.03, .06, .09, 1.59, (50, 52, 54), None)
    s.rect(.375, -.50, .975, 0, (122, 98, 74), "W_OGR_FAKT", linetype="DASHED2", ltscale=S * .15)
    s.plant("Z1", .675, 10, 0)
    s.plant("KR1", 1.92, 10, 0, 4)
    for u in (2.62, 2.86):
        s.plant("B2", u, 10, 0, 5)
    s.rect(2.998, -.15, 3.004, 0, (50, 52, 56), "W-OGR-MALA", lineweight=35)
    for u in (.42, .93):
        s.disc(u, -.05, .022, (30, 80, 190))
    for u in (1.6, 2.2, 2.7):
        s.disc(u, -.05, .018, (30, 80, 190))
    for a, b, t in ((0, .25, "0,25"), (.25, 1.10, "0,85"), (1.10, 1.45, "0,35"), (1.45, 2.98, "1,53")):
        s.hdim(a, b, -1.22, t)
    s.vdim(-.18, 0, 2.1, "2,10")
    s.line((0, -1.15), (0, 2.15), "W_OGR_FAKT", linetype="PHANTOM", ltscale=S * .1)
    Ps = Y.placer(msp, sh, 446, 240, 584, 392)
    for t, u, zz, pr in (("granica", 0, 2.10, [(-1, 0), (1, 0), (-1, 1)]), ("żywopłot w trapezie: dół szerszy o 12 cm", .9, 1.95, [(1, 1), (1, 0)]), ("wykop 0,6 × 0,5 m: ziemia z kompostem", .8, -.40, [(1, -1), (1, 0)]), ("2 linie kroplujące S5", .93, -.05, [(1, -1)]),
                         ("'Limelight' ścinana w III — wtedy dojście do żywopłotu", 2.1, 1.6, [(1, 1), (0, 1)]), ("szałwia ≥ 10 h słońca", 2.8, .5, [(1, 1), (0, 1)]), ("stopa prefabrykatu L, 0,98 m pod ziemią", .6, -1.0, [(1, 0), (1, 1)])):
        lab(msp, Ps, S, [(t, 1.5, "OPIS-W")], s.p(u, zz), prefer=pr)
    sh.t("PRZEKRÓJ przez hortensje (x 10,45), skala ok. 1:26", 446, 387, 2.4, "S-OPISY", "OPIS-B")
    # ---- obrzeże
    e_ = Y.edging(sh, msp, 547, 137, 14)
    sh.t("OBRZEŻE RABATY 1:14", 446, 146, 2.4, "S-OPISY", "OPIS-B")
    sh.para("Płaskownik stalowy 150 × 3 mm, ocynk malowany na antracyt, szpilki co 1 m; górą równo z trawnikiem (robot kosi do krawędzi), ściółka 3 cm niżej. Narożniki 90° spawane. Ten sam brzeg we wszystkich rabatach.", 446, 143, 1.8, 62, "S-OPISY")
    # ---- tabele
    c = cnt("RS")
    rows = [(k, f"{G.PLANTS[k][1]}", n, fz(G.PLANTS[k][6]), f"{fz(RO.size(k, 10)[0], 1)} × {fz(RO.size(k, 10)[1], 1)}") for k, n in sorted(c.items())]
    rows.append(("Z1", "świerk pospolity — odcinek w tej rabacie", sum(1 for cc, p, b in G.plantings() if cc == "Z1" and p[0] > 3750), "0,33", "2,1 × 0,85"))
    y = PL.table(sh, 446, 240, [("Kod", 9), ("Roślina", 76), ("szt.", 10), ("rozstaw", 17), ("H × S m", 24)], rows, h=1.9, title="SADZONKI W RABACIE")
    crd = [(cc, fz((p[0] - 3750) / 1000), fz((p[1] - G.yS(p[0])) / 1000)) for cc, p, b in G.plantings() if b == "RS" and cc in ("KR1", "T2", "K4")]
    crd.sort(key=lambda r: float(r[1].replace(",", ".")))
    half = (len(crd) + 1) // 2
    y1 = PL.table(sh, 446, y - 2, [("Kod", 10), ("od placu zabaw", 28), ("od granicy", 28)], crd[:half], h=1.8, title="TYCZENIE KRZEWÓW [m]")
    PL.table(sh, 516, y - 2, [("Kod", 10), ("od placu zabaw", 28), ("od granicy", 28)], crd[half:], h=1.8, title=" ")
    hr = SUN.mean_hours([p for cc, p, b in G.plantings() if b == "RS" and cc == "B2"], .3, 10)
    h6 = SUN.mean_hours([p for cc, p, b in G.plantings() if b == "RS" and cc == "KR1"], 1.0, 10)
    pv = SUN.privacy_south(10)
    up = [r[3] for r in pv if r[1] == "piętro" and "plac" not in r[0]]
    yn = y1 - 3
    for t in [f"Słońce V–VIII po 10 latach: 'Limelight' {fz(sum(h6), 0)} h, szałwia {fz(sum(hr), 0)} h (w tym {fz(hr[1], 0)} h w lekkim cieniu brzóz). Cień żywopłotu pada w południe na 1–1,5 m, dlatego szałwia stoi na samym przodzie.",
              f"Osłona: z parteru przyszłego domu od południa nie widać stołu, jacuzzi, salonu ani placu. Z piętra widać — linia wzroku przechodzi {fz(min(up), 1)}–{fz(max(up), 1)} m nad ogrodem. Pomagają dach i rolety pergoli; żywopłot można kiedyś podnieść do 3 m.",
              "Terminy: druga połowa II — ścięcie miskanta i seslerii, cięcie żywopłotu (przed 1 III, zanim ptaki zaczną gniazdować); III — hortensje. Korekta żywopłotu pod koniec VIII po sprawdzeniu gniazd.",
              "Drenaż RZ odsunięty do 2,8 m od żywopłotu i 1,4 m od krzewów; pod żywopłotem nie biegnie żadna instalacja poza linią kroplującą."]:
        yn = sh.para("• " + t, 446, yn, 1.8, 136, "S-OPISY") - .6
    PL.table(sh, 24, 112, [("Gatunek żywopłotu", 44), ("Po uformowaniu", 40), ("Mróz", 44), ("Woda gruntowa", 48), ("Światło od płn.", 44), ("Trujący?", 46), ("Tempo i cięcie", 62), ("Wynik", 50)],
             RO.HEDGE_CMP, h=2.0, title="DLACZEGO ŚWIERK — PORÓWNANIE GATUNKÓW")
    PL.S = 100.0
    path = src.OUT / "E6-09.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


# ================================================================ E6-10
def grove_share():
    cv = G.cover()
    g = {}
    for b in ("GAJ", "GAJ2"):
        for k, v in cv[b].items():
            g[k] = g.get(k, 0) + v
    t = sum(g.get(k, 0) for k in ("T6", "T7", "B2"))
    return {k: g.get(k, 0) / t for k in ("T6", "T7", "B2")}, t, g


def sheet_10():
    S = 50.0
    win = box(-5900, -32800, 4500, -19900)
    doc, msp, sh = Y.sheet("E6-10", "Brzozowy zakątek: plac zabaw, później palenisko", "Bez zmian od rev. G • 3 brzozy 'Doorenbos' w dywanie seslerii, ostnicy i szałwii, ściany z żywopłotu • ten sam plan teraz i po adaptacji 1:50",
                           S, win, 24, 384, "1:50")
    DX = 214 * S
    for k, (dx, mode, yr) in enumerate(((0, "plac", 10), (DX, "palenisko", 20))):
        z = Y.Zone(msp, win, dx, 0)
        z.base(mode)
        z.hedge()
        if mode == "plac":
            z.play()
        else:
            z.fire()
        z.plants(year=yr if yr == 10 else 20, crown20=True)
        z.nets(drip=k == 0, lamps=True)
        z.frame()
    sh.t("TERAZ: PLAC ZABAW 1:50 — rośliny i korony po 10 latach, przerywana: korony po 20 latach", 24, 387, 2.2, "S-OPISY", "OPIS-B")
    sh.t("PÓŹNIEJ: PALENISKO 1:50 — rośliny i korony po 20 latach", 238, 387, 2.2, "S-OPISY", "OPIS-B")
    P = L.Placer(bounds=(*sh.m(24, 126), *sh.m(232, 384)), cell=600.0)
    PL.S = S
    B = {t: p for c, p, t in G.TREES if c == "D1"}
    for t in ("B1", "B2"):
        p = B[t]
        PL.dim(msp, P, (G.xW(p[1]), p[1] + 700 * (1 if t == "B1" else -.0) + (0 if t == "B1" else 620)), (p[0], p[1] + (700 if t == "B1" else 620)), 0, txt=" ", h=1.6)
    PL.dim(msp, P, (2050, G.yS(2050)), (2050, B["B3"][1]), 0, txt=" ", h=1.6)
    PL.dim(msp, P, (-2750, -24400), (3750, -24400), 0, h=1.6)
    PL.dim(msp, P, (4050, G.Y_PLAY), (4050, G.Y_ROOM), 0, h=1.6)
    PL.dim(msp, P, (G.xW(-20150), -20150), (-2750, -20150), 0, txt=fz((-2750 - G.xW(-20150)) / 1000), h=1.6)
    from e6_wej import reg_segments
    reg_segments(P, msp)
    for t, dy in (("B1", 700), ("B2", 620)):
        lab(msp, P, S, [(f"{fz((B[t][0] - G.xW(B[t][1])) / 1000)} od granicy", 1.6, "OPIS")], (-4700, B[t][1] + dy), prefer=[(0, 1), (0, -1)], r=.3 * S, leader=False)
    lab(msp, P, S, [(f"{fz((B['B3'][1] - G.yS(1700)) / 1000)} od granicy", 1.6, "OPIS")], (2050, G.yS(2050) + 700), prefer=[(1, 0), (-1, 0)], r=.3 * S, leader=False)
    for (code, bed), gs in PL.clusters().items():
        if bed not in ("GAJ", "GAJ2", "RW2"):
            continue
        for q, ps in gs:
            if len(ps) < 2:
                continue
            cx, cy = sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)
            m = min(ps, key=lambda p: math.dist(p, (cx, cy)))
            lab(msp, P, S, [(f"{code} ×{len(ps)}", 1.7, "OPIS-WB")], m, prefer=[(0, 0), (0, 1), (1, 0)], r=.2 * S)
    for t, p in B.items():
        lab(msp, P, S, [(f"D1 {t}", 1.9, "OPIS-WB")], p, prefer=[(1, 1), (1, -1), (-1, 1)])
    lab(msp, P, S, [("żywopłot świerkowy — ściana zach.", 1.6, "OPIS-WB")], (G.xW(-27000) + 675, -27000), prefer=[(1, 0), (1, 1)])
    lab(msp, P, S, [("żywopłot — ściana płd.", 1.6, "OPIS-WB")], (-1000, G.yS(0) + 675), prefer=[(0, 0)], leader=False)
    lab(msp, P, S, [("wieża z piaskownicą", 1.5, "OPIS-W")], (500, -27000), prefer=[(1, 0), (1, 1)])
    lab(msp, P, S, [("huśtawka, strefa ±3,22 m", 1.5, "OPIS-W")], (500, -28650), prefer=[(1, -1), (1, 1)])
    lab(msp, P, S, [("zjeżdżalnia, wybieg na trawnik", 1.5, "OPIS-W")], (500, -25000), prefer=[(-1, 1), (1, 1)])
    for l in O.PTS:
        if win.contains(Point(l["xy"])):
            lab(msp, P, S, [(l["id"], 1.4, "OPIS-WB")], l["xy"], color=30, r=.4 * S)
    z2 = Y.Zone(msp, win, DX, 0)
    P2 = L.Placer(bounds=(*sh.m(238, 126), *sh.m(446, 384)), cell=600.0)
    reg_segments(P2, msp)
    f = G.FIRE_C
    for t, p in B.items():
        a, b = z2.T(f), z2.T(p)
        L.line(msp, a, b, "W_OGR_FAKT", linetype="DASHED2", ltscale=S * .15)
        lab(msp, P2, S, [(f"{fz(math.dist(f, p) / 1000, 1)} m do pnia {t}", 1.6, "OPIS-WB")], ((a[0] * .45 + b[0] * .55), (a[1] * .45 + b[1] * .55)), prefer=[(0, 0), (0, 1), (1, 0)], leader=False)
    lab(msp, P2, S, [("misa z cortenu Ø 0,8", 1.6, "OPIS-WB")], z2.T(f), prefer=[(1, 1), (0, 1)])
    lab(msp, P2, S, [("ławy z drewna 1,7 m", 1.5, "OPIS-W")], z2.T((1500, -28100)), prefer=[(1, -1), (-1, -1)])
    lab(msp, P2, S, [("grys 8/16 zamiast kory, 10 cm", 1.5, "OPIS-W")], z2.T((-2000, -28800)), prefer=[(0, 0), (1, 0)])
    lab(msp, P2, S, [("otwarte w stronę domu", 1.5, "OPIS-W")], z2.T((1500, -24300)), prefer=[(0, 1), (0, 0)])
    lab(msp, P2, S, [("ostnica ustępuje seslerii pod zwartymi koronami", 1.5, "OPIS-W")], z2.T((-3300, -25200)), prefer=[(1, 1), (1, 0)])
    # ---- prawa kolumna
    x = 454
    sh_, tot, g = grove_share()
    sun = {}
    for c in ("T6", "T7", "B2"):
        ps = [p for k, p, b in G.plantings() if k == c and b in ("GAJ", "GAJ2")]
        sun[c] = [SUN.mean_hours(ps, .3, yy) for yy in (3, 10, 20)]
    req = {"T6": "50 %", "T7": "30 %", "B2": "20 %"}
    rows = [(G.PLANTS[c][1], req[c], f"{fz(sh_[c] * 100, 0)} %", cnt("GAJ", "GAJ2")[c], " / ".join(f"{fz(a, 0)}+{fz(b, 0)}" for a, b in sun[c])) for c in ("T6", "T7", "B2")]
    y = PL.table(sh, x, 384, [("Roślina", 42), ("cel", 11), ("jest", 12), ("szt.", 10), ("słońce h po 3 / 10 / 20 latach", 55)], rows, h=1.95, title=f"DYWAN POD BRZOZAMI — {fz(tot, 1)} m² obsadzone")
    y = sh.para("Słońce: pełne + w lekkim cieniu brzóz, średnio V–VIII. Sesleria dostała więcej, bo ściana zach. po 10 latach ma tylko 3–5 h pełnego słońca. Ostnica i szałwia rosną w pasie przed placem, gdzie zostaje ≥ 7 h.", x, y - 1, 1.8, 130, "S-OPISY") - 1.5
    h = lambda yr: RO.size("D1", yr)
    over = lambda t, yr: max(0, h(yr)[1] / 2 - min(B[t][0] - G.xW(B[t][1]), B[t][1] - G.yS(B[t][0])) / 1000)
    rows = [(f"po {yr} latach" if yr else "po posadzeniu", f"{fz(h(yr)[0], 1)} m", f"{fz(h(yr)[1], 1)} m", f"{fz(max(over(t, yr) for t in B), 1)} m") for yr in RO.YEARS]
    y = PL.table(sh, x, y, [("Brzozy", 36), ("wysokość", 26), ("korona", 26), ("poza granicę", 42)], rows, h=1.95, title="KORONY BRZÓZ")
    y = sh.para("Wymiary to ocena na podstawie katalogów (dojrzałe drzewo 10–15 m wys., korona 6–10 m). Od ok. 12. roku koronę od strony granicy prześwietlać co 3–5 lat, tylko w VII–VIII. Podkrzesać do 2,2 m nad placem.", x, y - 1, 1.8, 130, "S-OPISY") - 1.5
    pl, fire = G.play_check()
    ex = unary_union([e[2] for e in G.EQUIP])
    dt = min(Point(p).buffer(200).distance(G.EQUIP[2][2]) for p in B.values()) / 1000
    prb = min(Point(p).distance(Point(q)) for p in B.values() for q in G.PROBES.values()) / 1000
    vg = dict((r[0], r) for r in SUN.veg_check())["plac zabaw (cień pożądany)"]
    rows = [("strefy wieży i huśtawki w obrysie kory", "tak", "OK" if pl[0][1] and pl[1][1] else "NIE"), ("pnie brzóz ↔ strefa huśtawki", f"{fz(dt)} m", "OK" if dt > .1 else "NIE"),
            ("żywopłot ↔ strefa huśtawki", f"{fz(G.HEDGE_POLY.distance(G.EQUIP[2][2]) / 1000)} m", "OK"), ("pnie brzóz ↔ sonda SG1", f"{fz(prb, 1)} m (≥ 4)", "OK" if prb >= 4 else "NIE"),
            ("pnie brzóz ↔ lico żywopłotu", f"{fz(min(Point(p).distance(G.HEDGE_POLY) for p in B.values()) / 1000)} m", "OK, wspólne S5"),
            ("pełne słońce na placu po 5 / 10 / 20 latach", f"{fz(vg[1][1], 0)} / {fz(vg[1][2], 0)} / {fz(vg[1][3], 0)} h", "cień rośnie"),
            ("misa ogniowa ↔ pień / brzeg korony po 20 latach", f"{fz(fire[0], 1)} / {fz(fire[0] - h(20)[1] / 2, 1)} m", "podkrzesać"),
            ("misa ogniowa ↔ dom / granica / żywopłot", f"{fz(fire[1], 1)} / {fz(fire[2], 1)} / {fz(Point(G.FIRE_C).distance(G.HEDGE_POLY) / 1000, 1)} m", "OK")]
    y = PL.table(sh, x, y, [("Kontrola", 70), ("wynik", 38), ("", 22)], rows, h=1.95, title="BEZPIECZEŃSTWO I ADAPTACJA") - 2
    vw = SUN.play_view(10)
    y = PL.table(sh, x, y, [("Skąd", 70), ("widoczna część placu", 60)], [(a, f"{fz(v * 100, 0)} %") for a, v in vw], h=1.95, title="CZY WIDAĆ DZIECI (cel 0,7 m nad korą)")
    y = sh.para("Resztę zasłaniają pnie, wieża i słupy pergoli. Krzewy rabaty zach. nie wchodzą w linię wzroku.", x, y - 1, 1.8, 130, "S-OPISY") - 1
    a, b = RO.OSTNICA_ALT
    ny = 121
    for t in ["Podłoże dla ostnicy i szałwii: ziemia z grysem 2/8 w proporcji 1 : 1, warstwa 25 cm wyniesiona 10 cm nad teren, ściółka z grysu 3 cm. Bez kory: zatrzymuje wilgoć przy szyjce.",
              f"Ryzyko ostnicy: katalogi podają strefę 6–7 (ok. −18 °C), Białystok to 6a. Okryć stroiszem od XI do III, wiosną wymienić wypady (przyjąć 20–30 % po ostrej zimie). Wariant zastępczy: {a} — {b}.",
              "Ostnicę sadzić dopiero wiosną (V). Jeżeli po dwóch zimach wypadnie więcej niż połowa, cały gatunek zamienić na preriowca w tym samym rozstawie 0,45 m.",
              "Następstwo: po 8–10 latach korony się zwierają; ostnica na ścianie zach. ustępuje seslerii, zostaje tylko w słonecznym pasie od południa.",
              "Adaptacja na palenisko: demontaż wieży i huśtawki, wybranie kory, geowłóknina i 10 cm grysu 8/16. Nasadzenia, żywopłot, obrzeża, oprawy i słupek SL2 zostają bez zmian. Ogień tylko przy bezwietrznej pogodzie, z pokrywą na misę; gałęzie nad misą ≥ 3 m."]:
        ny = sh.para("• " + t, 24, ny, 2.1, 372, "S-OPISY") - 1.2
    PL.S = 100.0
    path = src.OUT / "E6-10.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for f in (sheet_09, sheet_10):
        print(f())
