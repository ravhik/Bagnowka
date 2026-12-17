# -*- coding: utf-8 -*-
"""E6 — arkusze A2 (pion) 1:100: E6-01 plan zagospodarowania, E6-02 plan nasadzeń, E6-03 sondy PC, nawadnianie, oświetlenie.
Wygląd realistyczny: wypełnienia w kolorach materiałów (warstwy W_OGR_* pomijane przez QA), obrysy na W-OGR-* (QA)."""
import math
import random

import ezdxf
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union

import e6 as G
import src
import wlib as L

S = 100.0
L.REV, L.DATE = "E6 rev. C", "2026-12-11"
L.STADIUM = "Stadium: KONCEPCJA • E6 ogród rev. C • 2026-12-11"
LAY = {  # nazwa: (ACI, linetype, lw)
    "W-OGR-BUD": (7, "Continuous", 50), "W-OGR-NAW": (8, "Continuous", 18), "W-OGR-MALA": (250, "Continuous", 25),
    "W-OGR-MEBLE": (8, "Continuous", 13), "W-OGR-OGRODZ": (250, "Continuous", 35), "W-OGR-WYM": (7, "Continuous", 13),
    "W-OGR-NUM": (7, "Continuous", 18), "W-OGR-OPIS": (7, "Continuous", 13), "W-OGR-SOL": (150, "Continuous", 50),
    "W-OGR-SOL-OLD": (8, "DASHED", 25), "W-OGR-DESZCZ": (94, "DASHED", 35), "W-OGR-WODA": (5, "DASHED2", 35),
    "W-OGR-NAWADN": (4, "Continuous", 25), "W-OGR-OSW": (30, "Continuous", 25), "W-OGR-ELEKTR": (1, "Continuous", 25),
    "W_OGR_WYP": (7, "Continuous", 0), "W_OGR_FAKT": (8, "Continuous", 9), "W_OGR_ROSL": (3, "Continuous", 13),
    "A_PODKLAD": (8, "Continuous", 13),
}
C = dict(lawn=(178, 206, 134), bed=(150, 126, 100), hedge=(84, 122, 66), drive=(150, 151, 154), path=(196, 196, 192),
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
    fill(msp, G.PLOT, C["lawn"])
    fill(msp, beds, C["bed"])
    fill(msp, hedges, C["hedge"], raw=hedge_full)
    if textures:
        for h in G.HEDGES.values():
            scallop(msp, h, G.HEDGE_W)
    surf = [(unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT), C["drive"], (300, 600, True)),
            (unary_union([G.FPATH, G.LAND, G.WPATH]).intersection(G.PLOT).difference(G.BLD), C["path"], (600, 600, False)),
            (G.TERR, C["terr"], (1200, 600, False)),
            (G.opaska(), C["gravel"], None),
            (G.VEG.difference(unary_union(G.RAISED + [G.GREENH])), C["gravel"], None),
            (G.PLAY, C["bark"], None)]
    for g, rgb, jt in surf:
        fill(msp, g, rgb)
        if textures and jt:
            joints(msp, g, jt[0], jt[1], 0, 0, jt[2])
        elif textures and rgb in (C["gravel"], C["bark"]):
            dots(msp, g, 9 if rgb == C["gravel"] else 7, 25, (150, 140, 120) if rgb == C["gravel"] else (120, 84, 52))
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
    for g in [unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT), unary_union([G.FPATH, G.LAND, G.WPATH]).difference(G.BLD),
              G.TERR]:
        ol(msp, g.difference(G.BLD).buffer(0), "W-OGR-NAW")
    ol(msp, G.PLAY, "W-OGR-NAW")
    ol(msp, G.VEG, "W-OGR-NAW")
    # budynek
    fill(msp, G.BLD, C["bld"])
    import ezdxf as _e
    k01 = _e.readfile(str(src.PODKLAD[0]))
    for e in k01.modelspace():
        if e.dxf.layer == "A_Sciany_PB" and e.dxftype() in ("LWPOLYLINE", "LINE"):
            pts = [(p[0], p[1]) for p in e.get_points()] if e.dxftype() == "LWPOLYLINE" else [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]
            L.pline(msp, pts, "A_PODKLAD", close=e.dxftype() == "LWPOLYLINE" and e.closed, true_color=_e.colors.rgb2int((150, 150, 150)))
    ol(msp, G.BLD, "W-OGR-BUD")
    for oid, a, b, kind in G.OPENINGS:
        g = LineString([a, b]).buffer(110, cap_style=2)
        fill(msp, g, (120, 170, 200))
    return hard, beds, hedges, lawn


