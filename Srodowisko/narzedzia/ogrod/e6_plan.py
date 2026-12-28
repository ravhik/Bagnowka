# -*- coding: utf-8 -*-
"""E6 — arkusze A2 (pion) 1:100: E6-01 plan zagospodarowania, E6-02 nasadzenia, E6-03 sondy PC i sieci, E6-05 nawadnianie,
E6-06 oświetlenie, gniazda i krany; E6-07 strefa wejścia 1:50 (rev. E) (E6-04 detale: e6_det.py).
Wygląd realistyczny: wypełnienia w kolorach materiałów (warstwy W_OGR_* pomijane przez QA), obrysy na W-OGR-* (QA)."""
import math
import random

import ezdxf
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union

import e6 as G
import e6_naw as NW_
import e6_osw as O
import e6_ros as RO
import src
import wlib as L

S = 100.0
L.REV, L.DATE = f"E6 rev. {G.REV}", G.DATA
L.STADIUM = f"Stadium: KONCEPCJA • E6 ogród rev. {G.REV} • {G.DATA}"
LAY = {  # nazwa: (ACI, linetype, lw)
    "W-OGR-BUD": (7, "Continuous", 50), "W-OGR-NAW": (8, "Continuous", 18), "W-OGR-MALA": (250, "Continuous", 25),
    "W-OGR-MEBLE": (8, "Continuous", 13), "W-OGR-OGRODZ": (250, "Continuous", 35), "W-OGR-WYM": (7, "Continuous", 13),
    "W-OGR-NUM": (7, "Continuous", 18), "W-OGR-OPIS": (7, "Continuous", 13), "W-OGR-SOL": (150, "Continuous", 50),
    "W-OGR-SOL-OLD": (8, "DASHED", 25), "W-OGR-DESZCZ": (94, "DASHED", 35), "W-OGR-WODA": (5, "DASHED2", 35),
    "W-OGR-NAWADN": (4, "Continuous", 25), "W-OGR-OSW": (30, "Continuous", 25), "W-OGR-ELEKTR": (1, "Continuous", 25),
    "W_OGR_WYP": (7, "Continuous", 0), "W_OGR_FAKT": (8, "Continuous", 9), "W_OGR_ROSL": (3, "Continuous", 13),
    "A_PODKLAD": (8, "Continuous", 13),
}
C = dict(lawn=(178, 206, 134), bed=(150, 126, 100), hedge=(58, 92, 62), drive=(150, 151, 154), path=(196, 196, 192),
         terr=(224, 216, 202), step=(206, 198, 184), gravel=(216, 210, 197), bark=(178, 138, 98), sedum=(150, 172, 108),
         roof=(98, 98, 100), glass=(214, 232, 238), wood=(172, 130, 88), water=(150, 205, 225), white=(255, 255, 255),
         bld=(206, 206, 206), soil=(96, 76, 56), corten=(132, 84, 52), stone=(206, 206, 202), sand=(236, 222, 176),
         street=(225, 225, 225))
SEGS = []
MODE = ["full"]


def col(rgb):
    if MODE[0] == "pale":
        return tuple(int(255 - (255 - c) * 0.32) for c in rgb)
    return rgb


def polys(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]


def fill(msp, g, rgb, layer="W_OGR_WYP", raw=False):
    for P in polys(g):
        if P.area < 5000:
            continue
        h = msp.add_hatch(dxfattribs={"layer": layer})
        h.set_solid_fill(color=7, rgb=rgb if raw else col(rgb))
        h.paths.add_polyline_path(list(P.exterior.coords)[:-1], is_closed=True, flags=1)
        for i in P.interiors:
            h.paths.add_polyline_path(list(i.coords)[:-1], is_closed=True, flags=0)


def disc_fill(msp, c, r, rgb, layer="W_OGR_ROSL", raw=False):
    h = msp.add_hatch(dxfattribs={"layer": layer})
    h.set_solid_fill(color=7, rgb=rgb if raw else col(rgb))
    h.paths.add_edge_path().add_arc(c, r, 0, 360)


def ol(msp, g, layer, close=True, reg=True, **kw):
    """Obrys: geometria shapely lub lista punktów; segmenty warstw W- rejestrowane jako przeszkody etykiet."""
    lines = []
    if isinstance(g, (list, tuple)):
        lines = [list(g)]
    else:
        for P in polys(g):
            lines.append(list(P.exterior.coords)[:-1])
            lines += [list(i.coords)[:-1] for i in P.interiors]
        if g.geom_type in ("LineString",):
            lines, close = [list(g.coords)], False
    out = []
    for pts in lines:
        e = L.pline(msp, [(p[0], p[1]) for p in pts], layer, close=close, **kw)
        out.append(e)
        if reg and layer.startswith("W-"):
            q = pts + ([pts[0]] if close else [])
            SEGS.extend(zip(q[:-1], q[1:]))
    return out


def ln(msp, a, b, layer, reg=True, **kw):
    e = L.line(msp, a, b, layer, **kw)
    if reg and layer.startswith("W-"):
        SEGS.append((a, b))
    return e


def setup(doc):
    for name, (aci, lt, lw) in LAY.items():
        if name not in doc.layers:
            doc.layers.add(name, color=aci, linetype=lt, lineweight=lw)


class SheetP(L.Sheet):
    """Arkusz A2 w pionie (420 × 594)."""

    def __init__(self, msp, scale, origin, number, title, subtitle=""):
        self.msp, self.paper, self.S = msp, "A2", scale
        self.X0, self.Y0 = origin
        self.W, self.H = 420.0, 594.0
        self.number, self.title, self.subtitle = number, title, subtitle
        self.scale_txt, self.title_w = f"1:{int(scale)}", 180.0
        self.draw_frame()


# układ arkusza: działka od px 36, góra działki py 552
X0 = G.NW[0] - 36 * S
Y0 = G.YN - 552 * S


def new_sheet(num, title, sub):
    doc = L.new_doc()
    setup(doc)
    msp = doc.modelspace()
    sh = SheetP(msp, S, (X0, Y0), num, title, sub)
    SEGS.clear()
    return doc, msp, sh


# ---------------------------------------------------------------- tekstury
def joints(msp, g, dx, dy, ox=0.0, oy=0.0, stagger=False, rgb=(120, 120, 120)):
    x0, y0, x1, y1 = g.bounds
    lines = []
    y = oy + math.floor((y0 - oy) / dy) * dy
    k = 0
    while y <= y1:
        lines.append(LineString([(x0 - 1, y), (x1 + 1, y)]))
        sx = (dx / 2 if (stagger and k % 2) else 0)
        x = ox + sx + math.floor((x0 - ox - sx) / dx) * dx
        while x <= x1:
            lines.append(LineString([(x, y), (x, y + dy)]))
            x += dx
        y += dy
        k += 1
    for l in lines:
        c = l.intersection(g)
        for s in ([c] if c.geom_type == "LineString" else getattr(c, "geoms", [])):
            if s.geom_type == "LineString" and s.length > 30:
                a, b = s.coords[0], s.coords[-1]
                L.line(msp, a, b, "W_OGR_FAKT", true_color=ezdxf.colors.rgb2int(col(rgb)))


def dots(msp, g, density, r, rgb, seed=3):
    rnd = random.Random(seed)
    for P in polys(g):
        n = int(P.area / 1e6 * density)
        x0, y0, x1, y1 = P.bounds
        k = 0
        while k < n:
            p = (rnd.uniform(x0, x1), rnd.uniform(y0, y1))
            if P.contains(Point(p)):
                msp.add_circle(p, r, dxfattribs={"layer": "W_OGR_FAKT", "true_color": ezdxf.colors.rgb2int(col(rgb))})
                k += 1


