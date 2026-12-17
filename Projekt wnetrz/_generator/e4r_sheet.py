# -*- coding: utf-8 -*-
"""Arkusze E4 rev. B: E4-01 / E4-02 plan sufitu i oświetlenia (parter / piętro, A2 1:50) — oprawy na osiach mebli, wymiary od lic,
koordynacja sufitu (nawiewy, czujki, głośniki), na piętrze warstwice wysokości sufitu pod skosami; E4-03 / E4-04 wytyczne elektryczne
(gniazda, LAN, sterowanie — zmiany względem rev2)."""
import math

import numpy as np
from ezdxf import bbox
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import e0_plans as P
import e2
import e2c
import e2d
import e4
import e4c as D
import e4c_sheet as CS
import e4r as R
import src
import wlib as L

S = 50.0
ORIGIN = (-2300.0, -19200.0)
LY = dict(CS.LY, slope="W-OSW-SKOSY", ax="W-OSW-OSIE")
DAY = ("1.09", "1.10", "1.11")
X0 = 418.0                       # lewa krawędź kolumny tabel (mm papieru)

AXES = {0: [((10675, -4900), (10675, -9500), "oś wejścia"), ((10300, -9210), (15200, -9210), "oś korytarza"), ((12600, -4950), (12600, -7200), None),
            ((14500, -5810), (16800, -5810), None), ((16170, -7900), (16170, -10700), None), ((17070, -7900), (17070, -10800), None),
            ((15800, -12230), (17450, -12230), "oś przejścia"), ((14860, -10400), (14860, -16700), "oś przejścia / pas przed łóżkiem"),
            ((14200, -15275), (17450, -15275), "oś łóżka i TV"), ((400, -3200), (6700, -3200), None), ((400, -4935), (6700, -4935), None),
            ((5000, -7550), (5000, -8700), None), ((2230, -7100), (2230, -8700), None), ((8125, -6600), (8125, -7600), None)],
        1: [((3300, -9900), (13400, -9900), "oś holu"), ((10560, -6200), (10560, -8000), "oś drzwi"), ((13450, -11000), (13450, -16900), "kalenica skrzydła +2,50"),
            ((3300, -5400), (3300, -6800), None), ((16990, -5500), (16990, -6800), None), ((17030, -10200), (17030, -11500), None)]}
DIMS = {0: [("y", 9850, [-4660, -5300, -6600, -7900, -9210], 1), ("x", -7500, [9700, 10675, 11520], 1), ("x", -6150, [7800, 8750, 9700], 1),
            ("y", 9450, [-4920, -5460, -6380], 1), ("x", -9700, [10675, 13000, 14650, 15460], -1), ("y", 13250, [-8560, -9210, -9860], 1),
            ("x", -7700, [11700, 12260, 12600, 13640], 1), ("y", 13400, [-4920, -5220, -6840, -8300], 1),
            ("x", -7100, [13940, 14800, 15600, 16400, 17620], -1), ("y", 15150, [-3780, -4245, -5810, -7360], 1),
            ("x", -9000, [15640, 16170, 17070, 17620], 1), ("y", 15800, [-7620, -8100, -10110, -10980], 1), ("y", 17450, [-9980, -10480, -10980], -1),
            ("x", -12550, [15640, 16140, 16600, 17120, 17620], -1), ("y", 15800, [-11120, -12230, -13340], 1),
            ("x", -11500, [13660, 14371, 14860, 15460], 1), ("y", 15200, [-10020, -10850, -12240, -13480], 1),
            ("y", 15200, [-14275, -15275, -16275, -17300], 1), ("x", -16900, [13660, 14860, 15456], -1),
            ("x", -10200, [11680, 13008, 13460], 1), ("y", 13300, [-9900, -11050, -11620], -1),
            ("x", -7400, [7343, 8125, 8880], 1), ("y", 7550, [-6520, -6900, -7650], 1),
            ("x", -7300, [3760, 4160, 5000, 5720, 6320], 1), ("y", 5300, [-7020, -7620, -8220, -8820], -1),
            ("x", -8600, [160, 2230, 2839], 1), ("y", 1950, [-7020, -7250, -8450, -9420], 1),
            ("x", -2700, [160, 1819, 3472, 5126, 6975, 7600], 1), ("y", 7300, [-140, -2900, -3200, -3530, -3770, -4935, -5460, -6040], -1)],
        1: [("x", -10500, [3140, 3800, 5650, 7500, 9350, 11200, 13050, 13440], -1), ("y", 12400, [-8560, -9900, -10800], 1),
            ("y", 4400, [-5305, -5705, -6505, -6905], -1), ("x", -7300, [2800, 3300, 4985, 6755, 7640], 1), ("y", 5900, [-6060, -6900, -7694], 1),
            ("x", -6800, [7820, 8950, 10560, 12140], 1), ("y", 10800, [-5328, -6550, -7120, -7700, -8300], -1), ("x", -8000, [11140, 11640, 12140], -1),
            ("x", -7500, [12320, 13320, 15255, 16757, 16990, 17460], 1), ("y", 17250, [-5393, -5780, -6555, -6943], -1), ("y", 14300, [-6070, -7000, -8063], 1),
            ("x", -10300, [13620, 14450, 16050, 16799, 17030, 17460], 1), ("y", 17300, [-10083, -10470, -11245, -11633], -1), ("y", 15250, [-8905, -9700, -11261], 1),
            ("x", -16900, [10140, 12360, 12950, 13450, 13966, 16780], -1), ("y", 15300, [-12820, -13650, -15000, -17160], 1), ("y", 12100, [-10940, -11650], 1),
            ("x", -12700, [2800, 3812, 4171, 6179, 8034, 9260], -1), ("y", 5200, [-10940, -11807, -13040], 1)]}