def draw_structures(msp):
    # ZG — dach zielony, przegrody
    fill(msp, G.ZG, C["sedum"])
    ol(msp, G.ZG, "W-OGR-MALA")
    x0, y0, x1, y1 = G.ZG.bounds
    ln(msp, (x0, 3300), (x1, 3300), "W-OGR-MALA")
    dots(msp, G.ZG, 30, 40, (110, 140, 80), seed=7)
    ln(msp, (x0, 1800), (x1, 1800), "W-OGR-MALA")
    # miejsce postojowe dla gości — oznakowanie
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
    for r in G.RAISED:
        fill(msp, r, C["corten"])
        fill(msp, r.buffer(-60, join_style=2), C["soil"])
        ol(msp, r, "W-OGR-MALA")
        x0, y0, x1, y1 = r.buffer(-60, join_style=2).bounds
        for i in range(4):
            yy = y0 + (i + 0.5) * (y1 - y0) / 4
            for xx in (x0 + 280, x0 + 540, x0 + 800):
                disc_fill(msp, (xx, yy), 110, (120, 168, 90))
    # pergola
    ol(msp, G.PERGOLA, "W-OGR-MALA")
    x0, y0, x1, y1 = G.PERGOLA.bounds
    y = y0 + 220
    while y < y1 - 100:
        L.line(msp, (x0 + 60, y), (x1 - 60, y), "W_OGR_FAKT", true_color=ezdxf.colors.rgb2int(col((90, 90, 92))))
        y += 220
    for p in G.PERG_POSTS:
        fill(msp, box(p[0] - 75, p[1] - 75, p[0] + 75, p[1] + 75), (70, 70, 72))
    # jacuzzi dmuchane Ø 2,0
    tub = G.TUB
    fill(msp, tub, (232, 232, 228))
    inner = G.Point(*G.TUB_C).buffer(G.TUB_R - 200) if hasattr(G, "Point") else tub.buffer(-200)
    fill(msp, inner, C["water"])
    ol(msp, tub, "W-OGR-MALA")
    msp.add_circle(G.TUB_C, G.TUB_R - 200, dxfattribs={"layer": "W_OGR_FAKT"})
    # grill (blat wzdłuż zach. krawędzi, palniki)
    fill(msp, G.GRILL, (190, 192, 196))
    ol(msp, G.GRILL, "W-OGR-MALA")
    gx = (G.GRILL.bounds[0] + G.GRILL.bounds[2]) / 2
    for cy in (-15400, -16000):
        msp.add_circle((gx, cy), 200, dxfattribs={"layer": "W_OGR_FAKT"})
    L.pline(msp, list(G.GRILL_ST.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.15)
    # skrzynia-siedzisko na poduchy i pokrywę jacuzzi
    fill(msp, G.STORE, C["wood"])
    ol(msp, G.STORE, "W-OGR-MEBLE")
    # meble: stół 8 os., kanapa + fotele + stolik przy HS, krzesła i stoliki na tarasiku
    T = G.TABLE
    fill(msp, T, (150, 118, 84))
    ol(msp, T, "W-OGR-MEBLE")
    x0, y0, x1, y1 = T.bounds
    n = int((x1 - x0 - 100) // 650)
    for k in range(n):
        x = x0 + (x1 - x0 - n * 650 + 200) / 2 + k * 650
        for yy in (y1 + 50, y0 - 550):
            ol(msp, box(x, yy, x + 450, yy + 500), "W-OGR-MEBLE")
    for xx in (x0 - 550, x1 + 50):
        ol(msp, box(xx, (y0 + y1) / 2 - 225, xx + 500, (y0 + y1) / 2 + 225), "W-OGR-MEBLE")
    for b in [G.SOFA] + G.ARMCH:
        fill(msp, b, (190, 186, 176))
        ol(msp, b, "W-OGR-MEBLE")
    fill(msp, G.COFFEE, (150, 118, 84))
    ol(msp, G.COFFEE, "W-OGR-MEBLE")
    for ch, tc in G.BAND_SEATS:
        fill(msp, ch, (190, 186, 176))
        ol(msp, ch, "W-OGR-MEBLE")
        disc_fill(msp, tc, 250, (150, 118, 84))
        msp.add_circle(tc, 250, dxfattribs={"layer": "W-OGR-MEBLE"})
    for p in G.BIKES:
        ln(msp, (p[0], p[1] - 700), (p[0], p[1] + 700), "W-OGR-MEBLE")
    # plac zabaw
    for nm, g, z in G.EQUIP:
        x0, y0, x1, y1 = g.bounds
        if "huśt" in nm:
            ym = (y0 + y1) / 2
            ln(msp, (x0 + 150, ym), (x1 - 150, ym), "W-OGR-MALA", lineweight=50)
            for xx in (x0 + 150, x1 - 150):
                ln(msp, (xx, ym), (xx - 0, y0), "W-OGR-MALA")
                ln(msp, (xx, ym), (xx - 0, y1), "W-OGR-MALA")
            for xs in (x0 + 600, x0 + 1650):
                fill(msp, box(xs, ym - 200, xs + 450, ym + 200), (60, 60, 64))
        elif "wieża" in nm:
            fill(msp, g, C["wood"])
            fill(msp, g.buffer(-150, join_style=2), C["sand"])
            ol(msp, g, "W-OGR-MALA")
            ln(msp, (x0, y0), (x1, y1), "W-OGR-MALA")
            ln(msp, (x0, y1), (x1, y0), "W-OGR-MALA")
        else:
            fill(msp, g, (120, 150, 170))
            ol(msp, g, "W-OGR-MALA")
        L.pline(msp, list(z.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.25)
    # elementy podziemne (przerywane)
    for g in (G.CRATES, G.SZ_TANK):
        L.pline(msp, list(g.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.3)
    msp.add_circle(G.ZD_C, G.ZD_R, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.3})
    for c in (G.ZD_C, (18800, 3600)):
        msp.add_circle(c, 300, dxfattribs={"layer": "W-OGR-MALA"})
    for k, p in G.ZO.items():
        fill(msp, box(p[0] - 100, p[1] - 100, p[0] + 100, p[1] + 100), (60, 90, 170))
    fill(msp, box(G.NAW[0] - 300, G.NAW[1] - 200, G.NAW[0] + 300, G.NAW[1] + 200), (40, 40, 40))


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
    a = (G.WICKET[0], G.YN - 60)
    ln(msp, a, (G.WICKET[0] + 900 * math.cos(math.radians(-60)), G.YN - 60 + 900 * math.sin(math.radians(-60))), "W-OGR-OGRODZ")
    msp.add_arc((G.WICKET[0], G.YN - 60), 1000, -60, 0, dxfattribs={"layer": "W_OGR_FAKT"})
    fill(msp, box(G.WICKET[0] - 450, G.YN - 250, G.WICKET[0] - 150, G.YN + 50), (40, 40, 40))


def draw_plants(msp, codes_lbl=False):
    pts = G.plantings()
    for code, p, bed in pts:
        sp = G.PLANTS[code]
        rgb = sp[10]
        if code in ("D1", "D2"):
            r = sp[5] / 2 * 1000
            msp.add_circle(p, r, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col((70, 110, 60))), "lineweight": 25})
            for k in range(18):
                a = math.radians(k * 20)
                q = (p[0] + (r - 180) * math.cos(a), p[1] + (r - 180) * math.sin(a))
                msp.add_circle(q, 260, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col((90, 130, 70)))})
            for k in range(5):
                a = math.radians(k * 72 + 15)
                L.line(msp, p, (p[0] + r * 0.55 * math.cos(a), p[1] + r * 0.55 * math.sin(a)), "W_OGR_ROSL",
                       true_color=ezdxf.colors.rgb2int(col((120, 110, 90))))
            disc_fill(msp, p, 160, (240, 240, 236) if code == "D1" else (110, 90, 70))
            msp.add_circle(p, 160, dxfattribs={"layer": "W_OGR_ROSL"})
        else:
            r = min(sp[6], sp[5]) / 2 * 1000 * (0.95 if code != "K1" else 0.8)
            disc_fill(msp, p, r, rgb)
            msp.add_circle(p, r, dxfattribs={"layer": "W_OGR_ROSL", "true_color": ezdxf.colors.rgb2int(col(tuple(int(c * 0.7) for c in rgb)))})
            if code.startswith("T"):
                for k in range(3):
                    a = math.radians(k * 60)
                    L.line(msp, (p[0] - r * 0.7 * math.cos(a), p[1] - r * 0.7 * math.sin(a)), (p[0] + r * 0.7 * math.cos(a), p[1] + r * 0.7 * math.sin(a)),
                           "W_OGR_ROSL", true_color=ezdxf.colors.rgb2int(col(tuple(int(c * 0.6) for c in rgb))))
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


