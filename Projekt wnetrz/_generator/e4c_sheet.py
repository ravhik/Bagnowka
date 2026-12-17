# -*- coding: utf-8 -*-
"""Arkusz E4-11 (A2 1:50): plan sufitu strefy dziennej z osiami wyznaczenia i łańcuchami wymiarowymi, przekrój A-A salonu
(analiza odbić w ekranie TV 98″), detale D1 (karnisz w maskownicy) 1:10 i D2 (zabudowa TV z LED) 1:25, tabele: oprawy, obliczenia, sceny,
koordynacja sufitu z innymi branżami."""
import math

from ezdxf import bbox
from shapely.geometry import LineString, box

import e0_plans as P
import e2c
import e2d
import e4c as D
import src
import wlib as L

S = 50.0
CLIP = (2000.0, -18150.0, 13950.0, -8450.0)
RESERVE = (2000.0, -18150.0, 8700.0, -14050.0)     # taras — miejsce na przekrój A-A
ORIGIN = (CLIP[0] - 25 * S, CLIP[3] - 383 * S)
LY = dict(opr="W-OSW-OPRAWY", led="W-OSW-LED", gk="W-OSW-GK", dev="W-OSW-INSTAL", ax="W-OSW-OSIE", dim="W-OSW-WYMIARY", old="W-OSW-REV2",
          sec="W-OSW-PRZEKROJ", tab="S-TABELA")


# ---------------------------------------------------------------- przycięcie podkładu
def _attrs(e, layer=None):
    a = {"layer": layer or e.dxf.layer}
    for k in ("color", "linetype", "lineweight", "true_color", "ltscale"):
        if e.dxf.hasattr(k):
            a[k] = e.dxf.get(k)
    return a


def _add_clipped(msp, geom, attrs):
    if geom.is_empty:
        return
    parts = getattr(geom, "geoms", [geom])
    for g in parts:
        if g.geom_type == "LineString" and len(g.coords) >= 2:
            pts = list(g.coords)
            if len(pts) == 2:
                msp.add_line(pts[0], pts[1], dxfattribs=attrs)
            else:
                msp.add_lwpolyline(pts, dxfattribs=attrs)
        elif g.geom_type in ("MultiLineString", "GeometryCollection"):
            _add_clipped(msp, g, attrs)


def clip(msp, R):
    rb = box(*R)
    for e in list(msp):
        t = e.dxftype()
        if t in ("TEXT", "MTEXT"):
            p = e.dxf.insert
            if not (R[0] <= p.x <= R[2] and R[1] <= p.y <= R[3]):
                msp.delete_entity(e)
            continue
        b = bbox.extents([e])
        if not b.has_data:
            continue
        eb = box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
        if rb.contains(eb):
            continue
        if not rb.intersects(eb):
            msp.delete_entity(e)
            continue
        layer = e.dxf.layer
        subs = list(e.virtual_entities()) if t in ("INSERT", "LWPOLYLINE", "POLYLINE") else [e]
        for v in subs:
            vt = v.dxftype()
            a = _attrs(v, layer if (t == "INSERT" and v.dxf.layer == "0") or t != "INSERT" else v.dxf.layer)
            if vt == "LINE":
                g = LineString([(v.dxf.start.x, v.dxf.start.y), (v.dxf.end.x, v.dxf.end.y)])
            elif vt in ("ARC", "CIRCLE"):
                pts = [(p.x, p.y) for p in v.flattening(5.0)]
                g = LineString(pts) if len(pts) > 1 else None
            elif vt == "LWPOLYLINE":
                pts = [(p[0], p[1]) for p in v.get_points()]
                g = LineString(pts + ([pts[0]] if v.closed else [])) if len(pts) > 1 else None
            else:
                g = None
            if g is not None:
                _add_clipped(msp, g.intersection(rb), a)
        msp.delete_entity(e)
    rv = box(*RESERVE)
    for e in list(msp):
        b = bbox.extents([e])
        if b.has_data and rv.contains(box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)):
            msp.delete_entity(e)


# ---------------------------------------------------------------- symbole
def sym_dl(msp, x, y, beam, lay):
    msp.add_circle((x, y), 95, dxfattribs={"layer": lay})
    L.line(msp, (x - 140, y), (x + 140, y), lay)
    L.line(msp, (x, y - 140), (x, y + 140), lay)
    if beam <= 40:
        msp.add_circle((x, y), 45, dxfattribs={"layer": lay})


def sym_sp(msp, x, y, aim, lay):
    msp.add_circle((x, y), 95, dxfattribs={"layer": lay})
    L.line(msp, (x - 67, y - 67), (x + 67, y + 67), lay)
    L.line(msp, (x - 67, y + 67), (x + 67, y - 67), lay)
    dx, dy = aim[0] - x, aim[1] - y
    n = math.hypot(dx, dy) or 1
    L.arrow(msp, (x + dx / n * 100, y + dy / n * 100), (x + dx / n * 260, y + dy / n * 260), 70, lay)


def sym_pen(msp, a, b, lay):
    e = L.line(msp, a, b, lay)
    e.dxf.lineweight = 70
    ux, uy = (b[0] - a[0]), (b[1] - a[1])
    n = math.hypot(ux, uy)
    px, py = -uy / n * 70, ux / n * 70
    for p in (a, b):
        L.line(msp, (p[0] - px, p[1] - py), (p[0] + px, p[1] + py), lay)
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    msp.add_circle(c, 60, dxfattribs={"layer": lay})


