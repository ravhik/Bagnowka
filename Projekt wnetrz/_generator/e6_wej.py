# -*- coding: utf-8 -*-
"""E6-07 — strefa wejścia od furtki do drzwi (rev. H: świdośliwa Lamarcka w osi trawnika; rev. G: grupy zamiast krzewów na przemian, graby 'Frans Fontaine'; rev. F: ławka zamiast rowerów, nowe rośliny, GN-W2 na ścianie bocznej; układ z rev. E, uwaga inwestora: „bardzo przeanalizować … elegancki i funkcjonalny”).
A2 pion: plan 1:50 (okno x 6,3…15,3, y −5,0…7,9), przekrój W–W wzdłuż osi furtka–drzwi 1:50, analiza, kontrola funkcji
(e6.entry_check), materiały, rośliny, światło, rozważone warianty. Wszystko przycinane do okna planu."""
import math

import ezdxf
from shapely.geometry import Point, box, LineString, Polygon
from shapely.ops import unary_union

import e6 as G
import e6_osw as O
import e6_plan as PL
import src
import wlib as L

S = 50.0
WIN = box(6300, -5000, 15300, 7900)
PX0, PY0 = 24.0, 566.0                       # lewy górny róg okna planu na papierze
X0 = WIN.bounds[0] - PX0 * S
Y0 = WIN.bounds[3] - PY0 * S
SEC_U0, SEC_PX, SEC_PY = -0.8, 24.0, 205.0   # przekrój: u = odległość od linii ogrodzenia [m], z względem ±0,00 [m]
C = PL.C
VY = -800                                    # płaszczyzna przekroju V–V (przez ławkę i dziedziniec)
tc = ezdxf.colors.rgb2int


def clip(g):
    return g.intersection(WIN) if g is not None and not g.is_empty else g


def cf(msp, g, rgb, layer="W_OGR_WYP"):
    PL.fill(msp, clip(g), rgb, layer=layer, raw=True)


def co(msp, g, layer, **kw):
    g = clip(g)
    if g.is_empty:
        return
    if g.geom_type in ("LineString", "MultiLineString"):
        for s in getattr(g, "geoms", [g]):
            PL.ol(msp, list(s.coords), layer, close=False, **kw)
    else:
        PL.ol(msp, g, layer, **kw)


def cl(msp, pts, layer, **kw):
    co(msp, LineString(pts), layer, **kw)


def sp(u, z):
    """Punkt przekroju (u [m] od ogrodzenia w głąb działki, z [m] względem ±0,00) → model."""
    return (X0 + (SEC_PX + (u - SEC_U0) * 20.0) * S, Y0 + (SEC_PY + z * 20.0) * S)


def U(y):
    return (G.YN - y) / 1000.0


def reg_segments(P, msp):
    """Wszystkie linie warstw W- jako przeszkody opisów (Placer sam pomija to, co poza jego obszarem)."""
    for e in msp.query("LWPOLYLINE LINE"):
        if not e.dxf.layer.startswith("W-"):
            continue
        if e.dxftype() == "LINE":
            pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]
        else:
            pts = [(p[0], p[1]) for p in e.get_points()]
            if e.closed:
                pts.append(pts[0])
        for a, b in zip(pts[:-1], pts[1:]):
            P.add_segment(a, b, pad=0)


def tag(msp, P, n, xy, r=110):
    x, y = xy
    b = (x - r, y - r, x + r, y + r)
    if not P.free(b, pad=15):
        bb, need, _ = P.place(x, y, 2 * r, 2 * r, 25, 35, rings=30, gap=20, leader_from=0)
        c = ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
        d = math.dist(c, xy)
        if d > r:
            L.line(msp, xy, (c[0] + (x - c[0]) * r / d, c[1] + (y - c[1]) * r / d), "W-OGR-NUM", lineweight=13)
            msp.add_circle(xy, 22, dxfattribs={"layer": "W-OGR-NUM"})
        x, y = c
    P.add_obstacle(x - r, y - r, x + r, y + r)
    H = msp.add_hatch(dxfattribs={"layer": "W-OGR-NUM"})
    H.set_solid_fill(color=7, rgb=(255, 255, 255))
    H.paths.add_edge_path().add_arc((x, y), r, 0, 360)
    msp.add_circle((x, y), r, dxfattribs={"layer": "W-OGR-NUM", "lineweight": 25})
    L.text(msp, str(n), (x, y), 1.8 * S, "W-OGR-NUM", "OPIS-B", "MIDDLE_CENTER")