def scallop(msp, line, w, rgb=(60, 96, 48)):
    """Brzeg żywopłotu — łuki po obu stronach osi."""
    n = int(line.length // 450)
    for side in (-1, 1):
        off = line.parallel_offset(w / 2, "left" if side > 0 else "right")
        if off.is_empty:
            continue
        for i in range(n):
            p = off.interpolate((i + 0.5) / n, normalized=True)
            msp.add_circle((p.x, p.y), 230, dxfattribs={"layer": "W_OGR_FAKT", "true_color": ezdxf.colors.rgb2int(col(rgb))})


def stones(pts, w=600, d=400, pitch=700):
    out = []
    ls = LineString(pts)
    n = int(ls.length // pitch)
    for i in range(n + 1):
        t = min(ls.length, i * pitch + (ls.length - n * pitch) / 2)
        p = ls.interpolate(t)
        q = ls.interpolate(min(ls.length, t + 10)) if t + 10 <= ls.length else ls.interpolate(t - 10)
        a = math.atan2(q.y - p.y, q.x - p.x) if t + 10 <= ls.length else math.atan2(p.y - q.y, p.x - q.x)
        ca, sa = math.cos(a), math.sin(a)
        loc = [(-d / 2, -w / 2), (d / 2, -w / 2), (d / 2, w / 2), (-d / 2, w / 2)]
        out.append(Polygon([(p.x + x * ca - y * sa, p.y + x * sa + y * ca) for x, y in loc]))
    return out


STONE_PATHS = []   # rev. B: bez ścieżek z płyt (inwestor)
_OLD_STONES = [[(4000, -19900), (2600, -22400), (1300, -25500)], [(11300, -21900), (14300, -24100), (17300, -26200)],
               [(19200, -1830 - 300), (19200, -26200)], [(13700, -2330), (19200, -2330)]]


def stone_polys():
    out = []
    for i, pts in enumerate(STONE_PATHS):
        out += stones(pts, w=1000 if i >= 2 else 600, d=400, pitch=700)
    return [s for s in out if G.PLOT.contains(s)]


# ---------------------------------------------------------------- podkład planu
def draw_base(msp, sh, textures=True, hedge_full=False):
    hard, beds, hedges, lawn = G.surfaces()
    # ulica i obrys działki
    fill(msp, box(G.NW[0] - 600, G.YN, G.NE[0] + 600, G.YN + 1550), C["street"])
    fill(msp, G.PLOT, C["gravel"])
    fill(msp, lawn, C["lawn"])
    fill(msp, beds, C["bed"])
    fill(msp, hedges, C["hedge"], raw=hedge_full)
    if textures:
        for h in G.HEDGES.values():
            scallop(msp, h, G.HEDGE_W)
    surf = [(unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT), C["drive"], (300, 600, True)),
            (unary_union([G.FPATH, G.LAND, G.BENCH_PAD]).intersection(G.PLOT).difference(G.BLD), C["path"], (1200, 600, True, 9775)),
            (G.WPATH, C["path"], (600, 600, False)),
            (G.TERR, C["terr"], (1200, 600, False)),
            (G.opaska(), C["gravel"], None),
            (unary_union([G.VEG, G.TECH, G.VEG2]).difference(unary_union(G.RAISED + [G.STRAW, G.GREENH, G.COMPOST, G.FRUIT])), C["gravel"], None),
            (unary_union([G.DRY, G.KBED]).difference(G.BLD), (204, 198, 186), None),
            (G.PLAY, C["bark"], None)]
    for g, rgb, jt in surf:
        fill(msp, g, rgb)
        if textures and jt:
            joints(msp, g, jt[0], jt[1], jt[3] if len(jt) > 3 else 0, 0, jt[2])
        elif textures and rgb in (C["gravel"], C["bark"], (204, 198, 186)):
            dots(msp, g, 7 if rgb == C["bark"] else 9, 25, (120, 84, 52) if rgb == C["bark"] else (150, 140, 120))
    # pole wzmocnione pod jacuzzi (płyta pod wspornikami) — tylko obrys przerywany
    L.pline(msp, list(G.TUB_FIELD.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.2)
    # podmurówka oporowa na granicach zach., płd. i wsch. (ogród nawieziony ponad teren sąsiadów)
    band = G.PLOT.difference(G.PLOT.buffer(-220, join_style=2)).difference(box(G.NW[0] - 500, G.YN - 300, G.NE[0] + 500, G.YN + 500))
    fill(msp, band, (120, 120, 118))
    for k, (g, d) in G.STEPS.items():
        fill(msp, g, C["step"])
        x0, y0, x1, y1 = g.bounds
        for i in range(1, 3):
            if d == "S":
                ln(msp, (x0, y1 - 400 * i), (x1, y1 - 400 * i), "W-OGR-NAW")
            else:
                ln(msp, (x0, y0 + 400 * i - 400), (x1, y0 + 400 * i - 400), "W-OGR-NAW") if i > 1 else None
    for s in stone_polys():
        fill(msp, s, C["stone"])
        ol(msp, s, "W-OGR-NAW")
    # obrysy nawierzchni
    for g in [unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT), unary_union([G.FPATH, G.LAND, G.BENCH_PAD, G.WPATH]).difference(G.BLD),
              G.TERR]:
        ol(msp, g.difference(G.BLD).buffer(0), "W-OGR-NAW")
    ol(msp, G.PLAY, "W-OGR-NAW")
    ol(msp, unary_union([G.VEG, G.TECH, G.VEG2]), "W-OGR-NAW")
    ol(msp, hedges, "W-OGR-NAW")
    # budynek
    fill(msp, G.BLD, C["bld"])
    import ezdxf as _e
    for g in G.podklad():                                   # rev. I: ściany parteru z modelu domu (PW K), nie z K01
        L.pline(msp, list(g.coords), "A_PODKLAD", true_color=_e.colors.rgb2int((150, 150, 150)))
    ol(msp, G.BLD, "W-OGR-BUD")
    for oid, a, b, kind in G.OPENINGS:
        g = LineString([a, b]).buffer(110, cap_style=2)
        fill(msp, g, (120, 170, 200))
    return hard, beds, hedges, lawn


def draw_structures(msp, under=True):
    # śmietnik, drewutnia, narzędzia — dach zielony, przegrody, polana drewna
    fill(msp, G.ZG, C["sedum"])
    dots(msp, G.ZG, 30, 40, (110, 140, 80), seed=7)
    for g in (G.ZG_BINS, G.ZG_WOOD, G.ZG_TOOLS):
        ol(msp, g, "W-OGR-MALA")
    x0, y0, x1, y1 = G.ZG_BINS.bounds
    for i in range(1, 3):
        L.line(msp, (x1 - 750, y0 + (y1 - y0) * i / 3), (x1, y0 + (y1 - y0) * i / 3), "W_OGR_FAKT")
    x0, y0, x1, y1 = G.ZG_WOOD.bounds
    for i in range(9):
        msp.add_circle((x1 - 130, y0 + 120 + i * 245), 95, dxfattribs={"layer": "W_OGR_FAKT", "true_color": ezdxf.colors.rgb2int(col((120, 84, 52)))})
    x0, y0, x1, y1 = G.ZG_TOOLS.bounds                        # domek gospodarczy: drzwi dwuskrzydłowe 1,4 m
    for yy, s in (((y0 + y1) / 2 - 700, 1), ((y0 + y1) / 2 + 700, -1)):
        L.line(msp, (x1, yy), (x1 + 606, yy + s * 350), "W_OGR_FAKT")
    L.pline(msp, list(G.GUEST.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.2)
    # szklarnia, kompostownik, skrzynie
    fill(msp, G.GREENH, C["glass"])
    ol(msp, G.GREENH, "W-OGR-MALA")
    x0, y0, x1, y1 = G.GREENH.bounds
    ln(msp, (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), "W-OGR-MALA")
    for x in range(int(x0) + 660, int(x1), 660):
        L.line(msp, (x, y0), (x, y1), "W_OGR_FAKT")
    fill(msp, G.COMPOST, (140, 105, 70))
    ol(msp, G.COMPOST, "W-OGR-MALA")
    x0, y0, x1, y1 = G.COMPOST.bounds
    ln(msp, (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), "W-OGR-MALA")
    for r in G.RAISED + [G.STRAW]:
        fill(msp, r, C["corten"])
        fill(msp, r.buffer(-60, join_style=2), C["soil"])
        ol(msp, r, "W-OGR-MALA")
        if r is G.STRAW:
            continue
        x0, y0, x1, y1 = r.buffer(-60, join_style=2).bounds
        for i in range(4):
            yy = y0 + (i + 0.5) * (y1 - y0) / 4
            for xx in (x0 + 280, x0 + 540, x0 + 800):
                disc_fill(msp, (xx, yy), 110, (120, 168, 90))
    # jacuzzi dmuchane Ø 2,0
    fill(msp, G.TUB, (232, 232, 228))
    fill(msp, Point(*G.TUB_C).buffer(G.TUB_R - 200), C["water"])
    ol(msp, G.TUB, "W-OGR-MALA")
    msp.add_circle(G.TUB_C, G.TUB_R - 200, dxfattribs={"layer": "W_OGR_FAKT"})
    # grill gazowy
    fill(msp, G.GRILL, (190, 192, 196))
    fill(msp, G.GRILL_HOT, (120, 122, 126))
    ol(msp, G.GRILL, "W-OGR-MALA")
    for cx in (965, 1335):
        msp.add_circle((cx, (G.GRILL.bounds[1] + G.GRILL.bounds[3]) / 2), 130, dxfattribs={"layer": "W_OGR_FAKT"})
    # skrzynia, stół, krzesła (2 dostawiane — przerywane), kanapa, fotele, stolik
    fill(msp, G.STORE, C["wood"])
    ol(msp, G.STORE, "W-OGR-MEBLE")
    T = G.TABLE
    fill(msp, T, (150, 118, 84))
    ol(msp, T, "W-OGR-MEBLE")
    x0, y0, x1, y1 = T.bounds
    for k in range(3):
        x = x0 + 125 + k * 650
        for yy in (y1 + 50, y0 - 550):
            ol(msp, box(x, yy, x + 450, yy + 500), "W-OGR-MEBLE")
    for xx in (x0 - 550, x1 + 50):
        L.pline(msp, list(box(xx, (y0 + y1) / 2 - 225, xx + 500, (y0 + y1) / 2 + 225).exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.1)
    for b in [G.SOFA] + G.ARMCH:
        fill(msp, b, (190, 186, 176))
        ol(msp, b, "W-OGR-MEBLE")
    fill(msp, G.COFFEE, (150, 118, 84))
    ol(msp, G.COFFEE, "W-OGR-MEBLE")
    for ch, t_c in G.BAND_SEATS:
        fill(msp, ch, (190, 186, 176))
        ol(msp, ch, "W-OGR-MEBLE")
        disc_fill(msp, t_c, 250, (150, 118, 84))
        msp.add_circle(t_c, 250, dxfattribs={"layer": "W-OGR-MEBLE"})
    # pergola: lamele, belki między modułami, słupy
    ol(msp, G.PERGOLA, "W-OGR-MALA", lineweight=35)
    x0, y0, x1, y1 = G.PERGOLA.bounds
    y = y0 + 260
    while y < y1 - 100:
        L.line(msp, (x0 + 60, y), (x1 - 60, y), "W_OGR_FAKT", true_color=ezdxf.colors.rgb2int(col((150, 146, 138))))
        y += 260
    for x in (2500, 5700):
        for dx in (-60, 60):
            L.line(msp, (x + dx, y0), (x + dx, y1), "W_OGR_FAKT")
    for p in G.PERG_POSTS:
        fill(msp, box(p[0] - 60, p[1] - 60, p[0] + 60, p[1] + 60), (50, 50, 52))
    # ławka przy wejściu: siedzisko + oparcie od strony lilaków; donice na krawędzi tarasu
    fill(msp, G.BENCH, C["wood"])
    ol(msp, G.BENCH, "W-OGR-MEBLE")
    x0, y0, x1, y1 = G.BENCH.bounds
    L.line(msp, (x0, y1 - 70), (x1, y1 - 70), "W_OGR_FAKT")
    for p in G.POTS:
        q = box(p[0] - G.POT / 2, p[1] - G.POT / 2, p[0] + G.POT / 2, p[1] + G.POT / 2)
        fill(msp, q, (96, 98, 102))
        disc_fill(msp, p, 190, (70, 104, 76))
        for dx in (-150, 150):
            for dy in (-150, 150):
                disc_fill(msp, (p[0] + dx, p[1] + dy), 75, (158, 140, 204))
        ol(msp, q, "W-OGR-MEBLE")
    # plac zabaw
    for nm, g, z in G.EQUIP:
        x0, y0, x1, y1 = g.bounds
        if nm.startswith("wieża"):
            fill(msp, g, C["wood"])
            fill(msp, g.buffer(-150, join_style=2), C["sand"])
            ol(msp, g, "W-OGR-MALA")
            ln(msp, (x0, y0), (x1, y1), "W-OGR-MALA")
            ln(msp, (x0, y1), (x1, y0), "W-OGR-MALA")
        elif "huśtawka" in nm:                                  # belka N–S, podpora A, siedzisko Ø 1,0 (bocianie gniazdo) lub deska
            sx, (sy0, sy1) = G.SWING_X, G.SWING_Y
            fill(msp, box(sx - 60, sy0, sx + 60, sy1), C["wood"])
            ol(msp, box(sx - 60, sy0, sx + 60, sy1), "W-OGR-MALA")
            ln(msp, (sx - 900, sy0 + 45), (sx + 900, sy0 + 45), "W-OGR-MALA")
            c_ = (sx, (sy0 + sy1) / 2)
            fill(msp, Point(c_).buffer(500, 24).difference(box(sx - 60, sy0, sx + 60, sy1)), (226, 206, 160))
            msp.add_circle(c_, 500, dxfattribs={"layer": "W-OGR-MALA"})
            for s_ in (-1, 1):                                 # kierunek huśtania
                L.arrow(msp, (sx + s_ * 600, c_[1]), (sx + s_ * 1500, c_[1]), 180, "W-OGR-MALA")
        else:
            fill(msp, g, (120, 150, 170))
            ol(msp, g, "W-OGR-MALA")
        L.pline(msp, list(z.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.25)
    for p in G.LOGS:
        disc_fill(msp, p, 190, (190, 150, 104))
        msp.add_circle(p, 190, dxfattribs={"layer": "W-OGR-MALA"})
        msp.add_circle(p, 90, dxfattribs={"layer": "W_OGR_FAKT"})
    # stacja robota, jednostka klimatyzacji
    fill(msp, G.ROBOT, (90, 92, 96))
    ol(msp, G.ROBOT, "W-OGR-MEBLE")
    fill(msp, G.ACZ, (200, 202, 206))
    ol(msp, G.ACZ, "W-OGR-MEBLE")
    # elementy podziemne (przerywane) i włazy
    if under:
        for g in (G.CRATES, G.SZ_TANK):
            L.pline(msp, list(g.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.3)
        msp.add_circle(G.ZD_C, G.ZD_R, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.3})
    for c in (G.ZD_C, (18800, 3600)):
        msp.add_circle(c, 300, dxfattribs={"layer": "W-OGR-MALA"})
    fill(msp, box(G.NAW[0] - 300, G.NAW[1] - 200, G.NAW[0] + 300, G.NAW[1] + 200), (40, 40, 40))
    for k, v in G.SLUPKI.items():
        x, y = v["xy"]
        fill(msp, box(x - 130, y - 130, x + 130, y + 130), (60, 62, 66))


def draw_fences(msp):
    pl = G.PLOT_PTS
    front = LineString([pl[0], pl[1]])
    cuts = unary_union([box(G.GATE[0], G.YN - 500, G.GATE[1], G.YN + 500), box(G.WICKET[0], G.YN - 500, G.WICKET[1], G.YN + 500)])
    fr = front.difference(cuts)
    for s in getattr(fr, "geoms", [fr]):
        ln(msp, s.coords[0], s.coords[-1], "W-OGR-OGRODZ", lineweight=70)
        n = max(1, round(s.length / 2400))
        for i in range(n + 1):
            p = s.interpolate(i / n, normalized=True)
            fill(msp, box(p.x - 150, p.y - 150, p.x + 150, p.y + 150), (70, 70, 72))
    for a, b in ((pl[1], pl[2]), (pl[2], pl[3]), (pl[3], pl[0])):
        s = LineString([a, b])
        ln(msp, a, b, "W-OGR-OGRODZ", lineweight=35)
        n = max(1, round(s.length / 2500))
        for i in range(n + 1):
            p = s.interpolate(i / n, normalized=True)
            msp.add_circle((p.x, p.y), 60, dxfattribs={"layer": "W_OGR_FAKT"})
    # brama: skrzydło zamknięte + położenie po otwarciu, napęd; furtka
    ln(msp, (G.GATE[0], G.YN - 60), (G.GATE[1], G.YN - 60), "W-OGR-OGRODZ", lineweight=50)
    w = G.GATE[1] - G.GATE[0]
    L.pline(msp, [(G.GATE[0] - w, G.YN - 160), (G.GATE[0], G.YN - 160)], "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.3)
    L.pline(msp, [(G.GATE[0] - w - 1600, G.YN - 250), (G.GATE[0] - w, G.YN - 250)], "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.3)
    fill(msp, box(G.GATE[0] + 150, G.YN - 650, G.GATE[0] + 450, G.YN - 300), (40, 40, 40))
    a = (G.WICKET[1], G.YN - 60)                               # zawiasy od wsch., zamek od strony słupka z wideodomofonem (jak E6-07)
    ln(msp, a, (a[0] - 1000 * math.cos(math.radians(60)), a[1] - 1000 * math.sin(math.radians(60))), "W-OGR-OGRODZ")
    msp.add_arc(a, 1000, 180, 240, dxfattribs={"layer": "W_OGR_FAKT"})
    fill(msp, box(G.WICKET[0] - 450, G.YN - 250, G.WICKET[0] - 150, G.YN + 50), (40, 40, 40))


def dark(rgb, k=.7):
    return tuple(int(c * k) for c in rgb)


def plant_r(code, year=10):
    """Promień rośliny na planie [mm]: wymiar po `year` latach, dla traw i bylin nie więcej niż pół rozstawu."""
    sp = G.PLANTS[code]
    r = RO.size(code, year)[1] * 500
    return r if sp[6] >= .9 else min(r, sp[6] * 500 * .97)


def clusters():
    """Grupy jednogatunkowe: {(kod, rabata): [(obrys, [punkty])]}; obrys = wspólna granica sadzonek."""
    from collections import defaultdict
    d = defaultdict(list)
    for code, p, bed in G.plantings():
        if code[0] != "D" and code != "Z1":
            d[(code, bed)].append(p)
    out = {}
    for (code, bed), ps in d.items():
        s_ = G.PLANTS[code][6] * 1000
        r = max(plant_r(code), s_ * .56)
        u = unary_union([Point(p).buffer(r + 20, 12) for p in ps]).buffer(90).buffer(-90)
        out[(code, bed)] = [(q, [p for p in ps if q.buffer(30).contains(Point(p))]) for q in polys(u)]
    return out


def draw_plants(msp, codes_lbl=False, bounds=False, years=(10, 20)):
    """Rośliny w rozmiarze po 10 latach; korony drzew także po 20 latach (linia przerywana). bounds — granice grup jednogatunkowych."""
    pts = sorted(G.plantings(), key=lambda q: (G.PLANTS[q[0]][4], q[0]))      # niskie najpierw, żeby krzewy nie znikały pod bylinami
    for code, p, bed in pts:
        sp = G.PLANTS[code]
        rgb = sp[10]
        if code == "Z1":
            msp.add_circle(p, 45, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int((214, 226, 206))})
            continue
        if code[0] == "D":
            r = RO.size(code, years[0])[1] * 500
            if code == "D3":
                disc_fill(msp, p, r, rgb)
            msp.add_circle(p, r, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col((70, 110, 60))), "lineweight": 25})
            msp.add_circle(p, RO.size(code, years[1])[1] * 500, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col((70, 110, 60))), "linetype": "DASHED", "ltscale": S * .2})
            if code != "D3":
                for k in range(16):
                    a = math.radians(k * 22.5)
                    q = (p[0] + (r - 180) * math.cos(a), p[1] + (r - 180) * math.sin(a))
                    msp.add_circle(q, 240, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col((90, 130, 70)))})
                for k in range(5):
                    a = math.radians(k * 72 + 15)
                    L.line(msp, p, (p[0] + r * 0.55 * math.cos(a), p[1] + r * 0.55 * math.sin(a)), "W_OGR_ROSL",
                           true_color=ezdxf.colors.rgb2int(col((120, 110, 90))))
            disc_fill(msp, p, 160 if code == "D1" else 90, (240, 240, 236) if code == "D1" else (110, 90, 70))
            msp.add_circle(p, 160 if code == "D1" else 90, dxfattribs={"layer": "W_OGR_ROSL"})
        else:
            r = plant_r(code)
            disc_fill(msp, p, r, rgb)
            msp.add_circle(p, r, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col(dark(rgb)))})
            if code.startswith("T"):
                for k in range(3):
                    a = math.radians(k * 60)
                    L.line(msp, (p[0] - r * 0.7 * math.cos(a), p[1] - r * 0.7 * math.sin(a)), (p[0] + r * 0.7 * math.cos(a), p[1] + r * 0.7 * math.sin(a)),
                           "W_OGR_ROSL", true_color=ezdxf.colors.rgb2int(col(dark(rgb, .6))))
            elif code in ("K3", "K4"):                          # iglaki: gwiazdka
                for k in range(4):
                    a = math.radians(k * 45)
                    L.line(msp, (p[0] - r * 0.8 * math.cos(a), p[1] - r * 0.8 * math.sin(a)), (p[0] + r * 0.8 * math.cos(a), p[1] + r * 0.8 * math.sin(a)),
                           "W_OGR_ROSL", true_color=ezdxf.colors.rgb2int(col((150, 180, 150))))
    if bounds:
        for (code, bed), gs in clusters().items():
            for q, ps in gs:
                L.pline(msp, list(q.exterior.coords)[:-1], "W_OGR_ROSL", close=True, true_color=ezdxf.colors.rgb2int(dark(G.PLANTS[code][10], .5)), lineweight=30)
    return pts