def sym_led(msp, a, b, lay):
    e = L.line(msp, a, b, lay)
    e.dxf.lineweight = 50
    e.dxf.linetype, e.dxf.ltscale = "DASHED2", S * 0.5


def sym_dev(msp, kind, x, y, lay):
    if kind in ("nawiew", "wywiew"):
        L.rect(msp, x - 110, y - 110, x + 110, y + 110, lay)
        L.line(msp, (x - 110, y - 110), (x + 110, y + 110), lay)
        L.line(msp, (x - 110, y + 110), (x + 110, y - 110), lay)
    elif kind == "głośnik":
        msp.add_circle((x, y), 100, dxfattribs={"layer": lay})
        msp.add_circle((x, y), 45, dxfattribs={"layer": lay})
    elif kind.startswith("czujka") or kind.startswith("czujnik"):
        L.pline(msp, [(x - 75, y - 60), (x + 75, y - 60), (x, y + 70)], lay, close=True)
    else:
        L.rect(msp, x - 75, y - 75, x + 75, y + 75, lay)


# ---------------------------------------------------------------- wymiary
def dim_chain(msp, axis, fixed, vals, side=1, lay=LY["dim"], h=1.5):
    vals = sorted(set(round(v) for v in vals))
    ents = []
    if axis == "x":
        ents.append(L.line(msp, (vals[0] - 150, fixed), (vals[-1] + 150, fixed), lay))
        for v in vals:
            ents.append(L.line(msp, (v - 55, fixed - 55), (v + 55, fixed + 55), lay))
            ents.append(L.line(msp, (v, fixed - 120), (v, fixed + 120), lay))
        for a, b in zip(vals[:-1], vals[1:]):
            L.text(msp, f"{(b - a) / 10:.0f}", ((a + b) / 2, fixed + side * 55 + (0 if side > 0 else -h * S * 1.2)), h * S, lay, "OPIS", "BOTTOM_CENTER")
    else:
        ents.append(L.line(msp, (fixed, vals[0] - 150), (fixed, vals[-1] + 150), lay))
        for v in vals:
            ents.append(L.line(msp, (fixed - 55, v - 55), (fixed + 55, v + 55), lay))
            ents.append(L.line(msp, (fixed - 120, v), (fixed + 120, v), lay))
        for a, b in zip(vals[:-1], vals[1:]):
            L.text(msp, f"{(b - a) / 10:.0f}", (fixed - side * 55, (a + b) / 2), h * S, lay, "OPIS", "BOTTOM_CENTER", rot=90)
    return ents


# ---------------------------------------------------------------- tabela
def table(sh, x0, y0, cols, rows, h=1.6, pad=0.8, lead=1.3, head=True):
    """cols: [(tytuł, szer. mm)], rows: [[tekst]] — zwraca dolną krawędź (mm papieru)."""
    W = sum(c[1] for c in cols)
    y = y0
    allrows = ([[c[0] for c in cols]] if head else []) + rows
    for ri, r in enumerate(allrows):
        cells = [L.wrap(str(s), h, w - 2 * pad, "OPIS-B" if (head and ri == 0) else "OPIS") or [""] for s, (_, w) in zip(r, cols)]
        n = max(len(c) for c in cells)
        rh = 2 * pad + n * h * lead
        x = x0
        for c, (_, w) in zip(cells, cols):
            for i, s in enumerate(c):
                if s:
                    sh.t(s, x + pad, y - pad - h - i * h * lead, h, "S-OPISY", "OPIS-B" if (head and ri == 0) else "OPIS")
            x += w
        sh.ln((x0, y), (x0 + W, y), LY["tab"])
        y -= rh
    sh.ln((x0, y), (x0 + W, y), LY["tab"])
    x = x0
    for _, w in cols:
        sh.ln((x, y0), (x, y), LY["tab"])
        x += w
    sh.ln((x, y0), (x, y), LY["tab"])
    return y