# ---------------------------------------------------------------- E6-01
def sheet_01():
    MODE[0] = "full"
    doc, msp, sh = new_sheet("E6-01", "Plan zagospodarowania ogrodu",
                             "Rev. C • strefy, nawierzchnie, mała architektura, rzędne • ±0,00 = 154,00 m n.p.m. • tarasy P153,98, ogród nawieziony P153,88–153,95 (bez stopni)")
    draw_base(msp, sh)
    draw_structures(msp)
    draw_fences(msp)
    draw_plants(msp)
    axes(msp, sh)
    P = make_placer(sh)
    # wymiary
    chain(msp, P, [G.NW[0], G.GATE[0], G.GATE[1], G.WICKET[0], G.WICKET[1], G.NE[0]], 900, "x")
    chain(msp, P, [G.YN, 380, -9870, -13790, -19400, -24250, G.SW[1]], 900, "y")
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
    y = legend(sh, msp, 322, y - 2, [(C["terr"], "taras: gres 2 cm 60 × 120 na wspornikach, P153,98 — w poziomie trawnika"),
                                     ((120, 120, 118), "podmurówka oporowa pod ogrodzeniem (ogród +0,4–0,6 m nad terenem sąsiadów)"),
                                     (C["drive"], "podjazd, plac gospodarczy: płyty betonowe 60 × 30 grafit"),
                                     (C["path"], "dojście, podest, chodnik przy garażu: płyty jasnoszare"),
                                     (C["gravel"], "żwir płukany 8–16 / grys (opaska) w obrzeżu stalowym"), (C["bark"], "kora placowa 30 cm (plac zabaw)"),
                                     (C["lawn"], "trawnik (robot koszący)"), (C["bed"], "rabata, ściółka z kory / grysu"),
                                     (C["corten"], "skrzynie warzywne (corten)"), (C["sedum"], "dach zielony ZG (sedum)"),
                                     (C["glass"], "szklarnia"), (C["wood"], "mała architektura: drewno")], "LEGENDA NAWIERZCHNI")
    # dół: bilans PBC
    rows, A, pbc, tot = G.pbc_balance()
    agg = {}
    for k, a, t in rows:
        key = "biologicznie czynna" if t == "tak" else k
        agg[key] = agg.get(key, 0) + a
    yb = table(sh, 22, 148, [("Pozycja", 128), ("m²", 16), ("%", 14)],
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
             "Taras na wspornikach (jak PB, detal P4), krawędź w poziomie trawnika (obrzeże stalowe); pod jacuzzi pole wzmocnione 2,2 × 2,2 (płyta 12 cm). Rewizje — klapy w płytach.",
             "Przed nasypem: sondy, rowy solanki, deszczówka, linia ogrodowa, kable i podmurówka (E6-03); potem nasyp warstwami 30 cm, tarasy, nasadzenia."]
    yy = yb - 3
    for t in notes:
        yy = sh.para("• " + t, 22, yy, 1.5, 205, "S-OPISY") - 0.6
    path = src.GEN / "out" / "E6-01.dxf"
    doc.saveas(str(path))
    return path


