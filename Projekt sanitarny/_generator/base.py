# -*- coding: utf-8 -*-
"""Podkład architektoniczny rzutów (K01/K02) w szarości + zmiany architektury uzgodnione w rev2
(drzwi zewnętrzne 1.14 zlikwidowane) + elementy koordynacyjne (podciągi, piony, urządzenia elektryki)."""
import math

import ezdxf

import sanlib as L

BASE_STYLE = {
    "A_Sciany_PB": ((95, 95, 95), 25), "A_Kreskowanie": ((205, 205, 205), 9),
    "A_Stolarka": ((140, 140, 140), 13), "A_Schody": ((150, 150, 150), 13),
    "W_Meble": ((210, 210, 210), 9), "W_Sanitarne_AGD": ((120, 120, 120), 13),
    "W_Rezerwy": ((200, 200, 200), 9), "A_Osie": ((200, 200, 200), 9),
}
DROP_LAYERS = {"W_Tabele", "W_Numer_wyposazenia", "W_Numer_pomieszczenia", "TR-PION", "A_Wymiary",
               "REF-PION-W02", "K_Infrastruktura"}
DROP_BLOCKS = {"W114-02_Pompa_ciepla_gabaryt_roboczy", "W114-01_Zasobnik_CWU_rezerwa"}   # rysowane w projekcie IS na nowo
DOOR_114 = (770.0, -9880.0, 1790.0, -9420.0)

# osie konstrukcyjne (PW konstrukcji K-2): x [mm] dla 1…6, y dla A…H
AXES_X = {"1": 0.0, "2": 2500.0, "3": 7740.0, "4": 9140.0, "5": 13780.0, "6": 17760.0}
AXES_Y = {"A": 0.0, "B": -3650.0, "C": -4780.0, "D": -6880.0, "E": -8440.0, "F": -9560.0, "G": -13320.0, "H": -17440.0}

# podciągi stropu nad parterem (PW konstrukcji K-2): (opis, x1, y1, x2, y2, typ) — typ: "góra" = wystaje ponad płytę
# (w warstwach posadzki piętra), "dół" = poniżej spodu płyty (w suficie parteru)
BEAMS = [
    ("Poz-0.1 24×40, wierzch +3,20 (ponad płytę)", 9140.0, -13440.0, 13780.0, -13200.0, "góra"),
    ("Poz-0.3 24×30, wierzch +3,10 (ponad płytę)", 2380.0, -8440.0, 2620.0, -3650.0, "góra"),
    ("Poz-0.4 24×60, spód +2,40", 0.0, -3770.0, 13780.0, -3530.0, "dół"),
    ("Poz-0.5 24×40, spód +2,60", 2500.0, -8560.0, 7740.0, -8320.0, "dół"),
]


def arch_changes(msp, floor):
    if floor != 0:
        return
    x1, y1, x2, y2 = DOOR_114
    for e in list(msp):
        if e.dxf.layer != "A_Stolarka":
            continue
        t = e.dxftype()
        if t == "ARC":
            pts = [(e.dxf.center.x, e.dxf.center.y)]
        elif t == "LINE":
            pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]
        elif t == "LWPOLYLINE":
            pts = [(p[0], p[1]) for p in e.get_points()]
        else:
            continue
        if all(x1 - 80 <= px <= x2 + 80 and -10600 <= py <= y2 + 120 for px, py in pts):
            msp.delete_entity(e)
    L.line(msp, (790.0, -9420.0), (1770.0, -9420.0), "A_Sciany_PB")
    L.rect(msp, x1, -9680.0, x2, -9440.0, "A_Sciany_PB")
    L.rect(msp, x1, y1, x2, -9680.0, "A_Sciany_PB")
    yb, yt, d = -9680.0, -9440.0, 70.0
    c = x1 - (yt - yb)
    while c < x2:
        ax, ay = max(c, x1), yb + max(0.0, x1 - c)
        bx, by = min(c + (yt - yb), x2), yb + (min(c + (yt - yb), x2) - c)
        if bx > ax:
            L.line(msp, (ax, ay), (bx, by), "A_Kreskowanie")
        c += d