NOGO = {0: [((520, -2900, 5960, -140), "strefa otwartej bramy — bez opraw")]}


def masks(floor):
    """Maskownice karniszy (D1) i zabudowy TV (D2) — prostokąty w rzucie."""
    out = []
    lums = (D.LUM if floor == 0 else []) + [l for l in R.LUM if l["floor"] == floor]
    for l in lums:
        if l["kind"] != "LED":
            continue
        (a, b), = l["xy"][:1]
        if l["id"] in ("S3", "J3", "SM4", "G3a", "G3b"):
            if a[1] == b[1]:
                out.append(((min(a[0], b[0]), a[1] - 150, max(a[0], b[0]), a[1] + 150), "D1"))
            else:
                out.append(((a[0] - 150, min(a[1], b[1]), a[0] + 150, max(a[1], b[1])), "D1"))
        if l["id"] in ("S4", "SM7"):
            x = 13380 if l["id"] == "S4" else 13660
            out.append(((x, min(a[1], b[1]), x + 80, max(a[1], b[1])), "D2"))
    return out


def sym_lin(msp, l, lay):
    x, y = l["xy"]
    dx, dy = (l["dl"] / 2, 45) if l["ori"] == "x" else (45, l["dl"] / 2)
    L.rect(msp, x - dx, y - dy, x + dx, y + dy, lay)
    if l["ori"] == "x":
        L.line(msp, (x - dx, y), (x + dx, y), lay)
    else:
        L.line(msp, (x, y - dy), (x, y + dy), lay)


def sym_wall(msp, x, y, lay, night=False):
    r = 70 if night else 110
    msp.add_circle((x, y), r, dxfattribs={"layer": lay})
    if not night:
        L.line(msp, (x - r, y - r), (x + r, y + r), lay)