def plan(msp, sh, marks=True):
    hard, beds, hedges, lawn = G.surfaces()
    cf(msp, box(WIN.bounds[0], G.YN, WIN.bounds[2], WIN.bounds[3]), C["street"])
    cf(msp, G.PLOT, C["gravel"])
    cf(msp, lawn, C["lawn"])
    cf(msp, beds, C["bed"])
    PL.dots(msp, clip(G.opaska()), 30, 18, (150, 140, 120))
    drive = unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT)
    cf(msp, drive, C["drive"])
    PL.joints(msp, clip(drive), 300, 600, 0, 0, True)
    walk = unary_union([G.FPATH, G.LAND, G.BENCH_PAD]).difference(G.BLD)
    cf(msp, walk, C["path"])
    PL.joints(msp, clip(G.FPATH), 1200, 600, 9775, 0, True, rgb=(110, 110, 110))
    PL.joints(msp, clip(unary_union([G.LAND, G.BENCH_PAD]).difference(G.BLD)), 1200, 600, 8040, 0, True, rgb=(110, 110, 110))
    for g in (drive, walk):
        co(msp, g, "W-OGR-NAW")
    # lawenda: żwirowy wał wzdłuż podjazdu
    cf(msp, G.DRY, (206, 198, 182))
    PL.dots(msp, clip(G.DRY), 60, 16, (150, 140, 120))
    # odwodnienia liniowe
    for g in (box(9280, -4400, 11600, -4280), box(9775, 6980, 11575, 7100)):
        cf(msp, g, (90, 90, 92))
        co(msp, g, "W-OGR-MALA")
    # budynek
    cf(msp, G.BLD, C["bld"])
    k01 = ezdxf.readfile(str(src.PODKLAD[0]))
    for e in k01.modelspace():
        if e.dxf.layer == "A_Sciany_PB" and e.dxftype() in ("LWPOLYLINE", "LINE"):
            pts = [(p[0], p[1]) for p in e.get_points()] if e.dxftype() == "LWPOLYLINE" else [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]
            if e.dxftype() == "LWPOLYLINE" and e.closed:
                pts = pts + [pts[0]]
            g = clip(LineString(pts))
            for s in getattr(g, "geoms", [g]):
                if s.geom_type == "LineString" and not s.is_empty:
                    L.pline(msp, list(s.coords), "A_PODKLAD", true_color=tc((150, 150, 150)))
    co(msp, G.BLD, "W-OGR-BUD")
    for oid, a, b, kind in G.OPENINGS:
        g = LineString([a, b]).buffer(110, cap_style=2)
        if WIN.intersects(g):
            cf(msp, g, (120, 170, 200))
    sl = G.SIDELIGHT
    cf(msp, LineString(sl).buffer(110, cap_style=2), (150, 200, 225))
    # drzwi otwierane na zewnątrz: skrzydło i łuk
    hx, hy = G.DOOR_HINGE
    PL.ln(msp, (hx, hy), (hx, hy + G.DOOR_LEAF), "W-OGR-MALA", lineweight=35)
    msp.add_arc((hx, hy), G.DOOR_LEAF, 90, 180, dxfattribs={"layer": "W_OGR_FAKT"})
    # podsufitka wnęki
    L.pline(msp, [(8040, -3330), (13430, -3330)], "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.25)
    # ogrodzenie, furtka, słupki
    for x0_, x1_ in ((WIN.bounds[0], G.WICKET[0] - 240), (G.WICKET[1] + 240, WIN.bounds[2])):
        PL.ln(msp, (x0_, G.YN), (x1_, G.YN), "W-OGR-OGRODZ", lineweight=70)
    for x in (G.WICKET[0] - 240, G.WICKET[1], 13400, 15300 - 30):
        cf(msp, box(x, G.YN - 120, x + 240, G.YN + 120), (70, 70, 72))
    a = (G.WICKET[1], G.YN - 60)
    PL.ln(msp, a, (a[0] - 1000 * math.cos(math.radians(60)), a[1] - 1000 * math.sin(math.radians(60))), "W-OGR-OGRODZ")
    msp.add_arc(a, 1000, 180, 240, dxfattribs={"layer": "W_OGR_FAKT"})
    # rośliny (korony docelowe, przycięte do okna)
    for code, p, bed in sorted(G.plantings(), key=lambda q: G.PLANTS[q[0]][4]):
        if not WIN.buffer(2300).contains(Point(p)):
            continue
        spc = G.PLANTS[code]
        if code in ("Z1", "D1"):
            continue
        if code == "D6":                                       # korona szeroka: tylko obrys i pnie, żeby było widać trawnik pod nią
            r = PL.RO.size(code, 10)[1] * 500
            co(msp, Point(p).buffer(r, 48), "W_OGR_ROSL", true_color=tc((70, 110, 60)), lineweight=25)
            for k in range(20):
                q = (p[0] + (r - 190) * math.cos(k * math.pi / 10), p[1] + (r - 190) * math.sin(k * math.pi / 10))
                co(msp, Point(q).buffer(270, 16), "W_OGR_ROSL", true_color=tc((110, 145, 90)))
            for k in range(4):
                q = (p[0] + 130 * math.cos(math.radians(45 + 90 * k)), p[1] + 130 * math.sin(math.radians(45 + 90 * k)))
                if WIN.contains(Point(q)):
                    PL.disc_fill(msp, q, 55, (110, 90, 70), raw=True)
            continue
        if code == "D4":
            r = PL.RO.size(code, 10)[1] * 500
            cf(msp, Point(p).buffer(r, 36), (176, 196, 150))
            co(msp, Point(p).buffer(r, 36), "W_OGR_ROSL", true_color=tc((70, 110, 60)), lineweight=25)
            for k in range(3):
                q = (p[0] + 160 * math.cos(math.radians(30 + 120 * k)), p[1] + 160 * math.sin(math.radians(30 + 120 * k)))
                PL.disc_fill(msp, q, 55, (110, 90, 70), raw=True)
            continue
        r = PL.plant_r(code)
        g = Point(p).buffer(r, 28)
        cf(msp, g, spc[10], layer="W_OGR_ROSL")
        co(msp, g, "W_OGR_ROSL", true_color=tc(tuple(int(c * 0.7) for c in spc[10])))
    # ławka: siedzisko z listew, oparcie od strony lilaków
    cf(msp, G.BENCH, C["wood"])
    co(msp, G.BENCH, "W-OGR-MALA")
    bx0, by0, bx1, by1 = G.BENCH.bounds
    for k in range(1, 5):
        cl(msp, [(bx0, by0 + k * 80), (bx1, by0 + k * 80)], "W_OGR_FAKT")
    cf(msp, box(bx0, by1 - 60, bx1, by1), (90, 66, 46))
    # sieci pod ziemią
    cl(msp, G.SEWER, "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.3, true_color=tc((150, 90, 40)), lineweight=25)
    for path in (G.RAIN_A, G.RAIN_BR[6]):
        cl(msp, path, "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.3, true_color=tc((60, 160, 60)), lineweight=25)
    for k in ("K-F", "K-F2", "K-F3"):
        cl(msp, G.CABLES[k], "W_OGR_FAKT", linetype="DASHDOT", ltscale=S * 0.2, true_color=tc((200, 30, 30)), lineweight=18)
    # oś furtka–drzwi
    L.pline(msp, [(10675, 7750), (10675, -4440)], "W_OGR_FAKT", linetype="CENTER", ltscale=S * 0.3, true_color=tc((40, 40, 40)))
    # oprawy, gniazda, słupek furtki
    org = (230, 120, 0)
    for l in O.PTS:
        if not WIN.contains(Point(l["xy"])):
            continue
        x, y = l["xy"]
        PL.disc_fill(msp, (x, y), 110, org, raw=True)
        msp.add_circle((x, y), 170, dxfattribs={"layer": "W-OGR-OSW"})
        if l["az"] is not None:
            a_ = math.radians(l["az"])
            L.arrow(msp, (x, y), (x + 520 * math.cos(a_), y + 520 * math.sin(a_)), 120, "W-OGR-OSW")
    seg = O.LINES[1][1][0]
    PL.ln(msp, seg[0], seg[1], "W-OGR-OSW", lineweight=70, true_color=tc(org))
    ft = next(p for i, p, _ in G.EPTS if i == "FT/VD")
    cf(msp, box(ft[0] - 120, ft[1] - 120, ft[0] + 120, ft[1] + 120), (200, 30, 30))
    for k, xy, d in G.GN[:2]:
        cf(msp, box(xy[0] - 110, xy[1] - 110, xy[0] + 110, xy[1] + 110), (200, 30, 30))
    if not marks:
        return
    # oznaczenie przekroju V–V (y −0,8, patrzymy na południe)
    for x in (6550, 15050):
        L.solid_tri(msp, (x, VY - 420), (x - 170, VY), (x + 170, VY), "W-OGR-OPIS")
        L.text(msp, "V", (x, VY + 140), 2.2 * S, "W-OGR-OPIS", "OPIS-B", "BOTTOM_CENTER")
    L.pline(msp, [(6550, VY), (15050, VY)], "W_OGR_FAKT", linetype="PHANTOM", ltscale=S * 0.2)
    # oznaczenie przekroju W–W (patrzymy na zachód)
    for y in (7650, -4750):
        L.solid_tri(msp, (10675 - 420, y), (10675, y + 170), (10675, y - 170), "W-OGR-OPIS")
        L.text(msp, "W", (10675 - 560, y), 2.2 * S, "W-OGR-OPIS", "OPIS-B", "MIDDLE_RIGHT")


def annotate(msp, sh):
    P = L.Placer(bounds=(*sh.m(PX0, 302), *sh.m(PX0 + 180, PY0)), cell=600.0)
    for a, b in PL.SEGS:
        P.add_segment(a, b, pad=0)
    PL.S = S
    lab = lambda lines, xy, **kw: PL.label(msp, P, lines, xy, r=kw.pop("r", 0.6 * S), **kw)
    for x, y, v in ((10675, -3950, 153.98), (12300, -2350, 153.96), (10300, 1130, 153.86), (10300, 6750, 153.68), (6800, 1100, 153.96), (14700, 2300, 153.78)):
        PL.level_mark(msp, P, x, y, v)
    PL.dim(msp, P, (9775, 5450), (11575, 5450), 0, h=1.6)
    PL.dim(msp, P, (8250, -4440), (8250, -2140), 0, h=1.6)
    PL.dim(msp, P, (7350, 380), (7350, 1880), 0, h=1.6)
    PL.dim(msp, P, (11575, -2600), (13430, -2600), 0, h=1.6)
    PL.dim(msp, P, (14350, -2140), (14350, -450), 0, h=1.6)
    PL.dim(msp, P, (7200, 7500), (9775, 7500), 0, h=1.6)
    PL.dim(msp, P, (11575, 7500), (13430, 7500), 0, h=1.6)
    reg_segments(P, msp)
    for n in (3, 4, 5, 8, 31, 37, 38):
        e = next(q for q in G.ELEMENTS if q[0] == n)
        tag(msp, P, n, e[4])
    lab([("oś furtki = oś drzwi Dz1", 1.6, "OPIS-WB")], (10675, 4300), prefer=[(1, 0)], r=0.3 * S)
    lab([("łuk skrzydła r 1,03 — drzwi na zewnątrz", 1.5, "OPIS-W")], (10700, -3700), prefer=[(1, 1), (1, 0)])
    lab([("doświetle Dz1-d", 1.5, "OPIS-W")], (9680, -4500), prefer=[(-1, -1), (0, -1)])
    lab([("podsufitka +2,30, LED LW", 1.5, "OPIS-W")], (12900, -3330), prefer=[(1, 1), (0, 1)])
    lab([("odwodnienie liniowe przy progu", 1.4, "OPIS-W")], (11300, -4340), prefer=[(1, 0), (1, 1)])
    lab([("odwodnienie liniowe przy furtce", 1.4, "OPIS-W")], (11400, 7040), prefer=[(1, -1), (1, 0)])
    lab([("GN-W1 na ścianie bocznej", 1.4, "OPIS-WB")], G.GN[0][1], prefer=[(1, 0), (1, 1)], color=1)
    lab([("GN-W2 na ścianie bocznej", 1.4, "OPIS-WB")], G.GN[1][1], prefer=[(1, 0), (1, -1)], color=1)
    lab([("słupek furtki: wideodomofon, wrzutnik, numer podświetlany", 1.4, "OPIS-W")], (10055, 7270), prefer=[(-1, 1), (1, 1)])
    lab([("ławka 1,60 × 0,45", 1.5, "OPIS-WB"), ("przodem do drzwi, plecami do lilaków", 1.35, "OPIS-W")], (12900, -1000), prefer=[(1, -1), (1, 0)])
    lab([("lawenda na żwirowym wale", 1.4, "OPIS-W")], (7450, 3300), prefer=[(-1, 0), (-1, 1)])
    lab([("połączenie z podjazdem", 1.5, "OPIS-W")], (8400, 1130), prefer=[(-1, 0), (0, 1)])
    lab([("kanalizacja do szamba", 1.4, "OPIS-W")], (14000, 1300), prefer=[(1, 0)], color=8)
    lab([("deszczowa pod dojściem", 1.4, "OPIS-W")], (10500, -700), prefer=[(1, 0), (-1, 0)], color=8)
    lab([("trawnik frontowy", 1.6, "OPIS-W")], (14600, 3800), prefer=[(0, 0), (1, 0)], r=0.1 * S)
    codes = {}
    for code, p, bed in G.plantings():
        if WIN.contains(Point(p)) and code not in ("T5", "L1", "T1"):
            codes.setdefault(code, []).append(p)
    for code, ps in codes.items():
        for p in ps:
            lab([(code, 1.35, "OPIS-WB")], p, r=0.25 * S, prefer=[(1, 1), (-1, 1), (1, -1)])
    for code, xy in (("T5", (11850, 3100)), ("T5", (9520, 3250)), ("L1", (7800, 4300)), ("T5", (8600, -1900))):
        lab([(code, 1.35, "OPIS-WB")], xy, r=0.25 * S)
    for l in O.PTS:
        if WIN.contains(Point(l["xy"])):
            lab([(l["id"], 1.35, "OPIS-WB")], l["xy"], r=0.35 * S, color=30)
    lab([("LW", 1.5, "OPIS-WB")], (10700, -4320), r=0.25 * S, color=30, prefer=[(0, 1)])
    PL.north(msp, sh, 209, 546)
    PL.S = 100.0


def column_pts(w_, h_, z0=0.15, n=24):
    """Sylwetka drzewa kolumnowego (gładki obrys): lista (dx, z)."""
    side = []
    for i in range(n + 1):
        t = i / n
        r = w_ / 2 * min(0.72 + 1.6 * t, 1.0) * math.sqrt(max(0.0, 1 - max(0.0, (t - 0.45) / 0.55) ** 2.4))
        side.append((r, z0 + (h_ - z0) * t))
    return [(-a, b) for a, b in side] + [(a, b) for a, b in reversed(side)]


def section(msp, sh):
    """Przekrój W–W wzdłuż osi furtka–drzwi, patrząc na zachód (widać wyspę, dziedziniec ze świdośliwą i ścianę garażu)."""
    ln = lambda pts, layer="W-OGR-BUD", **kw: L.pline(msp, [sp(*p) for p in pts], layer, **kw)
    rc = lambda u0, z0, u1, z1, rgb: PL.fill(msp, Polygon([sp(u0, z0), sp(u1, z0), sp(u1, z1), sp(u0, z1)]), rgb, raw=True)
    zW, zC, zF, zT = -0.32, -0.14, -0.043, -0.02            # furtka, połączenie z podjazdem, krawędź podestu, próg
    uW, uF, uT = U(G.YN - 150), U(-2140), U(-4440)
    # teren za furtką (ulica) i ogrodzenie
    ln([(SEC_U0, -0.42), (-0.12, -0.42), (-0.12, zW)], "W-OGR-NAW")
    rc(-0.12, zW, 0.12, zW + 1.62, (70, 70, 72))
    for i in range(9):
        z = zW + 0.1 + i * 0.17
        ln([(0.12, z), (0.12, z + 0.09)], "W_OGR_FAKT")
    # ściana garażu (za przekrojem) i dom
    gU0 = U(380)
    rc(gU0, zT, uT, 3.53, (226, 226, 222))
    ln([(gU0, zT), (gU0, 3.53), (uT, 3.53)], "W-OGR-BUD")
    rc(gU0 - 0.05, 3.53, uT, 3.68, (98, 98, 100))
    uN = U(-3330)
    rc(uT, -0.45, uT + 0.45, 2.30, (206, 206, 206))
    rc(uT - 0.06, zT, uT, 2.28, (128, 92, 62))                # drzwi Dz1 w przekroju
    rc(uN, 2.30, uT + 0.45, 3.53, (236, 236, 232))
    rc(uN - 0.05, 3.53, uT + 0.45, 4.28, (98, 98, 100))
    ln([(uN, 2.30), (uT + 0.45, 2.30)], "W-OGR-BUD")
    ln([(uN, 2.30), (uN, 4.28), (uN + 0.9, 4.80)], "W-OGR-BUD")
    ln([(uT, -0.45), (uT, 2.30)], "W-OGR-BUD", lineweight=50)
    # LED w podsufitce i stożek światła
    led = (uT - 0.12, 2.29)
    PL.disc_fill(msp, sp(*led), 0.06 * 1000 * 20 * S / 1000 / 1.2, (230, 120, 0), raw=True)
    for du in (-1.3, -0.4):
        L.line(msp, sp(*led), sp(led[0] + du, zT + 0.05), "W_OGR_FAKT", true_color=tc((240, 170, 60)), linetype="DASHED2", ltscale=S * 0.1)
    # nawierzchnia: spadek 3 % do furtki, 1 % na podeście; warstwy
    surf = [(0.15, zW), (uF, zF), (uT, zT)]
    ln(surf, "W-OGR-NAW", lineweight=50)
    for dz, lw in ((0.08, 18), (0.12, 13), (0.42, 13)):
        ln([(u, z - dz) for u, z in surf], "W_OGR_FAKT", lineweight=lw)
    for u in [0.3 + 0.6 * i for i in range(int((uT - 0.3) / 0.6))]:
        z = zW + (zF - zW) * min(1, (u - 0.15) / (uF - 0.15)) if u < uF else zF + (zT - zF) * (u - uF) / (uT - uF)
        L.line(msp, sp(u, z), sp(u, z - 0.08), "W_OGR_FAKT")
    for u0 in (0.18, uT - 0.25):
        z0 = zW if u0 < 1 else zT
        rc(u0, z0 - 0.12, u0 + 0.12, z0 - 0.01, (90, 90, 92))
    # rośliny po zachodniej stronie osi (za płaszczyzną przekroju)
    def bush(u, w, h, rgb, z0):
        g = Point(0, 0).buffer(1, 24)
        pts = [sp(u + w / 2 * x, z0 + h / 2 + h / 2 * y) for x, y in list(g.exterior.coords) if y > -0.6]
        PL.fill(msp, Polygon(pts), rgb, raw=True)
        L.pline(msp, pts, "W_OGR_ROSL", close=True, true_color=tc(tuple(int(c * 0.7) for c in rgb)))
    zg = lambda u: zW + (zF - zW) * min(1, max(0, (u - 0.15) / (uF - 0.15)))
    for code, p, bed in sorted(G.plantings(), key=lambda q: q[1][0]):              # od najdalszych (zach.) do najbliższych osi
        if bed not in ("RISL", "RISL2", "drzewa") or code == "D6" or p[0] > 10675 or not WIN.contains(Point(p)):
            continue
        u = U(p[1])
        z0 = zg(u) + 0.03
        if code == "D3":                                       # grab kolumnowy po ok. 5 latach (h 4,3)
            pts = [sp(u + a_, z0 + b_) for a_, b_ in column_pts(1.2, 4.3)]
            PL.fill(msp, Polygon(pts), (120, 156, 92), raw=True)
            L.pline(msp, pts, "W_OGR_ROSL", close=True)
            L.line(msp, sp(u, z0), sp(u, z0 + 0.3), "W_OGR_ROSL", lineweight=35)
        elif code == "KR2":
            bush(u, 1.25, 1.25, (214, 224, 196), z0)
        elif code == "K4":
            bush(u, 0.75, 0.55, (74, 112, 84), z0)
        elif code == "L1":
            bush(u, 0.38, 0.42, (158, 140, 204), z0)
        elif code == "T5":
            bush(u, 0.42, 0.5, (190, 182, 128), z0)
        elif code == "D4":
            for du in (-0.18, 0.0, 0.2):
                L.line(msp, sp(u + du * 0.4, z0), sp(u + du, z0 + 2.0), "W_OGR_ROSL", lineweight=35, true_color=tc((110, 90, 70)))
            pts = [sp(u + 0.8 * math.sin(t), z0 + 3.2 + 1.5 * math.cos(t)) for t in [i * math.pi / 18 for i in range(37)]]
            PL.fill(msp, Polygon(pts), (176, 196, 150), raw=True)
            L.pline(msp, pts, "W_OGR_ROSL", close=True, true_color=tc((70, 110, 60)))
    # reflektor świdośliwy i cień na ścianie
    a1 = next(l for l in O.PTS if l["tree"] == "A1")
    ua = U(a1["xy"][1])
    PL.disc_fill(msp, sp(ua, zF + 0.05), 70, (230, 120, 0), raw=True)
    for du, dz in ((-0.7, 3.6), (0.5, 3.8)):
        L.line(msp, sp(ua, zF + 0.05), sp(ua + du, zF + dz), "W_OGR_FAKT", true_color=tc((240, 170, 60)), linetype="DASHED2", ltscale=S * 0.1)
    # opisy przekroju
    P = L.Placer(bounds=(*sh.m(SEC_PX - 2, SEC_PY - 22), *sh.m(SEC_PX + 262, SEC_PY + 96)), cell=600.0)
    reg_segments(P, msp)
    lab = lambda lines, xy, **kw: L.put_lines(msp, P, lines, xy[0], xy[1], kw.pop("r", 0.6 * S), S, prefer=kw.pop("prefer", None), **kw)
    for u, z, v in ((0.15, zW, 153.68), (U(1130), zg(U(1130)), 153.86), (uF, zF, 153.96), (uT - 0.3, zT, 153.98)):
        x, y = sp(u, z)
        L.solid_tri(msp, (x, y), (x - 0.9 * S, y + 1.4 * S), (x + 0.9 * S, y + 1.4 * S), "W-OGR-OPIS")
        P.add_obstacle(x - 0.9 * S, y, x + 0.9 * S, y + 1.4 * S)
        lab([(f"P{v:.2f}".replace(".", ","), 1.5, "OPIS-W")], (x, y + 0.7 * S), r=0.9 * S, prefer=[(1, 1), (-1, 1)], leader=False)
    lab([("spadek 3,0 % do furtki", 1.5, "OPIS-W")], sp(4.2, zg(4.2) + 0.05), prefer=[(0, 1)])
    lab([("podest 1 %", 1.4, "OPIS-W")], sp(10.6, zF + 0.02), prefer=[(0, 1), (-1, 1)])
    lab([("płyta 120 × 60 × 8, podsypka 4 cm, podbudowa 30 cm", 1.4, "OPIS-W")], sp(6.0, zg(6.0) - 0.3), prefer=[(0, -1)])
    lab([("ogrodzenie pełne h 1,60", 1.4, "OPIS-W")], sp(0.0, 1.2), prefer=[(1, 1), (1, 0)])
    lab([("przy furtce para 'Mops', dalej grupa 'Strong Annabelle'", 1.4, "OPIS-W")], sp(2.4, 1.35), prefer=[(0, 1)])
    lab([("połączenie z podjazdem 1,50", 1.4, "OPIS-W")], sp(6.2, 0.2), prefer=[(0, 1)])
    lab([("świdośliwa 'Obelisk' na tle ślepej ściany garażu", 1.4, "OPIS-W"), ("reflektor OG3.8: cień korony na ścianie", 1.35, "OPIS-W")],
        sp(U(-900), 3.6), prefer=[(-1, 1), (-1, 0)])
    lab([("podsufitka +2,30, LED LW 12 cm od ściany", 1.4, "OPIS-W")], sp(led[0], led[1]), prefer=[(1, 1), (1, 0)])
    lab([("drzwi Dz1, próg bez uskoku", 1.4, "OPIS-W")], sp(uT, 1.0), prefer=[(1, 0)])
    lab([("odwodnienie liniowe", 1.3, "OPIS-W")], sp(uT - 0.2, zT - 0.08), prefer=[(1, -1)])
    lab([("odwodnienie liniowe", 1.3, "OPIS-W")], sp(0.24, zW - 0.08), prefer=[(1, -1)])
    sh.t("PRZEKRÓJ W–W 1:50 — wzdłuż osi furtka → drzwi, widok na zachód", SEC_PX, SEC_PY - 26, 2.4, "S-OPISY", "OPIS-B")


VPY = 58.0


def sv(x, z):
    """Przekrój V–V (y −0,8, widok na południe — wschód po lewej): x [m] w układzie osi, z [m] względem ±0,00."""
    return (X0 + (24.0 + (15.3 - x) * 20.0) * S, Y0 + (VPY + z * 20.0) * S)


def section_v(msp, sh):
    poly = lambda pts, rgb, layer="W_OGR_FAKT": (PL.fill(msp, Polygon([sv(*p) for p in pts]), rgb, raw=True),
                                                 L.pline(msp, [sv(*p) for p in pts], layer, close=True))
    rc = lambda x0, z0, x1, z1, rgb, layer="W_OGR_FAKT": poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], rgb, layer)
    zP, zB = -0.08, -0.07
    # tło: tylna ściana wnęki z lamelami, doświetlem, drzwiami, oknem O3; podsufitka; pas tynku i blachy; skrzydło wsch. z oknem O4
    rc(8.04, -0.02, 13.43, 2.30, (172, 130, 88))
    for x in [8.04 + 0.09 * i for i in range(int(5.39 / 0.09))]:
        L.line(msp, sv(x, -0.02), sv(x, 2.30), "W_OGR_FAKT", true_color=tc((130, 96, 64)))
    sl = G.SIDELIGHT
    rc(sl[0][0] / 1000, -0.02, sl[1][0] / 1000, 2.28, (190, 222, 236), "W-OGR-BUD")
    rc(10.158, -0.02, 11.192, 2.28, (128, 92, 62), "W-OGR-BUD")
    L.line(msp, sv(10.30, 1.0), sv(10.30, 1.4), "W-OGR-BUD", lineweight=35)
    rc(12.63, -0.02, 13.40, 2.28, (190, 222, 236), "W-OGR-BUD")
    rc(8.04, 2.30, 13.43, 2.42, (236, 236, 232), "W-OGR-BUD")
    rc(8.04, 2.42, 15.3, 3.53, (236, 236, 232), "W-OGR-BUD")
    rc(8.04, 3.53, 15.3, 4.28, (98, 98, 100), "W-OGR-BUD")
    rc(13.43, -0.10, 15.3, 2.42, (236, 236, 232), "W-OGR-BUD")
    rc(14.6, 0.45, 15.3, 2.28, (190, 222, 236), "W-OGR-BUD")
    rc(13.37, 0.35, 13.43, 0.47, (200, 30, 30))
    rc(8.04, 0.35, 8.10, 0.47, (200, 30, 30))
    led = (13.0, 2.30)
    for x in (8.6, 9.7, 10.7, 11.7, 12.7):
        L.line(msp, sv(x, 2.29), sv(x - 0.25, 0.4), "W_OGR_FAKT", true_color=tc((240, 170, 60)), linetype="DASHED2", ltscale=S * 0.1)
    L.line(msp, sv(8.1, 2.29), sv(13.37, 2.29), "W-OGR-OSW", lineweight=70, true_color=tc((230, 120, 0)))
    # przekrój: ściana garażu (lewa krawędź rysunku = wschód; garaż po prawej)
    rc(7.6, -0.45, 8.04, 3.53, (190, 190, 190), "W-OGR-BUD")
    for k in range(10):
        L.line(msp, sv(7.6, -0.45 + k * 0.4), sv(8.04, -0.05 + k * 0.4), "W_OGR_FAKT")
    rc(7.6, 3.53, 8.04, 3.75, (98, 98, 100), "W-OGR-BUD")
    # teren w przekroju: rabata dziedzińca, dojście, stojak, trawnik frontowy
    ground = [(8.04, -0.12), (9.775, -0.12), (9.775, zP), (11.575, zP), (11.575, zB), (13.43, zB), (13.43, -0.20), (15.3, -0.20)]
    L.pline(msp, [sv(*p) for p in ground], "W-OGR-NAW", lineweight=50)
    for x0_, x1_ in ((9.775, 11.575), (11.575, 13.43)):
        rc(x0_, zP - 0.42, x1_, zP - 0.08, (214, 210, 198))
    # świdośliwa (w płaszczyźnie przekroju), śmiałek darniowy
    xa = 8.95
    for d in (-0.2, 0.0, 0.22):
        L.line(msp, sv(xa + d * 0.4, -0.12), sv(xa + d, 2.0), "W_OGR_ROSL", lineweight=35, true_color=tc((110, 90, 70)))
    pts = [sv(xa + 0.85 * math.sin(t), 3.25 + 1.5 * math.cos(t)) for t in [i * math.pi / 18 for i in range(37)]]
    PL.fill(msp, Polygon(pts), (176, 196, 150), raw=True)
    L.pline(msp, pts, "W_OGR_ROSL", close=True, true_color=tc((70, 110, 60)))
    for x in (8.35, 9.45):
        pts = [sv(x + 0.25 * math.cos(t), -0.12 + 0.50 * math.sin(t)) for t in [i * math.pi / 12 for i in range(13)]]
        PL.fill(msp, Polygon(pts), (190, 182, 128), raw=True)
    a1 = next(l for l in O.PTS if l["tree"] == "A1")
    xl = a1["xy"][0] / 1000
    PL.disc_fill(msp, sv(xl, -0.06), 60, (230, 120, 0), raw=True)
    for dx, z in ((-0.5, 3.4), (0.4, 3.6)):
        L.line(msp, sv(xl, -0.06), sv(xl + dx, z), "W_OGR_FAKT", true_color=tc((240, 170, 60)), linetype="DASHED2", ltscale=S * 0.1)
    # ławka w widoku od północy: nogi, siedzisko h 0,45 (oparcie jest za płaszczyzną przekroju, od strony lilaków)
    bx0, bx1 = G.BENCH.bounds[0] / 1000, G.BENCH.bounds[2] / 1000
    bx = (bx0 + bx1) / 2
    for x in (bx0 + 0.12, bx1 - 0.18):
        rc(x, zB, x + 0.06, zB + 0.41, (46, 46, 48), "W-OGR-MEBLE")
    rc(bx0, zB + 0.41, bx1, zB + 0.45, (172, 130, 88), "W-OGR-MEBLE")
    # opisy
    P = L.Placer(bounds=(*sh.m(22, VPY - 14), *sh.m(206, VPY + 104)), cell=600.0)
    reg_segments(P, msp)
    lab = lambda lines, xy, **kw: L.put_lines(msp, P, lines, xy[0], xy[1], kw.pop("r", 0.6 * S), S, prefer=kw.pop("prefer", None), **kw)
    for nm, x, z, pr in (("lamele drewniane", 8.6, 1.6, [(1, 1), (0, 1)]), ("doświetle Dz1-d", 9.68, 1.9, [(0, 1), (1, 1)]),
                         ("drzwi Dz1 (na zewnątrz)", 10.67, 1.2, [(0, 1), (-1, 1)]), ("okno O3", 13.0, 1.9, [(-1, 1), (0, 1)]),
                         ("GN-W2 na ścianie bocznej", 13.40, 0.41, [(1, 1), (-1, 1)]), ("podsufitka +2,30, LED LW", 12.2, 2.30, [(-1, 1), (0, 1)]),
                         ("świdośliwa 'Obelisk'", xa, 4.2, [(1, 1), (1, 0)]), ("śmiałek darniowy", 9.45, 0.25, [(1, 1), (0, 1)]),
                         ("ławka, siedzisko h 0,45 — 3,4 m od przeszkleń", bx, zB + 0.45, [(-1, 1), (0, 1)]),
                         ("ściana garażu (przekrój)", 7.8, 3.0, [(1, 0), (1, 1)]), ("trawnik frontowy", 14.4, -0.18, [(0, 1), (-1, 1)])):
        lab([(nm, 1.45, "OPIS-W")], sv(x, z), prefer=pr)
    for x0_, x1_ in ((9.775, 11.575), (11.575, 13.43), (8.04, 9.775)):
        a, b = sv(x1_, -0.62), sv(x0_, -0.62)
        L.line(msp, a, b, "W-OGR-WYM")
        for q in (a, b):
            L.line(msp, (q[0] - 0.5 * S, q[1] - 0.5 * S), (q[0] + 0.5 * S, q[1] + 0.5 * S), "W-OGR-WYM", lineweight=25)
            L.line(msp, (q[0], q[1] - 0.6 * S), (q[0], q[1] + 0.6 * S), "W-OGR-WYM")
        L.text(msp, f"{(x1_ - x0_):.2f}".replace(".", ","), ((a[0] + b[0]) / 2, a[1] - 0.4 * S), 1.5 * S, "W-OGR-WYM", "OPIS", "TOP_CENTER")
    sh.t("PRZEKRÓJ V–V 1:50 — przez dziedziniec i ławkę (y −0,8), widok na drzwi; wschód po lewej", 24, VPY - 22, 2.4, "S-OPISY", "OPIS-B")


def right(msp, sh):
    x = 214
    rows = [(n, w_, j, "OK" if ok else "NIE") for n, w_, j, ok in G.entry_check()]
    y = PL.table(sh, x, 566, [("Kryterium (furtka → drzwi)", 124), ("wymagane", 24), ("jest", 22), ("", 12)], rows, h=1.5,
                 title="STREFA WEJŚCIA — KONTROLA (z modelu e6.entry_check)")
    y = PL.table(sh, x, y - 3, [("Wytyczna z rev. G (bez zmian)", 70), ("Rozwiązanie", 112)], [
        ("Ograniczyć sadzenie na przemian", "W rev. F hortensje i kosodrzewiny stały naprzemiennie. Teraz po obu stronach dojścia jest ta sama, lustrzana sekwencja: 2 kosodrzewiny przy furtce → grupa 'Strong Annabelle' (4 i 3 szt.)."),
        ("Grab jednej odmiany", "'Frans Fontaine' zamiast 'Fastigiata': po 20 latach 2,5 m zamiast 5–6 m, bez corocznego cięcia."),
        ("Kosodrzewina bez cięcia", "Przy dojściu odmiana 'Mops' (5–6 cm przyrostu rocznie) zamiast 'Pumilio', która z czasem weszłaby na płyty."),
        ("Śmiałek jako brzeg", "Ciągłe pasmo śmiałka przy płytach z obu stron; słupki OG1 stoją w nim, nie za krzewami."),
        ("Zachowane", "Oś furtka–drzwi, ławka, lilaki 'Palibin', świdośliwa 'Obelisk' na tle ściany garażu, zwarty pas lawendy."),
    ], h=1.5, title="ZASADY KOMPOZYCJI ALEI")
    y = PL.table(sh, x, y - 3, [("Sekwencja od furtki do drzwi", 182)], [
        ("1. Furtka w osi drzwi: od progu ogrodu widać cel, nocą świecące lamele wnęki. Numer domu podświetlany w słupku.",),
        ("2. Aleja 6 m: po obu stronach to samo — para kosodrzewin 'Mops' przy furtce, dalej jednolita grupa białych hortensji z brzegiem ze śmiałka; nad nimi graby i świdośliwa Lamarcka.",),
        ("3. Otwarcie przy linii garażu: z lewej ławka przed lilakami, z prawej połączenie z podjazdem dla wysiadających z auta.",),
        ("4. Dziedziniec: świdośliwa na tle ślepej ściany garażu zatrzymuje wzrok; wiosną kwiat, jesienią kolor, nocą cień korony.",),
        ("5. Podest pod podsufitką: suche miejsce przed drzwiami, światło LED muska drewniane lamele.",),
    ], h=1.5, title="SEKWENCJA")
    y = PL.table(sh, x, y - 3, [("Materiał / wykonanie", 182)], [
        ("Płyty betonowe wielkoformatowe 120 × 60 × 8, jasnoszare, R11, fuga 3 mm; dojście w półwiązaniu w poprzek, podest i miejsce na ławkę w tym samym rastrze.",),
        ("Obrzeża ukryte (stal 5 mm pod rabatą); podsypka 4 cm, podbudowa z kruszywa 30 cm na nasypie.",),
        ("Spadek 3,0 % do furtki, 1 % w poprzek do rabaty wsch.; odwodnienie liniowe przy progu (bez progu) i przy furtce, do rury deszczowej.",),
        ("Kostka podjazdu grafit 60 × 30 — styk z płytami na równi; śnieg odgarniany na rabaty po obu stronach (hortensje cięte w marcu).",),
        ("Ławka: nogi stal czarna malowana proszkowo, siedzisko i oparcie z drewna olejowanego; kotwiona do płyt.",),
        ("Lawenda: wał 15 cm z ziemi i żwiru 1 : 1 na całej długości podjazdu, ściółka z grysu; bez linii kroplującej i bez soli z podjazdu.",),
    ], h=1.5, title="MATERIAŁY I WYKONANIE")
    from collections import Counter
    cnt = Counter(c for c, p, b in G.plantings() if b in ("RF2", "RISL", "RISL2") or (b == "drzewa" and p[1] > -3000))
    rows = [(c, f"{G.PLANTS[c][1]} ({G.PLANTS[c][0]})", n) for c, n in sorted(cnt.items())]
    y = PL.table(sh, x, y - 3, [("Kod", 10), ("Roślina", 160), ("szt.", 12)], rows, h=1.5, title="ROŚLINY STREFY WEJŚCIA")
    y = PL.table(sh, x, y - 3, [("Światło", 182)], [
        ("LW — LED w podsufitce wnęki: lamele i drzwi świecą, podest 84 lx przy Powrocie, 34 lx o zmierzchu.",),
        ("OG1 — 2 niskie słupki h 0,60 z daszkiem w paśmie śmiałka (wokół nich koło 0,5 m bez roślin), światło tylko w dół: ≥ 5 lx na płytach.",),
        ("OG3 — świdośliwa 'Obelisk' (cień korony na ścianie garażu), świdośliwa Lamarcka i dwa graby po obu stronach furtki; numer domu w słupku furtki.",),
        ("Scena Powrót (ruch, otwarcie bramy): LW 100 %, dojście 100 %, LB 60 %, front 40 % — 3 min.",),
    ], h=1.5, title="ŚWIATŁO")
    y = PL.table(sh, x, y - 3, [("Rozważony wariant", 70), ("Dlaczego nie", 112)], [
        ("A. Ławka we wnęce, pod podsufitką", "Suche miejsce, ale zasłania doświetle albo okno O3 i przeszkadza skrzydłu drzwi 1,03 m."),
        ("B. Ławka przy ścianie garażu", "Ślepa ściana jest najlepszym tłem dla świdośliwy i jej cienia."),
        ("C. Ławka bokiem, przodem do dojścia", "Plecami do otwartego trawnika i wiatru; wysuwa kolana na trasę do drzwi."),
        ("D. Świdośliwa Lamarcka na dziedzińcu zamiast 'Obelisk'", "Korona 4–5 m, a do ściany jest 0,9 m; owoce brudziłyby płyty przed drzwiami."),
    ], h=1.5, title="WARIANTY ROZWAŻONE")
    PL.table(sh, x, y - 3, [("Codziennie", 182)], [
        ("Śnieg: na rabaty po obu stronach dojścia i na trawnik frontowy; hortensje tniemy w marcu, kosodrzewina znosi przykrycie. Nie sypać soli — lawenda i iglaki jej nie znoszą.",),
        ("Kurier i listonosz: wrzutnik i wideodomofon w słupku furtki; paczki zostają przy furtce albo w wiatrołapie.",),
        ("Wóz asenizacyjny: wąż nad ogrodzeniem w osi włazu szamba (x 18,8) — między hortensjami a grabem F3 jest 2 m przerwy obsadzonej tylko śmiałkiem, 4 m do włazu.",),
        ("Woda z dojścia i podestu: odwodnienia liniowe do rury deszczowej pod dojściem; nic nie spływa do wnęki ani do garażu.",),
        ("Pod nawierzchnią: kanalizacja do szamba, rura deszczowa z naroża garażu, kabel K-F do opraw frontu; pod świdośliwą nic nie biegnie (≥ 1,5 m).",),
    ], h=1.5, title="CODZIENNE UŻYTKOWANIE")


def sheet_07():
    PL.SEGS.clear()
    doc = L.new_doc()
    PL.setup(doc)
    msp = doc.modelspace()
    sh = PL.SheetP(msp, S, (X0, Y0), "E6-07", "Strefa wejścia: od furtki do drzwi",
                   "Aleja bez zmian od rev. G; świdośliwa Lamarcka na trawniku przesunięta (E6-08, E6-13) • plan i przekroje 1:50 • kontrola funkcji, warianty")
    sh.scale_txt = "1:50"
    plan(msp, sh)
    L.rect(msp, *WIN.bounds, "W-OGR-NUM")
    annotate(msp, sh)
    section(msp, sh)
    right(msp, sh)
    section_v(msp, sh)
    path = src.GEN / "out" / "E6-07.dxf"
    doc.saveas(str(path))
    return path, [[X0, Y0], [X0 + 420 * S, Y0 + 594 * S]]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print(sheet_07())