# ---------------------------------------------------------------- etykiety
def make_placer(sh):
    P = L.Placer(bounds=(*sh.m(22, 150), *sh.m(318, 583)), cell=1500.0)
    for a, b in SEGS:
        P.add_segment(a, b, pad=0)
    return P


def disc(msp, c, n, r=2.2 * S, h=2.0 * S):
    H = msp.add_hatch(dxfattribs={"layer": "W-OGR-NUM"})
    H.set_solid_fill(color=7, rgb=(255, 255, 255))
    H.paths.add_edge_path().add_arc(c, r, 0, 360)
    msp.add_circle(c, r, dxfattribs={"layer": "W-OGR-NUM", "lineweight": 25})
    L.text(msp, str(n), c, h, "W-OGR-NUM", "OPIS-B", "MIDDLE_CENTER")


def tag_num(msp, P, n, xy, r=2.2 * S):
    x, y = xy
    b = (x - r, y - r, x + r, y + r)
    if P.free(b, pad=0.3 * S):
        P.add_obstacle(*b)
        disc(msp, (x, y), n, r)
        return
    bb, need, _ = P.place(x, y, 2 * r, 2 * r, 0.5 * S, 0.7 * S, rings=30, gap=0.4 * S, leader_from=0)
    c = ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
    d = math.dist(c, xy)
    if d > r:
        e = (c[0] + (x - c[0]) * r / d, c[1] + (y - c[1]) * r / d)
        L.line(msp, (x, y), e, "W-OGR-NUM", lineweight=13)
        msp.add_circle((x, y), 0.45 * S, dxfattribs={"layer": "W-OGR-NUM"})
    disc(msp, c, n, r)


def label(msp, P, lines, xy, r=0.6 * S, h=1.6, prefer=None, layer="W-OGR-OPIS", leader=True, color=None, mask=True):
    return L.put_lines(msp, P, lines, xy[0], xy[1], r, S, h=h, layer=layer, prefer=prefer, leader=leader, color=color, mask=mask)


def level_mark(msp, P, x, y, v):
    L.solid_tri(msp, (x, y), (x - 0.9 * S, y + 1.4 * S), (x + 0.9 * S, y + 1.4 * S), "W-OGR-OPIS")
    P.add_obstacle(x - 0.9 * S, y, x + 0.9 * S, y + 1.4 * S)
    label(msp, P, [(f"P{v:.2f}".replace(".", ","), 1.5, "OPIS-W")], (x, y + 0.7 * S), r=0.9 * S, prefer=[(1, 0), (-1, 0), (1, 1), (-1, 1)], leader=False)


def dim(msp, P, a, b, off, txt=None, h=1.5):
    """Wymiar liniowy z kreskami ukośnymi; off — przesunięcie linii wymiarowej (prostopadle)."""
    (ax, ay), (bx, by) = a, b
    L_ = math.dist(a, b)
    ux, uy = (bx - ax) / L_, (by - ay) / L_
    nx, ny = -uy, ux
    p1, p2 = (ax + nx * off, ay + ny * off), (bx + nx * off, by + ny * off)
    ln(msp, p1, p2, "W-OGR-WYM")
    for p, q in ((a, p1), (b, p2)):
        ln(msp, (q[0] - nx * 0.6 * S * (1 if off > 0 else -1) * 0 + (q[0] - p[0]) * 0, q[1]) if False else q,
           (q[0] + nx * 0.8 * S * (1 if off > 0 else -1), q[1] + ny * 0.8 * S * (1 if off > 0 else -1)), "W-OGR-WYM")
        t = 0.7 * S
        ln(msp, (q[0] - (ux + nx) * t / 1.414, q[1] - (uy + ny) * t / 1.414), (q[0] + (ux + nx) * t / 1.414, q[1] + (uy + ny) * t / 1.414), "W-OGR-WYM", lineweight=25)
    s = txt or f"{L_ / 1000:.2f}".replace(".", ",")
    rot = math.degrees(math.atan2(uy, ux))
    if rot > 90.1 or rot < -89.9:
        rot += 180
    m = ((p1[0] + p2[0]) / 2 + nx * 0.5 * S * (1 if off >= 0 else -1) * (1 if abs(rot) < 1 else 1), (p1[1] + p2[1]) / 2 + ny * 0.5 * S)
    w = L.text_width(s, h * S)
    if abs(rot) < 1:
        L.text(msp, s, ((p1[0] + p2[0]) / 2, max(p1[1], p2[1]) + 0.4 * S), h * S, "W-OGR-WYM", "OPIS", "BOTTOM_CENTER")
        P.add_obstacle((p1[0] + p2[0]) / 2 - w / 2, p1[1] + 0.3 * S, (p1[0] + p2[0]) / 2 + w / 2, p1[1] + 0.5 * S + h * S)
    else:
        L.text(msp, s, (p1[0] - 0.4 * S, (p1[1] + p2[1]) / 2), h * S, "W-OGR-WYM", "OPIS", "BOTTOM_CENTER", rot=90)
        P.add_obstacle(p1[0] - 0.6 * S - h * S, (p1[1] + p2[1]) / 2 - w / 2, p1[0] - 0.3 * S, (p1[1] + p2[1]) / 2 + w / 2)


def chain(msp, P, pts, off, axis):
    for a, b in zip(pts[:-1], pts[1:]):
        if axis == "x":
            dim(msp, P, (a, G.YN), (b, G.YN), off)
        else:
            dim(msp, P, (G.NW[0], b), (G.NW[0], a), off)


def north(msp, sh, px, py):
    c = sh.m(px, py)
    L.solid_tri(msp, (c[0], c[1] + 6 * S), (c[0] - 2.2 * S, c[1] - 3 * S), (c[0], c[1] - 1.5 * S), "W-OGR-OPIS")
    L.pline(msp, [(c[0], c[1] + 6 * S), (c[0] + 2.2 * S, c[1] - 3 * S), (c[0], c[1] - 1.5 * S)], "W-OGR-OPIS", close=True)
    L.text(msp, "N", (c[0], c[1] + 6.8 * S), 3.5 * S, "W-OGR-OPIS", "OPIS-B", "BOTTOM_CENTER")


def table(sh, x, y, cols, rows, h=1.55, title=None, lead=1.38, wrap_col=None):
    """Prosta tabela w mm papieru (x, y = lewy górny róg). cols: [(nagłówek, szer.)]. Zwraca y dolnej krawędzi."""
    h = L.hmin(h)
    W = sum(w for _, w in cols)
    if title:
        sh.t(title, x, y - 3.2, 2.4, "S-OPISY", "OPIS-B")
        y -= 5.0
    rh = h * lead + 1.0
    sh.rc(x, y - rh, x + W, y, "S-TABELA")
    xx = x
    for nm, w in cols:
        sh.t(nm, xx + 0.8, y - rh + 0.9, h * 0.92, "S-OPISY", "OPIS-B")
        xx += w
    y -= rh
    for r in rows:
        cells = []
        for (nm, w), v in zip(cols, r):
            cells.append(L.wrap(str(v), h, w - 1.6))
        n = max(len(c) for c in cells)
        hh = n * h * lead + 0.9
        sh.rc(x, y - hh, x + W, y, "S-TABELA")
        xx = x
        for (nm, w), c in zip(cols, cells):
            for i, s in enumerate(c):
                sh.t(s, xx + 0.8, y - (i + 1) * h * lead + 0.15, h, "S-OPISY")
            xx += w
        xx = x
        for nm, w in cols[:-1]:
            xx += w
            sh.ln((xx, y), (xx, y - hh), "S-TABELA")
        y -= hh
    return y


def legend(sh, msp, x, y, items, title):
    sh.t(title, x, y - 3.2, 2.4, "S-OPISY", "OPIS-B")
    y -= 6.5
    for rgb, txt in items:
        p0, p1 = sh.m(x, y - 0.4), sh.m(x + 8, y + 3.0)
        fill(msp, box(p0[0], p0[1], p1[0], p1[1]), rgb, layer="S-TABELA", raw=True)
        sh.rc(x, y - 0.4, x + 8, y + 3.0, "S-TABELA")
        for i, s in enumerate(L.wrap(txt, 1.55, 70)):
            sh.t(s, x + 10, y + 0.3 - i * 2.3, 1.55, "S-OPISY")
        y -= 4.6 + 2.3 * (len(L.wrap(txt, 1.55, 70)) - 1)
    return y