def load_base(floor):
    doc = ezdxf.readfile(str(L.GEN / "podklady" / ("K01.dxf" if floor == 0 else "K02.dxf")))
    msp = doc.modelspace()
    arch_changes(msp, floor)
    rooms = []
    for e in list(msp):
        lay = e.dxf.layer
        if lay == "W_Numer_pomieszczenia" and e.dxftype() == "TEXT":
            rooms.append((e.dxf.text.strip(), (e.dxf.insert.x, e.dxf.insert.y)))
        if lay in DROP_LAYERS or (e.dxftype() == "INSERT" and e.dxf.name in DROP_BLOCKS):
            msp.delete_entity(e)
            continue
        if lay in BASE_STYLE:
            e.dxf.color = 256
            if e.dxf.hasattr("true_color"):
                e.dxf.discard("true_color")
            e.dxf.lineweight = -1
    for name, (rgb, lw) in BASE_STYLE.items():
        if name in doc.layers:
            lay = doc.layers.get(name)
            lay.rgb = rgb
            lay.dxf.lineweight = lw
    for blk in doc.blocks:
        if blk.name.startswith("*"):
            continue
        for e in blk:
            if e.dxf.layer == "0":
                e.dxf.color = 0
                if e.dxf.hasattr("true_color"):
                    e.dxf.discard("true_color")
    L.setup_doc(doc)
    return doc, msp, rooms


def base_segments(msp):
    """Odcinki podkładu (ściany, stolarka) — przeszkody dla etykiet."""
    out = []
    for e in msp:
        lay = e.dxf.layer
        if lay not in ("A_Sciany_PB", "A_Stolarka"):
            continue
        t = e.dxftype()
        if t == "LINE":
            out.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)))
        elif t == "LWPOLYLINE":
            pts = [(p[0], p[1]) for p in e.get_points()]
            if e.closed and pts:
                pts.append(pts[0])
            out += list(zip(pts[:-1], pts[1:]))
        elif t == "ARC":
            c, r = e.dxf.center, e.dxf.radius
            a0, a1 = e.dxf.start_angle, e.dxf.end_angle
            if a1 < a0:
                a1 += 360
            n = max(4, int((a1 - a0) / 10))
            pts = [(c.x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c.y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            out += list(zip(pts[:-1], pts[1:]))
    return out


def draw_axes(msp, S, floor):
    """Osie konstrukcyjne z oznaczeniem (kółka na obrzeżach rzutu)."""
    ymax, ymin = 1400.0, -18600.0
    xmin, xmax = -1500.0, 19200.0
    r = 3.2 * S
    for k, x in AXES_X.items():
        L.line(msp, (x, ymin + 2 * r), (x, ymax - 3 * r), "S-KONSTR", color=253, lineweight=9)
        for yy in (ymin + r,):
            msp.add_circle((x, yy), r, dxfattribs={"layer": "S-OPISY", "color": 252})
            L.text(msp, k, (x, yy), 2.6 * S, "S-OPISY", "OPIS", "MIDDLE_CENTER", color=252)
    for k, y in AXES_Y.items():
        L.line(msp, (xmin + 2 * r, y), (xmax - 2 * r, y), "S-KONSTR", color=253, lineweight=9)
        for xx in (xmin + r, xmax - r):
            msp.add_circle((xx, y), r, dxfattribs={"layer": "S-OPISY", "color": 252})
            L.text(msp, k, (xx, y), 2.6 * S, "S-OPISY", "OPIS", "MIDDLE_CENTER", color=252)


def draw_beams(msp, S, floor, which=("góra",)):
    """Podciągi kolidujące z instalacjami w danej warstwie (hatch kreskami)."""
    for opis, x1, y1, x2, y2, typ in BEAMS:
        if typ not in which:
            continue
        L.rect(msp, x1, y1, x2, y2, "S-KONSTR", color=8)
        d = 120.0
        if (x2 - x1) > (y2 - y1):
            x = x1
            while x < x2:
                L.line(msp, (x, y1), (min(x + (y2 - y1), x2), y2), "S-KONSTR", color=8, lineweight=9)
                x += d
        else:
            y = y1
            while y < y2:
                L.line(msp, (x1, y), (x2, min(y + (x2 - x1), y2)), "S-KONSTR", color=8, lineweight=9)
                y += d