# ---------------------------------------------------------------- przekrój A-A i detal
def section(sh, msp, px, py):
    """Przekrój A-A wzdłuż osi TV (y −15,06), widok na płn.; lokalne x od lica ściany zach. (9,28), z od posadzki. Skala 1:50."""
    ox, oy = sh.m(px, py)
    T = lambda x, z: (ox + x, oy + z)
    lay = LY["sec"]
    ln = lambda a, b, **k: L.line(msp, T(*a), T(*b), lay, **k)
    pl = lambda pts, close=False: L.pline(msp, [T(*p) for p in pts], lay, close=close)
    sx = 13460 - 9280                                                                             # lico ściany wsch. (TV)
    s0, s1 = D.SCREEN[2], D.SCREEN[3]
    ents = []
    ents.append(pl([(-250, 0), (sx + 320, 0)]))
    ents.append(pl([(-250, 2800), (sx + 320, 2800)]))
    ents.append(pl([(-250, 3020), (sx + 320, 3020)]))
    ents.append(pl([(-250, -60), (0, -60), (0, 2800), (-250, 2800)], True))
    ents.append(pl([(sx, -60), (sx + 320, -60), (sx + 320, 2800), (sx, 2800)], True))
    ents.append(pl([(100, 0), (100, 820), (350, 820), (350, 440), (1150, 440), (1150, 120), (100, 120)]))   # sofa
    ents.append(pl([(1620, 360), (2320, 360), (2320, 400), (1620, 400)], True))                 # stolik
    ents.append(ln((1680, 0), (1680, 360)))
    ents.append(ln((2260, 0), (2260, 360)))
    ents.append(pl([(sx - 465, 150), (sx - 105, 150), (sx - 105, 450), (sx - 465, 450)], True))  # szafka RTV na nóżkach
    ents.append(pl([(sx - 80, 550), (sx, 550), (sx, 2200), (sx - 80, 2200)], True))              # zabudowa Ś8
    e = ln((sx - 110, s0), (sx - 110, s1))
    e.dxf.lineweight = 70                                                                         # ekran 98″
    ents.append(e)
    ents.append(pl([(1920, 2800), (2020, 2800), (2020, 2740), (1920, 2740)], True))             # S1a
    ents.append(ln((1970, 2740), (1970 - 2340 * math.tan(math.radians(12)), 400)))
    ents.append(ln((1970, 2740), (1970 + 2340 * math.tan(math.radians(12)), 400)))
    ents.append(pl([(2954, 2800), (3086, 2800), (3086, 2770), (2954, 2770)], True))             # nawiew
    for z0, z1 in ((2200, 2780), (550, 455)):                                                     # S4: LED góra / dół
        ents.append(ln((sx - 40, z0), (sx - 5, z1)))
    ex, ez = 650, 1100
    msp.add_circle(T(ex, ez), 45, dxfattribs={"layer": lay})                                     # oko
    xs = sx - 110
    zt = s1 + (s1 - ez) / (xs - ex) * xs
    zb = s0 - (ez - s0) / (xs - ex) * xs
    for zz, zw in ((s1, zt), (s0, zb)):
        ents.append(ln((ex, ez), (xs, zz)))
        e = ln((xs, zz), (0, zw))
        e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        e.dxf.color = 1
        ents.append(e)
    e = ln((0, max(zb, 0)), (0, min(zt, 2800)))
    e.dxf.lineweight = 100
    e.dxf.color = 1
    ents.append(e)
    for e in ents:
        P.reg_entity(e)
    sh.t("A-A  Przekrój przez salon w osi TV, widok na płn.  1:50", px, py + 3200 / S, 2.0, "S-OPISY", "OPIS-B")
    notes = [("ekran 98″: 0,55–1,77", sx + 380, 1100), ("oko widza 1,10", 700, 1250), ("S1a 24°", 2100, 2480), ("nawiew N-1.09", 3150, 2480),
             ("strop +2,80 (nadciąg Poz-0.1 nad stropem)", 250, 2880), ("Ś8 + S4", sx - 820, 2300)]
    for s, x, z in notes:
        sh.t(s, px + x / S, py + z / S, 1.4, "S-OPISY")
    rf = D.tv_reflection()[0]
    sh.t(f"ściana zach. widoczna w ekranie z sofy: {rf[1] / 1000:.2f}–{rf[2] / 1000:.2f} m; zasłona płd. także".replace(".", ","), px - 2, py - 7, 1.5, "S-OPISY", "OPIS-B")
    sh.t("→ w scenie Film ściana zach. bez światła, karnisz S3 wyłączony; świeci tylko S4 za ekranem (poza odbiciem)", px - 2, py - 10.5, 1.5, "S-OPISY")


def _marks(sh, msp, T, marks, lay):
    for t, x, z in marks:
        cx, cy = T(x, z)
        P.reg_entity(msp.add_circle((cx, cy), 85, dxfattribs={"layer": lay}))
        L.text(msp, t, (cx, cy), 1.3 * S, "S-OPISY", "OPIS-B", "MIDDLE_CENTER")