def slope_contours(msp, floor):
    """Warstwice sufitu piętra (model dachu e2.hceil) przycięte do pomieszczeń."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    polys = unary_union(list(src.room_polys(1).values()))
    xs, ys = np.arange(2400, 18000, 50.0), np.arange(-17500, -4300, 50.0)
    X, Y = np.meshgrid(xs, ys)
    Z = np.vectorize(lambda x, y: e2.hceil(x, y, flat=None))(X, Y)
    cs = plt.contour(X, Y, Z, levels=[1500, 1900, 2200, 2500])
    labels = []
    for lev, segs in zip(cs.levels, cs.allsegs):
        for seg in segs:
            if len(seg) < 2:
                continue
            g = LineString(seg).intersection(polys)
            for part in getattr(g, "geoms", [g]):
                if part.geom_type != "LineString" or part.length < 400:
                    continue
                e = msp.add_lwpolyline(list(part.coords), dxfattribs={"layer": LY["slope"]})
                e.dxf.linetype, e.dxf.ltscale = ("DASHED", S * 0.25) if lev < 2500 else ("CONTINUOUS", 1)
                P.reg_entity(e)
                labels.append((lev, part))
    plt.close("all")
    return labels


# ---------------------------------------------------------------- geometria istniejących linii (do omijania przez opisy)
def _scene(msp, layers=("W-OSW", "E-", "S-OPISY")):
    from shapely.geometry import box as _box
    from qa_overlap import text_box
    geoms = []
    for e in msp:
        lay, t = e.dxf.layer, e.dxftype()
        if not lay.startswith(layers):
            continue
        if t == "LINE":
            geoms.append(LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]))
        elif t == "LWPOLYLINE":
            pts = [(q[0], q[1]) for q in e.get_points()]
            if e.closed and pts:
                pts.append(pts[0])
            if len(pts) > 1:
                geoms.append(LineString(pts))
        elif t == "CIRCLE":
            geoms.append(Point(e.dxf.center.x, e.dxf.center.y).buffer(e.dxf.radius))
        elif t == "TEXT" and e.dxf.text.strip():
            geoms.append(_box(*text_box(e)))
    return geoms


def dim_chain_s(msp, axis, fixed, vals, side, geoms, h=1.5, part="all"):
    """Łańcuch wymiarowy jak CS.dim_chain, ale opis przenoszony na drugą stronę / wzdłuż odcinka, gdy trafia na linię lub tekst."""
    from shapely.geometry import box as _box
    from shapely.strtree import STRtree
    from qa_overlap import text_box
    vals = sorted(set(round(v) for v in vals))
    lay = LY["dim"]
    own = []
    if part == "text":
        pass
    elif axis == "x":
        own.append(L.line(msp, (vals[0] - 150, fixed), (vals[-1] + 150, fixed), lay))
        for v in vals:
            own.append(L.line(msp, (v - 55, fixed - 55), (v + 55, fixed + 55), lay))
            own.append(L.line(msp, (v, fixed - 120), (v, fixed + 120), lay))
    else:
        own.append(L.line(msp, (fixed, vals[0] - 150), (fixed, vals[-1] + 150), lay))
        for v in vals:
            own.append(L.line(msp, (fixed - 55, v - 55), (fixed + 55, v + 55), lay))
            own.append(L.line(msp, (fixed - 120, v), (fixed + 120, v), lay))
    ticks = [LineString([(v, fixed - 120), (v, fixed + 120)]) if axis == "x" else LineString([(fixed - 120, v), (fixed + 120, v)]) for v in vals]
    ticks.append(LineString([(vals[0] - 150, fixed), (vals[-1] + 150, fixed)]) if axis == "x" else LineString([(fixed, vals[0] - 150), (fixed, vals[-1] + 150)]))
    if part == "lines":
        geoms.extend(LineString([(o.dxf.start.x, o.dxf.start.y), (o.dxf.end.x, o.dxf.end.y)]) for o in own)
        return own
    tree = STRtree(geoms) if geoms else None
    placed = []
    for a, b in zip(vals[:-1], vals[1:]):
        txt = f"{(b - a) / 10:.0f}"
        mid, q = (a + b) / 2, (b - a) / 4
        best = None
        for sd in (side, -side):
            for sh_ in (0, -q, q):
                m = mid + sh_
                if axis == "x":
                    pos = (m, fixed + sd * 55 + (0 if sd > 0 else -h * S * 1.2))
                    e = L.text(msp, txt, pos, h * S, lay, "OPIS", "BOTTOM_CENTER")
                else:
                    pos = (fixed - sd * 55 + (0 if sd > 0 else h * S * 1.2), m)
                    e = L.text(msp, txt, pos, h * S, lay, "OPIS", "BOTTOM_CENTER", rot=90)
                bb = _box(*text_box(e))
                hit = any(bb.intersects(g) for g in ticks) or any(bb.intersects(g) for g in placed)
                if not hit and tree is not None:
                    hit = any(bb.intersects(geoms[i]) for i in tree.query(bb))
                if not hit:
                    best = e
                    placed.append(bb)
                    break
                msp.delete_entity(e)
            if best is not None:
                break
        if best is None:                                   # brak wolnego miejsca — położenie domyślne
            pos = (mid, fixed + side * 55 + (0 if side > 0 else -h * S * 1.2)) if axis == "x" else (fixed - side * 55 + (0 if side > 0 else h * S * 1.2), mid)
            e = L.text(msp, txt, pos, h * S, lay, "OPIS", "BOTTOM_CENTER", rot=0 if axis == "x" else 90)
            placed.append(_box(*text_box(e)))
    geoms.extend(LineString([(o.dxf.start.x, o.dxf.start.y), (o.dxf.end.x, o.dxf.end.y)]) for o in own)
    geoms.extend(placed)
    return own


def relocate_room_labels(msp, floor, geoms):
    """Numer pomieszczenia (ramka + tekst, warstwa W_Numer_pomieszczenia) przenoszony na najbliższe wolne miejsce w pomieszczeniu,
    gdy nachodzi na oprawę, urządzenie lub wymiar."""
    from shapely.geometry import box as _box
    from shapely.strtree import STRtree
    tree = STRtree(geoms)
    polys = src.room_polys(floor)
    boxes = [e for e in msp.query("LWPOLYLINE") if e.dxf.layer == "W_Numer_pomieszczenia"]
    moved = []
    for t in [e for e in msp.query("TEXT") if e.dxf.layer == "W_Numer_pomieszczenia"]:
        ip = t.dxf.align_point if (t.dxf.halign or t.dxf.valign) else t.dxf.insert
        fr = next((b for b in boxes if (lambda bb: bb.extmin.x <= ip.x <= bb.extmax.x and bb.extmin.y <= ip.y <= bb.extmax.y)(bbox.extents([b]))), None)
        if fr is None:
            continue
        bb = bbox.extents([fr])
        w, hh = bb.extmax.x - bb.extmin.x, bb.extmax.y - bb.extmin.y
        cur = _box(bb.extmin.x - 60, bb.extmin.y - 60, bb.extmax.x + 60, bb.extmax.y + 60)
        if not any(cur.intersects(geoms[i]) for i in tree.query(cur)):
            continue
        room = t.dxf.text.strip()
        poly = polys.get(room)
        if poly is None:
            continue
        inner = poly.buffer(-80)
        cx0, cy0 = (bb.extmin.x + bb.extmax.x) / 2, (bb.extmin.y + bb.extmax.y) / 2
        b0 = poly.bounds
        cands = sorted(((x, y) for x in np.arange(b0[0], b0[2], 100.0) for y in np.arange(b0[1], b0[3], 100.0)), key=lambda c: math.dist(c, (cx0, cy0)))
        for x, y in cands:
            nb = _box(x - w / 2 - 60, y - hh / 2 - 60, x + w / 2 + 60, y + hh / 2 + 60)
            if not inner.contains(_box(x - w / 2, y - hh / 2, x + w / 2, y + hh / 2)):
                continue
            if any(nb.intersects(geoms[i]) for i in tree.query(nb)):
                continue
            dx, dy = x - cx0, y - cy0
            fr.translate(dx, dy, 0)
            t.translate(dx, dy, 0)
            moved.append((room, round(math.dist((x, y), (cx0, cy0)))))
            break
    return moved


def build_rcp(floor):
    num = "E4-01" if floor == 0 else "E4-02"
    P.LATER.clear()
    L.REV, L.STADIUM = "E4-B", "Stadium: KONCEPCJA • E4 rev. B — oświetlenie od mebli (standard E4-11) • 2026-12-10"
    doc, msp = e2c.load(floor)
    e2d.apply(floor, doc, msp)
    if floor == 0:
        import e5
        e5.apply_e5(msp)
    for lay in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy", "W_Numer_wyposazenia"):
        if lay in doc.layers:
            doc.layers.get(lay).rgb = (190, 190, 190)
    for nm, (col, lw) in {LY["opr"]: (1, 25), LY["led"]: (1, 50), LY["gk"]: (8, 13), LY["dev"]: (5, 18), LY["ax"]: (9, 9), LY["dim"]: (7, 13),
                          LY["old"]: (9, 9), LY["tab"]: (7, 13), LY["slope"]: (30, 13)}.items():
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    title = "Plan sufitu i oświetlenia — parter" if floor == 0 else "Plan sufitu i oświetlenia — piętro"
    sub = ("Oprawy na osiach mebli E2 rev. D; wymiary w cm od lic ścian; strefa dzienna (1.09–1.11) — wyznaczenie na E4-11" if floor == 0 else
           "Oprawy na osiach mebli E2 rev. D; sufit GK +2,50 i skosy 30° — warstwice wysokości; wymiary w cm od lic ścian")
    sh = L.Sheet(msp, "A2", S, ORIGIN, num, title, sub)
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(X0 - 4, 402)), cell=350.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    P.PL[0] = placer
    P.base_obstacles(msp, placer)
    for e in msp:
        if e.dxftype() == "TEXT" and e.dxf.layer == "W_Numer_wyposazenia":
            p = e.dxf.insert
            placer.add_obstacle(p.x - 120, p.y - 90, p.x + 120, p.y + 90)
    ents = []
    # belki parteru
    if floor == 0:
        for b in R.BEAMS_DOWN + R.BEAMS_UP:
            e = L.rect(msp, b[1], b[2], b[3], b[4], LY["gk"])
            e.dxf.linetype, e.dxf.ltscale = "PHANTOM", S * 0.3
            ents.append(e)
            nm = b[0].split(" ")[0] + (" — podciąg" if b[5] == "dół" else " — nadciąg, bez puszek")
            cx, cy = (b[1] + b[3]) / 2, (b[2] + b[4]) / 2
            if b[0].startswith("Poz-0.1"):
                cx = 12600
            if b[0].startswith("Poz-0.4"):
                cx = 9800
            if b[0].startswith("Poz-0.3"):
                cy = -6300
            P.tag(msp, placer, [(nm, 1.3, "OPIS-W")], (cx, cy), r=100, color=8, rings=40, prio=3)
    for rc, nm in NOGO.get(floor, []):
        e = L.rect(msp, *rc, LY["gk"])
        e.dxf.linetype, e.dxf.ltscale = "DASHED2", S * 0.3
        ents.append(e)
        P.tag(msp, placer, [(nm, 1.4, "OPIS-W")], ((rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2), r=100, color=8, rings=40, prio=3)
    if floor == 1:
        labs = slope_contours(msp, floor)
        done = set()
        for lev, part in labs:
            key = (lev, round(part.centroid.x / 3000), round(part.centroid.y / 3000))
            if key in done:
                continue
            done.add(key)
            c = part.interpolate(0.5, normalized=True)
            P.tag(msp, placer, [(f"+{lev / 1000:.2f}".replace(".", ","), 1.3, "OPIS-W")], (c.x, c.y), r=60, color=30, rings=25, prio=4)
    for rc, nm in masks(floor):
        e = L.rect(msp, *rc, LY["gk"])
        e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        ents.append(e)
    for a, b, nm in AXES[floor] + ([] if floor else []):
        e = L.line(msp, a, b, LY["ax"])
        e.dxf.linetype, e.dxf.ltscale = "CENTER", S * 0.25
        ents.append(e)
        if nm:
            P.tag(msp, placer, [(nm, 1.3, "OPIS-W")], b, r=90, color=8, rings=30, prio=3)
    # oprawy
    lums = (D.LUM if floor == 0 else []) + [l for l in R.LUM if l["floor"] == floor]
    for l in lums:
        k = l["kind"]
        if k == "DL":
            CS.sym_dl(msp, *l["xy"], l["beam"], LY["opr"])
            if l.get("tilt"):
                x, y = l["xy"]
                L.line(msp, (x + 95, y + 95), (x + 190, y + 190), LY["opr"])
            c = l["xy"]
        elif k == "SP":
            CS.sym_sp(msp, *l["xy"], l["aim"], LY["opr"])
            c = l["xy"]
        elif k == "PEN":
            CS.sym_pen(msp, *l["xy"], LY["opr"])
            c = ((l["xy"][0][0] + l["xy"][1][0]) / 2, (l["xy"][0][1] + l["xy"][1][1]) / 2)
        elif k == "LIN":
            sym_lin(msp, l, LY["opr"])
            c = l["xy"]
        elif k in ("WALL", "NIGHT"):
            sym_wall(msp, *l["xy"], LY["opr"], night=k == "NIGHT")
            c = l["xy"]
        elif k == "MIR":
            nx, ny = l["n"]
            for x, y in l["xy"]:
                tx, ty = -ny, nx
                e = L.pline(msp, [(x - tx * 90, y - ty * 90), (x + tx * 90, y + ty * 90), (x + tx * 90 + nx * 50, y + ty * 90 + ny * 50),
                                  (x - tx * 90 + nx * 50, y - ty * 90 + ny * 50)], LY["led"], close=True)
            c = l["xy"][len(l["xy"]) // 2]
        else:
            segs = l["xy"] if k == "LED" else [l["xy"]]
            for a, b in segs:
                CS.sym_led(msp, a, b, LY["led"])
            a, b = segs[0]
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if floor == 0 and l["room"] in DAY and k in ("DL", "SP", "PEN"):
            lab = l["id"]
        elif k == "PEN":
            lab = f"{l['id']}  spód +" + f"{l['z'] / 1000:.2f}".replace(".", ",")
        elif floor == 1 and k in ("DL", "LIN") and R.zc(l) < 2480:
            lab = f"{l['id']} (+" + f"{R.zc(l) / 1000:.2f}".replace(".", ",") + ")"
        elif k in ("WALL", "NIGHT"):
            lab = f"{l['id']} h{l['h'] // 10}"
        else:
            lab = l["id"]
        P.tag(msp, placer, [(lab, 1.6, "OPIS-WB")], c, r=150, color=1, rings=60, prio=1)
    # położenia rev2 zmienionych opraw
    for p in src.rev2_points("E-OSW-PUNKTY", floor):
        mine = next((l for l in lums if l["id"] == p["id"] or (l["id"].startswith(p["id"]) and len(l["id"]) == len(p["id"]) + 1)), None)
        if not mine or mine["kind"] not in ("DL", "SP", "PEN", "LIN") or not p.get("xy"):
            continue
        new = mine["xy"] if mine["kind"] != "PEN" else ((mine["xy"][0][0] + mine["xy"][1][0]) / 2, (mine["xy"][0][1] + mine["xy"][1][1]) / 2)
        if math.dist(p["xy"], new) > 150:
            x, y = p["xy"]
            ents.append(L.line(msp, (x - 70, y - 70), (x + 70, y + 70), LY["old"]))
            ents.append(L.line(msp, (x - 70, y + 70), (x + 70, y - 70), LY["old"]))
            e = L.line(msp, (x, y), new, LY["old"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.2
            ents.append(e)
    # urządzenia sufitowe innych branż
    devs = [d for d in R.ceiling_devices() if d["floor"] == floor]
    if floor == 0:
        for did, kind, old, new, why, reg in D.DEV:
            devs.append(dict(id=did, kind=kind, old=old, xy=new, reg=reg))
        for v in src.INST["vent"]:
            if v["pom"] in DAY:
                vid = ("N-" if v["rodzaj"] == "nawiew" else "W-") + v["pom"]
                if not any(d["id"] == vid for d in devs):
                    devs.append(dict(id=vid, kind=v["rodzaj"], old=tuple(v["xy"]), xy=tuple(v["xy"])))
    for d in devs:
        kind = d["kind"]
        CS.sym_dev(msp, "czujka" if kind == "czujka" else kind, *d["xy"], LY["dev"])
        moved = math.dist(d["old"], d["xy"]) > 100
        if moved:
            x, y = d["old"]
            ents.append(L.line(msp, (x - 70, y - 70), (x + 70, y + 70), LY["old"]))
            ents.append(L.line(msp, (x - 70, y + 70), (x + 70, y - 70), LY["old"]))
            e = L.line(msp, d["old"], d["xy"], LY["old"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.2
            ents.append(e)
        reg = d.get("reg") or (R.MOVES[d["id"]][2] if d["id"] in R.MOVES else "—")
        P.tag(msp, placer, [(d["id"] + (f" ({reg})" if reg != "—" else ""), 1.35, "OPIS-W")], d["xy"], r=130, color=5, rings=50, prio=2)
    # wymiary (opisy omijają linie i symbole), potem numery pomieszczeń poza oprawami
    geoms = _scene(msp)
    for ax, fixed, vals, side in DIMS[floor]:
        ents += dim_chain_s(msp, ax, fixed, vals, side, geoms, part="lines")
    for ax, fixed, vals, side in DIMS[floor]:
        dim_chain_s(msp, ax, fixed, vals, side, geoms, part="text")
    moved = relocate_room_labels(msp, floor, geoms)
    for e in msp:
        if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "W_Numer_pomieszczenia":
            b = bbox.extents([e])
            placer.add_obstacle(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
    for e in list(msp):
        if e.dxf.layer in (LY["opr"], LY["led"], LY["gk"], LY["dev"], LY["ax"], LY["dim"], LY["old"]) and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
        if e.dxftype() == "TEXT" and e.dxf.layer in (LY["dim"], LY["ax"]):
            from qa_overlap import text_box
            placer.add_obstacle(*text_box(e))
    P.flush()
    # ---------------------------------------------------- kolumna tabel
    y = 400
    sh.t("ZESTAWIENIE OPRAW" + (" — PARTER" if floor == 0 else " — PIĘTRO"), X0, y, 2.3, "S-OPISY", "OPIS-B")
    rows = []
    typ = {"DL": "downlight", "SP": "spot", "PEN": "lampa wisząca", "LIN": "oprawa liniowa", "LED": "profil LED 24 V", "WALL": "kinkiet", "NIGHT": "nocna dopuszkowa",
           "STEP": "LED stopni", "MIR": "LED lustra, pionowe pasy"}
    if floor == 0:
        rows.append(["Ku1–Ku4, J1–J4, S1–S4", "1.09–1.11", "strefa dzienna — arkusz E4-11", "", "", "", "", "", "pełna tabela 4.3: E4B_oswietlenie.pdf"])
    for l in R.LUM:
        if l["floor"] != floor:
            continue
        sp = R.spec(l, floor)
        if l["kind"] == "LED":
            Lm = sum(math.dist(a, b) for a, b in l["xy"]) / 1000
            lm = f"{l['lmm']} lm/m × {Lm:.1f} m".replace(".", ",")
        elif l["kind"] == "MIR":
            lm = f"{l['lmm']} lm/m × {len(l['xy'])} × {(l['z'][1] - l['z'][0]) / 1000:.1f} m".replace(".", ",")
        elif l["kind"] == "LIN":
            lm = f"{l['lm']} ({l['dl'] / 1000:.1f} m)".replace(".", ",")
        else:
            lm = str(l["lm"])
        t = typ[l["kind"]] + (" ze skosem" if l.get("tilt") else "") + (f", {l['beam']}°" if l["kind"] == "DL" else "") + (f", UGR {l['ugr']}" if l.get("ugr") else "")
        rows.append([l["id"], l["room"], t, f"{lm} / {sp['W']} W".replace(".", ","), f"{l['cct']}, CRI {l['cri']}", l["ip"], sp["grp"].replace(" (230 V)", ""),
                     sp["otw"] if sp["otw"] != "—" else ("natynk" if l["kind"] == "LIN" else "profil" if l["kind"] in ("LED", "MIR") else "—"), l["ctrl"]])
    yt = CS.table(sh, X0, y - 3, [("ID", 15), ("Pom.", 9), ("Typ", 27), ("lm / W", 24), ("Barwa / CRI", 27), ("IP", 8), ("Gr.", 7), ("Otwór", 13), ("Sterowanie", 36)],
                  rows, h=1.25, pad=0.55, lead=1.25)
    keep = [i for i in R.UNCHANGED if any(p["id"] == i and ((p["room"].startswith("2.")) == (floor == 1)) for p in src.SPEC["points"])]
    yy = yt - 3.5
    for w in L.wrap("Bez zmian względem rev2 (LED mebli, kinkiety, nocne): " + ", ".join(keep) + ("" if floor else "") +
                    ("; usunięta: " + ", ".join(f"{r[0]} — {r[2]}" for r in R.REMOVED if (r[1].startswith("2.")) == (floor == 1)) if any((r[1].startswith("2.")) == (floor == 1) for r in R.REMOVED) else ""),
                    1.3, 165):
        sh.t(w, X0, yy, 1.3, "S-OPISY")
        yy -= 2.3
    # koordynacja
    yy -= 2.5
    sh.t("KOORDYNACJA SUFITU Z INNYMI BRANŻAMI", X0, yy, 2.0, "S-OPISY", "OPIS-B")
    rows = []
    for did, (xy, why, reg) in R.MOVES.items():
        d = next((q for q in R.ceiling_devices() if q["id"] == did), None)
        if d and d["floor"] == floor:
            rows.append([did, f"({d['old'][0] / 1000:.2f}; {d['old'][1] / 1000:.2f}) → ({xy[0] / 1000:.2f}; {xy[1] / 1000:.2f})".replace(".", ","), why, reg])
    if floor == 0:
        rows.append(["N-1.10, N-1.09, AU01, AU02, DET04", "strefa dzienna", "zob. E4-11", "WS / WE"])
    yb = CS.table(sh, X0, yy - 3, [("Element", 20), ("Było → jest", 40), ("Dlaczego", 95), ("Rej.", 11)], rows, h=1.25, pad=0.55, lead=1.25)
    # legenda
    yl = yb - 5
    sh.t("LEGENDA", X0, yl, 2.0, "S-OPISY", "OPIS-B")
    leg = [("dl", "downlight 50–60° (ogólne)"), ("dl36", "downlight 24–36° (zadaniowe)"), ("lin", "oprawa liniowa"), ("led", "profil LED (karnisz / zabudowa)"),
           ("wall", "kinkiet"), ("night", "oprawa nocna dopuszkowa"), ("gk", "maskownica karnisza D1 / zabudowa TV D2"), ("vent", "nawiew / wywiew PW IS"),
           ("spk", "głośnik sufitowy"), ("det", "czujka / czujnik"), ("old", "położenie w rev2 → nowe"), ("ax", "oś wyznaczenia")]
    if floor == 1:
        leg[1] = ("dl36", "downlight; kreska = oprawa na skosie z kompensacją kąta")
        leg.append(("slope", "warstwica sufitu +2,20 / +1,90 / +1,50 (skos 30°)"))
    else:
        leg.append(("beam", "podciąg / nadciąg — bez puszek wtapianych"))
    yy = yl - 5
    for i, (k, s) in enumerate(leg):
        col, row = i % 2, i // 2
        px, py = X0 + 3 + col * 84, yy - row * 5.5
        cx, cy = sh.m(px, py)
        if k in ("dl", "dl36"):
            CS.sym_dl(msp, cx, cy, 30 if k == "dl36" else 60, LY["opr"])
            if floor == 1 and k == "dl36":
                L.line(msp, (cx + 95, cy + 95), (cx + 190, cy + 190), LY["opr"])
        elif k == "lin":
            L.rect(msp, cx - 180, cy - 45, cx + 180, cy + 45, LY["opr"])
            L.line(msp, (cx - 180, cy), (cx + 180, cy), LY["opr"])
        elif k == "led":
            CS.sym_led(msp, (cx - 180, cy), (cx + 180, cy), LY["led"])
        elif k in ("wall", "night"):
            sym_wall(msp, cx, cy, LY["opr"], night=k == "night")
        elif k == "gk":
            e = L.rect(msp, cx - 180, cy - 60, cx + 180, cy + 60, LY["gk"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        elif k == "beam":
            e = L.rect(msp, cx - 180, cy - 60, cx + 180, cy + 60, LY["gk"])
            e.dxf.linetype, e.dxf.ltscale = "PHANTOM", S * 0.3
        elif k == "vent":
            CS.sym_dev(msp, "nawiew", cx, cy, LY["dev"])
        elif k == "spk":
            CS.sym_dev(msp, "głośnik", cx, cy, LY["dev"])
        elif k == "det":
            CS.sym_dev(msp, "czujka", cx, cy, LY["dev"])
        elif k == "old":
            L.line(msp, (cx - 70, cy - 70), (cx + 70, cy + 70), LY["old"])
            L.line(msp, (cx - 70, cy + 70), (cx + 70, cy - 70), LY["old"])
            e = L.line(msp, (cx, cy), (cx + 200, cy), LY["old"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.2
        elif k == "slope":
            e = L.line(msp, (cx - 180, cy), (cx + 180, cy), LY["slope"])
            e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.25
        else:
            e = L.line(msp, (cx - 180, cy), (cx + 180, cy), LY["ax"])
            e.dxf.linetype, e.dxf.ltscale = "CENTER", S * 0.25
        sh.t(s, px + 6, py - 0.7, 1.35, "S-OPISY")
    yy = yy - ((len(leg) + 1) // 2) * 5.5 - 3
    sh.t("ZASADY", X0, yy, 2.0, "S-OPISY", "OPIS-B")
    rules = (["1. Każda oprawa na osi z mebla, drzwi lub strefy pracy; nawiewy, czujki i głośniki w tych samych osiach (rejestry WS / WE).",
              "2. Bez opraw punktowych nad głowami siedzących i leżących (łóżko, sofa, WC): ≥ 0,60 m w rzucie.",
              "3. Strop betonowy +2,80: puszki wtapiane wg wymiarów przed betonowaniem; bez puszek w obrysie belek; oprawy ≥ 0,40 m od nawiewów, ≥ 0,50 m od czujek.",
              "4. Bez sufitów podwieszanych: LED tylko w maskownicach karniszy (D1) i w zabudowie TV (D2) — detale na E4-11.",
              "5. Garaż: bez opraw w strefie otwartej bramy; oprawy IP65 w poprzek stanowisk."] if floor == 0 else
             ["1. Każda oprawa na osi z mebla, drzwi lub strefy pracy; nawiewy, czujki i głośniki w tych samych osiach (rejestry WS / WE).",
              "2. Skosy: oprawy na skosie tylko nad meblami (biurka, wanna, składowanie) z kompensacją kąta; w przejściach oprawy na suficie +2,50.",
              "3. Biurka: dwie oprawy w ćwiartkach długości blatu, nad środkiem jego głębokości — przed uczniem, nie nad głową; do 500 lx lampa biurkowa.",
              "4. Łazienka 2.03: wanna bez oprawy nad twarzą — LED półki pod skosem; kabina z oprawą IP65.",
              "5. Siłownia: oprawy liniowe UGR < 16 w pasie pod kalenicą, nad przejściami między urządzeniami — nie nad ćwiczącym."])
    yy -= 4.5
    for r in rules:
        for w in L.wrap(r, 1.3, 166):
            sh.t(w, X0, yy, 1.3, "S-OPISY")
            yy -= 2.3
        yy -= 0.3
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path, sh.window, dict(table_bottom=yt, rules_bottom=yy, moved_labels=moved)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for fl in (0, 1):
        print(build_rcp(fl))


# ---------------------------------------------------------------- wytyczne elektryczne (gniazda, LAN, sterowanie)
EMOVE = dict(e4.EMOVE)
ENEW = [r for r in e4.ENEW if r[0] not in ("GN84", "GN85")] + [
    ("GN84", "1.10", (8820, -13190), 270, "Świąteczne w maskownicy karnisza J3 (nad przeszkleniem HS)"),
    ("GN85", "1.09", (12860, -17150), 270, "Świąteczne w maskownicy karnisza S3 (nad przeszkleniem płd.)")]
# zmiany z rozwinięć E5 (kuchnia): nowe położenia i wysokości punktów
EH = {}                                                  # id → wysokość [cm] po E5
import e5 as _E5                                         # noqa: E402
import e5b as _E5B                                       # noqa: E402,F401 — punkty z rozwinięć łazienek
import e5c as _E5C                                       # noqa: E402,F401 — punkty ze ścian TV, wiatrołapu, śluzy
for _pid, (_xy, _h, _d, _rg, _sy) in _E5.E5_PTS.items():
    if _rg != "WE":
        continue
    EH[_pid] = round(_h / 10)
    _i = next((i for i, r in enumerate(ENEW) if r[0] == _pid), None)
    if _i is not None:
        ENEW[_i] = (_pid, ENEW[_i][1], _xy, round(_h / 10), _d)
    else:
        EMOVE[_pid] = (_xy, "E5: " + _d)
ECHG = [("GN59", "1.09", "gniazdo zwykłe → sterowane (lampa podłogowa do czytania przy szezlongu; sceny Kolacja / Goście)")]
CTRL = [("G4", "1.04", "osobny klawisz w stacji przy drzwiach (oprawa nad biurkiem) — wyjście z rezerwy IO1"),
        ("P02.3a–b", "2.02", "osobny klawisz przy drzwiach (oprawy nad biurkiem) — wyjście z rezerwy IO1 (RP1)"),
        ("P2.04.3a–b", "2.04", "osobny klawisz przy drzwiach — wyjście z rezerwy IO2 (RP1)"),
        ("P2.05.3a–b", "2.05", "osobny klawisz przy drzwiach — wyjście z rezerwy IO2 (RP1)"),
        ("K7", "2.01", "kinkiet do czytania: łącznik na kinkiecie + wyjście z rezerwy IO1 (scena Noc wył.)"),
        ("Ku4 + J4", "1.10–1.11", "oś komunikacji: nowy ściemniacz z rezerwy R-AUT; klawisze w stacjach KL10 / KL11"),
        ("S3 / S4", "1.09", "S3 karnisz PWM2.CH1-2 (bez dodatkowych kanałów), S4 zabudowa TV PWM2.CH3"),
        ("SM7, ŁP2.03.07", "1.07, 2.03", "LED zabudowy TV / półki przy wannie — kanały z rezerwy PWM (RPral, RP1)")]


def build_el(floor):
    num = "E4-03" if floor == 0 else "E4-04"
    P.LATER.clear()
    L.REV, L.STADIUM = "E4-B", "Stadium: KONCEPCJA • E4 rev. B — wytyczne elektryczne • 2026-12-10"
    doc, msp = e2c.load(floor)
    e2d.apply(floor, doc, msp)
    if floor == 0:
        import e5
        e5.apply_e5(msp)
    for lay in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy", "W_Numer_wyposazenia"):
        if lay in doc.layers:
            doc.layers.get(lay).rgb = (200, 200, 200)
    CH = "W-E4-ZMIANA"
    for nm, col in ((CH, 1), ("W-E4-ELEKTR", 5)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=18)
    sh = L.Sheet(msp, "A2", S, ORIGIN, num, "Wytyczne elektryczne — " + ("parter" if floor == 0 else "piętro"),
                 "Gniazda, LAN i sterowanie wg PW elektryki rev2 (ID zachowane); zmiany i nowe punkty E4 rev. B na czerwono — rejestr WE w E4B_oswietlenie.pdf")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(X0 - 4, 402)), cell=400.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    P.PL[0] = placer
    P.base_obstacles(msp, placer)
    for e in msp:
        if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "W_Numer_pomieszczenia":
            b = bbox.extents([e])
            placer.add_obstacle(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
    fl_rooms = lambda r: (r.startswith("2.")) == (floor == 1)
    pts = [p for p in src.rev2_points(None, floor) if p["layer"] in ("E-GNIAZDA", "E-LAN", "E-OSW-STEROWANIE") and not str(p["h"]).startswith("sufit")
           and not p["id"].startswith(("CAM", "AU0", "AP04"))]
    chg = {c[0] for c in ECHG}
    for p in pts:
        xy = EMOVE.get(p["id"], (p["xy"], ""))[0]
        x, y = xy
        lay = CH if (p["id"] in EMOVE or p["id"] in chg) else "W-E4-ELEKTR"
        if p["layer"] == "E-GNIAZDA":
            msp.add_arc((x, y), 80, 0, 180, dxfattribs={"layer": lay})
            L.line(msp, (x - 80, y), (x + 80, y), lay)
        elif p["layer"] == "E-LAN":
            L.rect(msp, x - 60, y - 60, x + 60, y + 60, lay)
        else:
            msp.add_circle((x, y), 60, dxfattribs={"layer": lay})
        lab = f"{p['id']} h{EH.get(p['id'], p['h'])}" if str(p["h"]).isdigit() else p["id"]
        if p["id"] in chg:
            lab += " (sterowane)"
        P.tag(msp, placer, [(lab, 1.35, "OPIS-W")], (x, y), r=100, color=1 if lay == CH else 5, rings=50)
    for nid, room, xy, h, desc in ENEW:
        if fl_rooms(room):
            x, y = xy
            msp.add_circle((x, y), 70, dxfattribs={"layer": CH})
            L.line(msp, (x - 70, y - 70), (x + 70, y + 70), CH)
            P.tag(msp, placer, [(f"{nid}" + (f" h{h}" if h else ""), 1.45, "OPIS-WB")], (x, y), r=100, color=1, rings=60)
    for e in list(msp):
        if e.dxf.layer in (CH, "W-E4-ELEKTR") and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
    P.flush()
    y = 400
    sh.t("WYTYCZNE ELEKTRYCZNE — ZMIANY E4 rev. B", X0, y, 2.3, "S-OPISY", "OPIS-B")
    y -= 5
    lines = ["◠ gniazdo (h w cm od posadzki)   ▭ LAN   ○ sterowanie (przycisk / panel)   ⊗ nowy punkt E4 (czerwony = zmiana).",
             "Osprzęt Simon 55 Line, kolor dobrany do tła (jasnoszary mat / kaszmir). Panele PoE poza strefami łazienkowymi; przyciski monostabilne przy wejściach.",
             "Oprawy, LED i urządzenia sufitowe — arkusze " + ("E4-01 i E4-11" if floor == 0 else "E4-02") + "."]
    rows = [[n, r, d] for n, r, xy, h, d in ENEW if fl_rooms(r)]
    rows += [[pid, next((q["room"] for q in src.SPEC["points"] if q["id"] == pid), ""), d] for pid, (xy, d) in EMOVE.items()
             if fl_rooms(next((q["room"] for q in src.SPEC["points"] if q["id"] == pid), "1."))]
    rows += [[i, r, d] for i, r, d in ECHG if fl_rooms(r)]
    for ln in lines:
        for w in L.wrap(ln, 1.5, 165):
            sh.t(w, X0, y, 1.5, "S-OPISY")
            y -= 2.8
        y -= 0.5
    y -= 2
    sh.t("Gniazda / LAN / punkty nowe i przesunięte", X0, y, 2.0, "S-OPISY", "OPIS-B")
    y = CS.table(sh, X0, y - 3, [("ID", 16), ("Pom.", 11), ("Opis", 139)], rows, h=1.35, pad=0.6)
    y -= 6
    sh.t("Sterowanie oświetlenia — zmiany względem rev2", X0, y, 2.0, "S-OPISY", "OPIS-B")
    crow = [[a, b, c] for a, b, c in CTRL if any(fl_rooms(r.strip()) for r in b.replace("–", ",").split(","))]
    y = CS.table(sh, X0, y - 3, [("Obwód", 24), ("Pom.", 16), ("Zmiana", 126)], crow, h=1.35, pad=0.6)
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path, sh.window


if __name__ == "__main__":
    for fl in (0, 1):
        print(build_el(fl))
