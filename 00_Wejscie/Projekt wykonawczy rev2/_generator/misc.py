# -*- coding: utf-8 -*-
"""E01 teren, E07.2 dach, E08 trasy, E13 LAN/SATEL, K00 legenda."""
import json
import math
import re

import ezdxf
from ezdxf.addons import Importer

import bglib as L
from bglib import Sheet, text, line, pline, rect, arrow, SPEC
import symbols
import plans as P

PTS = {p["id"]: p for p in SPEC["points"]}


_EXT = {}


def blk_box(doc, name, x, y, sc, pad=0.0):
    """Rzeczywisty obrys wstawionego bloku (bez obrotu) — przeszkoda dla etykiet."""
    from ezdxf import bbox as _bb
    if name not in _EXT:
        ents = [e for e in doc.blocks.get(name) if e.dxftype() not in ("ATTDEF",)]
        _EXT[name] = _bb.extents(ents) if ents else None
    ext = _EXT[name]
    if ext is None or not ext.has_data:
        return (x - 3 * sc, y - 3 * sc, x + 3 * sc, y + 3 * sc)
    return (x + ext.extmin.x * sc - pad, y + ext.extmin.y * sc - pad, x + ext.extmax.x * sc + pad, y + ext.extmax.y * sc + pad)


def T(msp, s, x, y, h, st="OPIS-W", al="LEFT", lay="E-OPISY", rot=0, color=None):
    return text(msp, s, (x, y), h, lay, st, al, rot=rot, color=color)