def detail(sh, msp, px, py):
    """D1 — karnisz w maskownicy przykręconej do stropu (bez sufitu podwieszanego), 1:10 (geometria ×5 względem modelu 1:50).
    Lokalne: x od lica ściany, z od posadzki (widok od 2,25 m)."""
    k = 5.0
    ox, oy = sh.m(px, py)
    T = lambda x, z: (ox + x * k, oy + (z - 2250) * k)
    lay = LY["sec"]
    pl = lambda pts, close=False: P.reg_entity(L.pline(msp, [T(*p) for p in pts], lay, close=close))
    ln = lambda a, b, **kw: P.reg_entity(L.line(msp, T(*a), T(*b), lay, **kw))
    zw = 2300
    pl([(-120, 3060), (-120, zw), (0, zw), (0, 2800)])                       # ściana / nadproże
    pl([(0, 2800), (430, 2800)])
    pl([(-120, 3020), (430, 3020)])
    for i in range(0, 560, 60):                                               # kreskowanie stropu
        x0 = -120 + i
        ln((x0, 2800), (min(x0 + 220, 430), 2800 + min(220, 430 - x0)))
    for z in range(int(zw), 2800, 70):                                        # kreskowanie ściany
        ln((-120, z), (0, min(z + 120, 2800)))
    slot = 150
    pl([(slot, 2800), (slot, 2650), (slot + 150, 2650), (slot + 150, 2800)])
    pl([(slot + 12, 2800), (slot + 12, 2662), (slot + 150, 2662)])
    pl([(slot - 22, 2780), (slot, 2780), (slot, 2742), (slot - 22, 2742)], True)          # profil LED
    pl([(45, 2800), (105, 2800), (105, 2770), (45, 2770)], True)                         # szyna
    for z0 in range(2770, 2250, -60):                                                    # zasłona (fala)
        pl([(75, z0), (90, z0 - 15), (75, z0 - 30), (60, z0 - 45), (75, z0 - 60)])
    ln((-80, zw), (-80, 2250))                                                           # rama okna
    ln((-40, zw), (-40, 2250))
    for z in (2560, 2420):
        ln((slot - 22, 2761), (95, z), linetype="DASHED", ltscale=S * 0.15)
    _marks(sh, msp, T, [("1", 25, 2730), ("2", slot + 50, 2725), ("3", slot + 75, 2590), ("4", 125, 2330)], lay)
    zdim = 3110
    xs = [0, slot, slot + 150]
    for a, b in zip(xs[:-1], xs[1:]):
        P.reg_entity(L.line(msp, T(a, zdim), T(b, zdim), LY["dim"]))
        sh.t(f"{(b - a) / 10:.0f}", px + (a + b) / 2 * k / S, py + (zdim - 2250) * k / S + 0.6, 1.4, LY["dim"], "OPIS", "BOTTOM_CENTER")
    for v in xs:
        P.reg_entity(L.line(msp, T(v - 20, zdim - 20), T(v + 20, zdim + 20), LY["dim"]))
    P.reg_entity(L.line(msp, T(slot + 230, 2650), T(slot + 230, 2800), LY["dim"]))
    for v in (2650, 2800):
        P.reg_entity(L.line(msp, T(slot + 210, v - 20), T(slot + 250, v + 20), LY["dim"]))
    sh.t("15", px + (slot + 230) * k / S - 0.7, py + (2725 - 2250) * k / S, 1.4, LY["dim"], "OPIS", "BOTTOM_CENTER", rot=90)
    sh.t("+2,80", px + 440 * k / S, py + (2800 - 2250) * k / S - 0.7, 1.4, "S-OPISY")
    sh.t("+2,65", px + (slot + 260) * k / S, py + (2650 - 2250) * k / S - 0.7, 1.4, "S-OPISY")
    sh.t("D1  Karnisz w maskownicy z LED (S3, J3, SM4, G3)  1:10", px - 120 * k / S, py + (3110 - 2250) * k / S + 5, 1.8, "S-OPISY", "OPIS-B")
    lines = ["1  szyna Wave z napędem, kotwiona w stropie (bez sufitu podwieszanego)",
             "2  profil LED kątowy, opal, 10 W/m — oświetla zasłonę od góry",
             "3  maskownica 15 × 15 cm: GK 2 × 12,5 lub MDF lakier. na profilu do stropu,",
             "    tylko nad oknem (od ściany do ściany), malowana jak sufit; zasilacz w LZ",
             "4  zasłona Wave od sufitu do posadzki (zakrywa nadproże +2,30 i okno)"]
    y = py - 8
    for s_ in lines:
        sh.t(s_, px - 120 * k / S, y, 1.4, "S-OPISY")
        y -= 2.6
    return y


def detail_tv(sh, msp, px, py):
    """D2 — płytka zabudowa ściany TV Ś8 z dwiema liniami LED (S4), przekrój pionowy prostopadły do ściany, 1:25 (×2 względem 1:50).
    Lokalne: x od lica ściany wsch. w głąb salonu (rysowane w lewo), z od posadzki."""
    k = 2.0
    ox, oy = sh.m(px, py)
    T = lambda x, z: (ox - x * k, oy + z * k)
    lay = LY["sec"]
    pl = lambda pts, close=False: P.reg_entity(L.pline(msp, [T(*p) for p in pts], lay, close=close))
    ln = lambda a, b, **kw: P.reg_entity(L.line(msp, T(*a), T(*b), lay, **kw))
    pl([(-200, -60), (0, -60), (0, 2800), (-200, 2800)])                       # ściana wsch. (rzut przekroju)
    for z in range(0, 2800, 160):
        ln((-200, z), (0, min(z + 200, 2800)))
    pl([(-200, 2800), (900, 2800)])
    pl([(-200, 3020), (900, 3020)])
    pl([(0, 0), (900, 0)])
    pl([(0, 550), (80, 550), (80, 2200), (0, 2200)], True)                    # zabudowa Ś8 8 cm
    pl([(15, 2160), (60, 2160), (60, 2200)])                                   # wnęka LED górna
    pl([(15, 590), (60, 590), (60, 550)])                                      # wnęka LED dolna
    pl([(105, 150), (465, 150), (465, 450), (105, 450)], True)                 # szafka RTV na nóżkach
    ln((140, 0), (140, 150))
    ln((430, 0), (430, 150))
    pl([(85, 550), (115, 550), (115, 1770), (85, 1770)], True)                 # TV 98″ na wieszaku płaskim
    for z1, x1 in ((2780, 5), (2780, 160)):                                    # światło górne na ścianę i sufit
        ln((38, 2200), (x1, z1), linetype="DASHED", ltscale=S * 0.15)
    for z1, x1 in ((455, 110), (455, 300)):                                    # światło dolne na blat szafki
        ln((38, 550), (x1, z1), linetype="DASHED", ltscale=S * 0.15)
    _marks(sh, msp, T, [("1", 40, 1400), ("2", 300, 2350), ("3", 250, 660), ("4", 300, 1200), ("5", 300, 300)], lay)
    for zz, s_ in ((2200, "+2,20"), (550, "+0,55"), (450, "+0,45"), (1770, "+1,77")):
        sh.t(s_, px - 640 * k / S, py + zz * k / S - 0.6, 1.4, "S-OPISY")
    sh.t("D2  Zabudowa TV Ś8 z LED (S4)  1:25", px - 900 * k / S, py + 3020 * k / S + 4, 1.8, "S-OPISY", "OPIS-B")
    lines = ["1  płyta drewnopodobna / GK lakier. 8 cm na ruszcie, szer. 2,45 = szafka RTV",
             "2  wnęka LED górna (opal, 300 lm/m) — światło na ścianę do sufitu",
             "3  wnęka LED dolna (300 lm/m) — poświata nad szafką; w scenie Film 10 %, 6500 K",
             "4  TV 98″ na wieszaku płaskim we wnęce zabudowy, środek ekranu +1,16",
             "5  szafka RTV na nóżkach; zasilacz 24 V na wentylowanej półce, przepust w zabudowie"]
    y = py - 6
    for s_ in lines:
        sh.t(s_, px - 900 * k / S, y, 1.4, "S-OPISY")
        y -= 2.6
    return y