# ---------------------------------------------------------------- E6-02 nasadzenia
def sheet_02():
    MODE[0] = "pale"
    doc, msp, sh = new_sheet("E6-02", "Plan nasadzeń", "Drzewa, kolumny, krzewy, trawy i byliny • kody wg tabeli • rozstawy docelowe")
    draw_base(msp, sh, textures=False, hedge_full=True)
    draw_structures(msp)
    draw_fences(msp)
    MODE[0] = "full"
    for h in G.HEDGES.values():
        scallop(msp, h, G.HEDGE_W)
    pts = draw_plants(msp)
    MODE[0] = "pale"
    P = make_placer(sh)
    # etykiety grup: (kod, rabata) → środek ciężkości, liczba
    from collections import defaultdict
    grp = defaultdict(list)
    for code, p, bed in pts:
        if code in ("D1", "D2", "D3"):
            continue
        grp[(code, bed)].append(p)
    for code, p, tid in G.TREES:
        label(msp, P, [(f"{code} {tid}", 1.7, "OPIS-WB")], p, r=0.4 * S, prefer=[(1, 1), (-1, 1), (1, -1), (-1, -1)])
    for (code, bed), ps in sorted(grp.items()):
        cx, cy = sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)
        q = min(ps, key=lambda p: math.dist(p, (cx, cy)))
        label(msp, P, [(f"{code} ×{len(ps)}", 1.6, "OPIS-WB")], q, r=0.3 * S)
    for k, h in G.HEDGES.items():
        m = h.interpolate(0.5, normalized=True)
        n = round(h.length / 1000 * 3)
        label(msp, P, [(f"Z1 {h.length / 1000:.1f} mb = {n} szt.".replace(".", ","), 1.6, "OPIS-WB")], (m.x, m.y), r=0.4 * S)
    north(msp, sh, 306, 572)
    from collections import Counter
    cnt = Counter(c for c, p, b in pts)
    rows = []
    for code, sp in G.PLANTS.items():
        q = cnt.get(code, 0)
        rows.append((code, f"{sp[1]} ({sp[0]})", q, sp[3], f"{sp[4]:.1f} × {sp[5]:.1f}".replace(".", ",")))
    y = table(sh, 322, 583, [("Kod", 7), ("Gatunek", 41), ("szt.", 7), ("Sadzenie", 17), ("H × S", 12)], rows, h=1.4, title="ZESTAWIENIE ROŚLIN")
    notes = [f"Trawnik z rolki ok. {G.surfaces()[3].area / 1e6:.0f} m² (mieszanka sportowo-rekreacyjna) na 15 cm ziemi urodzajnej na nasypie; robot koszący (stacja przy chodniku zach.).",
             "Rabaty: 30 cm ziemi + kompost na nasypie; ściółka kora sosnowa 5–7 cm. Drzewa: dół 1,0 × 1,0 × 0,8 z ziemią urodzajną, palikowanie 3 paliki.",
             "Bariery korzeniowe 0,6 m (HDPE): graby G1, G2, G5 (przyłącze wody, linia ogrodowa, ZD), sosny przy zbiorniku szczelnym; malin 0,4 m (kontrola K12).",
             "Korony w obrysie działki: graby 1,1 m od granicy (szer. 2 m), brzozy 3,1 m od ogrodzenia płd. (szer. 5 m), sosny 0,65 m (szer. 1,3 m).",
             "Bez roślin silnie trujących (pies, dzieci): zamiast tui sosna kolumnowa; bez cisa, złotokapu, wawrzynka, konwalii, tojadu, naparstnicy, trzmieliny. "
             "Hortensje — tylko lekko szkodliwe po zjedzeniu (jak w modelu inwestora).",
             "Strefy sond r = 4 m (E6-03): wyłącznie trawnik i rośliny płytko korzeniące się, bez drzew."]
    yy = y - 3
    for t in notes:
        yy = sh.para("• " + t, 322, yy, 1.45, 84, "S-OPISY") - 0.6
    yb = table(sh, 22, 148, [("Kod", 8), ("Woda gruntowa 1,0–1,4 m", 46), ("Mróz (USDA, Białystok 6a)", 34), ("Uwagi", 112)],
               [(c, sp[7], sp[8], sp[9]) for c, sp in G.PLANTS.items()], h=1.35, title="ODPORNOŚĆ NA WODĘ GRUNTOWĄ I MRÓZ")
    path = src.GEN / "out" / "E6-02.dxf"
    doc.saveas(str(path))
    return path