def axes(msp, sh):
    for k, x in src.AXES_X.items():
        c = (x, G.YN + 1500)
        msp.add_circle(c, 1.6 * S, dxfattribs={"layer": "W_OGR_FAKT"})
        L.text(msp, k, c, 1.8 * S, "W-OGR-OPIS", "OPIS-B", "MIDDLE_CENTER")
        L.line(msp, (x, G.YN + 1500 - 1.6 * S), (x, G.YN + 200), "W_OGR_FAKT", linetype="CENTER", ltscale=S * 0.2)


# ---------------------------------------------------------------- wstawka: później palenisko zamiast placu zabaw (1:150)
def inset_fire(sh, msp, yt):
    from shapely import affinity
    k = 100.0 / 150.0
    win = box(-5500, -32500, 7100, -22600)
    px0, py0 = 322, yt - 6 - 9900 * k / S
    ox, oy = sh.m(px0, py0)
    T = lambda g: affinity.translate(affinity.scale(g, k, k, origin=(win.bounds[0], win.bounds[1])), ox - win.bounds[0], oy - win.bounds[1])
    Tp = lambda p: (ox + (p[0] - win.bounds[0]) * k, oy + (p[1] - win.bounds[1]) * k)
    hard, beds, hedges, lawn = G.surfaces()
    fill(msp, T(win), C["lawn"], raw=True)
    fill(msp, T(beds.intersection(win)), C["bed"], raw=True)
    fill(msp, T(win.difference(G.PLOT.buffer(-150))), (170, 170, 168), raw=True)
    fill(msp, T(G.PLAY), C["gravel"], raw=True)
    L.pline(msp, list(T(G.PLAY).exterior.coords)[:-1], "W-OGR-NAW", close=True)
    f = G.FIRE_C
    disc_fill(msp, Tp(f), 1900 * k, (226, 214, 190), raw=True)
    disc_fill(msp, Tp(f), 420 * k, (60, 60, 62), raw=True)
    disc_fill(msp, Tp(f), 300 * k, (236, 130, 40), raw=True)
    import e6_fire as FI
    for a, wd in [(a_, 1700) for a_, k_ in FI.SEATS if k_ == "ława"]:          # dwie ławy przy gaju
        c = (f[0] + 1900 * math.cos(math.radians(a)), f[1] + 1900 * math.sin(math.radians(a)))
        g = affinity.rotate(box(c[0] - 300, c[1] - wd / 2, c[0] + 300, c[1] + wd / 2), a, origin=c)
        fill(msp, T(g), (172, 130, 88), raw=True)
        L.pline(msp, list(T(g).exterior.coords)[:-1], "W-OGR-MEBLE", close=True)
    for a in [a_ for a_, k_ in FI.SEATS if k_ == "fotel"]:                      # fotele, od domu wolne wejście
        c = (f[0] + 1900 * math.cos(math.radians(a)), f[1] + 1900 * math.sin(math.radians(a)))
        g = affinity.rotate(box(c[0] - 350, c[1] - 350, c[0] + 350, c[1] + 350), a, origin=c)
        fill(msp, T(g), (190, 186, 176), raw=True)
        L.pline(msp, list(T(g).exterior.coords)[:-1], "W-OGR-MEBLE", close=True)
    for code, p, tid in G.TREES:
        if win.contains(Point(p)):
            arc = Point(*Tp(p)).buffer(RO.size(code, 10)[1] * 500 * k, 24).exterior.intersection(T(win))
            for g in getattr(arc, "geoms", [arc]):
                L.pline(msp, list(g.coords), "W_OGR_ROSL", true_color=ezdxf.colors.rgb2int((70, 110, 60)), lineweight=25)
            disc_fill(msp, Tp(p), 160, (245, 245, 240), raw=True)
            msp.add_circle(Tp(p), 160, dxfattribs={"layer": "W_OGR_ROSL"})
    b = T(win).bounds
    L.rect(msp, *b, "W-OGR-NUM")
    sh.t("PÓŹNIEJ: PALENISKO Z WYPOCZYNKIEM 1:150", px0, yt - 4, 2.4, "S-OPISY", "OPIS-B")
    d_t, d_b, d_p = G.play_check()[1]
    sh.para(f"Ten sam plac: kora ustępuje żwirowi, misa ogniowa Ø 0,8, {d_t:.1f} m od pni brzóz i {d_p:.1f} m od granicy, dwie ławy od strony brzóz i cztery fotele. ".replace(".", ",", 2)
            + "Słupek SL2 z gniazdami i grzybki już tam będą.", px0, py0 - 1.5, 1.45, 84, "S-OPISY")


# ---------------------------------------------------------------- E6-01
def sheet_01():
    MODE[0] = "full"
    doc, msp, sh = new_sheet("E6-01", "Plan zagospodarowania ogrodu",
                             "Rev. K: wolny trawnik przed oknem 1.04, rabata wsch. domknięta trawami i hortensjami • szczegóły: E6-07…E6-12 • ±0,00 = 154,00 m n.p.m.")
    draw_base(msp, sh)
    draw_structures(msp)
    draw_fences(msp)
    draw_plants(msp)
    axes(msp, sh)
    P = make_placer(sh)
    # wymiary
    chain(msp, P, [G.NW[0], G.GATE[0], G.GATE[1], G.WICKET[0], G.WICKET[1], G.NE[0]], 900, "x")
    chain(msp, P, [G.YN, G.Y_GN, G.Y_114, G.Y_PN, -19400, G.Y_ROOM, G.Y_SN, G.SW[1]], 900, "y")
    north(msp, sh, 306, 572)
    L.text(msp, "ULICA (droga dojazdowa) — ogrodzenie frontowe pełne", sh.m(150, 559), 1.8 * S, "W-OGR-OPIS", "OPIS", "MIDDLE_CENTER")
    L.text(msp, "BUDYNEK", (12000, -9200), 2.6 * S, "W-OGR-OPIS", "OPIS-B", "MIDDLE_CENTER")
    L.text(msp, "±0,00 = 154,00 m n.p.m.", (12000, -10000), 1.7 * S, "W-OGR-OPIS", "OPIS", "MIDDLE_CENTER")
    for nm, xy in (("salon 1.09", (11200, -15500)), ("jadalnia 1.10", (7600, -11400)), ("kuchnia 1.11", (4400, -11300)),
                   ("sypialnia 1.07", (15700, -15600)), ("garaż 1.15", (3700, -3200)), ("wiatrołap", (9700, -6000))):
        L.text(msp, nm, xy, 1.5 * S, "W-OGR-OPIS", "OPIS", "MIDDLE_CENTER")
        P.add_obstacle(xy[0] - 1200, xy[1] - 120, xy[0] + 1200, xy[1] + 120)
    P.add_obstacle(12000 - 2500, -10200, 12000 + 2500, -8800)
    for x, y, v, d in G.LEVELS:
        level_mark(msp, P, x, y, v)
    for n, txt, dims_, mat, xy in G.ELEMENTS:
        tag_num(msp, P, n, xy)
    for nm, a, b in G.SECTIONS:
        for p in (a, b):
            L.solid_tri(msp, p, (p[0] - 0.8 * S, p[1] + (1.5 * S if p == a else -1.5 * S)), (p[0] + 0.8 * S, p[1] + (1.5 * S if p == a else -1.5 * S)), "W-OGR-OPIS")
            P.add_obstacle(p[0] - 0.9 * S, p[1] - 1.6 * S, p[0] + 0.9 * S, p[1] + 1.6 * S)
            label(msp, P, [(f"{nm}", 2.2, "OPIS-B")], p, r=1.0 * S, prefer=[(1, 0), (-1, 0)], leader=False)
        L.line(msp, a, b, "W_OGR_FAKT", linetype="PHANTOM", ltscale=S * 0.2)
    # prawa kolumna: zestawienie elementów
    y = table(sh, 322, 583, [("Nr", 6), ("Element", 52), ("Wymiary", 26)],
              [(n, t, d) for n, t, d, m, xy in G.ELEMENTS], h=1.45, title="ZESTAWIENIE ELEMENTÓW")
    y_leg = legend(sh, msp, 322, y - 2, [(C["terr"], "taras: gres 2 cm 60 × 120 na wspornikach; wariant: deska kompozytowa — ten sam poziom"),
                                     ((120, 120, 118), "podmurówka oporowa pod ogrodzeniem (ogród +0,4–0,6 m nad terenem sąsiadów)"),
                                     (C["drive"], "podjazd, plac gospodarczy do ogrodzenia: kostka betonowa 60 × 30 × 8 grafit"),
                                     (C["path"], "dojście 1,80, podest i miejsce na ławkę: płyty 120 × 60 jasnoszare w półwiązaniu; chodnik przy garażu 60 × 40"),
                                     (C["gravel"], "żwir: opaska, warzywnik, pas techniczny z włazem i zaworami"), (C["bark"], "kora placowa 30 cm (plac zabaw, później palenisko)"),
                                     (C["lawn"], "trawnik bez słupków i pokryw, bez wysp na trawniku głównym (robot koszący)"), (C["bed"], "rabata: ciemna kora kompostowana; brzeg ze stali 3 mm w poziomie trawnika"),
                                     ((204, 198, 186), "grys 8/16 w rabatach sucholubnych (lawenda, zioła)"), (C["hedge"], "żywopłot formowany ze świerka, h 2,0–2,2 m"),
                                     (C["corten"], "skrzynie warzywne (corten)"), (C["sedum"], "dach zielony ZG (sedum)"),
                                     (C["glass"], "szklarnia"), (C["wood"], "mała architektura: drewno")], "LEGENDA NAWIERZCHNI")
    # dół: bilans PBC
    rows, A, pbc, tot = G.pbc_balance()
    agg = {}
    for k, a, t in rows:
        key = "biologicznie czynna" if t == "tak" else k
        agg[key] = agg.get(key, 0) + a
    yb = table(sh, 22, 141, [("Pozycja", 128), ("m²", 16), ("%", 14)],
               [(k, f"{a:.1f}".replace(".", ","), f"{a / A * 100:.1f}".replace(".", ",")) for k, a in agg.items() if k != "biologicznie czynna"] +
               [("POWIERZCHNIA BIOLOGICZNIE CZYNNA (trawniki, rabaty, skrzynie) — wymagane ≥ 40 %", f"{pbc:.1f}".replace(".", ","),
                 f"{pbc / A * 100:.1f}".replace(".", ","))], h=1.45, title=f"BILANS TERENU (działka wg mapy {A:.1f} m²; PB: 1123 m²)".replace(".", ","))
    fa, fv, fh = G.fill_volume()
    notes = ["Rzędne: ±0,00 = 154,00 m n.p.m. Front wg PB: podest P153,98, dojście ok. 3 % do furtki P153,68, podjazd 1,5 % (P153,96 → P153,86). "
             f"Ogród za frontem nawieziony do poziomu tarasów (decyzja inwestora): trawnik P153,95 przy tarasach, spadek 0,5 % do P153,88 przy granicy — "
             f"bez stopni i skarp. Nasyp piaszczysty ok. {fv:.0f} m³ + ziemia urodzajna ok. {fh:.0f} m³.",
             "Na granicach zach., płd. i wsch. teren ogrodu jest 0,4–0,6 m wyżej niż u sąsiadów (153,3–153,5): podmurówka oporowa pod panelem 3D (E6-04, detal E); "
             "woda wsiąka na działce (piasek), bez spływu na sąsiednie działki. Zmiana rzędnych na granicy — uzgodnić z projektantem PB (zapis PZT).",
             "Przy ścianach opaska żwirowa 0,5 m na P153,90 (−0,10); izolację cokołu poprowadzić min. 0,30 nad nowy teren (rejestr WK).",
             "Taras na wspornikach (jak PB, detal P4), krawędź w poziomie trawnika (obrzeże stalowe); pod jacuzzi pole wzmocnione 2,2 × 2,2 (płyta 12 cm). Gres i deska kompozytowa mają tę samą podbudowę i poziom — wybór można zostawić do zakupu.",
             "Plac zabaw: linie przerywane wokół urządzeń to strefy bezpieczne wg PN-EN 1176 (wieża 1,5 m, huśtawka ±3,22 m, wybieg zjeżdżalni 2,0 m — na trawniku równym z korą). Wieża i huśtawka to jeden zestaw ogrodowy; od strony huśtawki wieża ma ażurową balustradę bez wyjścia. Przed nasypem: sondy, rowy solanki, deszczówka, linia ogrodowa, kable i podmurówka (E6-03); potem nasyp warstwami 30 cm, tarasy, nasadzenia.",
             "Korony drzew: linia ciągła — po 10 latach, przerywana — po 20 latach (ocena projektowa na podstawie katalogów szkółek). Pozostałe rośliny pokazane w rozmiarze po 10 latach.",
             "Trawnik ma tylko proste krawędzie i narożniki 90°; najwęższy przejazd robota 1,66 m (narożnik tarasu – poszerzona rabata zach.). Plac zabaw i warzywnik kończą się na jednej linii (y −24,78). Zraszacze tylko na krawędziach (E6-05)."]
    yy = yb - 3
    for t in notes:
        yy = sh.para("• " + t, 22, yy, 1.5, 158, "S-OPISY") - 0.6
    inset_fire(sh, msp, y_leg - 3)
    path = src.OUT / "E6-01.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path