def import_floor(doc, floor, name):
    """Importuje podkład kondygnacji (bez elementów do pominięcia) jako blok."""
    src, smsp, rooms, walls = P.load_base(floor)
    imp = Importer(src, doc)
    blk = doc.blocks.new(name=name)
    ents = [e for e in smsp if e.dxf.layer not in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy")]
    imp.import_entities(ents, target_layout=blk)
    imp.finalize()
    for lay, (rgb, lw) in P.BASE_STYLE.items():
        if lay in doc.layers:
            doc.layers.get(lay).rgb = rgb
    return rooms, walls


# ----------------------------------------------------------------------------- E08 trasy
_PX, _PY = SPEC.get("pion", (2858.0, -8727.0))
ROUTES0 = {
    "T01": [(2280, -6450), (600, -6450), (600, -7400)],
    "T02": [(600, -7400), (600, -8300), (_PX, -8300), (_PX, _PY)],
    "T03": [(1200, -7500), (1200, -7100), (8700, -7100), (8700, -7900), (11500, -7900), (12170, -8140)],
}
ROUTES1 = {"T02": [(_PX, _PY), (_PX, -10300), (7970, -10300), (7970, -11250)]}


def build_routes():
    doc = L.new_doc()
    symbols.define_plan_blocks(doc)
    msp = doc.modelspace()
    S = 100.0
    rooms0, walls0 = import_floor(doc, 0, "BASE_K01")
    rooms1, walls1 = import_floor(doc, 1, "BASE_K02")
    sh = Sheet(msp, "A2", S, (-3400.0, -31600.0), "E08", "Trasy kablowe, pion i przepusty (1/…)",
               "Parter (lewa) i piętro (prawa) • koryta, rury, peszle, przejścia przez ściany fundamentowe P01–P07 • skala 1:100")
    DX1 = 19400.0  # przesunięcie piętra
    msp.add_blockref("BASE_K01", (0, 0))
    msp.add_blockref("BASE_K02", (DX1, 0))
    placer = L.Placer(bounds=(*sh.m(21, 128), *sh.m(408, 392)), cell=800.0)
    placer.add_obstacle(*sh.m(20, 380), *sh.m(410, 410))
    T(msp, "PARTER", -1000, 2600, 4.0 * S, "OPIS-B")
    T(msp, "PIĘTRO", DX1 + 2300, 2600, 4.0 * S, "OPIS-B")
    placer.add_obstacle(-1000, 2500, -1000 + L.text_width("PARTER", 4.0, "OPIS-B") * S, 2600 + 4.2 * S)
    placer.add_obstacle(DX1 + 2300, 2500, DX1 + 2300 + L.text_width("PIĘTRO", 4.0, "OPIS-B") * S, 2600 + 4.2 * S)
    labels = []

    def board(bid, dx=0.0):
        b = P.BOARDS[bid]
        x, y = b["xy"]
        rect(msp, x + dx - 250, y - 120, x + dx + 250, y + 120, "E-ROZDZIELNICE")
        hh = msp.add_hatch(dxfattribs={"layer": "E-ROZDZIELNICE"})
        hh.paths.add_polyline_path([(x + dx - 250, y - 120), (x + dx + 250, y - 120), (x + dx + 250, y + 120)], is_closed=True)
        hh.set_solid_fill()
        placer.add_obstacle(x + dx - 260, y - 130, x + dx + 260, y + 130)
        labels.append(([(bid + ("?" if b.get("hold") else ""), 2.0, "OPIS-B")], x + dx, y, 300))
    for bid in ("RG-E", "RG-A", "R-AUT", "RACK", "SATEL", "RPral", "LZ-S", "LZ-J"):
        board(bid)
    for bid in ("RP1", "AUDIO-2.07"):
        board(bid, DX1)

    def route(pts, rid, dx=0.0, lay="E-TRASY", w=0.9):
        pp = [(x + dx, y) for x, y in pts]
        pl = msp.add_lwpolyline(pp, dxfattribs={"layer": lay, "const_width": w * S})
        placer.add_polyline(pp, pad=w * S / 2 + 10)
        mx = (pp[len(pp) // 2 - 1][0] + pp[len(pp) // 2][0]) / 2
        my = (pp[len(pp) // 2 - 1][1] + pp[len(pp) // 2][1]) / 2
        labels.append(([(rid, 2.4, "OPIS-B")], mx, my, 0.6 * S))
    for rid, pts in ROUTES0.items():
        route(pts, rid)
    for rid, pts in ROUTES1.items():
        route(pts, rid + " (piętro)", DX1)
    # promieniste T04/T05/T06
    r0 = {r: p for r, p in rooms0}
    r1 = {r: p for r, p in rooms1}

    def spokes(src, rooms, rdict, rid, dx=0.0):
        sx, sy = P.BOARDS[src]["xy"]
        for r in rooms:
            if r in rdict:
                x, y = rdict[r]
                l = msp.add_line((sx + dx, sy), (x + dx, y - 300), dxfattribs={"layer": "E-TRASY-SYG", "lineweight": 18})
                l.dxf.ltscale = S * 0.5
                placer.add_segment((sx + dx, sy), (x + dx, y - 300), pad=20)
        labels.append(([(rid, 2.2, "OPIS-B")], sx + dx, sy - 300, 3.0 * S))
    spokes("RPral", ["1.01", "1.02", "1.04", "1.05", "1.06", "1.07", "1.08"], r0, "T04")
    spokes("R-AUT", ["1.09", "1.10", "1.11", "1.12", "1.13"], r0, "T05")
    spokes("RP1", ["2.01", "2.02", "2.03", "2.04", "2.05", "2.06"], r1, "T06", DX1)
    # pion
    for dx in (0.0, DX1):
        msp.add_blockref("PL_PION", (P.PION[0] + dx, P.PION[1]), dxfattribs={"layer": "E-PION", "xscale": S, "yscale": S})
        placer.add_obstacle(P.PION[0] + dx - 3.4 * S, P.PION[1] - 3.4 * S, P.PION[0] + dx + 3.4 * S, P.PION[1] + 3.4 * S)
    labels.append(([("PION: 2×Ø75 energia + 2×Ø75 sygnał, EI 60", 1.8, "OPIS-W")], P.PION[0], P.PION[1], 3.6 * S))
    labels.append(([("T08 ↑ dach (Ø32): C329, C330, C435", 1.8, "OPIS-W")], P.PION[0] + DX1, P.PION[1], 3.6 * S))
    labels.append(([("T09 ↑ PV DC do W10 (kanał metalowy, ≥10 cm od AC)", 1.7, "OPIS-W")], 4130, -6515, 2.0 * S))
    # przepusty
    pas_lab = []
    for ps in SPEC["passages"]:
        x, y = ps["xy"]
        msp.add_blockref("PL_PRZEPUST", (x, y), dxfattribs={"layer": "E-TRASY", "xscale": S, "yscale": S})
        ang = 90 if y > -1000 else (0 if x > 17000 else 180 if x < 500 else -90)
        ex, ey = x + 900 * math.cos(math.radians(ang)), y + 900 * math.sin(math.radians(ang))
        L.arrow(msp, (x, y), (ex, ey), 1.8 * S, "E-TEREN")
        placer.add_obstacle(x - 2.5 * S, y - 2.5 * S, x + 2.5 * S, y + 2.5 * S)
        placer.add_segment((x, y), (ex, ey), pad=30)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pas_lab.append(([(ps["id"], 2.2, "OPIS-B"), (ps["pipes"], 1.6, "OPIS-W")], ex, ey, 0.6 * S,
                        [(ca, sa), (ca - sa * 0.5, sa + ca * 0.5), (ca + sa * 0.5, sa - ca * 0.5)]))
    # nazwy pomieszczeń, potem pozostałe opisy
    for rid, (x, y) in rooms0:
        L.put_lines(msp, placer, [(rid, 2.0, "OPIS")], x, y, 0, S, layer="E-OPISY", color=8, prefer=[(0, 0.01)], leader=False)
    for rid, (x, y) in rooms1:
        L.put_lines(msp, placer, [(rid, 2.0, "OPIS")], x + DX1, y, 0, S, layer="E-OPISY", color=8, prefer=[(0, 0.01)], leader=False)
    for ls, x, y, r, pref in pas_lab:
        L.put_lines(msp, placer, ls, x, y, r, S, layer="E-TEREN", prefer=pref)
    for ls, x, y, r in labels:
        L.put_lines(msp, placer, ls, x, y, r, S, layer="E-TRASY")
    # panel: tabela tras i przepustów
    x0, y = 22.0, 122.0
    sh.t("TRASY KABLOWE (rozdz. 3.9 specyfikacji)", x0, y, 3.0, "E-OPISY", "OPIS-B")
    y -= 5
    col_w = 190.0
    ystart = y
    for k, r in enumerate(SPEC["routes"]):
        if k == 6:
            x0, y = 22.0 + col_w, ystart
        sh.t(r["id"], x0, y - 2.0, 2.0, "E-OPISY", "OPIS-B")
        yy = sh.para(f"{r['path']} — {r['content']}", x0 + 9, y, 1.65, col_w - 14, "E-OPISY", "OPIS-W", 1.38)
        yy = sh.para(f"Konstrukcja: {r['constr']}" + (f"; {r['note']}" if r["note"] not in ("—", "") else ""), x0 + 9, yy, 1.55, col_w - 14, "E-OPISY", "OPIS-W", 1.38)
        y = yy - 1.4
    x0, y = 412.0, 392.0
    sh.t("PRZEPUSTY P01–P07", x0, y - 3.0, 2.8, "E-OPISY", "OPIS-B")
    y -= 7
    for ps in SPEC["passages"]:
        sh.t(ps["id"], x0, y - 2.0, 2.0, "E-OPISY", "OPIS-B")
        y = sh.para(f"{ps['place']} • X;Y {int(ps['xy'][0])};{int(ps['xy'][1])} • {ps['pipes']} • {ps['cables']}", x0 + 9, y, 1.7, 160, "E-OPISY", "OPIS-W") - 1.2
    y -= 3
    for s in ["Rury PE z kołnierzem uszczelniającym — wykonać przed izolacją fundamentów; przepusty w ścianie oddzielenia pożarowego garaż/dom i w stropie uszczelnić masą EI 60.",
              "Energia i sygnał w osobnych korytach / rurach, odstęp ≥ 5 cm (PN-EN 50174-2); w posadzce tylko w rurach, nigdy w wylewce grzejnej nad pętlami.",
              "Strefy instalacyjne: pion 15 cm od narożników / ościeżnic, poziom 30 cm od sufitu i od posadzki."]:
        y = sh.para("• " + s, x0, y, 1.75, 166, "E-OPISY", "OPIS-W") - 0.8
    wins = [sh.window] + karty_pages(msp, -3400.0 + (594 + 40) * S, -31600.0, S)
    n = len(wins)
    for t_ in msp.query("TEXT"):
        if "/…)" in t_.dxf.text:
            t_.dxf.text = t_.dxf.text.replace("/…)", f"/{n})")
    fn = L.OUT / "E08.dxf"
    doc.saveas(str(fn))
    return fn, wins


KCOLS = [("Punkt", 24), ("Kabel", 16), ("Typ", 46), ("Zakończenie", 30), ("Obwód", 28)]


def karty_pages(msp, x_base, y_base, S):
    """Karty pomieszczeń: punkt → kabel → zakończenie → obwód (wszystkie pomieszczenia, numeracja rev2)."""
    HT = 2.5
    lh = HT * 1.34
    byroom = {}
    for p in SPEC["points"]:
        byroom.setdefault(p["room"], []).append(p)
    def rkey(r):
        if r.startswith("1."):
            return (0, r)
        if r.startswith("2."):
            return (1, r)
        return (2, r)
    blocks = []
    for r in sorted(byroom, key=rkey):
        rows = []
        for p in sorted(byroom[r], key=lambda q: q["id"]):
            cabs = [(p["cable"], p["type"], p["from"])] + [(e["cable"], e["type"], e["from"]) for e in p["extra_cables"]]
            cabs = [c for c in cabs if c[0] and c[0] != "—"] or [("—", "—", p["board"] if p["board"] not in ("", "—") else "—")]
            for k, (cab, typ, src) in enumerate(cabs):
                end = (f"← {src}" if src in PTS else (f"→ {src}" if src not in ("", "—") else "—"))
                circ = p["circuit"] if p["circuit"] not in ("", "—") else "—"
                pid = (p["id"] + ("?" if p.get("hold") else "")) if k == 0 else "  ·"
                vals = [pid, cab, typ, end, circ]
                wr = [L.wrap(v, HT, w - 1.4, "OPIS-W") or [""] for v, (_, w) in zip(vals, KCOLS)]
                rows.append((p, wr, max(len(x) for x in wr)))
        name = L.ROOM_NAMES.get(r, r)
        blocks.append((f"Karta {r} — {name}" if r[:2] in ("1.", "2.") else f"Karta {r}", rows))
    colw = sum(w for _, w in KCOLS)
    wins = []
    page = 0
    while blocks:
        page += 1
        X0 = x_base + (page - 1) * (594 + 40) * S
        sh = Sheet(msp, "A2", S, (X0, y_base), "E08", f"Karty pomieszczeń: punkt → kabel → zakończenie → obwód ({page + 1}/…)",
                   "Numeracja rev2 (zestawienia CSV rev2) • → rozdzielnica / urządzenie, ← mostek od punktu • kolor: zmiana rev2 • ? do potwierdzenia przez inwestora")
        cols = [(22.0, 390.0, 13.0), (22.0 + colw + 12, 390.0, 13.0), (22.0 + 2 * (colw + 12), 390.0, 92.0)]
        ci = 0
        x, y, ymin = cols[0]

        def header(x, y):
            xx = x
            for nm, w in KCOLS:
                sh.t(nm, xx + 0.8, y - HT - 0.4, HT, "E-OPISY", "OPIS-WB")
                xx += w
            sh.ln((x, y - HT - 1.6), (x + colw, y - HT - 1.6), "E-RAMKA-CIENKA")
            return y - HT - 2.8
        y = header(x, y)
        while blocks:
            title, rows = blocks[0]
            need = 2.8 * 1.5 + 1.5 + (rows[0][2] * lh if rows else 0)
            if y - need < ymin:
                ci += 1
                if ci >= len(cols):
                    break
                x, y, ymin = cols[ci]
                y = header(x, y)
            sh.t(title, x + 0.8, y - 3.2, 2.8, "E-OPISY", "OPIS-B")
            y -= 5.4
            while rows:
                p, wr, n = rows[0]
                if y - n * lh - 0.6 < ymin:
                    break
                col = L.REV_COLOR if p.get("rev2") else None
                xx = x
                for (nm, w), ls in zip(KCOLS, wr):
                    for i, s_ in enumerate(ls):
                        T(msp, s_, X0 + (xx + 0.8) * S, y_base + (y - (i + 1) * lh + 0.7) * S, HT * S,
                          "OPIS-WB" if nm == "Punkt" else "OPIS-W", color=col)
                    xx += w
                y -= n * lh + 0.3
                rows.pop(0)
            if rows:
                ci += 1
                if ci >= len(cols):
                    blocks[0] = (title + " (cd.)", rows)
                    break
                x, y, ymin = cols[ci]
                y = header(x, y)
                blocks[0] = (title + " (cd.)", rows)
            else:
                blocks.pop(0)
        wins.append(sh.window)
    return wins


# ----------------------------------------------------------------------------- E01 teren
def e01_transform():
    e1, e2 = (13277.0, -16227.0), (28976.0, -37041.0)
    k1, k2 = (-340.0, 340.0), (18150.0, -17830.0)
    ve = (e2[0] - e1[0], e2[1] - e1[1])
    vk = (k2[0] - k1[0], k2[1] - k1[1])
    s = math.hypot(*vk) / math.hypot(*ve)
    th = math.atan2(vk[1], vk[0]) - math.atan2(ve[1], ve[0])
    c, sn = math.cos(th) * s, math.sin(th) * s

    def tf(p):
        dx, dy = p[0] - e1[0], p[1] - e1[1]
        return (k1[0] + c * dx - sn * dy, k1[1] + sn * dx + c * dy)
    return tf


def build_site():
    doc = L.new_doc()
    symbols.define_plan_blocks(doc)
    msp = doc.modelspace()
    S = 150.0
    rooms0, walls0 = import_floor(doc, 0, "BASE_K01")
    sh = Sheet(msp, "A2", S, (-12000.0, -32500.0), "E01", "Plan terenu — instalacje zewnętrzne i doziemne",
               "WLZ, światłowód, bramy, furtka, oświetlenie ogrodu, nawadnianie, deszczówka, jacuzzi • położenia robocze — wytyczyć na Z01 przed wykopem (U10) • 1:150")
    msp.add_blockref("BASE_K01", (0, 0))
    tf = e01_transform()
    src = ezdxf.readfile(str(L.GEN / "podklady" / "E01_teren_wyk.dxf"))
    ref_segs = []
    if "A_Granice" not in doc.layers:
        doc.layers.add("A_Granice", color=8)
    for e in src.modelspace():
        if e.dxf.layer == "REF-PB" and e.dxftype() == "LINE":
            a, b = tf((e.dxf.start.x, e.dxf.start.y)), tf((e.dxf.end.x, e.dxf.end.y))
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            l = msp.add_line(a, b, dxfattribs={"layer": "A_Granice", "color": 8, "lineweight": 25})
            ref_segs.append((a, b))
    T(msp, "granice działki / pas drogowy / podjazd — orientacyjnie wg Z01 (E01 wykonawcy), do weryfikacji geodezyjnej",
      -9000, 13500, 1.8 * S, color=8)
    # punkty terenowe
    terrain = [p for p in SPEC["points"] if p["layer"] == "E-TEREN" and p["xy"]]
    blk = {"ZK": "PL_ZK", "FO": "PL_PRZEPUST", "BW": "PL_NAPED", "BW-S": "PL_KT", "FT-Z": "PL_SKRZ", "LIST": "PL_KT",
           "SZ": "PL_SKRZ", "SZ-R": "PL_SKRZ", "DZ-P": "PL_SKRZ", "DZ-S": "PL_ZA", "NAW": "PL_SKRZ", "GRUNT": "PL_SKRZ",
           "ROB": "PL_GN_H", "OG1": "PL_OPRAWA_OGR", "OG2": "PL_OPRAWA_OGR", "OG3": "PL_OPRAWA_OGR", "EL": "PL_KINKIET",
           "ŚW1": "PL_GN_H", "ŚW2": "PL_GN_H", "UZIOM": "PL_UZIOM", "DOL": "PL_SKRZ"}
    placer = L.Placer(bounds=(*sh.m(21, 12), *sh.m(322, 392)), cell=1200.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1]), *sh.m(sh.tb[2], sh.tb[3] + 2))
    for a, b in ref_segs:
        placer.add_segment(a, b, pad=20)
    for p in terrain + [PTS["JAC"], PTS["FT"], PTS["AGR"], PTS["AC-Z"], PTS["GN48"], PTS["W19"]]:
        x, y = p["xy"]
        b = blk.get(p["id"], "PL_SKRZ")
        if p["id"] == "FT":
            b = "PL_FT"
        if p["id"] in ("AGR", "GN48"):
            b = "PL_GN_3F" if p["id"] == "AGR" else "PL_GN_H"
        lay = "E-TEREN"
        msp.add_blockref(b, (x, y), dxfattribs={"layer": lay, "xscale": S, "yscale": S})
        placer.add_obstacle(*blk_box(doc, b, x, y, S, 0.3 * S))
    # trasy: od przepustów do punktów
    pas = {ps["id"]: ps["xy"] for ps in SPEC["passages"]}
    pas_labels = []
    groups = {"P01": ["ZK", "FO"], "P02": ["BW", "FT", "FT-Z", "LIST", "OG1"], "P03": ["SZ", "SZ-R", "EL", "ŚW1"],
              "P04": ["DZ-P", "DZ-S", "NAW", "GRUNT", "ROB"], "P05": [], "P06": ["JAC", "OG2", "OG3", "ŚW2"],
              "P07": ["AC-Z"]}
    for pid, ids in groups.items():
        px, py = pas[pid]
        msp.add_blockref("PL_PRZEPUST", (px, py), dxfattribs={"layer": "E-TRASY", "xscale": S, "yscale": S})
        placer.add_obstacle(px - 2.5 * S, py - 2.5 * S, px + 2.5 * S, py + 2.5 * S)
        pas_labels.append((pid, px, py))
        for i in ids:
            q = PTS[i]
            x, y = q["xy"]
            sig = "Cat.6" in q["type"] or "HDPE" in q["type"] or "U/UTP" in q["type"]
            lay = "E-TEREN-SYG" if sig else "E-TEREN"
            pts = [(px, py), (px, y), (x, y)] if abs(x - px) > 300 and abs(y - py) > 300 else [(px, py), (x, y)]
            pl = msp.add_lwpolyline(pts, dxfattribs={"layer": lay, "lineweight": 35})
            pl.dxf.ltscale = S * 0.5
            placer.add_polyline(pts, pad=30)
    for pid, px, py in pas_labels:
        L.put_lines(msp, placer, [(pid, 2.2, "OPIS-B")], px, py, 2.6 * S, S, layer="E-TRASY")
    # etykiety punktów
    for p in terrain + [PTS["JAC"], PTS["FT"], PTS["AGR"], PTS["AC-Z"], PTS["GN48"], PTS["W19"]]:
        x, y = p["xy"]
        cabs = [p["cable"]] + [e["cable"] for e in p["extra_cables"]]
        types = [p["type"]] + [e["type"] for e in p["extra_cables"]]
        l2 = " · ".join(f"{c} {t}" for c, t in zip(cabs, types) if c and c != "—")
        lines = [(p["id"] + ("?" if p.get("hold") else ""), 2.4, "OPIS-WB")]
        for ln in L.wrap(l2, 1.7, 70, "OPIS-W") if l2 else []:
            lines.append((ln, 1.7, "OPIS-W"))
        circ = p["circuit"] if p["circuit"] not in ("—", "") else ""
        if circ:
            lines.append((circ, 1.7, "OPIS-W"))
        L.put_lines(msp, placer, lines, x, y, 3 * S, S, layer="E-TEREN", step=1.0 * S, rings=60)
    # tabela punktów (prawa kolumna)
    x0, y = 330.0, 390.0
    sh.t("PRZYŁĄCZA I ODBIORNIKI TERENOWE (tab. 3.11)", x0, y, 3.0, "E-OPISY", "OPIS-B")
    y -= 5
    cols = [(0, "ID", 16), (16, "Opis", 100), (116, "Kabel", 22), (138, "Typ", 42), (180, "Obwód / sterowanie", 72)]
    for dx, s, _ in cols:
        sh.t(s, x0 + dx, y, 1.9, "E-OPISY", "OPIS-B")
    y -= 3.2
    for p in terrain + [PTS["JAC"]]:
        vals = [p["id"] + ("?" if p.get("hold") else ""), p["desc"], p["cable"], p["type"],
                ((p["circuit"] + " · ") if p["circuit"] not in ("—", "") else "") + p["ctrl"]]
        wr = [L.wrap(v, 1.6, w - 1.5, "OPIS-W") or [""] for v, (_, _, w) in zip(vals, cols)]
        col = L.REV_COLOR if p.get("rev2") else None
        for (dx, _, _), ls in zip(cols, wr):
            for i, s_ in enumerate(ls):
                text(msp, s_, sh.m(x0 + dx, y - i * 2.35), 1.6 * S, "E-OPISY", "OPIS-WB" if dx == 0 else "OPIS-W", color=col)
        y -= 2.35 * max(len(v) for v in wr) + 0.7
    y -= 3
    for s in ["Kable YKY w rurach osłonowych: energia Ø50–Ø110 (czerwone), sygnał Ø40 (niebieskie); głębokość 0,7 m, pod podjazdem 1,0 m; taśma ostrzegawcza 0,3 m nad rurą.",
              "Korytarz FO (HDPE Ø40) i rezerwy 2×DVK Ø50 równolegle z WLZ, w odległości ≥ 10 cm.",
              "Kable sygnałowe zewnętrzne Cat.6 PE żelowany; na obu końcach SPD-ETH (RACK / RG-A).",
              "Uziom fundamentowy otokowy FeZn 30×4 + 4 złącza kontrolne, R ≤ 10 Ω; LPS klasy III wg PN-EN 62305-3 (U8).",
              "WLZ YKY 5×16 Cu (C308) w rurze DVK Ø110 — moc przyłączeniowa 22 kW, zabezpieczenie przedlicznikowe 32 A gG, Δu = 0,37 % [rev2]."]:
        y = sh.para("• " + s, x0, y, 1.8, 250, "E-OPISY", "OPIS-W") - 0.6
    sh.t("N ↑", 300, 380, 6.0, "E-OPISY", "OPIS-B")
    fn = L.OUT / "E01.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


# ----------------------------------------------------------------------------- E07.2 dach
def build_roof():
    doc = L.new_doc()
    symbols.define_plan_blocks(doc)
    msp = doc.modelspace()
    S = 100.0
    sh = Sheet(msp, "A3", S, (-2600.0, -20200.0), "E07.2", "Rzut dachu — PV, LPS, maszt, ogrzewanie rynien",
               "Warstwa E-DACH • pola PV, zwody i przewody odprowadzające, maszt WS01/WS02/ANT2, RS-D2 • skala 1:100")
    src = ezdxf.readfile(str(L.GEN / "podklady" / "E07_dach_wyk.dxf"))

    def tf(p):
        return ((p[0] - 3097.0) / 0.9707 - 340.0, (p[1] + 25757.0) / 0.961 + 340.0)
    for e in src.modelspace():
        if e.dxftype() == "LINE" and e.dxf.layer in ("E-LPS", "E-PV-DC", "REF-PB") and e.dxf.start.y < -25000:
            a, b = tf((e.dxf.start.x, e.dxf.start.y)), tf((e.dxf.end.x, e.dxf.end.y))
            lay = {"E-LPS": "E-DACH", "E-PV-DC": "E-DACH", "REF-PB": "E-OPISY"}[e.dxf.layer]
            kw = {"color": 8} if lay == "E-OPISY" else {}
            l = msp.add_line(a, b, dxfattribs={"layer": lay, **kw})
            if e.dxf.layer == "E-LPS":
                l.dxf.linetype = "DASHED2"
                l.dxf.ltscale = S * 0.6
                l.dxf.lineweight = 35
    # elementy E-DACH ze specyfikacji
    placer = L.Placer(bounds=(*sh.m(21, 12), *sh.m(410, 282)), cell=600.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1]), *sh.m(sh.tb[2], sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(20, 10), *sh.m(228, 21))
    for e in msp.query("LINE"):
        placer.add_segment((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y), pad=20)
    roof_pts = {}
    for p in [q for q in SPEC["points"] if q["layer"] == "E-DACH"]:
        x, y = p["xy"]
        b = {"WS01": "PL_ANT", "WS02": "PL_ANT", "ANT2": "PL_ANT", "RS-D2": "PL_WYP_1F", "PV-DC": "PL_SKRZ", "LPS": "PL_UZIOM"}[p["id"]]
        msp.add_blockref(b, (x, y), dxfattribs={"layer": "E-DACH", "xscale": S, "yscale": S})
        placer.add_obstacle(*blk_box(doc, b, x, y, S, 0.3 * S))
        roof_pts[p["id"]] = (x, y)
    lps = [(3097, -25757), (11095, -25757), (21046, -29417), (21046, -43219), (12505, -43219), (3097, -35518)]
    zk = [tf(p) for p in lps]
    for (x, y) in zk:
        placer.add_obstacle(x - 2.6 * S, y - 2.6 * S, x + 2.6 * S, y + 2.6 * S)
    mx, my = roof_pts.get("WS01", (8300, -8000))
    L.put_lines(msp, placer, [("MASZT h ≥ 1,5 m nad kalenicą, w strefie ochronnej LPS:", 1.9, "OPIS-WB"),
                              ("WS01 stacja pogodowa RS-485 (C329 → GW-RA)", 1.6, "OPIS-W"),
                              ("WS02 anemometr progowy + deszcz NO (C435 → R-AUT IO2.DI05; C436 → RPral IO3.DI09)", 1.6, "OPIS-W"),
                              ("ANT2 router LTE/5G PoE (C330 → RACK, SPD-ETH)", 1.6, "OPIS-W"),
                              ("przepust dachowy z kołnierzem; T08 rura Ø32 przez PION", 1.6, "OPIS-W")], mx, my, 3.2 * S, S,
                layer="E-DACH", rings=80)
    rx, ry = roof_pts.get("RS-D2", (4300, -200))
    L.put_lines(msp, placer, [("RS-D2 kabel grzejny rynien garażu 30 W/m ≈ 20 m", 1.7, "OPIS-WB"),
                              ("RG-Q17 RCBO B10 • IO1.DO08 (T < +3 °C i opad) + termostat oblodzeniowy • C331 YDYp 3×1,5", 1.5, "OPIS-W")],
                rx, ry, 3.2 * S, S, layer="E-DACH", rings=80)
    yy = -18300.0
    for s in ["PV-DC: 3 pola (PV1–PV3), 12–15 kWp, H1Z2Z2-K 6 mm² (C332) → W10; SPD DC + rozłącznik DC przy falowniku; oznakowanie PSP; uzgodnienie ppoż. (U7).",
              "LPS klasy III: zwody na kalenicy i krawędziach (linia przerywana), 6 przewodów odprowadzających, złącza kontrolne ZK1–ZK6 h 50 cm; odstęp separacyjny s od PV; projekt LPS wg PN-EN 62305-3 (U8).",
              "Obrys dachu i pola PV wg rzutu dachu wykonawcy (A03) — orientacyjnie; położenie modułów wg projektu PV."]:
        for ln in L.wrap(s, 1.6, 196, "OPIS-W"):
            T(msp, ln, 0, yy, 1.6 * S, lay="E-DACH")
            yy -= 1.6 * 1.4 * S
    for k, (x, y) in enumerate(zk):
        msp.add_blockref("PL_UZIOM", (x, y), dxfattribs={"layer": "E-DACH", "xscale": S * 0.8, "yscale": S * 0.8})
        L.put_lines(msp, placer, [(f"ZK{k+1}", 1.6, "OPIS-WB")], x, y, 2.6 * S, S, layer="E-DACH")
    fn = L.OUT / "E07.2.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


# ----------------------------------------------------------------------------- E13 LAN / SATEL
def build_lan():
    doc = L.new_doc()
    symbols.define_schem_blocks(doc)
    msp = doc.modelspace()
    sh = Sheet(msp, "A3", 1.0, (0, 0), "E13.1", "Sieć LAN / PoE — schemat strukturalny i RACK",
               "RACK 19″ 22U (1.14), switche SW-A (PoE) i SW-B (automatyka/LAN), uplinki SW-DIN, VLAN, SPD-ETH, UPS")
    t = lambda s, x, y, h=1.8, st="OPIS-W", al="LEFT": text(msp, s, (x, y), h, "S-OPISY", st, al)

    def bx(x1, y1, x2, y2, title, ls=()):
        rect(msp, x1, y1, x2, y2, "S-APARATY")
        t(title, x1 + 1.2, y2 - 3.0, 1.9, "OPIS-WB")
        for k, s in enumerate(ls):
            t(s, x1 + 1.2, y2 - 5.6 - k * 2.3, 1.5)
    bx(24, 240, 64, 262, "ONT + przełącznica FO", ["HDPE Ø40, C307", "z granicy działki"])
    bx(80, 236, 126, 266, "Router / firewall", ["WAN1 FO, WAN2 LTE (ANT2)", "VLAN, DHCP, DNS lokalny", "WireGuard (bez przekierowań)"])
    line(msp, (64, 251), (80, 251), "S-PRZEWODY")
    bx(150, 222, 214, 270, "SW-A  PoE+ 24 × 1 GbE", ["budżet ≥ 400 W, 2–4 × SFP+", "AP01–AP04 (C198–C201)", "CAM01–CAM07 (C220–C226)",
                                                  "FT (C309), PN1–PN4, HA1, ZB01", "ANT2 (C330), uplinki A z SW-DIN"])
    bx(150, 168, 214, 214, "SW-B  48 × 1 GbE", ["LAN01–LAN08 (C203–C218, C381/382)", "HA-SRV, NVR, NAS, ETHM-1 (C305)",
                                              "wzmacniacze audio, GW, liczniki", "uplinki B z SW-DIN"])
    pline(msp, [(126, 251), (138, 251), (138, 246), (150, 246)], "S-PRZEWODY")
    pline(msp, [(138, 251), (138, 191), (150, 191)], "S-PRZEWODY")
    line(msp, (182, 222), (182, 214), "S-PRZEWODY")
    t("RSTP", 184, 217.5, 1.5)
    ys = 150
    for k, (sw, a, b, loc) in enumerate([("SW-DIN-RG", "C440", "C441", "RG-A, garaż"), ("SW-DIN-RA", "lokalnie", "lokalnie", "R-AUT, 1.14"),
                                         ("SW-DIN-RPral", "C021", "C022", "RPral, 1.03"), ("SW-DIN-RP1", "C189", "C437", "RP1, 2.07")]):
        x = 24 + k * 50
        bx(x, ys - 20, x + 44, ys, sw, [loc, "24 V DC, RSTP, VLAN", f"↑A {a}  ↑B {b}"])
        pline(msp, [(x + 14, ys), (x + 14, ys + 8), (146, ys + 8), (146, 240), (150, 240)], "S-STER")
        pline(msp, [(x + 30, ys), (x + 30, ys + 4), (148, ys + 4), (148, 180), (150, 180)], "S-STER")
    t("Moduły ESP (IO, PWM, GW) na portach lokalnych SW-DIN; 2 uplinki do SW-A i SW-B (D3). Wariant oszczędnościowy: 1 switch w RACK, 1 uplink.", 24, 124, 1.6)
    # RACK
    rx = 240
    rect(msp, rx, 110, rx + 50, 270, "S-APARATY")
    t("RACK 19″ 22U, gł. 600", rx + 1, 272, 1.9, "OPIS-WB")
    units = ["przełącznica FO + ONT", "router / firewall", "SW-A PoE+ 24p", "SW-B 48p", "patchpanel PP01–PP24", "patchpanel PP25–PP48",
             "panel SPD-ETH 8×RJ45", "HA-SRV (półka)", "NVR (2U)", "", "wzmacniacze audio 1–3", "UPS 2 kVA (2U)", "", "PDU 8×C13",
             "panel wentylatorów 35 °C", "rezerwa", "rezerwa", "rezerwa", "rezerwa", "rezerwa", "rezerwa", "rezerwa"]
    for k in range(22):
        y1 = 268 - (k + 1) * 7.0
        rect(msp, rx + 3, y1, rx + 47, y1 + 7.0, "S-TABELA")
        t(f"{k+1:2d}", rx + 4, y1 + 2.4, 1.5, "OPIS-WB")
        if units[k]:
            t(units[k], rx + 9, y1 + 2.4, 1.6)
    # VLAN
    vx, vy = 300, 268
    t("VLAN", vx, vy, 2.2, "OPIS-B")
    for k, (v, n, m, i) in enumerate([("10", "MGMT", "switche, router, UPS, SW-DIN, AP", "nie"), ("20", "LAN", "komputery, TV, telefony", "tak"),
                                      ("30", "IoT", "moduły ESP, GW, ETHM-1, LS, PC, AHU, EV, falownik", "nie — tylko z HA-SRV"),
                                      ("40", "CCTV", "kamery, NVR, FT (SIP)", "nie"), ("50", "GUEST", "Wi-Fi gości", "tak, izolacja"),
                                      ("60", "SERW", "HA-SRV, NAS, MQTT", "aktualizacje")]):
        y = vy - 4 - k * 5.4
        t(f"{v}  {n}", vx, y, 1.8, "OPIS-WB")
        t(m, vx + 18, y, 1.5)
        t("internet: " + i, vx + 18, y - 2.2, 1.4)
    y = 226
    for s in ["SPD-ETH (13 szt.): kable zewnętrzne CAM01–CAM06, FT, AP04, ANT2, WS01/WS02, BW-S, SZ, DZ-S, GRUNT, LIST — 8 w RACK, 5 w RG-A/R-AUT; ekran/PE do LEP 1.14.",
              "UPS online 2 kVA: autonomia ≥ 60 min przy 300 W; styk UPS-OK → RG/IO2.DI06; karta SNMP/NUT.",
              "Okablowanie Cat.6 U/UTP klasy E — certyfikacja 100 % torów (permanent link), opis portu patchpanelu = ID kabla Cxxx.",
              "NVR lokalny ONVIF S/T, 2×HDD RAID1, zapis 30 dni, bez chmury; dostęp zdalny tylko przez VPN.",
              "Adresacja statyczna / rezerwacje DHCP dla VLAN 30/40; OTA ESPHome tylko z HA-SRV."]:
        for i, ln in enumerate(L.wrap(s, 1.7, 105, "OPIS-W")):
            t(("• " if i == 0 else "   ") + ln, 300, y, 1.7)
            y -= 2.4
        y -= 0.6
    fn = L.OUT / "E13.1.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


def build_satel():
    doc = L.new_doc()
    symbols.define_schem_blocks(doc)
    msp = doc.modelspace()
    sh = Sheet(msp, "A3", 1.0, (0, 0), "E13.2", "System alarmowy SATEL — schemat blokowy i przydział linii",
               "INTEGRA 64 Plus + ETHM-1 Plus + 6 × INT-E + INT-ORS • linie Z01–Z51, wyjścia OUT1–OUT6 • stopień 2 (PN-EN 50131)")
    t = lambda s, x, y, h=1.7, st="OPIS-W", al="LEFT": text(msp, s, (x, y), h, "S-OPISY", st, al)
    rect(msp, 24, 196, 96, 266, "S-APARATY")
    t("SATEL INTEGRA 64 Plus", 26, 262, 2.1, "OPIS-WB")
    for k, s in enumerate(["obudowa OPU-4 P (1.14), h 150 cm", "zasilacz 40 VA + akumulator 17 Ah", "ETHM-1 Plus (C305 → SW-B, VLAN 30)",
                           "→ integracja HA (natywna)", "INT-ORS: OUT4/OUT5/OUT6 → rozdzielnice", "6 × INT-E (ekspandery wejść)",
                           "manipulatory: MAN01 (szafa 1.01), MAN02 (1.14)", "kontroler wejścia Dz1: KD01 (C292), KD02 (C293)", "RG-Q36 RCBO B6 (szyna B1)"]):
        t(s, 26, 258 - k * 2.6, 1.55)
    rows = []
    for p in SPEC["points"]:
        mz = re.search(r"Z(\d\d)", p["ctrl"])
        if p["layer"] in ("E-SATEL", "E-TEREN") and mz and (p["layer"] == "E-SATEL" or "SATEL" in p["ctrl"]):
            d = p["desc"] if p["desc"] not in ("—", "") else p["note"]
            rows.append(("Z" + mz.group(1), p["id"], d.split(".")[0], p["cable"], p["type"]))
    rows.append(("Z49", "W7", "Krańcówka zaworu W7 (zamknięty)", "C120", "YTKSY 3×2×0,8"))
    rows.sort()
    x0, y0 = 104, 268
    t("Linie (wejścia) — przydział", x0, y0, 2.1, "OPIS-WB")
    y = y0 - 4
    col = 0
    for z, pid, d, c, ty in rows:
        xx = x0 + col * 152
        t(z, xx, y, 1.6, "OPIS-WB")
        t(pid, xx + 9, y, 1.6, "OPIS-WB")
        t(f"{c} {ty}", xx + 104, y, 1.45)
        for i, ln in enumerate(L.wrap(d, 1.45, 78, "OPIS-W")):  # pełny opis, bez ucinania [rev2]
            t(ln, xx + 24, y, 1.45)
            y -= 2.55
        if y < 120:
            y = y0 - 4
            col += 1
    t("Wyjścia", 24, 190, 2.1, "OPIS-WB")
    outs = [("OUT1/OUT2", "SY01 sygnalizator zewn. SP-4003 (C294); W7 zawór — zamknięcie (C120, 12 V z akum.)"),
            ("OUT3", "SY02 sygnalizator wewn. SPW-220, hol 2.01 (C295)"),
            ("OUT4 (INT-ORS)", "PIR02 → RPral/IO1.DI09 — światło nocne korytarza (C396)"),
            ("OUT5 (INT-ORS)", "STOP rekuperatora HV02 przy alarmie DET (C433) — sprzętowo"),
            ("OUT6 (INT-ORS)", "PIR06/PIR07 → RP1/IO1.DI10/DI11 — światło nocne holu (C397)")]
    yo = 185.0
    for o, d in outs:
        t(o, 24, yo, 1.6, "OPIS-WB")
        for i, ln in enumerate(L.wrap(d, 1.5, 52, "OPIS-W")):
            t(ln, 46, yo - i * 2.2, 1.5)
        yo -= 2.2 * max(1, len(L.wrap(d, 1.5, 52, "OPIS-W"))) + 1.2
    y = yo - 3
    for s in ["Czujki pożarowe DET01–DET08: linie 24 h z pamięcią alarmu, czujki 4-przewodowe, kabel YTDY 6×0,5.",
              "Zalanie ZA01–ZA08 (Z34–Z41) → OUT → zamknięcie W7 ≤ 15 s; krańcówki W7 → Z49 i R-AUT/IO2.DI07/DI08 [rev2: ZA08].",
              "Kontaktrony YTKSY 2×2×0,5; BR01+BR02 jednym kablem C257 YTKSY 4×2×0,5 (Z21 zamknięta, Z51 otwarta).",
              "Autonomia ≥ 12 h z akumulatora; test alarmu z akumulatora przy odbiorze (rozdz. 5.2)."]:
        for i, ln in enumerate(L.wrap(s, 1.6, 74, "OPIS-W")):
            t(("• " if i == 0 else "   ") + ln, 24, y, 1.6)
            y -= 2.3
        y -= 0.5
    fn = L.OUT / "E13.2.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


# ----------------------------------------------------------------------------- K00 legenda
def build_legend():
    doc = L.new_doc()
    symbols.define_plan_blocks(doc)
    symbols.define_schem_blocks(doc)
    msp = doc.modelspace()
    sh = Sheet(msp, "A3", 1.0, (0, 0), "K00", "Legenda symboli i zasady oznaczeń",
               "Symbole rzutów wg PN-EN 60617-11 (+ legenda K00 / Konstruktorska W-04), symbole schematów wg PN-EN 60617-2/-6/-7, warstwy CAD wg rozdz. 3.0")
    t = lambda s, x, y, h=1.8, st="OPIS-W", al="LEFT", lay="E-OPISY": text(msp, s, (x, y), h, lay, st, al)
    t("RZUTY (1:50, symbole skalowane ×50)", 22, 266, 2.4, "OPIS-B")
    y = 260
    col = 0
    for blk, desc in P.LEGEND_TEXT.items():
        x = 22 + col * 132
        wall = blk in ("PL_GN", "PL_GN_H", "PL_GN_3F", "PL_KL", "PL_PANEL", "PL_WYP_1F", "PL_WYP_3F", "PL_NAPED", "PL_TS",
                       "PL_TH", "PL_RJ", "PL_KINKIET", "PL_OSW_NOC", "PL_CZ_SCIANA")
        msp.add_blockref(blk, (x + 5, y - (2.4 if wall else 0) - 0.4), dxfattribs={"layer": "E-OPISY", "xscale": 1.0, "yscale": 1.0})
        for i, ln in enumerate(L.wrap(desc, 1.65, 112, "OPIS-W")[:2]):
            t(ln, x + 12, y - 0.8 - i * 2.3, 1.65)
        y -= 6.8
        if y < 134:
            y = 260
            col += 1
    t("SCHEMATY (PN-EN 60617)", 22, 128, 2.4, "OPIS-B")
    sch = [("S_CB", "wyłącznik nadprądowy (MCB) B/C In"), ("S_RCD", "wyłącznik różnicowoprądowy RCD 30 mA"),
           ("S_RCBO", "wyłącznik różnicowonadprądowy RCBO"), ("S_QS", "rozłącznik izolacyjny"), ("S_FUSE", "bezpiecznik topikowy"),
           ("S_K", "zestyk stycznika (K-B2, K-OK)"), ("S_NO", "zestyk zwierny przekaźnika (DO)"), ("S_NC", "zestyk rozwierny (TK01)"),
           ("S_PRZEL", "przełącznik I-0-II (QS-B1, QS-B2)"), ("S_SPD", "ogranicznik przepięć SPD"), ("S_CT", "przekładnik prądowy (CT)"),
           ("S_KWH", "licznik energii"), ("S_COIL", "cewka stycznika / przekaźnika"), ("S_INV", "falownik / przekształtnik"),
           ("S_PSU", "zasilacz AC/DC"), ("S_BAT", "bateria / akumulator"), ("S_PV", "generator PV"), ("S_EARTH", "uziemienie"),
           ("S_LAMP", "odbiornik — oprawa"), ("S_GN", "odbiornik — gniazdo"), ("S_M", "silnik / napęd"), ("S_R", "grzejnik / odbiornik rezyst."),
           ("S_ROZDZ", "podrozdzielnica")]
    y = 118
    col = 0
    for blk, desc in sch:
        x = 22 + col * 70
        sc = 0.55 if blk in ("S_INV", "S_PV") else 0.75
        msp.add_blockref(blk, (x + 4, y - (6 if blk in ("S_LAMP", "S_GN", "S_M", "S_R", "S_ROZDZ", "S_INV", "S_PV", "S_BAT", "S_EARTH", "S_COIL") else 4.5) + (6 if blk in ("S_LAMP", "S_GN", "S_M", "S_R", "S_ROZDZ") else 0)),
                         dxfattribs={"layer": "S-APARATY", "xscale": sc, "yscale": sc})
        t(desc, x + 10, y - 2.0, 1.6)
        y -= 8.0
        if y < 64:
            y = 118
            col += 1
    # zasady oznaczeń
    x0 = 306
    y = 152
    t("ZASADY OZNACZEŃ", x0, y, 2.4, "OPIS-B")
    rules = ["Punkt: ID (np. K4a, GN53, KL3) — ciągłość numeracji wykonawcy; (nowy) = punkt dodany w specyfikacji v1.0.",
             "Obwód: <rozdzielnica>-Qnn (RG-Q01, RA-Q09, RPral-Q05, RP1-Q21).",
             "Adres: <rozdzielnica>/<jednostka>.<kanał> — IO1.DO05, PWM2.CH3, DIM1.O1, IO2.DI07, PWM1.IN2.",
             "Kabel: Cxxx — ten sam numer na rzucie, w zestawieniu kabli i na opaskach obu końców.",
             "Grupy LED: A (PWM centralny + LZ), B (230 V z DO + zasilacz lokalny), C (PWM po Cat.6 do repeatera LZ-S/LZ-J).",
             "Szyny: N — sieć; B1 — backup krytyczny (EPS/agregat); B2 — backup komfortowy (K-B2, ZRZUT).",
             "Kolor czerwony z dopiskiem [rev2] — zmiana rev2 wg zlecenia inwestora z 2026-12-06 (rejestr zmian: rozdz. 8). Rzuty E02–E07 drukowane monochromatycznie, w kolorze tylko [rev2].",
             "Znak „?” przy ID — element wstrzymany, do potwierdzenia przez inwestora (rozdz. 8.4).",
             "Czujniki temperatury TS: S — sterujący strefę listwy LS01–LS03, P — pomiarowy; ukryte pod zaślepką, bez lokalnej nastawy.",
             "Kolory szyn na E10/E11 i ramek rzędów na E14: N niebieski, B1 zielony, B2 pomarańczowy, SELV fioletowy.",
             "Wysokości h w cm od posadzki wykończonej do osi puszki."]
    y -= 4
    for s in rules:
        for i, ln in enumerate(L.wrap(s, 1.65, 100, "OPIS-W")):
            t(("• " if i == 0 else "   ") + ln, x0, y, 1.65)
            y -= 2.3
        y -= 0.4
    # warstwy
    y = 260
    x0 = 290
    t("WARSTWY CAD (rozdz. 3.0)", x0, 266, 2.4, "OPIS-B")
    for name, (aci, lt, lw, desc) in list(L.SPEC_LAYERS.items())[:16]:
        rect(msp, x0, y - 1.6, x0 + 4, y + 0.8, name)
        line(msp, (x0, y - 0.4), (x0 + 4, y - 0.4), name)
        t(f"{name}  (ACI {aci}, {lt})", x0 + 6, y - 1.2, 1.55, "OPIS-WB")
        t(desc, x0 + 6, y - 3.4, 1.4)
        y -= 6.2
    fn = L.OUT / "K00.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["routes", "site", "roof", "lan", "satel", "legend"]
    fns = {"routes": build_routes, "site": build_site, "roof": build_roof, "lan": build_lan, "satel": build_satel,
           "legend": build_legend}
    res = {}
    for w in which:
        fn, win = fns[w]()
        paper = "A2" if w in ("routes", "site") else "A3"
        scale = {"routes": 125, "site": 150, "roof": 100}.get(w, 1)
        if isinstance(win[0][0], list):
            res[fn.stem] = {"dxf": str(fn), "pages": win, "paper": paper, "scale": 100}
        else:
            res[fn.stem] = {"dxf": str(fn), "window": win, "paper": paper, "scale": scale}
        print(fn.name)
    wf = L.OUT / "windows.json"
    old = json.loads(wf.read_text()) if wf.exists() else {}
    old.update(res)
    wf.write_text(json.dumps(old, indent=1))