# ---------------------------------------------------------------- E6-03 instalacje
SEC_RGB = {"S1": (196, 226, 170), "S2": (168, 214, 196), "S3": (214, 234, 160), "S4": (240, 212, 170), "S5": (236, 196, 196),
           "S6": (222, 204, 236), "S7": (250, 236, 160), "S8": (196, 212, 240)}


def sec_geoms():
    hard, beds, hedges, lawn = G.surfaces()
    bz = lambda *ks: unary_union([G.BEDS[k] for k in ks]).difference(G.BLD)
    return {"S1": lawn.intersection(box(-6000, -33000, 8750, -17500)), "S2": lawn.intersection(box(8750, -33000, 23000, -17500)),
            "S3": lawn.difference(box(-6000, -33000, 23000, -17500)), "S4": bz("RW"),
            "S5": bz("RS", "RE"), "S6": unary_union([bz("RF1", "RF2", "RISL", "RISL2"), G.HERBS]),
            "S8": unary_union(G.RAISED + [G.GREENH])}


def sheet_03():
    MODE[0] = "pale"
    doc, msp, sh = new_sheet("E6-03", "Sondy PC, nawadnianie 8 sekcji, oświetlenie ogrodu",
                             "Nowe położenie sond (kryteria PW IS S-01), trasy solanki, deszczówka, linia ogrodowa, sekcje NAW, oprawy 2700 K, punkty elektryczne (WE)")
    draw_base(msp, sh, textures=False)
    MODE[0] = "full"
    for k, g in sec_geoms().items():
        fill(msp, g, SEC_RGB[k])
    MODE[0] = "pale"
    draw_structures(msp)
    draw_fences(msp)
    MODE[0] = "full"
    # drzewa — pierścienie S7
    for code, p, tid in G.TREES:
        msp.add_circle(p, 900, dxfattribs={"layer": "W_OGR_FAKT", "true_color": ezdxf.colors.rgb2int((200, 160, 0)), "lineweight": 35})
        msp.add_circle(p, 160, dxfattribs={"layer": "W-OGR-MALA"})
    # sondy stare / nowe
    for k, xy in G.PROBES_OLD.items():
        msp.add_circle(xy, 4000, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.2})
        L.line(msp, (xy[0] - 350, xy[1] - 350), (xy[0] + 350, xy[1] + 350), "W_OGR_FAKT", lineweight=35)
        L.line(msp, (xy[0] - 350, xy[1] + 350), (xy[0] + 350, xy[1] - 350), "W_OGR_FAKT", lineweight=35)
    for k, xy in G.PROBES.items():
        msp.add_circle(xy, 4000, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.3, "lineweight": 35,
                                             "true_color": ezdxf.colors.rgb2int((0, 120, 160))})
        disc_fill(msp, xy, 300, (0, 120, 160), raw=True)
    tc = lambda rgb: ezdxf.colors.rgb2int(rgb)
    for path in G.BRINE_OLD:
        ol(msp, path, "W-OGR-SOL-OLD", close=False, ltscale=S * 0.3, true_color=tc((150, 150, 150)))
    for path in G.BRINE:
        ol(msp, path, "W-OGR-SOL", close=False, true_color=tc((0, 150, 180)), lineweight=50)
    for path in (G.RAIN_N, G.RAIN_S):
        ol(msp, path, "W-OGR-DESZCZ", close=False, ltscale=S * 0.3, true_color=tc((80, 170, 80)))
    for path in G.GARDEN_LINES:
        ol(msp, path, "W-OGR-WODA", close=False, ltscale=S * 0.3, true_color=tc((60, 90, 200)))
    ol(msp, [(G.WATER_X, G.YN), (G.WATER_X, -8900), (-340, -8900)], "W-OGR-WODA", close=False, ltscale=S * 0.3, true_color=tc((60, 90, 200)))
    # linia główna nawadniania (deszczówka) NAW → sekcje
    main = [[G.ZD_C, G.NAW], [G.NAW, (-2000, -23900), (16300, -23900), (16300, -26100), (20300, -26100), (20300, -3000)],
            [(16300, -26100), (16300, -29500), G.ZO["ZO4"]],
            [G.NAW, (-3450, -19900), (-3450, -13300), (-2900, -12500), (-2900, 1000)]]
    for path in main:
        ol(msp, path, "W-OGR-NAWADN", close=False, lineweight=35, true_color=ezdxf.colors.rgb2int((60, 160, 220)))
    fill(msp, box(G.NAW[0] - 350, G.NAW[1] - 250, G.NAW[0] + 350, G.NAW[1] + 250), (0, 80, 160), raw=True)
    L.line(msp, (G.NAW_OLD[0] - 350, G.NAW_OLD[1] - 350), (G.NAW_OLD[0] + 350, G.NAW_OLD[1] + 350), "W_OGR_FAKT", lineweight=35)
    L.line(msp, (G.NAW_OLD[0] - 350, G.NAW_OLD[1] + 350), (G.NAW_OLD[0] + 350, G.NAW_OLD[1] - 350), "W_OGR_FAKT", lineweight=35)
    # zmiany WS: stare położenia (szare, przerywane / krzyżyk)
    msp.add_circle(G.ZD_C_OLD, G.ZD_R, dxfattribs={"layer": "W_OGR_FAKT", "linetype": "DASHED", "ltscale": S * 0.2, "true_color": tc((150, 150, 150))})
    ol(msp, G.SEWER_OLD, "W-OGR-SOL-OLD", close=False, ltscale=S * 0.3, true_color=tc((150, 150, 150)))
    ol(msp, G.SEWER, "W-OGR-DESZCZ", close=False, ltscale=S * 0.3, true_color=tc((150, 90, 40)), lineweight=35)
    for k, xy in G.ZO_OLD.items():
        if math.dist(xy, G.ZO[k]) > 100:
            L.line(msp, (xy[0] - 250, xy[1] - 250), (xy[0] + 250, xy[1] + 250), "W_OGR_FAKT", lineweight=35)
            L.line(msp, (xy[0] - 250, xy[1] + 250), (xy[0] + 250, xy[1] - 250), "W_OGR_FAKT", lineweight=35)
    # oświetlenie
    org = ezdxf.colors.rgb2int((230, 120, 0))
    for l in G.LIGHTS:
        x, y = l["xy"]
        if l["grp"] == "OG1":
            disc_fill(msp, (x, y), 200, (230, 120, 0), raw=True)
            msp.add_circle((x, y), 320, dxfattribs={"layer": "W-OGR-OSW"})
        elif l["grp"] == "EL":
            msp.add_arc((x, y), 300, 0, 360, dxfattribs={"layer": "W-OGR-OSW"})
            disc_fill(msp, (x, y), 150, (230, 120, 0), raw=True)
        elif l["grp"] == "OG2":
            L.solid_tri(msp, (x, y + 300), (x - 260, y - 150), (x + 260, y - 150), "W-OGR-OSW", true_color=org)
        else:
            disc_fill(msp, (x, y), 220, (230, 120, 0), raw=True)
            a = math.radians(l["aim_az"])
            q = (x + 900 * math.cos(a), y + 900 * math.sin(a))
            L.arrow(msp, (x, y), q, 220, "W-OGR-OSW")
            SEGS.append(((x, y), q))
    for lid, segs, lmm in G.LED_LINES:
        for a, b in segs:
            L.line(msp, a, b, "W_OGR_FAKT", true_color=org, lineweight=50, linetype="DASHED2", ltscale=S * 0.15)
    # punkty elektryczne (WE)
    EPTS = G.EPTS
    for k, xy, d in EPTS:
        fill(msp, box(xy[0] - 160, xy[1] - 160, xy[0] + 160, xy[1] + 160), (200, 30, 30), raw=True)
    P = make_placer(sh)
    for k, xy in G.PROBES.items():
        label(msp, P, [(f"{k}", 1.8, "OPIS-WB"), (f"({xy[0] / 1000:.2f}; {xy[1] / 1000:.2f})".replace(".", ","), 1.5, "OPIS-W")], xy, r=0.5 * S,
              prefer=[(1, 1), (-1, 1)])
    for k, xy in G.PROBES_OLD.items():
        label(msp, P, [(f"{k} PW IS (do likwidacji)", 1.4, "OPIS-W")], xy, r=0.5 * S, prefer=[(1, -1), (-1, -1)], color=8)
    label(msp, P, [("NAW (nowe)", 1.6, "OPIS-WB")], G.NAW, r=0.5 * S)
    label(msp, P, [("NAW PW IS", 1.4, "OPIS-W")], G.NAW_OLD, r=0.5 * S, color=8)
    label(msp, P, [("ZD PW IS → przesunięty", 1.4, "OPIS-W")], G.ZD_C_OLD, r=0.5 * S, color=8)
    label(msp, P, [("ZD (nowy)", 1.5, "OPIS-WB")], G.ZD_C, r=0.4 * S)
    label(msp, P, [("kanalizacja do szamba — odsunięta od hortensji", 1.4, "OPIS-W")], (13300, 600), r=0.3 * S, prefer=[(1, 0), (1, -1)])
    label(msp, P, [("6 × PE100-RC 40 do kolektora SOL w 1.14", 1.5, "OPIS-W")], (G.COLL[0], -16000), r=0.3 * S, prefer=[(1, 0)])
    for k, g in sec_geoms().items():
        big = max(polys(g), key=lambda q: q.area)
        c = big.representative_point()
        label(msp, P, [(k, 2.2, "OPIS-B")], (c.x, c.y), r=0.2 * S, leader=False)
    label(msp, P, [("S7", 2.2, "OPIS-B")], (G.TREES[2][1][0], G.TREES[2][1][1] + 900), r=0.3 * S)
    for k, xy in G.ZO.items():
        label(msp, P, [(k, 1.5, "OPIS-WB")], xy, r=0.3 * S, color=5)
    for l in G.LIGHTS:
        label(msp, P, [(l["id"], 1.45, "OPIS-WB")], l["xy"], r=0.45 * S, color=30)
    for lid, segs, lmm in G.LED_LINES:
        a, b = segs[0]
        label(msp, P, [(lid, 1.45, "OPIS-WB")], ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), r=0.3 * S, color=30)
    for k, xy, d in EPTS:
        label(msp, P, [(k, 1.45, "OPIS-WB")], xy, r=0.4 * S, color=1)
    north(msp, sh, 306, 572)
    # tabele
    pr, pp = G.probe_check()
    crit = {}
    for k, nm, d, dmin, ok in pr:
        crit.setdefault(nm, []).append((d, dmin, ok))
    rows = [(nm, f"≥ {v[0][1]:.1f}".replace(".", ","), " / ".join(f"{d:.1f}".replace(".", ",") for d, _, _ in v), "OK" if all(o for _, _, o in v) else "NIE")
            for nm, v in crit.items()]
    rows += [("rozstaw " + k, "≥ 8,0", f"{d:.2f}".replace(".", ","), "OK" if ok else "NIE") for k, d, ok in pp]
    y = table(sh, 322, 583, [("Kryterium (SG1 / SG2 / SG3)", 40), ("wym. m", 11), ("jest m", 22), ("", 11)], rows, h=1.35,
              title="SONDY PC — KONTROLA S-01")
    o, n = G.trench_len(G.BRINE_OLD), G.trench_len(G.BRINE)
    y = sh.para(f"Rowy solanki: {o:.1f} m → {n:.1f} m (−{(1 - n / o) * 100:.0f} %). Przegląd siatki 0,25 m: najkrótsza trasa spełniająca "
                f"wszystkie kryteria = położenia SG1–SG3 z planu.".replace(".", ",", 2), 322, y - 1.5, 1.4, 84, "S-OPISY") - 1
    irr = G.irrigation()
    y = table(sh, 322, y - 1, [("Sekcja", 9), ("Zakres", 47), ("pow.", 13), ("m³/h", 15)],
              [(s, d, f"{a:.0f} {u}", f"{q:.2f}".replace(".", ",")) for s, d, a, u, q, ok in irr], h=1.35,
              title=f"NAWADNIANIE — 8 SEKCJI (pompa DZ-P {G.PUMP_M3H:.1f} m³/h)".replace(".", ","))
    from collections import Counter
    cnt = Counter(l["grp"] for l in G.LIGHTS)
    lrows = [("OG1", f"{cnt['OG1']} słupków h 0,6, 300 lm, ULOR 0 %", "Q42"), ("EL", f"{cnt['EL']} kinkietów, tylko w dół, 400 lm", "Q42"),
             ("OG2", f"{cnt['OG2']} reflektorów 200 lm (trawy, hortensje)", "Q12"),
             ("OG3", f"{cnt['OG3']} reflektorów drzew 500 lm, 24°, kratka", "Q12"), ("PG1", "LED w belkach pergoli 2 × 7,9 m, ściemnialny", "nowy"),
             ("GN-JAC", "gniazdo jacuzzi dmuchanego 16 A IP44, osobny obwód, RCD 30 mA typ A", "nowy")]
    y = table(sh, 322, y - 1, [("Grupa", 10), ("Oprawy / punkty (2700 K, IP65–67)", 60), ("Obwód", 14)], lrows, h=1.35, title="OŚWIETLENIE I ZASILANIE")
    leg = [((0, 120, 160), "sonda nowa + strefa r = 4 m (bez fundamentów, drzew, wykopów)"), ((150, 150, 150), "położenie wg PW IS — do zmiany (rejestr WS)"),
           ((0, 150, 180), "solanka 6 × PE100-RC 40, gł. 1,2–1,4 m"), ((80, 170, 80), "kanalizacja deszczowa (PW IS, bez zmian)"),
           ((60, 90, 200), "linia ogrodowa / przyłącze wody"), ((60, 160, 220), "linia główna nawadniania PE 32 (deszczówka)"),
           ((150, 90, 40), "kanalizacja do zbiornika szczelnego — nowa trasa (WS)"),
           ((230, 120, 0), "oprawy i linie LED 2700 K"), ((200, 30, 30), "punkt elektryczny (WE)")]
    y = legend(sh, msp, 322, y - 1, leg, "LEGENDA")
    yb = table(sh, 22, 148, [("Zasada", 208)], [
        ("Olśnienie: reflektory OG3 stoją po stronie domu i świecą od domu, elewacja 78°, wiązka 24° z kratką; kąt do oczu widzów (okna salonu, "
         "jadalni, kuchni, sypialni, okna sąsiadów na parterze i piętrze) ≥ wiązka/2 + 31° (kontrola automatyczna, wynik w opisie E6).",),
        ("Bez „czarnego lustra”: scena Ogród wieczór — OG3 (drzewa 5–20 lx pionowo) + OG2 (trawy) + PG1 10 %, gdy w salonie/jadalni działa scena Kolacja lub Film.",),
        ("Strefy sond: w promieniu 4 m tylko trawnik, nawierzchnie na nasypie bez ław i rury nawadniające (gł. 0,3 m) — bez fundamentów, drzew, słupów i wykopów w gruncie rodzimym.",),
        ("Kolejność robót: sondy i rowy solanki → kanalizacja deszczowa i ZD → linia ogrodowa, NAW, kable → podmurówka oporowa → nasyp → tarasy → nasadzenia.",),
    ], h=1.4, title="ZASADY")
    path = src.GEN / "out" / "E6-03.dxf"
    doc.saveas(str(path))
    return path


def main():
    out = [sheet_01(), sheet_02(), sheet_03()]
    win = [list(L.Sheet.m(type("o", (), dict(X0=X0, Y0=Y0, S=S))(), 0, 0)), None]
    for p in out:
        print(p)
    print("okno:", [[X0, Y0], [X0 + 420 * S, Y0 + 594 * S]])


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