# ---------------------------------------------------------------- E6-02 nasadzenia
def bed_table():
    """Zestawienie nasadzeń wg rabat: {rabata: {kod: szt.}} i powierzchnie."""
    from collections import defaultdict
    t = defaultdict(lambda: defaultdict(int))
    for c, p, b in G.plantings():
        if b == "drzewa":
            b = next((k for k, g in G.BEDS.items() if g.contains(Point(p))), "—")
        elif b == "ZYW":
            b = "GAJ" if p[0] < -4000 and p[1] > G.Y_PLAY else ("GAJ2" if p[0] < 3750 else "RS")
        t[b][c] += 1
    return t


def sheet_02():
    MODE[0] = "pale"
    doc, msp, sh = new_sheet("E6-02", "Plan nasadzeń", "Grupy jednogatunkowe z granicami, kody i liczba sztuk • rośliny w rozmiarze po 10 latach, korony drzew także po 20 latach (przerywane)")
    draw_base(msp, sh, textures=False, hedge_full=True)
    draw_structures(msp)
    draw_fences(msp)
    MODE[0] = "full"
    for h in G.HEDGES.values():
        scallop(msp, h, G.HEDGE_W)
    pts = draw_plants(msp, bounds=True)
    MODE[0] = "pale"
    P = make_placer(sh)
    for code, p, tid in G.TREES:
        label(msp, P, [(f"{code} {tid}", 1.7, "OPIS-WB")], p, r=0.4 * S, prefer=[(1, 1), (-1, 1), (1, -1), (-1, -1)])
    nz = sum(c == "Z1" for c, p, b in pts)
    label(msp, P, [(f"Z1 ×{nz} żywopłot", 1.7, "OPIS-WB")], (1500, G.yS(1500) + 675), r=0.3 * S, prefer=[(0, 0)], leader=False)
    for (code, bed), gs in sorted(clusters().items(), key=lambda q: -len(q[1])):
        for q, ps in gs:
            if len(ps) < (5 if code == "T6" else 4 if code == "T5" else 1):
                continue
            cx, cy = sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)
            m = min(ps, key=lambda p: math.dist(p, (cx, cy)))
            label(msp, P, [(f"{code} ×{len(ps)}", 1.45, "OPIS-WB")], m, r=0.3 * S)
    north(msp, sh, 306, 572)
    from collections import Counter
    cnt = Counter(c for c, p, b in pts)
    rows = []
    for code, sp in G.PLANTS.items():
        q = cnt.get(code, 0)
        if code in G.POT_PLANTS:
            q = f"{q} + {G.POT_PLANTS[code]}"
        a, b = RO.size(code, 10), RO.size(code, 20)
        hs = f"{fz(a[0], 1)} × {fz(a[1], 1)}" + (f" / {fz(b[0], 1)} × {fz(b[1], 1)}" if code[0] == "D" or code in ("K3", "K4") else "")
        rows.append((code, f"{sp[1]} ({sp[0]})", q, sp[3], hs, fz(sp[6], 2)))
    y = table(sh, 322, 583, [("Kod", 6.5), ("Gatunek", 34), ("szt.", 8), ("Sadzonka", 15.5), ("H×S 10/20 lat", 13.5), ("rozst.", 6.5)], rows, h=1.35, title="ZESTAWIENIE ROŚLIN")
    ev, es, tot = G.evergreen_share()
    bc = G.bulb_count()
    notes = [f"Zieleń zimozielona (świerk, kosodrzewiny): {fz(ev * 100)} % z {fz(tot)} m² rabat ozdobnych po 10–15 latach, z częściowo zimozieloną seslerią, lawendą i ziołami {fz(es * 100)} %.",
             f"Trawnik z rolki ok. {G.surfaces()[3].area / 1e6:.0f} m² (mieszanka sportowo-rekreacyjna) na 15 cm ziemi urodzajnej. „+ 3” i „+ 12” to rośliny do 3 donic.",
             "Rabaty: 30 cm ziemi z kompostem na nasypie, ściółka z ciemnej kory kompostowanej 5 cm. Pod seslerią i preriowcem bez kory świeżej i torfu (nie znoszą zakwaszenia).",
             "Preriowiec i szałwia w gaju: podłoże z grysem 2/8 (1 : 1 pod szałwią, 1 : 3 pod preriowcem), wyniesione 10 cm, ściółka z grysu.",
             "Drzewa: dół 1,0 × 1,0 × 0,8 m, 3 paliki. Bez barier korzeniowych: rury deszczowe bliżej niż 2,5 m od pnia wykonać z PE zgrzewanego (bez kielichów) — E6-03.",
             "Żywopłot: jeden rząd w wykopie 0,6 × 0,5 m, 3 szt./m, dwie linie kroplujące; szczegóły E6-09.",
             "Cebulowe (opcja, sadzić w X): " + "; ".join(f"{a} {n} szt." for (a, l), n in bc.items()) + ". Bez tulipanów, narcyzów, hiacyntów i czosnków — szkodliwe dla psa.",
             "Cis odrzucony jako silnie trujący (plac zabaw, pies). Lekko szkodliwe po zjedzeniu: hortensje, lawenda.",
             "Strefy sond r = 4 m (E6-03): tylko trawnik i krzewy, bez drzew i żywopłotu."]
    yy = y - 3
    for t in notes:
        yy = sh.para("• " + t, 322, yy, 1.4, 84, "S-OPISY") - 0.5
    t = bed_table()
    order = [c for c in G.PLANTS if cnt.get(c)]
    brow = []
    for b in list(G.BEDS) + ["TRUS"]:
        if t.get(b):
            ar = (G.STRAW if b == "TRUS" else G.BEDS[b]).area / 1e6
            brow.append((G.BED_NAMES[b], fz(ar, 1), ", ".join(f"{c} {t[b][c]}" for c in order if t[b].get(c))))
    table(sh, 22, 141, [("Rabata", 44), ("m²", 10), ("Rośliny (kod i liczba sztuk z planu)", 146)], brow, h=1.45, title="NASADZENIA WG RABAT")
    path = src.OUT / "E6-02.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path


# ---------------------------------------------------------------- E6-03 instalacje
SEC_RGB = {"S1": (150, 205, 120), "S2": (110, 190, 170), "S3": (120, 170, 225), "S4": (235, 205, 110), "S5": (200, 140, 90), "S6": (200, 130, 190), "S7": (175, 215, 95)}
SEC_LINE = {"S1": (40, 130, 30), "S2": (0, 120, 110), "S3": (30, 80, 190), "S4": (190, 140, 0), "S5": (150, 70, 10), "S6": (150, 30, 130), "S7": (95, 140, 0)}


def tc(rgb):
    return ezdxf.colors.rgb2int(rgb)


def cross(msp, xy, r=300):
    L.line(msp, (xy[0] - r, xy[1] - r), (xy[0] + r, xy[1] + r), "W_OGR_FAKT", lineweight=35)
    L.line(msp, (xy[0] - r, xy[1] + r), (xy[0] + r, xy[1] - r), "W_OGR_FAKT", lineweight=35)


def pale(rgb, k=0.45):
    return tuple(int(255 - (255 - c) * k) for c in rgb)


def fz(v, n=0):
    return f"{v:.{n}f}".replace(".", ",")


def sec_geoms():
    hard, beds, hedges, lawn = G.surfaces()
    bz = lambda *ks: unary_union([G.BEDS[k] for k in ks]).difference(unary_union([G.BLD] + list(hard.values())))
    S1 = box(-6000, -33000, 9200, 1000)
    dry = unary_union([Point(p).buffer(max(260, G.PLANTS[c][6] * 560)) for c, p, b in G.plantings() if c in NW_.DRYC and b in NW_.DRY_BEDS]).buffer(80).buffer(-80)
    wet = bz(*[k for k in G.BEDS if k not in ("OWOC", "BOR")]).difference(unary_union([G.DRY, dry, G.HEDGE_POLY.buffer(60)]))
    return {"S1": lawn.intersection(S1), "S2": lawn.difference(S1).intersection(box(9000, -33000, 23000, -19400)), "S7": lawn.intersection(box(13000, -19400, 23000, 7000)), "S3": wet, "S4": dry.intersection(unary_union(list(G.BEDS.values()))), "S5": G.HEDGE_POLY,
            "S6": unary_union(G.RAISED + [G.STRAW, G.GREENH, G.BOR])}