# ---------------------------------------------------------------- arkusz
def build():
    P.LATER.clear()
    L.REV, L.STADIUM = "E4-B", "Stadium: KONCEPCJA • E4 rev. B1 — oświetlenie strefy dziennej (uwagi inwestora: bez sufitów podwieszanych) • 2026-12-10"
    doc, msp = e2c.load(0)
    e2d.apply(0, doc, msp)
    import e5
    e5.apply_e5(msp)
    clip(msp, CLIP)
    polys = src.room_polys(0)
    keep = polys["1.08"].union(polys["1.09"]).union(polys["1.10"]).union(polys["1.11"]).buffer(250)
    from shapely.geometry import Point as _Pt
    for e in list(msp):
        if not e.dxf.layer.startswith("W_") or e.dxf.layer == "W_Numer_pomieszczenia" and e.dxftype() == "LWPOLYLINE":
            continue
        b = bbox.extents([e])
        if b.has_data and not keep.contains(_Pt((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2)):
            msp.delete_entity(e)
    for t in [e for e in msp.query("TEXT") if e.dxf.layer == "W_Numer_pomieszczenia" and e.dxf.text.strip() == "1.09"]:
        ip = t.dxf.align_point if t.dxf.halign or t.dxf.valign else t.dxf.insert
        dx, dy = 10950 - ip.x, -13880 - ip.y                     # numer 1.09 poza oprawą S2a
        for e in list(msp.query("LWPOLYLINE")):
            if e.dxf.layer == "W_Numer_pomieszczenia":
                bb = bbox.extents([e])
                if bb.extmin.x <= ip.x <= bb.extmax.x and bb.extmin.y <= ip.y <= bb.extmax.y:
                    e.translate(dx, dy, 0)
        t.translate(dx, dy, 0)
    for e in list(msp):     # ramki numerów pomieszczeń bez numeru
        if e.dxf.layer == "W_Numer_pomieszczenia" and e.dxftype() == "LWPOLYLINE":
            b = bbox.extents([e])
            if not keep.contains(_Pt((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2)):
                msp.delete_entity(e)
    for lay in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy", "W_Numer_wyposazenia"):
        if lay in doc.layers:
            doc.layers.get(lay).rgb = (190, 190, 190)
    for nm, (col, lw) in {LY["opr"]: (1, 25), LY["led"]: (1, 50), LY["gk"]: (8, 13), LY["dev"]: (5, 18), LY["ax"]: (9, 9), LY["dim"]: (7, 13),
                          LY["old"]: (9, 9), LY["sec"]: (7, 18), LY["tab"]: (7, 13)}.items():
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    sh = L.Sheet(msp, "A2", S, ORIGIN, "E4-11", "Oświetlenie strefy dziennej — plan sufitu, wyznaczenie opraw",
                 "Kuchnia 1.11 • jadalnia 1.10 • salon 1.09 — oprawy na osiach mebli E2 rev. D; wymiary w cm od lic ścian / osi")
    placer = L.Placer(bounds=(*sh.m(22, 187), *sh.m(266, 385)), cell=300.0)
    placer.add_obstacle(*sh.m(28, 185), *sh.m(132, 266))      # przekrój A-A
    P.PL[0] = placer
    P.base_obstacles(msp, placer)
    for e in msp:
        if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "W_Numer_pomieszczenia":
            b = bbox.extents([e])
            placer.add_obstacle(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
        if e.dxftype() == "TEXT" and e.dxf.layer == "W_Numer_wyposazenia":
            p = e.dxf.insert
            placer.add_obstacle(p.x - 120, p.y - 90, p.x + 120, p.y + 90)
    ents = []
    # strefa belki Poz-0.1
    b1 = D.BEAM01
    e = L.rect(msp, *b1, LY["gk"])
    e.dxf.linetype, e.dxf.ltscale = "PHANTOM", S * 0.3
    ents.append(e)
    P.tag(msp, placer, [("Poz-0.1 — bez puszek", 1.3, "OPIS-W")], ((b1[0] + b1[2]) / 2 + 1200, (b1[1] + b1[3]) / 2), r=100, color=8, rings=30)
    # maskownice karniszy (D1) i zabudowa TV Ś8 (D2) — bez sufitów podwieszanych
    gk = [((9280, -17300, 13460, -17000), "D1"), ((5840, -13340, 8780, -13040), "D1"), ((13380, -16280, 13460, -13830), "D2")]
    for rc, nm in gk:
        e = L.rect(msp, *rc, LY["gk"])
        e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        ents.append(e)
    P.tag(msp, placer, [("maskownica karnisza D1", 1.4, "OPIS-W")], (11300, -17150), r=120, color=8, rings=40)
    P.tag(msp, placer, [("maskownica karnisza D1", 1.4, "OPIS-W")], (7300, -13190), r=120, color=8, rings=40)
    P.tag(msp, placer, [("zabudowa TV Ś8 — D2", 1.4, "OPIS-W")], (13420, -16100), r=120, color=8, rings=40)
    # osie wyznaczenia
    axes = [((3000, -9300), (3000, -12350), "linia blatu"), ((3700, -10070), (10700, -10070), "oś komunikacji"),
            ((5058, -10780), (5058, -13180), "oś półwyspu"), ((7950, -9900), (7950, -12300), "oś stołu"),
            ((9550, -15060), (13450, -15060), "oś TV"), ((12300, -13500), (12300, -16600), None), ((3910, -10900), (3910, -12300), "oś przejścia")]
    for a, b, nm in axes:
        e = L.line(msp, a, b, LY["ax"])
        e.dxf.linetype, e.dxf.ltscale = "CENTER", S * 0.25
        ents.append(e)
        if nm:
            P.tag(msp, placer, [(nm, 1.3, "OPIS-W")], b, r=90, color=8, rings=30, prio=3)
    # oprawy
    for l in D.LUM:
        k = l["kind"]
        if k == "DL":
            sym_dl(msp, *l["xy"], l["beam"], LY["opr"])
            c = l["xy"]
        elif k == "SP":
            sym_sp(msp, *l["xy"], l["aim"], LY["opr"])
            c = l["xy"]
        elif k == "PEN":
            sym_pen(msp, *l["xy"], LY["opr"])
            c = ((l["xy"][0][0] + l["xy"][1][0]) / 2, (l["xy"][0][1] + l["xy"][1][1]) / 2)
        else:
            segs = l["xy"] if k == "LED" else [l["xy"]]
            for a, b in segs:
                sym_led(msp, a, b, LY["led"])
            a, b = segs[0]
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        lab = l["id"] if k not in ("PEN",) else f"{l['id']}  spód +{l['z'] / 1000:.2f}".replace(".", ",")
        P.tag(msp, placer, [(lab, 1.7, "OPIS-WB")], c, r=150, color=1, rings=60, prio=1)
    # rev2 — położenia pierwotne zmienionych opraw
    for p in src.rev2_points("E-OSW-PUNKTY", 0):
        mine = next((l for l in D.LUM if l["id"] == p["id"]), None)
        if not mine or mine["kind"] not in ("DL", "SP", "PEN") or not p.get("xy"):
            continue
        new = mine["xy"] if mine["kind"] != "PEN" else ((mine["xy"][0][0] + mine["xy"][1][0]) / 2, (mine["xy"][0][1] + mine["xy"][1][1]) / 2)
        if math.dist(p["xy"], new) > 150:
            x, y = p["xy"]
            ents.append(L.line(msp, (x - 70, y - 70), (x + 70, y + 70), LY["old"]))
            ents.append(L.line(msp, (x - 70, y + 70), (x + 70, y - 70), LY["old"]))
            e = L.line(msp, (x, y), new, LY["old"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.2
            ents.append(e)
    # urządzenia innych branż
    for did, kind, old, new, why, reg in D.DEV:
        sym_dev(msp, kind, *new, LY["dev"])
        if math.dist(old, new) > 100:
            x, y = old
            ents.append(L.line(msp, (x - 70, y - 70), (x + 70, y + 70), LY["old"]))
            ents.append(L.line(msp, (x - 70, y + 70), (x + 70, y - 70), LY["old"]))
            e = L.line(msp, old, new, LY["old"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.2
            ents.append(e)
        P.tag(msp, placer, [(did + (f" ({reg})" if reg != "—" else ""), 1.4, "OPIS-W")], new, r=130, color=5, rings=50, prio=2)
    # przekrój A-A — linia cięcia
    for x0, x1, xa in ((9000, 9200, 9100), (13700, 13900, 13800)):
        e = L.line(msp, (x0, -15060), (x1, -15060), LY["ax"])
        e.dxf.lineweight = 50
        ents.append(e)
        ents.append(L.arrow(msp, (xa, -15060), (xa, -14760), 100, LY["ax"]))
        L.text(msp, "A", (xa, -15250), 2.2 * S, LY["ax"], "OPIS-B", "TOP_CENTER")
    # wymiary
    ents += dim_chain(msp, "y", 2250, [-8980, -9300, -10070, -10270, -10800, -10970, -11670, -12870, -13190])
    ents += dim_chain(msp, "x", -13900, [2660, 3000, 3910, 4200, 4950, 5700, 7200, 7950, 8700], side=-1)
    ents += dim_chain(msp, "x", -9830, [8700, 10200, 11540])
    ents += dim_chain(msp, "x", -12450, [10350, 10945, 11540], side=-1)
    ents += dim_chain(msp, "y", 10050, [-12030, -12305, -12580])
    ents += dim_chain(msp, "y", 6450, [-9578, -10070, -10780, -11180, -11530, -12780, -13180])
    ents += dim_chain(msp, "x", -17950, [9280, 11250, 12300, 12490, 13460], side=-1)
    ents += dim_chain(msp, "y", 12950, [-12613, -12900, -13760, -15060, -16360, -17300])
    for e in list(msp):
        if e.dxf.layer in (LY["opr"], LY["led"], LY["gk"], LY["dev"], LY["ax"], LY["dim"], LY["old"]) and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
        if e.dxftype() == "TEXT" and e.dxf.layer in (LY["dim"], LY["ax"]):
            from qa_overlap import text_box
            b = text_box(e)
            placer.add_obstacle(*b)
    section(sh, msp, 38, 199)
    P.flush()
    # ---------------------------------------------------- detale i tabele
    yD = min(detail(sh, msp, 45, 85), detail_tv(sh, msp, 205, 50))
    # zestawienie opraw
    X0 = 270
    sh.t("ZESTAWIENIE OPRAW — STREFA DZIENNA (ID wg rev2, nowe w tej samej konwencji)", X0, 396, 2.3, "S-OPISY", "OPIS-B")
    groups = [("Ku1a–Ku1e", ["Ku1a", "Ku1b", "Ku1c", "Ku1d", "Ku1e"]), ("Ku2", ["Ku2"]), ("Ku3", ["Ku3"]), ("Ku4a–b", ["Ku4a", "Ku4b"]), ("Ku5", ["Ku5"]), ("J1", ["J1"]), ("J2", ["J2"]),
              ("J3", ["J3"]), ("J4a–d", ["J4a", "J4b", "J4c", "J4d"]), ("S1a", ["S1a"]), ("S1b", ["S1b"]), ("S2a–b", ["S2a", "S2b"]), ("S3", ["S3"]), ("S4", ["S4"])]
    typ = {"DL": "downlight wpuszczany, dark-light", "SP": "spot wpuszczany kierunkowy", "PEN": "lampa wisząca liniowa", "LED": "profil LED 24 V (karnisz / zabudowa / cokół)", "STEP": "LED pod noskami stopni"}
    rows = []
    for nm, ids in groups:
        ls = [l for l in D.LUM if l["id"] in ids]
        l = ls[0]
        if l["kind"] in ("LED", "STEP"):
            segs = l["xy"] if l["kind"] == "LED" else [l["xy"]]
            Lm = sum(math.dist(a, b) for a, b in segs) / 1000
            lm = f"{l['lmm']} lm/m × {Lm:.1f} m".replace(".", ",")
            ang = "—"
        else:
            lm = f"{len(ls)} × {l['lm']}" + (f" + {l['up']}↑" if l.get("up") else "")
            ang = f"{l['beam']}°" if "beam" in l else "mikropryzmat"
        why = l["why"] if len(ls) == 1 else l["why"].split(";")[0] + "; " + "; ".join(f"{x['id']} y {x['xy'][1] / 1000:.2f}".replace(".", ",") for x in ls)
        rows.append([nm, l["room"], typ[l["kind"]], why, lm, ang, l["cct"], l["cri"], l["ctrl"], l["rev2"]])
    yt = table(sh, X0, 393, [("ID", 15), ("Pom.", 9), ("Typ", 30), ("Położenie — z czego wynika", 95), ("Strumień [lm]", 24), ("Rozsył", 13),
                             ("Barwa", 24), ("CRI", 14), ("Obwód / sterowanie (rev2)", 41), ("Względem rev2", 47)], rows, h=1.4, pad=0.7)
    # obliczenia
    sh.t("OBLICZENIA — punkt po punkcie (cos^m, linie LED jako szereg źródeł, + LED okapu 2 × 250 lm) + składowa odbita; MF 0,8; ρ 0,5", X0, yt - 5, 2.0, "S-OPISY", "OPIS-B")
    scs = ["Pełne (Goście / sprzątanie)", "Gotowanie", "Kolacja"]
    st = {s: D.zone_stats(D.SCENES[s], s) for s in scs}
    rows = []
    for i, z in enumerate(D.ZONES):
        r = [z[0], f"{z[3] / 1000:.2f}".replace(".", ",")]
        for s in scs:
            v = st[s][i]
            r.append(f"{v['Em']} / {v['U0']:.2f}".replace(".", ",") + ("" if v["ok"] is None else (f"  (cel {v['Et']} / {v['U0t']:.1f})".replace(".", ",") + ("  ✓" if v["ok"] else "  ✗"))))
        rows.append(r)
    ec = {s: [round(D.e_cyl(x, y, 1200, D.SCENES[s]) + D.indirect(D.SCENES[s])["1.10"]) for x, y in D.CHAIRS] for s in scs}
    rows.append(["Twarze przy stole — E cyl. min–maks (cel ≥ 50 przy pełnym)", "1,20"] + [f"{min(ec[s])}–{max(ec[s])} lx" for s in scs])
    yr = table(sh, X0, yt - 8, [("Strefa", 70), ("z [m]", 12), ("Pełne: Em [lx] / U0", 74), ("Gotowanie", 74), ("Kolacja", 74)], rows, h=1.4, pad=0.7)
    # sceny
    sh.t("SCENY — poziomy obwodów [%] (lokalnie w ESPHome; HA = nadbudowa)", X0, yr - 5, 2.0, "S-OPISY", "OPIS-B")
    yS = table(sh, X0, yr - 8, [("Obwód", 30)] + [(s, 17.5) for s in SCENE_COLS], SCENE_ROWS, h=1.35, pad=0.6)
    # legenda
    yl = yS - 6
    sh.t("LEGENDA", X0, yl, 2.0, "S-OPISY", "OPIS-B")
    leg = [("dl", "downlight 60° (ogólne / komunikacja)"), ("dl36", "downlight 24–36° (zadaniowe / akcent)"), ("sp", "spot kierunkowy (kierunek)"),
           ("pen", "lampa wisząca liniowa"), ("led", "profil / taśma LED"), ("gk", "maskownica karnisza D1 / zabudowa TV D2"), ("vent", "nawiew / wywiew PW IS"),
           ("spk", "głośnik sufitowy"), ("det", "czujka / czujnik"), ("old", "położenie w rev2 → nowe"), ("ax", "oś wyznaczenia")]
    yy = yl - 5
    for i, (k, s) in enumerate(leg):
        col, row = i % 2, i // 2
        px, py = X0 + 3 + col * 68, yy - row * 6
        cx, cy = sh.m(px, py)
        if k in ("dl", "dl36"):
            sym_dl(msp, cx, cy, 30 if k == "dl36" else 60, LY["opr"])
        elif k == "sp":
            sym_sp(msp, cx, cy, (cx + 300, cy - 300), LY["opr"])
        elif k == "pen":
            sym_pen(msp, (cx - 150, cy), (cx + 150, cy), LY["opr"])
        elif k == "led":
            sym_led(msp, (cx - 180, cy), (cx + 180, cy), LY["led"])
        elif k == "gk":
            e = L.rect(msp, cx - 180, cy - 60, cx + 180, cy + 60, LY["gk"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        elif k == "vent":
            sym_dev(msp, "nawiew", cx, cy, LY["dev"])
        elif k == "spk":
            sym_dev(msp, "głośnik", cx, cy, LY["dev"])
        elif k == "det":
            sym_dev(msp, "czujka", cx, cy, LY["dev"])
        elif k == "old":
            L.line(msp, (cx - 70, cy - 70), (cx + 70, cy + 70), LY["old"])
            L.line(msp, (cx - 70, cy + 70), (cx + 70, cy - 70), LY["old"])
            e = L.line(msp, (cx, cy), (cx + 200, cy), LY["old"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.2
        else:
            e = L.line(msp, (cx - 180, cy), (cx + 180, cy), LY["ax"])
            e.dxf.linetype, e.dxf.ltscale = "CENTER", S * 0.25
        sh.t(s, px + 6, py - 0.7, 1.45, "S-OPISY")
    # koordynacja sufitu
    y = yy - 6 * 6 - 4
    sh.t("KOORDYNACJA SUFITU Z INNYMI BRANŻAMI", X0, y, 2.0, "S-OPISY", "OPIS-B")
    rows = [[d[0], d[1], f"({d[2][0] / 1000:.2f}; {d[2][1] / 1000:.2f})".replace(".", ","), f"({d[3][0] / 1000:.2f}; {d[3][1] / 1000:.2f})".replace(".", ","), d[4], d[5]]
            for d in D.DEV]
    yb = table(sh, X0, y - 3, [("Element", 16), ("Rodzaj", 24), ("Było (rev2 / PW IS)", 28), ("Jest", 28), ("Dlaczego", 200), ("Rej.", 10)], rows, h=1.4, pad=0.7)
    sh.t("ZASADY ROZMIESZCZENIA", X0, yb - 5, 2.0, "S-OPISY", "OPIS-B")
    rules = ["1. Każda oprawa na osi wyprowadzonej z mebla lub strefy pracy; nawiewy, głośniki i czujki w tych samych osiach i rytmach.",
             "2. Światło zadaniowe nad przednią połową blatu (34 cm od ściany) — dłonie i głowa nie zacieniają blatu; nad płytą tylko światło okapu.",
             "3. Bez opraw punktowych nad głowami siedzących (sofa, szezlong, fotel, krzesła, hokery): odstęp ≥ 0,60 m w rzucie.",
             "4. LED tylko tam, gdzie ma funkcję: w karniszach (zasłona zamiast czarnego lustra, D1) i w zabudowie TV (D2); bez sufitów podwieszanych i szczelin.",
             "5. Strop betonowy: puszki wtapiane wg wymiarów tego arkusza przed betonowaniem; poza belką Poz-0.1; odstęp od nawiewów ≥ 0,40 m, od czujek ≥ 0,50 m.",
             "6. Oprawy: CRI ≥ 90 (kuchnia i stół ≥ 95, R9 > 50), głęboko osadzone źródło (dark-light), migotanie Pst ≤ 1, SVM ≤ 0,4; ściemnianie do 1 %."]
    yy = yb - 9
    for r in rules:
        for w in L.wrap(r, 1.4, 300):
            sh.t(w, X0, yy, 1.4, "S-OPISY")
            yy -= 2.5
        yy -= 0.3
    path = L.OUT / "E4-11.dxf"
    doc.saveas(str(path))
    return path, sh.window, dict(table_bottom=yt, calc_bottom=yr, scenes_bottom=yS, detail_bottom=yD, rules_bottom=yy)


SCENE_COLS = ["Rano", "Gotowanie", "Kolacja", "Film", "Goście", "Noc", "Wyjście", "Nieobecn."]
SCENE_ROWS = [
    ["Ku1 blat", "60", "100", "—", "—", "100", "—", "—", "—"],
    ["Ku2 półwysep", "40", "100", "20", "—", "80", "—", "—", "losowo"],
    ["Ku3 cokół", "—", "—", "30", "10", "40", "10 (MW)", "—", "—"],
    ["Ku5 witryna", "—", "30", "50", "—", "70", "—", "—", "losowo"],
    ["Ku4 + J4 oś kom.", "40", "60", "—", "—", "80", "5 (MW)", "—", "losowo"],
    ["J1 stół", "—", "30", "60 2200 K", "—", "100", "—", "—", "losowo"],
    ["J2 stopnie", "30", "30", "30", "10", "50", "10 (MW)", "—", "—"],
    ["J3 zasłona HS", "—", "40", "40", "—", "70", "—", "—", "—"],
    ["S1 stolik + kominek", "—", "—", "30 / 40", "—", "80", "—", "—", "—"],
    ["S2 przed TV", "—", "—", "—", "—", "80", "—", "—", "—"],
    ["S3 karnisz płd.", "30", "30", "40 2400 K", "—", "70", "—", "—", "losowo"],
    ["S4 zabudowa TV", "—", "—", "30", "10 6500 K", "60", "—", "—", "—"],
    ["GN59 lampa podł.", "—", "—", "wł.", "—", "wł.", "—", "—", "losowo"],
]

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    p, win, info = build()
    print(p, [[round(v) for v in w] for w in win], info)