# ---------------------------------------------------------------- E6-03 sondy i sieci
def sheet_03():
    MODE[0] = "pale"
    doc, msp, sh = new_sheet("E6-03", "Sondy pompy ciepła i sieci w ogrodzie",
                             "Sondy wg kryteriów PW IS S-01 • deszczówka do zbiornika przy szklarni • studnia • woda do kranów • trasy kabli • szare: położenia z PW IS do zmiany")
    draw_base(msp, sh, textures=False)
    draw_structures(msp)
    draw_fences(msp)
    MODE[0] = "full"
    for code, p, tid in G.TREES:
        msp.add_circle(p, 160, dxfattribs={"layer": "W-OGR-MALA"})
    gr = (150, 150, 150)
    for k, xy in G.PROBES_OLD.items():
        cross(msp, xy)
    for k, xy in G.PROBES.items():
        msp.add_circle(xy, 4000, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.3, "lineweight": 35, "true_color": tc((0, 120, 160))})
        disc_fill(msp, xy, 300, (0, 120, 160), raw=True)
    L.pline(msp, list(G.CRATES_F.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.2, true_color=tc(gr))
    for path in G.BRINE_OLD + G.RAIN_OLD + [G.SEWER_OLD]:
        ol(msp, path, "W_OGR_FAKT", close=False, linetype="DASHED", ltscale=S * 0.25, true_color=tc(gr), lineweight=18)
    msp.add_circle(G.ZD_C_OLD, G.ZD_R, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.2, "true_color": tc(gr)})
    L.pline(msp, list(G.CRATES_OLD.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.2, true_color=tc(gr))
    cross(msp, G.NAW_OLD, 250)
    for path in G.BRINE:
        ol(msp, path, "W-OGR-SOL", close=False, true_color=tc((0, 150, 180)), lineweight=50)
    for path in [G.RAIN_A, G.RAIN_B] + G.RAIN_BR + [G.RAIN_OVER]:
        ol(msp, path, "W-OGR-DESZCZ", close=False, linetype="Continuous", true_color=tc((60, 160, 60)), lineweight=35)
    for k, xy in G.RS_PTS.items():
        msp.add_circle(xy, 130, dxfattribs={"layer": "W_OGR_FAKT", "true_color": tc((60, 160, 60)), "lineweight": 35})
    fill(msp, Point(*G.ZD_C).buffer(G.ZD_R), (150, 215, 150), raw=True)
    msp.add_circle(G.ZD_C, G.ZD_R, dxfattribs={"layer": "W-OGR-MALA", "true_color": tc((40, 120, 40)), "lineweight": 35})
    msp.add_circle(G.ZD_C, 300, dxfattribs={"layer": "W-OGR-MALA"})
    ol(msp, G.CRATES, "W-OGR-DESZCZ", linetype="DASHED", ltscale=S * 0.3, true_color=tc((60, 160, 60)))
    x0, y0, x1, y1 = G.CRATES.bounds
    for i in range(3):
        yy = y0 + (i + 0.5) * (y1 - y0) / 3
        L.line(msp, (x0 + 200, yy), (x1, yy), "W_OGR_FAKT", true_color=tc((60, 160, 60)), linetype="DASHED2", ltscale=S * 0.2, lineweight=25)
    for path in G.GARDEN_LINES:
        ol(msp, path, "W-OGR-WODA", close=False, linetype="Continuous", true_color=tc((40, 70, 210)), lineweight=35)
    ol(msp, [(G.WATER_X, G.YN), (G.WATER_X, -8900), (-340, -8900)], "W-OGR-WODA", close=False, linetype="DASHED", ltscale=S * 0.3, true_color=tc((40, 70, 210)))
    for path in G.WELL_LINES:                                # rev. N: studnia → komora NAW → zbiornik i kran ZO3
        ol(msp, path, "W-OGR-WODA", close=False, linetype="Continuous", true_color=tc((90, 160, 230)), lineweight=35)
    fill(msp, G.NAW_BOX, (190, 215, 245), raw=True)
    ol(msp, G.NAW_BOX, "W-OGR-WODA", true_color=tc((40, 70, 210)), lineweight=35)
    disc_fill(msp, G.ST, 300, (40, 70, 210), raw=True)
    ol(msp, G.SEWER, "W-OGR-DESZCZ", close=False, linetype="Continuous", true_color=tc((150, 90, 40)), lineweight=35)
    for k, path in G.CABLES.items():
        ol(msp, path, "W-OGR-ELEKTR", close=False, linetype="DASHDOT", ltscale=S * 0.2, true_color=tc((200, 30, 30)), lineweight=25)
    msp.add_circle(G.SO, 180, dxfattribs={"layer": "W-OGR-MALA", "true_color": tc((40, 70, 210)), "lineweight": 35})
    for k, v in G.SLUPKI.items():
        x, y = v["xy"]
        fill(msp, box(x - 160, y - 160, x + 160, y + 160), (200, 30, 30), raw=True)
    P = make_placer(sh)
    for k, v in G.SLUPKI.items():
        t = k + (f" + {v['tap']}" if v["tap"] else "")
        label(msp, P, [(t, 1.6, "OPIS-WB")], v["xy"], r=0.4 * S, color=1)
    for k, xy in G.PROBES.items():
        label(msp, P, [(f"{k}", 1.8, "OPIS-WB"), (f"({fz(xy[0] / 1000, 2)}; {fz(xy[1] / 1000, 2)})", 1.5, "OPIS-W")], xy, r=0.5 * S, prefer=[(1, 1), (-1, 1)])
    for k, xy in G.PROBES_OLD.items():
        label(msp, P, [(f"{k} PW IS", 1.4, "OPIS-W")], xy, r=0.5 * S, prefer=[(1, -1), (-1, -1)], color=8)
    label(msp, P, [("NAW komora: zawory, filtry", 1.6, "OPIS-WB")], G.NAW, r=0.5 * S)
    label(msp, P, [("ST studnia", 1.8, "OPIS-WB"), (f"({fz(G.ST[0] / 1000, 2)}; {fz(G.ST[1] / 1000, 2)})", 1.5, "OPIS-W")], G.ST, r=0.5 * S, prefer=[(1, -1), (1, 0)], color=5)
    label(msp, P, [("ZD zbiornik deszczówki 5 m³", 1.6, "OPIS-WB")], (G.ZD_C[0] - 700, G.ZD_C[1] - 700), r=0.4 * S, prefer=[(-1, 0), (-1, -1)])
    label(msp, P, [("RZ skrzynki rozsączające 9,0 × 2,0 × 0,42", 1.5, "OPIS-WB")], (9200, -26900), r=0.3 * S, prefer=[(-1, 1), (0, 1)])
    label(msp, P, [("RZ wg rev. F", 1.4, "OPIS-W")], (9800, -30300), r=0.3 * S, prefer=[(0, -1), (1, -1)], color=8)
    label(msp, P, [("żywopłot: ≥ 2,8 m od RZ, nic pod nim", 1.4, "OPIS-WB")], (6000, G.yS(6000) + 675), r=0.3 * S, prefer=[(0, 0), (0, 1)], leader=False)
    label(msp, P, [("ZD PW IS → przeniesiony do szklarni", 1.4, "OPIS-W")], G.ZD_C_OLD, r=0.5 * S, color=8, prefer=[(1, 0), (1, -1)])
    label(msp, P, [("kanalizacja do szamba (1,5 m od naroża, 1,0 m od lilaków)", 1.4, "OPIS-W")], (14000, 1500), r=0.3 * S, prefer=[(1, 0), (1, -1)])
    label(msp, P, [("solanka 6 × PE100-RC 40 do kolektora w 1.14", 1.5, "OPIS-W")], (6400, -22600), r=0.3 * S, prefer=[(0, -1), (0, 1)])
    label(msp, P, [("kolektor wschodni Ø160", 1.5, "OPIS-W")], (18900, -8000), r=0.3 * S, prefer=[(-1, 0), (1, 0)])
    label(msp, P, [("kolektor zachodni Ø160", 1.5, "OPIS-W")], (-2100, -13000), r=0.3 * S, prefer=[(-1, 0), (1, 0)])
    label(msp, P, [("trasa kabli", 1.5, "OPIS-W")], (11800, -20300), r=0.3 * S, prefer=[(0, -1), (0, 1)])
    label(msp, P, [("SO", 1.5, "OPIS-WB")], G.SO, r=0.3 * S)
    label(msp, P, [("przyłącze wody", 1.4, "OPIS-W")], (G.WATER_X, -4500), r=0.3 * S, prefer=[(-1, 0), (1, 0)])
    for k, xy in G.RS_PTS.items():
        label(msp, P, [(k, 1.3, "OPIS-W")], xy, r=0.25 * S, color=8)
    north(msp, sh, 306, 572)
    pr, pp = G.probe_check()
    crit = {}
    for k, nm, d, dmin, ok in pr:
        crit.setdefault(nm, []).append((d, dmin, ok))
    rows = [(nm, f"≥ {fz(v[0][1], 1)}", " / ".join(fz(d, 1) for d, _, _ in v), "OK" if all(o for _, _, o in v) else "NIE") for nm, v in crit.items()]
    rows += [("rozstaw " + k, "≥ 8,0", fz(d, 2), "OK" if ok else "NIE") for k, d, ok in pp]
    y = table(sh, 322, 583, [("Kryterium (SG1 / SG2 / SG3)", 40), ("wym. m", 11), ("jest m", 22), ("", 11)], rows, h=1.35, title="SONDY PC — KONTROLA S-01")
    R = G.rain_levels()
    y = table(sh, 322, y - 2, [("Deszczówka", 64), ("", 20)], [
        ("rury spustowe: start (przykrycie 0,40 m)", f"P{fz(R['z0'], 2)}"), (f"kolektor wschodni {R['la']:.0f} m, spadek 1 % → wlot do ZD", f"P{fz(R['za'], 2)}"),
        (f"kolektor zachodni {R['lb']:.0f} m, spadek 1 % → wlot do ZD", f"P{fz(R['zb'], 2)}"), ("przelew ze zbiornika", f"P{fz(R['over'], 2)}"),
        ("dno skrzynek rozsączających RZ", f"P{fz(R['rz'], 2)}"), ("wysoka woda gruntowa (PW K)", f"P{fz(R['gw'], 2)}"),
        ("zapas dna RZ nad wodą gruntową (wymagane ≥ 0,40)", f"{fz(R['margin'], 2)} m"),
        (f"RZ: pojemność; potrzeba przy pełnym ZD i deszczu 5-letnim", f"{fz(G.rain_store()[1], 1)}; {fz(G.rain_store()[0][5], 1)} m³"),
        ("długość rur deszczowych: PW IS → teraz", f"{R['total_old']:.0f} → {R['total']:.0f} m")], h=1.35, title="DESZCZÓWKA — RZĘDNE I DŁUGOŚCI")
    o, n = G.trench_len(G.BRINE_OLD), G.trench_len(G.BRINE)
    y = sh.para(f"Rowy solanki: {fz(o, 1)} → {fz(n, 1)} m. Zbiornik stoi przy szklarni: właz, zawory NAW i słupek SL4 są w żwirowym pasie technicznym, "
                "nie w trawniku. Rury spustowe z garażu idą pod chodnikiem, połączeniem z podjazdem i pod dojściem — z dala od świdośliwy na dziedzińcu. Rev. G: drenaż RZ przesunięty o 1,8 m na północ, żeby korzenie żywopłotu i hortensji go nie zarosły; słupek SL2 z kablem 0,8 m na północ, przed żywopłot.", 322, y - 1.5, 1.4, 84, "S-OPISY") - 1
    leg = [((0, 120, 160), "sonda + strefa r = 4 m (bez fundamentów i drzew)"), ((0, 150, 180), "solanka, gł. 1,2–1,4 m"), ((60, 160, 60), "kanalizacja deszczowa, zbiornik ZD, drenaż RZ"),
           ((40, 70, 210), "woda z domu: linia do kranu ZO2, przyłącze"), ((90, 160, 230), "woda ze studni: zbiornik ZD i kran ZO3"), ((150, 90, 40), "kanalizacja do zbiornika szczelnego"),
           ((200, 30, 30), "kable w rurach osłonowych, słupki SL"), ((150, 150, 150), "położenia wg PW IS — do zmiany (rejestr WS)")]
    legend(sh, msp, 322, y - 1, leg, "LEGENDA")
    table(sh, 22, 148, [("Zasady", 208)], [
        ("Strefy sond: w promieniu 4 m tylko trawnik i nawierzchnie na nasypie bez ław; rury i kable ogrodowe płytko (do 0,8 m), ≥ 0,7 m od rur solanki lub z izolacją na skrzyżowaniu.",),
        ("Korytarz zachodni (x −2,10…−2,70) i południowy (y −20,0…−20,3): deszczówka i kable w jednym szerokim wykopie, skrzyżowania z solanką pod kątem prostym.",),
        ("Kolejność robót: sondy i rowy solanki → studnia → kanalizacja deszczowa i ZD → woda, rury osłonowe kabli → podmurówka oporowa → nasyp → rury nawadniania → taras i nawierzchnie → nasadzenia.",),
        ("Drzewa a rury: bez ekranów korzeniowych. Przy odległości 1,5–2,5 m od pnia rura deszczowa z PE zgrzewanego doczołowo (bez kielichów, przez które wrastają korzenie), dalej zwykła PVC.",),
        ("Zbiornik ZD: sprawdzić na wypór (woda gruntowa powyżej dna) — płyta kotwiąca i pasy wg producenta. Przy przykryciu rur < 0,8 m izolacja XPS 5 cm nad rurą.",),
        ("Studnia ST: " + ", ".join(f"{n} {fz(j, 1)} m (≥ {fz(d, 1)})" for n, d, j, _ in G.well_check()) + ". Miejsce i głębokość potwierdza hydrogeolog; wiercić przed zbiornikiem i szklarnią.",),
    ], h=1.4, title="ZASADY")
    path = src.OUT / "E6-03.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path


# ---------------------------------------------------------------- E6-05 nawadnianie
def sheet_05():
    MODE[0] = "pale"
    hs = NW_.build()
    doc, msp, sh = new_sheet("E6-05", f"Nawadnianie: 7 sekcji, {len(hs)} zraszaczy",
                             "3 sekcje trawnika, rabaty, rośliny sucholubne, drzewa z żywopłotem, uprawy jadalne • zraszacze tylko na krawędziach • woda nie trafia na taras, ściany ani do sąsiada")
    draw_base(msp, sh, textures=False)
    MODE[0] = "full"
    geo = sec_geoms()
    for k, g in geo.items():
        fill(msp, g, pale(SEC_RGB[k], 0.5))
    MODE[0] = "pale"
    draw_structures(msp, under=False)
    draw_fences(msp)
    MODE[0] = "full"
    for h in hs:
        g = NW_.sector(h, 30)
        L.pline(msp, list(g.exterior.coords)[:-1], "W_OGR_FAKT", close=True, true_color=tc(SEC_LINE[h["sec"]]), lineweight=9)
    for k in ("S3", "S4", "S5", "S6"):
        for Q in polys(geo[k]):
            r = Q.buffer(-200, join_style=2)
            guard = 0
            while not r.is_empty and guard < 6:
                for q in polys(r):
                    L.pline(msp, list(q.exterior.coords)[:-1], "W_OGR_FAKT", close=True, true_color=tc(SEC_LINE[k]), linetype="DASHED2", ltscale=S * 0.08, lineweight=13)
                r = r.buffer(-400, join_style=2)
                guard += 1
    for p in [p for _, p, _ in G.TREES] + G.CONIF:
        msp.add_circle(p, 600, dxfattribs={"layer": "W_OGR_FAKT", "true_color": tc(SEC_LINE["S5"]), "lineweight": 35})
        msp.add_circle(p, 110, dxfattribs={"layer": "W-OGR-MALA"})
    for k, paths in NW_.mains().items():
        for path in paths:
            L.pline(msp, path, "W_OGR_FAKT", true_color=tc(SEC_LINE[k]), lineweight=30)
    for nm, (_, g) in NW_.PASS_OK.items():                    # rury osłonowe pod dojściem i chodnikiem
        os_ = sorted({round(y / 400) for s, n, x, y, _ in NW_.przejscia() if n == nm})
        for o in os_:
            q = [(x, y) for s, n, x, y, _ in NW_.przejscia() if n == nm and round(y / 400) == o]
            b, y0, y1 = g.bounds, min(v[1] for v in q) - 90, max(v[1] for v in q) + 90
            L.pline(msp, [(b[0] - 150, y0), (b[2] + 150, y0), (b[2] + 150, y1), (b[0] - 150, y1)], "W_OGR_FAKT", close=True, true_color=tc((60, 60, 60)), lineweight=35)
    for h in hs:
        disc_fill(msp, h["xy"], 150, SEC_LINE[h["sec"]], raw=True)
        msp.add_circle(h["xy"], 150, dxfattribs={"layer": "W-OGR-NAWADN", "true_color": tc((0, 0, 0))})
    fill(msp, G.NAW_BOX, (0, 80, 160), raw=True)
    disc_fill(msp, G.ST, 250, (90, 160, 230), raw=True)
    P = make_placer(sh)
    for h in hs:
        P.add_obstacle(h["xy"][0] - 160, h["xy"][1] - 160, h["xy"][0] + 160, h["xy"][1] + 160)
    label(msp, P, [("NAW: 7 zaworów, filtry", 1.7, "OPIS-WB")], G.NAW, r=0.6 * S, prefer=[(1, 1), (1, 0)])
    label(msp, P, [("ST studnia", 1.7, "OPIS-WB")], G.ST, r=0.5 * S, prefer=[(1, -1), (1, 0)])
    label(msp, P, [("ZD + pompa DZ-P", 1.7, "OPIS-WB")], G.ZD_C, r=0.6 * S, prefer=[(1, -1), (-1, 0)])
    for k, xy in (("S1", (-2600, -6500)), ("S1", (4200, -22300)), ("S2", (13600, -22300)), ("S7", (16800, 1000)), ("S7", (19800, -9000)),
                  ("S3", (-3500, -27200)), ("S3", (G.xW(-6000) + 700, -6000)), ("S3", (10400, -30500)), ("S3", (G.xE(-14000) - 800, -14000)), ("S3", (16400, 6200)),
                  ("S3", (600, -12400)), ("S4", (-700, -30200)), ("S4", (8200, -30000)), ("S5", (4000, -31745)), ("S5", (-4700, -28500)), ("S6", (19300, -30900)), ("S6", (14000, -30700)), ("S6", (21700, -22000))):
        label(msp, P, [(k, 2.4, "OPIS-WB")], xy, r=0.1 * S, leader=False)
    for h in hs:
        a = math.radians(h["face"])
        c, s_ = round(math.cos(a)), round(math.sin(a))
        label(msp, P, [(h["id"], 1.25, "OPIS-W")], h["xy"], r=0.22 * S, prefer=[(-c, -s_), (c, s_)])
    north(msp, sh, 306, 572)
    secs, ev, w = NW_.sections(hs)
    y = table(sh, 322, 583, [("", 7), ("Co podlewa", 34), ("m³/h", 9), ("bar", 7), ("min", 8), ("Kiedy", 19)],
              [(r["sec"], f"{r['name']} — {r['kind']}, {r['area']}", fz(r["q"], 2), fz(r["need"], 1), fz(r["minutes"]), r["every"]) for r in secs], h=1.35, title="SEKCJE (szczyt lata)")
    y = table(sh, 322, y - 2, [("Trawnik", 36), ("mm/h", 12), ("CU", 12), ("DU", 12), ("min", 12)],
              [(r[0], fz(r[2], 1), f"{r[3] * 100:.0f} %", f"{r[4] * 100:.0f} %", fz(r[5], 1)) for r in ev], h=1.35, title="RÓWNOMIERNOŚĆ OPADU (symulacja co 0,2 m)")
    y = sh.para(f"CU ≥ 80 % i DU ≥ 70 % uchodzą za dobry wynik. Model: opad maleje liniowo od zraszacza do końca zasięgu, bez wiatru; po montażu sprawdzić kubeczkami. Najsłabsze miejsce ma co najmniej połowę średniej. Na nawierzchnie trafia {fz(w['hard'] / w['total'] * 100, 1)} % wody.",
                322, y - 1.2, 1.35, 84, "S-OPISY") - 1
    from collections import Counter
    cn = Counter((h["model"], h["arc"]) for h in hs)
    rr = lambda m, a: [h["R"] for h in hs if h["model"] == m and h["arc"] == a]
    rows = [(f"{m}, łuk {a}°", n, f"{fz(min(rr(m, a)), 1)}–{fz(max(rr(m, a)), 1)}" if min(rr(m, a)) != max(rr(m, a)) else fz(rr(m, a)[0], 1)) for (m, a), n in sorted(cn.items())]
    y = table(sh, 322, y - 1, [("Dysza (Hunter MP Rotator lub równoważna)", 52), ("szt.", 12), ("zasięg m", 20)], rows, h=1.35, title="ZRASZACZE WYNURZALNE 10 cm (2,8 bar)")
    d, days, mins = NW_.water_day(secs)
    rz = {r["sec"]: r["rozrzut"] for r in secs if r["rozrzut"] is not None}
    ro = {s: max(v.values()) - min(v.values()) for s, v in ((s, NW_.siec(s, hs, True)[0]) for s in rz)}
    st = {q: NW_.bilans_zrodla(secs, q) for q in (0.5, 1.0, NW_.WELL_Q)}
    qm = max(r["q"] for r in secs)
    y = table(sh, 322, y - 2, [("Wydajność studni", 26), ("najniżej w zbiorniku", 32), ("pompa studni na dobę", 26)],
              [(f"{fz(q, 1)} m³/h", f"{fz(v[0], 1)} m³", f"do {fz(v[2], 1)} h") for q, v in st.items()], h=1.35, title="ŹRÓDŁO WODY: 3 TYGODNIE SUSZY")
    for t in [f"Woda: w szczycie lata średnio {fz(d, 1)} m³ na dobę, najwięcej {fz(st[1.0][1], 1)} m³. Żadna sekcja nie bierze więcej niż {fz(qm, 2)} m³/h, a studnię założono na {fz(NW_.WELL_Q, 1)} m³/h. Dzięki zbiornikowi wystarczy nawet studnia 0,5 m³/h.",
              f"Zamknięte pętle trawnika idą krawędzią przez wszystkie zraszacze. Różnica ciśnienia w sekcji: " + ", ".join(f"{s} {fz(rz[s], 3)} bar" for s in rz) + " (rura zasilana z jednej strony: do " + fz(max(ro.values()), 2) + " bar). Do tego głowice z regulatorem 2,8 bar.",
              f"Pompa DZ-P: {fz(NW_.PUMP_Q, 1)} m³/h przy {fz(NW_.PUMP_H, 1)} bar lub więcej, elektroniczna kontrola przepływu, filtr dyskowy 120 mesh za pompą, sekcje pracują po kolei: jednego dnia S1 i S3, drugiego S2 i S7.",
              "Studnia zawiedzie: zbiornik ma wodę na ok. pół doby do doby. Potem wąż z kranu ZO2 do szyjki zbiornika, z wylotem nad wodą. Stałej rury z domu nie ma.",
              f"Godziny: start 3:30, ok. {fz(mins)} min na dobę — koniec przed świtem, trawa schnie rano.",
              "Czujnik GRUNT i prognoza deszczu wstrzymują S1–S5 i S7, sekcja S6 (szklarnia, skrzynie) pracuje zawsze; ilość wody zmienia się z pogodą (HA), nie na sztywno.",
              "Jesień: wyłączyć sezon, spuścić wodę w komorze NAW, przedmuchać pętle 2–3 bar, wyjąć filtry i pompę ze zbiornika; w zbiorniku zostawić 1/3 wody (wypór). Wiosna: czyszczenie zbiornika i filtrów, płukanie pętli, próba sekcji.",
              "Wszystkie zraszacze stoją na krawędzi trawnika, 6 cm od niej, co najmniej 1 m od siebie, równo z darnią — na środku trawnika nie ma żadnego.",
              "Rabaty i drzewa mają osobne sekcje: jedna linia dla wszystkich rabat dawałaby szałwii i preriowcowi 21 mm na tydzień zamiast 7–8, a drzewom i żywopłotowi za płytko i za krótko.",
              f"S4 bierze tylko {fz(next(r['q'] for r in secs if r['sec'] == 'S4'), 2)} m³/h — otwierać ją razem z S5. Dla S6 naczynie przeponowe 24 l przy pompie.",
              "Rabata przed kuchnią: zaworek ręczny na linii S3. Borówki: osobny zawór ręczny; woda ze studni bywa twarda, więc raz w roku sprawdzić pH. Donice: zasobnik wody, dolewanie z kranu ZO2."]:
        y = sh.para("• " + t, 322, y - 1.2, 1.4, 84, "S-OPISY")
    table(sh, 22, 148, [("Rury i zasady montażu", 208)], [
        ("Wszystkie sekcje zaczynają się w komorze NAW w żwirze przy szklarni. Pętle S1, S2, S3 i S7 z PE 32, S4–S6 z PE 25, gł. 0,30 m; zraszacze wprost na pętli, na przegubach. S3 i S5 mają po dwie pętle: zachodnią i wschodnią.",),
        ("Pod podjazdem, placem, tarasem i placem zabaw nie ma żadnej rury. Dwa przejścia pod dojściem do drzwi i jedno pod chodnikiem przy garażu: rury osłonowe Ø 110, po dwie rury sekcji w każdej, ułożone przed nawierzchnią. Rury co najmniej 0,5 m od pni.",),
        ("Dysze rotacyjne mają ten sam opad przy każdym łuku i zasięgu (ok. 10 mm/h przy rozstawie równym zasięgowi), więc w jednej sekcji mogą pracować różne łuki. Wolny opad wsiąka bez kałuż.",),
        ("Pasy przy garażu (2,4 m) i przy sypialni (2,2 m): dwa rzędy zraszaczy na mijankę co ok. 2,4 m, łuki od ściany i od chodnika — woda nie trafia na elewację, taras ani do sąsiada.",),
        ("S3 rabaty: 1,6 l/h co 40 cm, rzędy co 50 cm pod ściółką. S4 sucholubne: 1,0 l/h co 40 cm, po dwóch sezonach tylko w suszę. Lawenda przy podjeździe bez podlewania.",),
        ("S5: dwie linie 1,6 l/h wzdłuż żywopłotu i pętla 15 emiterów przy każdym drzewie; rzadko, a długo — korzenie idą w głąb. Po 3 latach pętle drzew można zamknąć, żywopłot zostaje. S6: skrzynie i truskawki 2,3 l/h co 33 cm, codziennie po 20 min.",),
    ], h=1.4, title="WYKONANIE")
    path = src.OUT / "E6-05.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path


# ---------------------------------------------------------------- E6-06 oświetlenie, gniazda, krany
def sheet_06():
    MODE[0] = "pale"
    n_ = len(O.PTS)
    doc, msp, sh = new_sheet("E6-06", "Oświetlenie, gniazda i krany",
                             f"{n_} {'oprawy' if n_ % 10 in (2, 3, 4) and n_ % 100 not in (12, 13, 14) else 'opraw'} i {len(O.LINES)} linii LED, 2700 K • świecą drzewa, dojścia i taras; rabaty bez opraw • 4 słupki, 2 krany, 5 gniazd na elewacji")
    draw_base(msp, sh, textures=False)
    draw_structures(msp, under=False)
    draw_fences(msp)
    draw_plants(msp)
    MODE[0] = "full"
    org, warm = (230, 120, 0), (255, 226, 150)
    for k, path in G.CABLES.items():
        L.pline(msp, path, "W_OGR_FAKT", linetype="DASHDOT", ltscale=S * 0.2, true_color=tc((215, 120, 120)), lineweight=18)
    # plamy światła (schemat)
    for l in O.PTS:
        if l["grp"] in ("OG1", "OG5", "OG6"):
            disc_fill(msp, l["xy"], 1100 if l["grp"] == "OG1" else 900, warm, raw=True)
        elif l["grp"] == "OG3":
            t = next(p for _, p, t in G.TREES if t == l["tree"])
            disc_fill(msp, t, {"B": 1500, "G": 800, "F": 800, "A": 800}[l["tree"][0]], warm, raw=True)
            msp.add_circle(t, 130, dxfattribs={"layer": "W-OGR-MALA"})
    for lid, segs, h, lmm, wm, d, c in O.LINES:
        for sg in segs:
            if lid == "LB":
                fill(msp, box(sg[0][0], 400, sg[-1][0], 2100), warm, raw=True)
            elif lid == "LW":
                fill(msp, box(sg[0][0], -4420, sg[-1][0], -2400), warm, raw=True)
            for a, b in zip(sg[:-1], sg[1:]):
                L.line(msp, a, b, "W_OGR_FAKT", true_color=tc(org), lineweight=70, linetype="Continuous")
                SEGS.append((a, b))
    SHOW = {"EL3": (G.STORE.bounds[2] - 150, G.Y_JS)}         # symbol obok gniazda GN-T (w rzeczywistości jedno nad drugim)
    for l in O.PTS:
        x, y = SHOW.get(l["id"], l["xy"])
        if l["grp"] == "OG1":
            disc_fill(msp, (x, y), 170, org, raw=True)
            msp.add_circle((x, y), 270, dxfattribs={"layer": "W-OGR-OSW"})
        elif l["grp"] in ("OG5", "OG6"):
            disc_fill(msp, (x, y), 130, org, raw=True)
            msp.add_circle((x, y), 210, dxfattribs={"layer": "W-OGR-OSW"})
        elif l["grp"] == "OG4":
            disc_fill(msp, (x, y), 110, org, raw=True)
        elif l["grp"] == "EL":
            fill(msp, box(x - 130, y - 200, x + 130, y), org, raw=True)
        elif l["grp"] == "ELW":
            fill(msp, box(x, y - 130, x + 200, y + 130), org, raw=True)
        else:
            disc_fill(msp, (x, y), 150, org, raw=True)
            a = math.radians(l["az"])
            q = (x + 650 * math.cos(a), y + 650 * math.sin(a))
            L.arrow(msp, (x, y), q, 200, "W-OGR-OSW")
            SEGS.append(((x, y), q))
    # gniazda, słupki, krany
    for k, xy, d in G.GN:
        fill(msp, box(xy[0] - 170, xy[1] - 170, xy[0] + 170, xy[1] + 170), (200, 30, 30), raw=True)
    for k, v in G.SLUPKI.items():
        x, y = v["xy"]
        msp.add_circle((x, y), 420, dxfattribs={"layer": "W-OGR-ELEKTR", "true_color": tc((200, 30, 30)), "lineweight": 50})
        disc_fill(msp, (x, y), 230, (200, 30, 30), raw=True)
        if v["tap"]:
            disc_fill(msp, (x + 330, y - 330), 190, (40, 70, 210), raw=True)
    w19 = (G.W19[0], G.W19[1] + 420)
    rob = next(p for i, p, _ in G.EPTS if i == "ROB")
    for xy in (w19, rob):
        fill(msp, box(xy[0] - 120, xy[1] - 120, xy[0] + 120, xy[1] + 120), (130, 20, 100), raw=True)
    klt = O.KLAWISZ["xy"]                                   # rev. I: klawisz scen KL-T (wejścia RG/IO1)
    fill(msp, box(klt[0] - 110, klt[1] - 110, klt[0] + 110, klt[1] + 110), (40, 40, 40), raw=True)
    fill(msp, Point(*O.CZUJKA["xy"]).buffer(110), (200, 30, 30), raw=True)      # rev. M: czujka światła wejścia
    for _i, _xy, _c, _w in O.REZERWA:                       # rev. L: tylko rura pod kabel
        msp.add_circle(_xy, 170, dxfattribs={"layer": "W-OGR-OSW", "linetype": "DASHED2", "ltscale": S * 0.1})
    P = make_placer(sh)
    for l in O.PTS:
        P.add_obstacle(l["xy"][0] - 150, l["xy"][1] - 150, l["xy"][0] + 150, l["xy"][1] + 150)
    for k, v in G.SLUPKI.items():
        x, y = v["xy"]
        P.add_obstacle(x - 430, y - 530, x + 530, y + 430)
    for k, v in G.SLUPKI.items():
        rows = [(k + " " + v["name"].split(" (")[0], 1.8, "OPIS-WB"), (v["sock"], 1.35, "OPIS-W")] + ([(f"kran {v['tap']}: {v['water']}", 1.35, "OPIS-W")] if v["tap"] else [])
        label(msp, P, rows, v["xy"], r=0.6 * S, color=1, prefer=[(1, 0), (1, 1), (1, -1), (-1, 0)])
    for k, xy, d in G.GN:
        label(msp, P, [(k, 1.6, "OPIS-WB")], xy, r=0.45 * S, color=1)
    label(msp, P, [("W19 pergola", 1.5, "OPIS-WB")], w19, r=0.4 * S, color=6)
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).resolve().parents[1] / "pt2"))
    import kamery                                           # rev. M (P-300): kamery i Wi-Fi na elewacji, położenia z bazy punktów domu
    pk, kam = kamery.dane()
    for k, pole in {**kam["pola"], "AP04": None}.items():      # CAM10 wisi na ścianie piętra, nad garażem
        xy = tuple(pk[k][2:4])
        fill(msp, box(xy[0] - 90, xy[1] - 90, xy[0] + 90, xy[1] + 90), (20, 90, 160), raw=True)
        for da in (-0.5, 0.5) if pole else ():
            a = math.radians(pole["os"] + da * pole["kat"])
            L.line(msp, xy, (xy[0] + 900 * math.cos(a), xy[1] + 900 * math.sin(a)), "W_OGR_FAKT", true_color=tc((20, 90, 160)), lineweight=18)
        label(msp, P, [(k, 1.5, "OPIS-WB")], xy, r=0.4 * S, color=5)
    label(msp, P, [("PIR09", 1.5, "OPIS-WB")], O.CZUJKA["xy"], r=0.4 * S, prefer=[(1, 1), (0, 1), (-1, 1)])
    label(msp, P, [("KL-T", 1.5, "OPIS-WB")], klt, r=0.4 * S, prefer=[(-1, 1), (-1, 0), (0, 1)])
    label(msp, P, [("stacja robota", 1.4, "OPIS-W")], rob, r=0.4 * S)
    for l in O.PTS:
        label(msp, P, [(l["id"], 1.35, "OPIS-WB")], SHOW.get(l["id"], l["xy"]), r=0.4 * S, color=30)
    for lid, segs, h, lmm, wm, d, c in O.LINES:
        a, b = segs[0][0], segs[0][1]
        label(msp, P, [(lid, 1.8, "OPIS-WB")], ((a[0] + b[0]) / 2, a[1]), r=0.3 * S, color=30, prefer=[(0, 1), (0, -1), (1, 1)])
    north(msp, sh, 306, 572)
    gp = O.group_power()
    cnt = lambda g: sum(l["grp"] == g for l in O.PTS)
    pw = O.power()
    ltab = [("LB", "LED nad bramą garażową: profil w nadprożu, 5,5 m", pw["LB"]), ("LW", "LED w podsufitce wnęki wejściowej, 5,3 m, muska lamele", pw["LW"]),
            ("OG1", f"{cnt('OG1')} niskie słupki h 0,60 przy dojściu, w paśmie śmiałka", pw["OG1"]), ("OG4", "1 punkt w płycie na końcu chodnika, przy tarasie", pw["OG4"]),
            ("OG6", f"{cnt('OG6')} grzybki h 0,50 w rabacie zach., między hortensjami", pw["OG6"]),
            ("EL", "2 małe kinkiety w dół: tarasik (EL1) i taras główny (EL3)", pw["EL"]), ("ELW", "2 małe kinkiety w dół na ścianie wsch. (EL4, EL5)", pw["ELW"]), ("PG1", "LED w belce pergoli od domu, 10 m", pw["PG1"]), ("PG3", "LED w belce pergoli od ogrodu, 10 m", pw["PG3"]), ("PG2", "2 reflektory na stół w belkach pergoli", pw["PG2"]),
            ("OG3", f"{cnt('OG3')} reflektorów drzew: 3 brzozy, 2 graby zach., 2 graby przy furtce, świdośliwa na dziedzińcu", pw["OG3"]),
            ("SZK", "zwykła oprawa IP65 230 V w szklarni", pw["SZK"]), ("rura", f"{len(O.REZERWA)} miejsc na późniejsze oprawy rabat (puste kółko)", 0)]
    y = table(sh, 322, 583, [("", 9), ("Oświetlenie (2700 K, włącz / wyłącz)", 63), ("W", 12)], [(a, b, fz(c)) for a, b, c in ltab], h=1.35, title="OPRAWY")
    ks = list(O.GROUPS)
    y = table(sh, 322, y - 2, [("Scena", 15.6)] + [(k, 5.7) for k in ks], [[n.split(" /")[0]] + ["wł." if d.get(k) else "–" for k in ks] for n, w, d in O.SCENES], h=1.2, title="SCENY")
    y = sh.para("DOJ = OG1 + OG6; DRO = brzozy, graby zach., OG4 i szklarnia; DRF = graby i świdośliwa od frontu. Noc: ciemno; LW i DOJ na ruch przy wejściu (PIR09), LB, LW i DOJ przy otwartej bramie. Gasną 3 min po ostatnim ruchu. "
                "Wyjścia RG/IO1: " + ", ".join(f"{k} {v[1]}" for k, v in O.WYJ.items()) + "; klawisz KL-T (Kolacja, Ogród, Przyjęcie, wyłącz) na wejściach DI11–DI14 tego samego modułu.", 322, y - 1.2, 1.3, 84, "S-OPISY") - 1
    y = table(sh, 322, y - 1, [("", 12), ("Położenie i rodzaj", 72)], [(k, d) for k, xy, d in G.GN], h=1.35, title="GNIAZDA NA ELEWACJI (tylko wskazane miejsca)")
    y = table(sh, 322, y - 2, [("", 9), ("Słupek h 0,60, RAL 7024, gniazda IP54 z klapką", 75)],
              [(k, f"{v['name']}: {v['sock']}" + (f"; kran {v['tap']} ({v['water']})" if v["tap"] else "; bez kranu")) for k, v in G.SLUPKI.items()], h=1.35, title="SŁUPKI Z GNIAZDAMI I KRANY")
    r = G.socket_reach()
    y = sh.para(f"Kosiarka na kablu 25 m sięga każdego miejsca trawnika (najdalej {fz(r[0])} m od gniazda).", 322, y - 1.2, 1.4, 84, "S-OPISY") - 1
    y = table(sh, 322, y - 1, [("Zasilanie W19: 3 fazy, puszka IP65 w belce przy domu", 84)], [
        (f"L1: silniki dachu (3 moduły); obok puszka LZ-PG: dwa zasilacze 24 V IP67 po {next(z['Pn'] for z in O.zasilacze() if z['zasilacz'] == 'LZ-PG1')} W (PG1, PG3) i zaciski 230 V dla PG2 i EL3; kabel YDY 7×1,5 z RG — klawisz KL-T i HA",),
        ("L2: rolety ZIP: zachód (przy jacuzzi) i dwa moduły od południa; moduł przy kanapie zostaje otwarty na ogród, kabel w rezerwie",),
        ("L3: promiennik 2 kW na belce między stołem a kanapą (x 5,70)",), ("1 głośnik w belce przy domu, skierowany na taras (kabel C230 do wzmacniacza w 1.14)",),
        ("wiatr lub deszcz: czujnik i sterownik producenta pergoli zwija rolety i ustawia lamele; dach, rolety i promiennik z pilota",)], h=1.35, title="PERGOLA")
    table(sh, 22, 148, [("Zasady", 208)], [
        ("Najjaśniejsze są pnie brzóz (300 lm), potem graby i świdośliwa (200 lm). Rabaty, trawnik, żywopłot i grab F3 zostają ciemne. Do miejsc na oprawy rabat (OG2, OG5) prowadzą puste rury z pilotem.",),
        ("Olśnienie: reflektory stoją w rabatach i świecą stromo w górę przez osłonę i kratkę; wiązka mija okna domu i sąsiadów oraz oczy siedzących o co najmniej 15° (wynik w opisie).",),
        (f"Równowaga: z salonu widać {len(O.ring()[0][1])} punktów światła, odstępy {min(O.ring()[0][2]):.0f}–{max(O.ring()[0][2]):.0f}° (największa przerwa celowo przy kompostowniku). Chodnik przy garażu dostaje z grzybków OG6 tylko światło orientacyjne (ok. 0,1 lx); jeśli będzie za ciemno, wystarczy dołożyć jedną oprawę nad oknem garażu.",),
        ("Bez ściemniania: każdą grupę włącza przekaźnik boneIO w RG. Kinkiety, słupki, grzybki, reflektory frontu i stołu oraz lampa szklarni to oprawy 230 V z zasilaczem w środku. Taśmy LED i reflektory drzew przy słupkach mają zasilacz 24 V obok, w dostępnym miejscu: garaż, komory SL2 i SL3, puszka przy W19. Obwody RG-Q12 i RG-Q42 z RCD 30 mA, w gruncie YKY w rurach DVK.",),
        ("Jacuzzi: osobne gniazdo 16 A w słupku SL3, 2,16 m od brzegu (poza strefą 1), RCD 30 mA. Spód belek pergoli na 2,55 m — oprawy i silniki powyżej strefy 1 (2,50 m); w module z jacuzzi tylko taśma 24 V.",),
        ("Kran ZO2 przy grillu z wodociągu, za podlicznikiem ogrodowym (także do jacuzzi), spuszczany na zimę przez SO. Kran ZO3 przy szklarni ze studni, tabliczka „woda nie do picia”. Trzeci kran, ZG-BR, jest w garażu.",),
    ], h=1.4, title="ZASADY")
    path = src.OUT / "E6-06.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path


def main():
    out = [sheet_01(), sheet_02(), sheet_03(), sheet_05(), sheet_06()]
    win = [list(L.Sheet.m(type("o", (), dict(X0=X0, Y0=Y0, S=S))(), 0, 0)), None]
    for p in out:
        print(p)
    print("okno:", [[X0, Y0], [X0 + 420 * S, Y0 + 594 * S]])


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
