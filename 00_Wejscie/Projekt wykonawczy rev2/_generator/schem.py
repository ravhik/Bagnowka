# -*- coding: utf-8 -*-
"""Schematy zasadnicze (jednokreskowe) rozdzielnic E10–E11, A3 1:1 (mm papieru).

Symbole wg PN-EN 60617 (bloki S_*). Każdy odpływ = kolumna: aparat(y) → przewód → odbiornik,
pod nią tabela: obwód, faza, zabezpieczenie, RCD, przewód, kable, L, P, Δu.
"""
import json
import math
import re
import sys
from collections import defaultdict

import bglib as L
from bglib import Sheet, text, line, pline, rect, arrow, SPEC
import symbols

CIRC = {c["id"]: c for c in SPEC["circuits"]}
CIRC1 = {c["id"]: c for c in L.SPEC1["circuits"]}
KZN = {d["circuit"]: d for d in SPEC.get("devices", {}).get("K-ZN", [])}
RED = L.REV_COLOR


def changed(cid, field):
    a, b = CIRC.get(cid, {}).get(field), CIRC1.get(cid, {}).get(field)
    return cid not in CIRC1 or a != b


def bus_legend(msp, x, y, max_x=None):
    """Legenda kolorów szyn; przy max_x pozycje przenoszone do kolejnego wiersza. Zwraca y ostatniego wiersza."""
    text(msp, "Kolory szyn (wspólne z E14):", (x, y), 1.7, "S-OPISY", "OPIS-WB")
    x0 = x + L.text_width("Kolory szyn (wspólne z E14):", 1.7, "OPIS-WB") + 3
    xx = x0
    for k in ("N", "B1", "B2", "SELV"):
        wk = 9.5 + L.text_width(L.BUS_NAME[k], 1.6, "OPIS-W")
        if max_x is not None and xx + wk > max_x and xx > x0:
            y -= 2.8
            xx = x0
        line(msp, (xx, y + 0.8), (xx + 8, y + 0.8), "S-SZYNY", lineweight=70, color=L.BUS_COL[k])
        text(msp, L.BUS_NAME[k], (xx + 9.5, y), 1.6, "S-OPISY", "OPIS-W")
        xx += wk + 5
    return y
POINTS = SPEC["points"]
CAB_BY_CIRC = defaultdict(list)
for c in SPEC["cables"]:
    for cid in re.findall(r"(?:RG|RA|RPral|RP1)-Q\d\d", c["circuit"]):
        CAB_BY_CIRC[cid].append(c)

GAMMA = 56.0
PITCH = 15.0
Y_BUS, Y_GRP, Y_SUB, Y_DEV, Y_LOAD = 236.0, 216.0, 210.0, 186.0, 150.0
TAB_TOP, ROW_H = 138.0, 6.2
ROWS = ["Obwód", "Faza", "Zabezp.", "RCD / gr.", "Przewód", "Kable / Lmax", "P [kW]", "Δu [%]"]


def parse_cable(t):
    m = re.search(r"(\d)\s*[×x]\s*(\d+(?:,\d+)?)", t or "")
    if not m:
        return None, None
    return int(m.group(1)), float(m.group(2).replace(",", "."))


def lmax(cid):
    ls = [float(c["len"]) for c in CAB_BY_CIRC.get(cid, []) if re.fullmatch(r"\d+(\.\d+)?", str(c["len"]))]
    return max(ls) if ls else None


def du_pct(p_kw, Lm, S, three):
    if not (p_kw and Lm and S):
        return None
    if three:
        return 100.0 * p_kw * 1000 * Lm / (GAMMA * S * 400.0 ** 2)
    return 200.0 * p_kw * 1000 * Lm / (GAMMA * S * 230.0 ** 2)


def io_outputs(cid):
    """Wyjścia przekaźnikowe modułów zasilane z obwodu (np. IO1.DO01–DO07)."""
    outs = defaultdict(set)
    for p in POINTS:
        if p["circuit"] != cid:
            continue
        for m in re.finditer(r"(IO\d|DIM\d)\.(DO|O)(\d+)", p["ctrl"]):
            outs[m.group(1)].add(int(m.group(3)))
    res = []
    for unit, s in sorted(outs.items()):
        s = sorted(s)
        pre = "DO" if unit.startswith("IO") else "O"
        res.append(f"{unit}.{pre}{s[0]:02d}" + (f"–{s[-1]:02d}" if len(s) > 1 else ""))
    return ", ".join(res)


def load_block(desc):
    d = desc.lower()
    if re.search(r"zasilanie (sekcji|rpral|rp1)", d):
        return "S_ROZDZ", None
    if "oświetlenie" in d:
        return "S_LAMP", None
    if re.search(r"lz\d|ps24|zasilacz|transformator", d):
        return "S_PSU", None
    if re.search(r"napęd|brama|pompa|sprężarka|robot|klimatyzator|rekuperator|bieżnia", d):
        return "S_M", None
    if re.search(r"grzałka|grzejnik|sauna|płyta|grzanie|piekarnik", d):
        return "S_R", None
    if re.search(r"falownik", d):
        return "S_INV_SMALL", None
    if re.search(r"wallbox", d):
        return "S_ODB", "EV"
    if re.search(r"rack|ups", d):
        return "S_ODB", "UPS"
    if re.search(r"satel", d):
        return "S_ODB", "SAT"
    if re.search(r"listwa co", d):
        return "S_ODB", "LS"
    if re.search(r"automatyka", d):
        return "S_ODB", "PC"
    if re.search(r"furtka", d):
        return "S_ODB", "FT"
    if re.search(r"rezerwa wallbox", d):
        return "S_ODB", "W9"
    return "S_GN", None


class Col:
    def __init__(self, cid, group=None, own_rcd=None):
        self.c = CIRC[cid]
        self.cid = cid
        self.group = group
        self.own_rcd = own_rcd


def ins(msp, name, x, y, sx=1.0, sy=None, rot=0.0, layer="S-APARATY"):
    return msp.add_blockref(name, (x, y), dxfattribs={"layer": layer, "xscale": sx, "yscale": sy or sx,
                                                       "rotation": rot})


def slashes(msp, x, y, n, layer="S-PRZEWODY"):
    for i in range(n):
        yy = y + (i - (n - 1) / 2) * 1.3
        line(msp, (x - 1.2, yy - 0.6), (x + 1.2, yy + 0.6), layer)


def vtext(msp, s, x, y, h=1.9, layer="S-OPISY", style="OPIS-W"):
    text(msp, s, (x, y), h, layer, style, "LEFT", rot=90)


def short_rcd(r):
    r = r.replace("RCBO 30 mA A (osobny)", "RCBO 30mA A")
    r = r.replace("RCBO 30 mA A", "RCBO 30mA A")
    m = re.match(r"(\w[\w-]*) \(RCD 4P 40 A A 30 mA.*", r)
    if m:
        return m.group(1)
    m = re.match(r"RCD 4P (\d+) A (?:typ )?(\w) 30 mA", r)
    if m:
        return f"4P {m.group(1)}A {m.group(2)}"
    if r.startswith("—"):
        return "—"
    if r.startswith("wg DTR"):
        return "wg DTR"
    return r[:14]


def draw_columns(msp, cols, x0, bus_y, sheet_rows_x, bus="B1"):
    """Rysuje kolumny odpływów zaczynając od x0; zwraca x końca."""
    groups = []
    x = x0
    for i, col in enumerate(cols):
        col.x = x + PITCH / 2
        x += PITCH
    # grupy RCD / K-B2
    gmap = defaultdict(list)
    for col in cols:
        if col.group:
            gmap[col.group["name"]].append(col)
    for gname, gcols in gmap.items():
        g = gcols[0].group
        gx = gcols[0].x - 4.0
        x1, x2 = gcols[0].x - 5.5, gcols[-1].x + 3.5
        line(msp, (gx, bus_y), (gx, Y_GRP + 12), "S-PRZEWODY")
        ins(msp, g["block"], gx, Y_GRP)
        if g["block"] == "S_K":
            # cewka K-B2 obok
            ins(msp, "S_COIL", gx - 6.5, Y_GRP + 6, 0.7)
            line(msp, (gx - 4.4, Y_GRP + 6), (gx - 1.2, Y_GRP + 6), "S-STER", linetype="DASHED2")
        line(msp, (gx, Y_GRP), (gx, Y_SUB), "S-PRZEWODY")
        line(msp, (x1, Y_SUB), (x2, Y_SUB), "S-SZYNY", lineweight=50,
             color=L.BUS_COL["B2" if g["block"] == "S_K" else bus])
        msp.add_blockref("S_KROPKA", (gx, Y_SUB), dxfattribs={"layer": "S-PRZEWODY"})
        msp.add_blockref("S_KROPKA", (gx, bus_y), dxfattribs={"layer": "S-PRZEWODY"})
        slashes(msp, gx, Y_GRP + 15.5, 4)
        text(msp, g["label"], (gx + 3.4, Y_GRP + 13.2), 1.9, "S-OPISY", "OPIS-WB")
        text(msp, g["desc"], (gx + 3.4, Y_GRP + 10.6), 1.6, "S-OPISY", "OPIS-W")
        if g.get("desc2"):
            text(msp, g["desc2"], (gx + 3.4, Y_GRP + 8.2), 1.6, "S-OPISY", "OPIS-W")
    for col in cols:
        c = col.c
        x = col.x
        top = Y_SUB if col.group else bus_y
        three = "3P" in c["prot"] or c["phase"] == "L1-L3"
        prot = c["prot"]
        is_rcbo = prot.startswith("RCBO")
        if col.own_rcd:  # własny RCD w rzędzie grup
            line(msp, (x, bus_y), (x, Y_GRP + 12), "S-PRZEWODY")
            ins(msp, "S_RCD", x, Y_GRP)
            text(msp, short_rcd(col.own_rcd), (x + 1.4, Y_GRP - 2.4), 1.6, "S-OPISY", "OPIS-W")
            text(msp, "30 mA", (x + 1.4, Y_GRP - 4.6), 1.6, "S-OPISY", "OPIS-W")
            line(msp, (x, Y_GRP), (x, Y_DEV + 12), "S-PRZEWODY")
            msp.add_blockref("S_KROPKA", (x, bus_y), dxfattribs={"layer": "S-PRZEWODY"})
        else:
            line(msp, (x, top), (x, Y_DEV + 12), "S-PRZEWODY")
            msp.add_blockref("S_KROPKA", (x, top), dxfattribs={"layer": "S-PRZEWODY"})
        if prot.startswith("—"):
            # rezerwa miejsca
            rect(msp, x - 2.5, Y_DEV, x + 2.5, Y_DEV + 12, "S-RAMKI")
            text(msp, "rez.", (x, Y_DEV + 6), 1.6, "S-OPISY", "OPIS-W", "MIDDLE_CENTER")
        else:
            ins(msp, "S_RCBO" if is_rcbo else "S_CB", x, Y_DEV)
        pv = prot.replace("RCBO ", "")
        pcol = RED if changed(col.cid, "prot") else None
        px = x + (5.6 if is_rcbo else 3.4)
        if not prot.startswith("—"):
            text(msp, pv.replace(" 3P", ""), (px, Y_DEV + 8.6), 2.0, "S-OPISY", "OPIS-WB", color=pcol)
            if " 3P" in pv:
                text(msp, "3P", (px, Y_DEV + 6.2), 1.6, "S-OPISY", "OPIS-W", color=pcol)
            elif is_rcbo:
                text(msp, "30 mA", (px, Y_DEV + 6.2), 1.4, "S-OPISY", "OPIS-W", color=pcol)
        # przewód (+ stycznik zrzutu K-ZN) i odbiornik
        kz = KZN.get(col.cid)
        n, S = parse_cable(c["cable"])
        if kz:
            KY, KS = 168.0, 0.85
            line(msp, (x, Y_DEV), (x, KY + 12 * KS), "S-PRZEWODY")
            msp.add_blockref("S_K", (x, KY), dxfattribs={"layer": "E-ZMIANY", "xscale": KS, "yscale": KS})
            line(msp, (x, KY), (x, Y_LOAD), "S-PRZEWODY")
            text(msp, kz["id"], (x + 1.4, KY + 5.6), 1.6, "E-ZMIANY", "OPIS-WB")
            text(msp, "← " + kz["do"].split(".")[-1], (x + 1.4, KY + 3.2), 1.4, "E-ZMIANY", "OPIS-W")
            if n:
                slashes(msp, x, Y_DEV - 3.3, n)
        else:
            line(msp, (x, Y_DEV), (x, Y_LOAD), "S-PRZEWODY")
            if n:
                slashes(msp, x, Y_DEV - 4.0, n)
        blk, inner = load_block(c["load"])
        if blk == "S_INV_SMALL":
            rect(msp, x - 3, Y_LOAD - 7, x + 3, Y_LOAD - 1, "S-APARATY")
            line(msp, (x - 3, Y_LOAD - 7), (x + 3, Y_LOAD - 1), "S-APARATY")
            line(msp, (x, Y_LOAD), (x, Y_LOAD - 1), "S-APARATY")
        elif blk == "S_PSU":
            line(msp, (x, Y_LOAD), (x, Y_LOAD - 0.8), "S-APARATY")
            ins(msp, blk, x, Y_LOAD - 4.8)
        else:
            ins(msp, blk, x, Y_LOAD)
        if inner:
            text(msp, inner, (x, Y_LOAD - 3.6), 1.5, "S-OPISY", "OPIS-WB", "MIDDLE_CENTER")
        if blk == "S_M":
            text(msp, "M", (x, Y_LOAD - 4.2), 2.0, "S-OPISY", "OPIS-B", "MIDDLE_CENTER")
        # opis odbioru (pionowo)
        desc = re.sub(r"\s*—\s*zrzut K-ZN\d\s*\[rev2\]", "", c["load"])
        io = "" if kz else io_outputs(col.cid)
        full = desc + (f" — przez {io}" if io else "")
        maxw = 15.0 if kz else 28.0
        parts = L.wrap(full, 1.8, maxw, "OPIS-W")
        if len(parts) > 5:
            print("  !! opis odbioru > 5 wierszy (ucięty!):", col.cid, full)
        dcol = RED if ("[rev2]" in full or changed(col.cid, "load")) else None
        for k, ptxt in enumerate(parts[:5]):
            text(msp, ptxt, (x + 3.0 + k * 2.3, Y_LOAD + 2.0), 1.8, "S-OPISY", "OPIS-W", "LEFT", rot=90, color=dcol)
        # tabela
        Lm = lmax(col.cid)
        if col.cid in ("RG-Q01", "RG-Q32"):
            Lm = 4.0
        du = du_pct(c["p_kw"], Lm, S, three)
        ncab = len(CAB_BY_CIRC.get(col.cid, []))
        vals = [col.cid.replace("RPral-", "RPral-\n"), "3F" if three else c["phase"], prot.replace("RCBO ", ""),
                (col.group["name"] if col.group and col.group["block"] != "S_K" else short_rcd(c["rcd"])),
                c["cable"].replace(" (wewn.)", "").replace("H07V-K", "H07V-K"),
                f"{ncab} / {L.fmt_len(int(Lm)) if Lm else '—'}",
                L.fmt_len(f"{c['p_kw']:.2f}"), (L.fmt_len(f"{du:.2f}") if du is not None else "—")]
        rowchg = [c.get("rev2") or changed(col.cid, "id"), changed(col.cid, "phase"), changed(col.cid, "prot"),
                  changed(col.cid, "rcd"), changed(col.cid, "cable"), False, changed(col.cid, "p_kw"), False]
        for r, v in enumerate(vals):
            yy = TAB_TOP - (r + 0.5) * ROW_H
            cc = RED if rowchg[r] else None
            vv = v.split("\n")
            if len(vv) == 2:
                text(msp, vv[0], (x, yy + 1.2), 1.6, "S-TABELA", "OPIS-WB", "MIDDLE_CENTER", color=cc)
                text(msp, vv[1], (x, yy - 1.2), 1.6, "S-TABELA", "OPIS-WB", "MIDDLE_CENTER", color=cc)
                continue
            hh = 1.7
            st = "OPIS-WB" if r == 0 else "OPIS-W"
            while L.text_width(v, hh, st) > PITCH - 1.0 and hh > 1.05:
                hh -= 0.1
            if L.text_width(v, hh, st) > PITCH - 1.0 and " " in v:
                a, b = v.split(" ", 1)
                text(msp, a, (x, yy + 1.1), hh, "S-TABELA", st, "MIDDLE_CENTER", color=cc)
                text(msp, b, (x, yy - 1.1), hh, "S-TABELA", st, "MIDDLE_CENTER", color=cc)
            else:
                text(msp, v, (x, yy), hh, "S-TABELA", st, "MIDDLE_CENTER", color=cc)
        col.du = du
    xe = x0 + PITCH * len(cols)
    # siatka tabeli
    for r in range(len(ROWS) + 1):
        yy = TAB_TOP - r * ROW_H
        line(msp, (sheet_rows_x, yy), (xe, yy), "S-TABELA")
    for k in range(len(cols) + 1):
        xx = x0 + k * PITCH
        line(msp, (xx, TAB_TOP), (xx, TAB_TOP - len(ROWS) * ROW_H), "S-TABELA")
    return xe


def draw_row_labels(msp, x1, x2):
    line(msp, (x1, TAB_TOP), (x1, TAB_TOP - len(ROWS) * ROW_H), "S-TABELA")
    for r, lab in enumerate(ROWS):
        yy = TAB_TOP - (r + 0.5) * ROW_H
        text(msp, lab, (x1 + 1.2, yy), 1.8, "S-TABELA", "OPIS-WB", "MIDDLE_LEFT")
    for r in range(len(ROWS) + 1):
        line(msp, (x1, TAB_TOP - r * ROW_H), (x2, TAB_TOP - r * ROW_H), "S-TABELA")


def draw_incoming(msp, x, inc, spd=None, mainsw=None):
    """Zasilanie sekcji: linia z góry, rozłącznik główny, SPD; zwraca x szyny początku."""
    ytop = 268.0
    line(msp, (x, ytop), (x, Y_BUS), "S-PRZEWODY")
    slashes(msp, x, ytop - 3, 5)
    for k, s in enumerate(inc):
        text(msp, s, (x + 2.0, ytop - 1.2 - k * 2.6), 1.9 if k == 0 else 1.7, "E-ZMIANY" if "rev2" in s else "S-OPISY",
             "OPIS-WB" if k == 0 else "OPIS-W")
    if mainsw:
        ins(msp, "S_QS", x, 246.5)
        text(msp, mainsw[0], (x + 3.0, 254.5), 1.9, "S-OPISY", "OPIS-WB")
        text(msp, mainsw[1], (x + 3.0, 251.9), 1.6, "S-OPISY", "OPIS-W")
        if len(mainsw) > 2:
            text(msp, mainsw[2], (x + 3.0, 249.4), 1.6, "E-ZMIANY" if "rev2" in mainsw[2] else "S-OPISY", "OPIS-W")
    if spd:
        ny = 242.5
        msp.add_blockref("S_KROPKA", (x, ny), dxfattribs={"layer": "S-PRZEWODY"})
        line(msp, (x, ny), (x - 7, ny), "S-PRZEWODY")
        line(msp, (x - 7, ny), (x - 7, 234), "S-PRZEWODY")
        ins(msp, "S_SPD", x - 7, 222)
        ins(msp, "S_EARTH", x - 7, 222)
        text(msp, spd[0], (x - 12.5, 238.5), 1.8, "S-OPISY", "OPIS-WB", "RIGHT")
        for k, s in enumerate(spd[1:]):
            text(msp, s, (x - 12.5, 235.8 - k * 2.3), 1.5, "E-ZMIANY" if "rev2" in s else "S-OPISY", "OPIS-W", "RIGHT")


def board_sheet(code, title, sub, sections, notes, extra=None):
    """sections: lista dict(inc=[...], spd=..., mainsw=..., cols=[Col...], bus_label=...)"""
    doc = L.new_doc()
    symbols.define_schem_blocks(doc)
    msp = doc.modelspace()
    sh = Sheet(msp, "A3", 1.0, (0.0, 0.0), code, title, sub)
    rows_x1, rows_x2 = 22.0, 52.0
    draw_row_labels(msp, rows_x1, rows_x2)
    x = 56.0
    first = True
    for sec in sections:
        xin = x + 18.0
        draw_incoming(msp, xin, sec["inc"], sec.get("spd"), sec.get("mainsw"))
        xcols = xin + 8.0
        bus = sec.get("bus", "B1")
        xe = draw_columns(msp, sec["cols"], xcols, Y_BUS, rows_x2 if first else xcols, bus)
        # szyna
        line(msp, (xin - 2, Y_BUS), (xe - 2, Y_BUS), "S-SZYNY", lineweight=70, color=L.BUS_COL[bus])
        text(msp, sec["bus_label"], (xin + 1.5, Y_BUS + 1.4), 1.9, "S-OPISY", "OPIS-WB")
        if first:
            line(msp, (rows_x2, TAB_TOP), (xcols, TAB_TOP), "S-TABELA")
            for r in range(len(ROWS) + 1):
                line(msp, (rows_x2, TAB_TOP - r * ROW_H), (xcols, TAB_TOP - r * ROW_H), "S-TABELA")
        else:
            for r in range(len(ROWS) + 1):
                line(msp, (x, TAB_TOP - r * ROW_H), (xcols, TAB_TOP - r * ROW_H), "S-TABELA")
        x = xe + 6.0
        first = False
    # legenda kolorów szyn i uwagi (lewy dół, obok tabelki rysunkowej)
    bus_legend(msp, 22, 81.6)
    y = 76.0
    text(msp, "Uwagi:", (22, y), 2.0, "S-OPISY", "OPIS-B")
    y -= 3.2
    for n in notes:
        lines_n = L.wrap(n, 1.7, 200, "OPIS-W")
        if y - 2.35 * (len(lines_n) - 1) < 11:
            print("  !! uwagi nie mieszczą się:", code, n[:50])
            break
        for i, ln in enumerate(lines_n):
            text(msp, ("• " if i == 0 else "   ") + ln, (22, y), 1.7, "E-ZMIANY" if n.startswith("[rev2") else "S-OPISY", "OPIS-W")
            y -= 2.35
    if extra:
        extra(msp, sh)
    fn = L.OUT / f"{code}.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


def grp(name, rcd_desc, block="S_RCD", desc2=None):
    return {"name": name, "label": name, "desc": rcd_desc, "block": block, "desc2": desc2}


SCHEM_COMMON = [
    "Symbole wg PN-EN 60617; oznaczenia obwodów wg specyfikacji v1.0 (rozdz. 2.6–2.9). Odpływy jednofazowe zabezpieczać aparatem 1P+N (RCBO) lub 1P za RCD 4P grupy.",
    "Δu [%] — spadek napięcia obwodu końcowego przy P i Lmax (γ = 56 m/Ωmm²), bez spadku na WLZ i zasilaniu rozdzielnicy (pełne zestawienie: część opisowa, rozdz. 5).",
    "Kable i zaciski opisane ID (Cxxx) na obu końcach; aparaty opisane numerem obwodu. Rezerwa ≥ 30 % modułów.",
]


def build_rpral():
    P1 = grp("P1", "RCD 4P 40 A, 30 mA, typ A")
    P2 = grp("P2", "RCD 4P 40 A, 30 mA, typ A")
    P3 = grp("P3", "RCD 4P 40 A, 30 mA, typ A")
    B2 = grp("K-B2", "stycznik 4P 40 A, cewka 24 V DC", "S_K", "szyna B2 — zrzut przy pracy wyspowej")
    order = [("RPral-Q01", P1), ("RPral-Q10", P1), ("RPral-Q11", P1), ("RPral-Q13", P1),
             ("RPral-Q02", P2), ("RPral-Q04", P2), ("RPral-Q08", P2), ("RPral-Q12", P2),
             ("RPral-Q03", P3), ("RPral-Q07", P3), ("RPral-Q09", P3),
             ("RPral-Q15", None), ("RPral-Q16", None),
             ("RPral-Q05", B2), ("RPral-Q06", B2), ("RPral-Q14", B2)]
    cols = [Col(c, g) for c, g in order]
    sec = dict(inc=["z RG-Q33 (szyna B1)", "C020 YDY 5×6, L ≈ 18 m", "C25 3P w RG-E"],
               mainsw=["QS-RPral", "rozłącznik 4P 63 A", "[rev1] dodany"],
               spd=["SPD T2", "4P, Up ≤ 1,5 kV", "[rev1] dodany"],
               bus_label="Szyna B1  3/N/PE ~400/230 V TN-S", cols=cols, bus="B1")
    notes = SCHEM_COMMON + [
        "Cewka K-B2 zasilana linią ZRZUT 24 V z RG/IO2.DO01 (C447, YTKSY 2×2×0,8) — fail-safe: brak napięcia na linii = K-B2 otwarty (pralka GN3, suszarka GN4, klimatyzacja AC-Z).",
        "Wyjścia przekaźnikowe modułów IO zasilane z obwodów oświetleniowych (Q01, Q03) — numeracja DO wg E12; zaciski modułów opisać adresem (np. IO1.DO05 = Pr1).",
        "[rev1] SPD T2 i rozłącznik główny QS-RPral dodane przez projektanta (odległość od RG ≈ 18 m > 10 m — PN-HD 60364-5-534).",
        "[rev2] Łazienka 1.05: LED lustra Ł2 → IO2.DO02, mata W1 → IO2.DO10 (osobne wyjścia, do puszki za lustrem YDYp 4×1,5: L-LED, L-mata, N, PE); N10 usunięty — IO3.DO09–DO10 wolne; LED karniszowy G3 → PWM2.CH5 (E12).",
        "[rev2] K-B2 otwierany także w pracy sieciowej przez PMS 22 kW (stopień 7, linia ZRZUT RG/IO2.DO01) — szyna B2 jako przedostatni stopień ograniczenia mocy.",
    ]
    return board_sheet("E11.3", "Schemat zasadniczy rozdzielnicy RPral (1.03)",
                       "Podrozdzielnica strefy prywatnej • szyny B1 i B2 • 3 grupy RCD + RCBO • obudowa 8×24 mod.",
                       [sec], notes)


def build_rp1():
    R1 = grp("R1", "RCD 4P 40 A, 30 mA, typ A")
    R2 = grp("R2", "RCD 4P 40 A, 30 mA, typ A")
    R3 = grp("R3", "RCD 4P 40 A, 30 mA, typ A")
    B2 = grp("K-B2", "stycznik 4P 40 A, cewka 24 V DC", "S_K", "szyna B2")
    order = [("RP1-Q01", R1), ("RP1-Q07", R1), ("RP1-Q08", R1), ("RP1-Q09", R1),
             ("RP1-Q02", R2), ("RP1-Q04", R2),
             ("RP1-Q03", R3), ("RP1-Q05", R3), ("RP1-Q06", R3),
             ("RP1-Q10", None), ("RP1-Q11", None), ("RP1-Q12", None),
             ("RP1-Q13", B2), ("RP1-Q14", B2)]
    sec1 = dict(inc=["z RG-Q34 (szyna B1)", "C188 YDY 5×10, L ≈ 20 m", "C32 3P w RG-E"],
                mainsw=["QS-RP1", "rozłącznik 4P 63 A", "[rev1] dodany"],
                spd=["SPD T2", "4P, Up ≤ 1,5 kV", "[rev1] dodany"],
                bus_label="Szyna B1  3/N/PE TN-S", cols=[Col(c, g) for c, g in order], bus="B1")
    sec2 = dict(inc=["z RG-Q02 (szyna N)", "C451 YDY 5×4, 20 m", "C20 3P + K-ZN1 w RG-E [rev2]"],
                mainsw=["QS-RP1-N", "rozł. 4P 40 A", "[rev1] dodany"],
                bus_label="Szyna N", cols=[Col("RP1-Q21", None, own_rcd="RCD 4P 25 A A 30 mA")], bus="N")
    notes = SCHEM_COMMON + [
        "Sekcja N (sauna W15 9 kW + sterownik W16) zasilana wyłącznie z szyny sieciowej N w RG-E — przy pracy wyspowej bez napięcia; sterownik sauny bez samoczynnego wznowienia po zaniku.",
        "Cewka K-B2 zasilana linią ZRZUT 24 V z RG/IO2.DO01 (C190) — fail-safe (grzejnik W14, bieżnia GN43).",
        "[rev1] SPD T2 i rozłączniki główne QS-RP1, QS-RP1-N dodane przez projektanta (L ≈ 20 m od RG).",
        "[rev2] Sekcja N sauny odłączana stycznikiem K-ZN1 w RG-E (RG-Q02 C20 3P, zrzut z LM01 przez RG/IO2.DO07); łazienka 2.03: LED lustra ŁP2.03.04 → IO1.DO07, mata W13 → IO1.DO10 (osobne wyjścia, YDYp 4×1,5).",
        "[rev2] K-B2 otwierany także w pracy sieciowej przez PMS 22 kW (stopień 7, linia ZRZUT RG/IO2.DO01).",
    ]
    return board_sheet("E11.4", "Schemat zasadniczy rozdzielnicy RP1 (2.07)",
                       "Podrozdzielnica piętra • szyny B1, B2 i sekcja N (sauna) • obudowa 7×24 mod.",
                       [sec1, sec2], notes)


def build_raut():
    RA1 = grp("RA1", "RCD 4P 40 A, 30 mA, typ A")
    RA2 = grp("RA2", "RCD 4P 40 A, 30 mA, typ A")
    RA3 = grp("RA3", "RCD 4P 40 A, 30 mA, typ A")
    order = [("RA-Q01", RA1), ("RA-Q09", RA1), ("RA-Q12", RA1),
             ("RA-Q02", RA2), ("RA-Q04", RA2), ("RA-Q05", RA2),
             ("RA-Q03", RA3), ("RA-Q06", RA3), ("RA-Q11", RA3),
             ("RA-Q07", None), ("RA-Q08", None), ("RA-Q10", None), ("RA-Q13", None)]
    sec = dict(inc=["z RG-Q32 (szyna B1)", "C450 YDY 5×10, L ≈ 4–5 m", "C32 3P w RG-E"],
               mainsw=["QS-RA-B1", "rozłącznik 4P 63 A", "[rev1] dodany"],
               bus_label="Szyna B1  3/N/PE TN-S", cols=[Col(c, g) for c, g in order], bus="B1")
    notes = SCHEM_COMMON + [
        "LZ-S (szafka RTV 1.09) i LZ-J (pod schodami) zasilane 230 V z R-AUT/IO1.DO10 i DO11 (obwód RA-Q01; kable C412, C414 YDYp 3×1,5); sygnał PWM po Cat.6 (C413, C415).",
        "[rev2] Repeatery LZ-S i LZ-J — do potwierdzenia przez inwestora (wymagana wentylacja szafki RTV i rewizja pod schodami).",
        "R-AUT 4 m od RG-E (ta sama strefa ochrony) — SPD T2 nie jest wymagany; [rev1] rozłączniki główne sekcji dodane.",
    ]
    f1 = board_sheet("E11.1", "Schemat zasadniczy rozdzielnicy R-AUT (1.14) — sekcja B1",
                     "Podrozdzielnica parteru • szyna B1 (zasilanie rezerwowane z EPS) • 3 grupy RCD + RCBO",
                     [sec], notes)
    N1 = grp("RA-N1", "RCD 4P 40 A, 30 mA, typ A")
    N2 = grp("RA-N2", "RCD 4P 40 A, 30 mA, typ A")
    order2 = [("RA-Q22", N1), ("RA-Q23", N1), ("RA-Q24", N1), ("RA-Q25", N2), ("RA-Q26", N2),
              ("RA-Q27", N2), ("RA-Q28", N2)]
    cols2 = [Col("RA-Q21", None, own_rcd="RCD 4P 25 A A 30 mA")] + [Col(c, g) for c, g in order2]
    sec2 = dict(inc=["z RG-Q01 (szyna N)", "C449 YDY 5×10, L ≈ 4–5 m", "C40 3P w RG-E"],
                mainsw=["QS-RA-N", "rozłącznik 4P 63 A", "[rev1] dodany"],
                bus_label="Szyna N (sieć)  3/N/PE TN-S", cols=cols2, bus="N")
    notes2 = SCHEM_COMMON + [
        "Okap GN22 (RA-Q25) przez stycznik K-OK 20 A, cewka 24 V DC w szeregu z termostatem TK01 (NC, 60 °C) — blokada sprzętowa przy pracy kominka; stan K-OK → IO1.DI12.",
        "Sekcja N bez zasilania przy pracy wyspowej (indukcja, piekarnik, zmywarka, blaty B, spiżarnia).",
    ]
    f2 = board_sheet("E11.2", "Schemat zasadniczy rozdzielnicy R-AUT (1.14) — sekcja N",
                     "Podrozdzielnica parteru • szyna N (sieć) • kuchnia, spiżarnia, śluza",
                     [sec2], notes2)
    return f1, f2


def build_rg_feeders():
    own = lambda cid: CIRC[cid]["rcd"] if CIRC[cid]["rcd"].startswith("RCD 4P") else None
    n_ids = [f"RG-Q{n:02d}" for n in range(1, 19)]
    cols = [Col(c, None, own_rcd=own(c)) for c in n_ids]
    sec = dict(inc=["szyna N RG-E (za LM01)", "patrz E10.2"],
               bus_label="Szyna N (sieć)  3/N/PE ~400/230 V", cols=cols, bus="N")
    notes = SCHEM_COMMON + [
        "[rev2] Zrzuty N (moc przyłączeniowa 22 kW, 32 A): styczniki modułowe 4P 25 A AC-1 K-ZN1 (RG-Q02, sauna W15), K-ZN2 (RG-Q05, grzałka W6), K-ZN3 (RG-Q06, jacuzzi JAC); cewki 24 V DC z RG/IO2.DO07–DO09, fail-safe (brak sygnału = odbiór odłączony). Progi PMS: prąd fazy > 30 A przez 5 s albo > 32 A przez 2 s (dalej co 1 s) → kolejny stopień, stopnie nieaktywne pomijane; powrót po 60 s przy rezerwie > mocy odbioru.",
        "[rev2] PMS (system zarządzania mocą 22 kW, LM01 → GW-RG → RG/IO2, bez udziału HA): st. 1 ładowanie BESS z sieci, st. 2 EV W8 (DLB → 0), st. 3 OG2/OG3, ŚW1/ŚW2, RS-D2, DZ-P, nawadnianie NAW1–NAW8 (wyjścia DO), st. 4 JAC — K-ZN3, st. 5 W6 — K-ZN2, st. 6 sauna W15 — K-ZN1, st. 7 szyna B2 — K-B2 (linia ZRZUT), st. 8 EVU sprężarki PC, st. 9 bufor BESS (limit poboru W10).",
        "[rev2] RG-Q03 wallbox W8: DLB z LM01 ograniczone do mocy przyłączeniowej 22 kW (32 A/faza, rezerwa 2 A); RCD typ B 30 mA (lub typ A + RDC-DD 6 mA w urządzeniu wg PN-HD 60364-7-722); zezwolenie W8-EN z RG/IO2.DO06.",
        "RG-Q04 — rezerwa miejsca (8 mod.) na wallbox W9: MCB 3P + RCD typ B; do W9 tylko peszel Ø50 z pilotem (C128).",
        "Obwody zewnętrzne (YKY) RG-Q06–Q14: osobne RCBO / RCD; SPD-ETH na kablach sygnałowych terenu w RG-A.",
    ]
    f1 = board_sheet("E10.3", "Schemat zasadniczy RG-E — odpływy szyny N (RG-Q01…Q18)",
                     "Rozdzielnica główna, garaż 1.15 • szyna sieciowa N (bez zasilania z EPS)", [sec], notes)
    b_ids = [f"RG-Q{n:02d}" for n in range(31, 43)]
    cols2 = [Col(c, None, own_rcd=own(c)) for c in b_ids]
    sec2 = dict(inc=["szyna B1 RG-E (za QS-B1)", "patrz E10.2"],
                bus_label="Szyna B1 (backup krytyczny)  3/N/PE", cols=cols2, bus="B1")
    notes2 = SCHEM_COMMON + [
        "Szyna B1 zasilana z wyjścia EPS falownika przez QS-B1 (poz. I) lub z toru rezerwowego QS-B2 (sieć / agregat).",
        "W trybie wyspy prąd zwarciowy ograniczony do 1,5–2 × In falownika — ochrona przeciwporażeniowa realizowana przez RCD 30 mA we wszystkich obwodach; pomiar Zs w obu trybach.",
        "RG-Q31 sprężarka PC: RCD typ B (wg DTR PC), soft-start / inwerter, wyłącznik serwisowy 4P przy jednostce.",
    ]
    f2 = board_sheet("E10.4", "Schemat zasadniczy RG-E — odpływy szyny B1 (RG-Q31…Q42)",
                     "Rozdzielnica główna, garaż 1.15 • szyna backup B1 (EPS / agregat)", [sec2], notes2)
    return f1, f2


# ----------------------------------------------------------------------------- RG-E: źródła
def build_rg_sources():
    doc = L.new_doc()
    symbols.define_schem_blocks(doc)
    msp = doc.modelspace()
    sh = Sheet(msp, "A3", 1.0, (0.0, 0.0), "E10.2", "Schemat zasadniczy RG-E — zasilanie, pomiar i źródła",
               "WLZ, rozłącznik główny z PWP, licznik LM01, SPD T1+T2, szyny N i B1, przełączniki QS-B1/QS-B2, falownik, agregat, GSU")
    T = lambda s, x, y, h=1.9, st="OPIS-W", al="LEFT", lay="S-OPISY": text(msp, s, (x, y), h, lay, st, al)
    # ZK
    rect(msp, 24, 212, 66, 246, "S-RAMKI")
    T("ZK — złącze kablowo-", 37.6, 243.4, 1.6, "OPIS-WB")
    T("pomiarowe OSD,", 37.6, 241.1, 1.4)
    T("granica działki (N)", 37.6, 239.0, 1.4)
    line(msp, (36, 252), (36, 236.8), "S-PRZEWODY")
    T("sieć OSD 3/PEN ~400/230 V", 37.5, 250.0, 1.5)
    ins(msp, "S_FUSE", 36, 226, 0.9)
    T("32 A gG [rev2]", 38.3, 231.0, 1.7, "OPIS-WB", lay="E-ZMIANY")
    pline(msp, [(36, 226), (36, 217), (54, 217), (54, 220)], "S-PRZEWODY")
    ins(msp, "S_KWH", 54, 220, 0.6)
    T("kWh", 54, 223.6, 1.3, "OPIS-B", "MIDDLE_CENTER")
    T("licznik OSD", 51, 214.0, 1.4)
    pline(msp, [(54, 227.2), (54, 238), (80, 238), (80, 234)], "S-PRZEWODY")
    T("WLZ C308 YKY 5×16 Cu", 25, 208.0, 1.8, "OPIS-WB")
    T("L ≈ 25 m, rura DVK Ø110, Δu = 0,37 % (32 A) [rev2]", 25, 205.6, 1.5, lay="E-ZMIANY")
    T("moc przyłączeniowa 22 kW [rev2]", 25, 203.2, 1.5, lay="E-ZMIANY")
    # QS-G
    X = 80.0
    rect(msp, 70, 92, 236, 262, "S-RAMKI")
    T("RG-E  (garaż 1.15, natynkowa IP41, kl. II, 9×24 mod.)", 72, 259.5, 1.9, "OPIS-WB")
    ins(msp, "S_QS", X, 222)
    T("QS-G", X + 3, 230.5, 2.0, "OPIS-WB")
    T("rozłącznik 4P 63 A", X + 3, 228.0, 1.6)
    T("z cewką wybijakową Y1 (PWP)", X + 3, 225.8, 1.6)
    line(msp, (X, 222), (X, 216), "S-PRZEWODY")
    # GSU / PEN -> N+PE (rozdział)
    ins(msp, "S_CT", X, 204)
    line(msp, (X, 216), (X, 216), "S-PRZEWODY")
    T("CT 100/5 A", X + 2.5, 210.5, 1.6)
    rect(msp, X + 14, 205, X + 30, 213, "S-APARATY")
    T("LM01", X + 22, 210.6, 1.8, "OPIS-WB", "MIDDLE_CENTER")
    T("Modbus kl. 1", X + 22, 207.4, 1.4, al="MIDDLE_CENTER")
    line(msp, (X + 1.6, 210), (X + 14, 209), "S-STER", linetype="DASHED2")
    T("→ GW-RG (DLB, HA)", X + 31, 208.5, 1.5)
    # SPD T1+T2
    line(msp, (X, 204), (X, 196), "S-PRZEWODY")
    msp.add_blockref("S_KROPKA", (X, 200), dxfattribs={"layer": "S-PRZEWODY"})
    line(msp, (X, 200), (X - 7, 200), "S-PRZEWODY")
    line(msp, (X - 7, 200), (X - 7, 195), "S-PRZEWODY")
    ins(msp, "S_SPD", X - 7, 183)
    ins(msp, "S_EARTH", X - 7, 183)
    T("SPD T1+T2 4P", X - 9, 192.5, 1.8, "OPIS-WB", "RIGHT")
    T("Iimp 12,5 kA/biegun", X - 9, 190.0, 1.5, al="RIGHT")
    T("Up ≤ 1,5 kV, PE ≥ 16 mm²", X - 9, 187.8, 1.5, al="RIGHT")
    T("połączenia ≤ 0,5 m", X - 9, 185.6, 1.5, al="RIGHT")
    # szyna N
    YN = 190.0
    line(msp, (X, 196), (X, YN), "S-PRZEWODY")
    line(msp, (X - 4, YN), (232, YN), "S-SZYNY", lineweight=70, color=L.BUS_COL["N"])
    T("SZYNA N (sieć)  3/N/PE ~400/230 V TN-S", X + 2, YN + 1.4, 2.0, "OPIS-WB")
    arrow(msp, (205, YN - 4), (230, YN - 4), 1.8, "S-OPISY")
    T("RG-Q01…Q18 → E10.3", 206, YN - 7.0, 1.8, "OPIS-WB")
    # RG-Q20 bypass -> QS-B2 I
    def feeder(x, label, prot, y_top=YN, y_dev=170.0):
        line(msp, (x, y_top), (x, y_dev + 12), "S-PRZEWODY")
        msp.add_blockref("S_KROPKA", (x, y_top), dxfattribs={"layer": "S-PRZEWODY"})
        ins(msp, "S_CB", x, y_dev)
        T(label, x + 3.4, y_dev + 9.6, 1.9, "OPIS-WB")
        T(prot, x + 3.4, y_dev + 7.2, 1.7)
        slashes(msp, x, y_top - 4, 3)
    feeder(100, "RG-Q20", "C40 3P")
    T("bypass serwisowy", 103.4, 167.0, 1.5)
    # QS-B2
    QB2 = (112.0, 120.0)
    ins(msp, "S_PRZEL", QB2[0], QB2[1])
    T("QS-B2", QB2[0] - 14, QB2[1] + 4, 2.0, "OPIS-WB")
    T("I-0-II, 4P 63 A", QB2[0] - 16, QB2[1] + 1.6, 1.5)
    T("I", QB2[0] - 5.6, QB2[1] + 13.4, 1.7, "OPIS-B")
    T("II", QB2[0] + 4.8, QB2[1] + 13.4, 1.7, "OPIS-B")
    pline(msp, [(100, 170), (100, 140), (QB2[0] - 4, 140), (QB2[0] - 4, QB2[1] + 12)], "S-PRZEWODY")
    T("H07V-K 10 mm²", 101.5, 146, 1.5)
    # AGR
    xa = 130.0
    ins(msp, "S_WTYK", xa, 196, 1.0)
    T("AGR", xa + 3, 205, 2.0, "OPIS-WB")
    T("gniazdo wejściowe CEE 32 A 5P IP67", xa + 3, 202.6, 1.5)
    T("elewacja N, h 120 cm; C420 YKY 5×6", xa + 3, 200.4, 1.5)
    line(msp, (xa, 196), (xa, 182), "S-PRZEWODY")
    ins(msp, "S_CB", xa, 170)
    T("RG-Q21", xa + 3.4, 179.6, 1.9, "OPIS-WB")
    T("C25 3P [rev2]", xa + 3.4, 177.2, 1.7, lay="E-ZMIANY")
    T("AGR + QS-B2 — do potwierdzenia przez inwestora [rev2]", xa + 3, 211.6, 1.5, lay="E-ZMIANY")
    rect(msp, xa + 9, 182.6, xa + 25, 188.2, "S-APARATY")
    T("H  obecność U", xa + 17, 185.4, 1.4, al="MIDDLE_CENTER")
    T("→ RG/IO1.DI09", xa + 26, 184.8, 1.4)
    line(msp, (xa, 185.4), (xa + 9, 185.4), "S-STER", linetype="DASHED2")
    pline(msp, [(xa, 170), (xa, 140), (QB2[0] + 4, 140), (QB2[0] + 4, QB2[1] + 12)], "S-PRZEWODY")
    T("agregat 3F 12–15 kVA, N izolowany (bez mostka N-PE)", xa + 3, 215, 1.5)
    ins(msp, "S_GEN", xa, 222, 0.8)
    T("G", xa, 222.6, 2.4, "OPIS-B", "MIDDLE_CENTER")
    T("3~", xa, 219.6, 1.4, al="MIDDLE_CENTER")
    line(msp, (xa, 218.6), (xa, 208), "S-PRZEWODY", linetype="DASHED2")
    # falownik
    feeder(180, "RG-Q19", "C32 3P")
    T("RCD 4P A 300 mA S", 183.4, 164.8, 1.5)
    T("(jeśli wymaga DTR)", 183.4, 162.8, 1.5)
    WX, WY = 186.0, 140.0
    ins(msp, "S_INV", WX, WY, 1.4)
    T("W10  falownik hybrydowy 3F", WX + 10, WY + 2.6, 1.9, "OPIS-WB")
    T("EPS ≥ 12 kW 3F (zal. 15–20 kW), ≤ 20 ms", WX + 10, WY + 0.2, 1.5)
    T("tor N nieprzełączany / bonding OFF", WX + 10, WY - 2.0, 1.5)
    pline(msp, [(180, 170), (180, 160), (WX - 3, 160), (WX - 3, WY + 8.4)], "S-PRZEWODY")
    T("GRID", WX - 2.5, WY + 9.4, 1.5, "OPIS-B")
    T("C129 YDY 5×10", 184.6, 155.6, 1.5)
    # PV + BESS
    ins(msp, "S_PV", 222, 156, 0.9)
    T("PV 12–15 kWp, 3 MPPT", 214, 165.5, 1.5)
    T("C332 H1Z2Z2-K 6 mm²", 196.4, 149.9, 1.35)
    T("SPD DC, rozł. DC", 196.4, 147.6, 1.35)
    pline(msp, [(222, 152.4), (222, 146), (WX + 8.4, 146)], "S-PRZEWODY")
    ins(msp, "S_BAT", 222, 128, 0.9)
    T("BESS LFP 15–20 kWh", 214, 121, 1.5)
    pline(msp, [(222, 132.5), (222, 136), (WX + 8.4, 136)], "S-PRZEWODY")
    # EPS -> RG-Q22 -> QS-B1 I
    line(msp, (WX, WY - 8.4), (WX, 124), "S-PRZEWODY")
    T("EPS", WX + 1.2, WY - 11.0, 1.5, "OPIS-B")
    T("C130 YDY 5×10", WX + 1.5, 125.5, 1.5)
    ins(msp, "S_CB", WX, 112)
    T("RG-Q22", WX + 3.4, 121.6, 1.9, "OPIS-WB")
    T("C40 3P + wyzw. Y2", WX + 3.4, 119.2, 1.6)
    T("[rev1] Y2 od PWP", WX + 3.4, 117.0, 1.5)
    # QS-B1
    QB1 = (150.0, 96.0)
    msp.add_blockref("S_PRZEL", QB1, dxfattribs={"layer": "S-APARATY", "xscale": -1, "yscale": 1})
    T("QS-B1", QB1[0] - 20, QB1[1] + 4, 2.0, "OPIS-WB")
    T("I-0-II, 4P 63 A", QB1[0] - 20, QB1[1] + 1.6, 1.5)
    T("N wyprzedzający", QB1[0] - 20, QB1[1] - 0.6, 1.5)
    T("II", QB1[0] - 8.6, QB1[1] + 8.6, 1.7, "OPIS-B")
    T("I", QB1[0] + 5.6, QB1[1] + 8.6, 1.7, "OPIS-B")
    pline(msp, [(WX, 112), (WX, 112), (WX, 110), (QB1[0] + 4, 110), (QB1[0] + 4, QB1[1] + 12)], "S-PRZEWODY")
    pline(msp, [(QB2[0], QB2[1]), (QB2[0], 114), (QB1[0] - 4, 114), (QB1[0] - 4, QB1[1] + 12)], "S-PRZEWODY")
    # szyna B1
    YB = 94.0
    line(msp, (QB1[0], QB1[1]), (QB1[0], YB), "S-PRZEWODY")
    line(msp, (84, YB), (232, YB), "S-SZYNY", lineweight=70, color=L.BUS_COL["B1"])
    T("SZYNA B1 (backup)  3/N/PE", 86, YB + 1.4, 2.0, "OPIS-WB")
    arrow(msp, (205, YB - 3), (230, YB - 3), 1.8, "S-OPISY")
    T("RG-Q31…Q42 → E10.4", 200, YB - 6.0, 1.8, "OPIS-WB")
    rect(msp, 162, 96.5, 176, 102.5, "S-APARATY")
    T("LM-B", 169, 99.5, 1.6, "OPIS-WB", "MIDDLE_CENTER")
    line(msp, (QB1[0], YB + 0.0), (QB1[0], YB), "S-PRZEWODY")
    # GSU
    rect(msp, 26, 92, 66, 132, "S-RAMKI")
    T("GSU — główna szyna uziemiająca", 27, 129.5, 1.8, "OPIS-WB")
    for k, s in enumerate(["rozdział PEN → N + PE (jeden punkt N-PE,", "trwały w każdym trybie: sieć, wyspa,", "agregat, bypass)",
                           "bednarka FeZn 30×4 z uziomu (2 wyprow.)", "LgY 16 → W10, BESS, PC, zasobniki,",
                           "rury metalowe, pergola, RACK; LEP 1.14", "PE SPD ≥ 16 mm²"]):
        T(s, 27.5, 126.5 - k * 2.4, 1.5)
    ins(msp, "S_EARTH", 46, 100, 1.2)
    line(msp, (46, 108), (46, 100), "S-PE")
    line(msp, (36, 108), (56, 108), "S-SZYNY", lineweight=50)
    T("PE", 57, 107.4, 1.6, "OPIS-B")
    # PWP i sygnały (prawa strona)
    rect(msp, 244, 199, 408, 266, "S-RAMKI")
    T("PWP i sygnały do RG-A (24 V SELV)", 246, 263, 2.0, "OPIS-WB")
    ins(msp, "S_PWP", 252, 254, 1.0)
    T("Przycisk PWP (żółta obudowa, szybka)", 258, 258.6, 1.7, "OPIS-WB")
    T("przy Dz1/ZK lub drzwiach garażu — U7 (rzeczoznawca ppoż.)", 258, 256.2, 1.5)
    for k, s in enumerate(["→ Y1 cewka wybijakowa QS-G (odłączenie sieci)",
                           "→ Y2 wyzwalacz wzrostowy RG-Q22 (odłączenie toru EPS) [rev1]",
                           "→ styk STOP falownika W10; stan PWP → RG/IO2.DI07"]):
        T(s, 258, 253.0 - k * 2.5, 1.6)
    sig = [("W10 EPS-STATUS", "RG/IO2.DI01"), ("W10 SOC-LOW", "RG/IO2.DI02"), ("W10 ALARM", "RG/IO2.DI03"),
           ("QS-B1 styk poz.", "RG/IO2.DI04"), ("QS-B2 styk poz.", "RG/IO2.DI05"), ("UPS-OK (RACK)", "RG/IO2.DI06"),
           ("ZRZUT 24 V → K-B2 RPral/RP1", "RG/IO2.DO01 (C447, C190)"), ("AGR-START (opcja)", "RG/IO2.DO02"),
           ("EVU blokada sprężarki PC", "RG/IO2.DO03 (C418)"), ("SG-Ready SG1 / SG2", "RG/IO2.DO04 / DO05"),
           ("W8-EN zezwolenie EV (DLB ≤ 22 kW) [rev2]", "RG/IO2.DO06"),
           ("K-ZN1 zrzut sauny W15 (RG-Q02) [rev2]", "RG/IO2.DO07"), ("K-ZN2 zrzut grzałki W6 (RG-Q05) [rev2]", "RG/IO2.DO08"),
           ("K-ZN3 zrzut jacuzzi JAC (RG-Q06) [rev2]", "RG/IO2.DO09")]
    yy = 243.0
    for a, b in sig:
        lay_s = "E-ZMIANY" if "[rev2]" in a else "S-OPISY"
        T(a.replace(" [rev2]", ""), 248, yy, 1.6, lay=lay_s)
        T(b, 330, yy, 1.6, "OPIS-WB", lay=lay_s)
        line(msp, (322, yy + 0.6), (328.5, yy + 0.6), "S-STER", linetype="DASHED2")
        yy -= 2.9
    # uwagi
    notes = [
        "Punkt N-PE wyłącznie na GSU; falownik: tor N wyjścia EPS nieprzełączany (N wspólny z GRID) albo przekaźnik N-PE wyspy wyłączony; agregat podłączany 4P (z N), bez mostka N-PE po stronie agregatu — RCD szyny B działają w każdym trybie.",
        "Praca normalna: QS-B1 poz. I (EPS falownika na stałe). Serwis falownika: QS-B2 poz. I + QS-B1 poz. II (szyna B1 z sieci przez RG-Q20). Agregat: QS-B2 poz. II + QS-B1 poz. II.",
        "Ochrona w trybie wyspy: prąd zwarciowy falownika 1,5–2 × In — wszystkie obwody szyny B z RCD 30 mA, MCB B6–B16, pomiar Zs i RCD w obu trybach (rozdz. 5.1 opisu).",
        "Sygnał ZRZUT (fail-safe): K-B2 w RPral i RP1 zasilane linią 24 V; otwarcie przy wyspie i (SOC < 50 % lub P falownika < 15 kW); powrót po 60 s od powrotu sieci, kolejno co 5 s.",
        "[rev2] Moc przyłączeniowa 22 kW (32 A/faza), zabezpieczenie przedlicznikowe 32 A gG wg warunków OSD (U1); WLZ C308 YKY 5×16 bez zmian (Δu = 0,37 %); zalecenie R1 (5×25) usunięte.",
        "[rev2] PMS (system zarządzania mocą 22 kW, LM01 → GW-RG → RG/IO2, bez udziału HA): st. 1 ładowanie BESS z sieci, st. 2 EV W8 (DLB → 0), st. 3 OG2/OG3, ŚW1/ŚW2, RS-D2, DZ-P, nawadnianie NAW1–NAW8 (wyjścia DO), st. 4 JAC — K-ZN3, st. 5 W6 — K-ZN2, st. 6 sauna W15 — K-ZN1, st. 7 szyna B2 — K-B2 (linia ZRZUT), st. 8 EVU sprężarki PC, st. 9 bufor BESS (limit poboru W10). Zapotrzebowanie niesterowane po st. 1–8 ≤ 32 A na fazę (bilans — rozdz. 4 opisu).",
        "[rev2] RG-Q21 (wejście agregatu, YKY 5×6): C25 3P (Iz 5×6 w ziemi/rurze ≥ 34 A × 0,8 — In ≤ k·Iz spełnione); AGR i QS-B2 do potwierdzenia przez inwestora, bypass serwisowy RG-Q20 → QS-B2 poz. I zostaje.",
        "[rev1] Wyzwalacz Y2 na RG-Q22: QS-B1 jest ręczny i nie może być wyłączony cewką — odłączenie toru EPS przez PWP realizuje Y2 + styk STOP falownika.",
    ]
    yl = bus_legend(msp, 246, 195.0, max_x=407.0)
    y = min(189.0, yl - 3.6)
    text(msp, "Uwagi:", (246, y), 2.0, "S-OPISY", "OPIS-B")
    y -= 3.2
    for n in notes:
        for i, ln in enumerate(L.wrap(n, 1.65, 160, "OPIS-W")):
            text(msp, ("• " if i == 0 else "   ") + ln, (246, y), 1.65,
                 "E-ZMIANY" if n.startswith("[rev2") else "S-OPISY", "OPIS-W")
            y -= 2.3
        y -= 0.5
    fn = L.OUT / "E10.2.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


# ----------------------------------------------------------------------------- struktura
def build_structure():
    doc = L.new_doc()
    symbols.define_schem_blocks(doc)
    msp = doc.modelspace()
    sh = Sheet(msp, "A3", 1.0, (0.0, 0.0), "E10.1", "Schemat strukturalny zasilania budynku",
               "Złącze, RG-E/RG-A, podrozdzielnice, szyny N / B1 / B2, źródła rezerwowe, linia ZRZUT • stan docelowy wg specyfikacji v1.0")
    T = lambda s, x, y, h=1.9, st="OPIS-W", al="LEFT", lay="S-OPISY": text(msp, s, (x, y), h, lay, st, al)

    def box(x1, y1, x2, y2, title, lines=(), fill=False, lay="S-APARATY", color=None):
        rect(msp, x1, y1, x2, y2, lay, **({"color": color} if color else {}))
        T(title, x1 + 1.5, y2 - 3.2, 2.1, "OPIS-WB")
        for k, s in enumerate(lines):
            T(s.replace(" [rev2]", ""), x1 + 1.5, y2 - 6.0 - k * 2.4, 1.6, lay="E-ZMIANY" if "[rev2]" in s else "S-OPISY")
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    def conn(pts, label=None, at=None, lay="S-PRZEWODY", h=1.6, al="LEFT"):
        pline(msp, pts, lay)
        if label:
            T(label, *(at or (pts[0][0] + 1.2, (pts[0][1] + pts[1][1]) / 2)), h, al=al)

    box(24, 226, 70, 262, "ZK (OSD)", ["licznik dwukierunkowy", "zabezp. 32 A gG [rev2]", "moc przyłącz. 22 kW (U1) [rev2]"])
    box(92, 196, 228, 262, "RG-E  garaż 1.15", ["QS-G 63 A + Y1 (PWP), LM01 (CT 100/5)", "SPD T1+T2, GSU (punkt N-PE)",
                                                 "szyna N: RG-Q01…Q22", "QS-B1, QS-B2 (I-0-II)", "szyna B1: RG-Q31…Q42",
                                                 "zrzuty N: K-ZN1…K-ZN3 ← LM01 (RG/IO2) [rev2]"])
    conn([(70, 244), (92, 244)], "C308 YKY 5×16, ≈25 m", (71, 246))
    box(240, 216, 300, 262, "W10 + BESS", ["falownik hybrydowy 3F", "BESS LFP 15–20 kWh", "PV 12–15 kWp (dach)",
                                            "GRID ← RG-Q19 (C129)", "EPS → RG-Q22 (C130)"])
    conn([(228, 242), (240, 242)])
    conn([(228, 232), (240, 232)])
    box(240, 186, 300, 212, "AGR (elewacja N)", ["CEE 32 A 5P, agregat 12–15 kVA", "C420 YKY 5×6 → RG-Q21 C25 [rev2]",
                                                 "→ QS-B2 poz. II", "do potwierdzenia przez inwestora [rev2]"])
    conn([(228, 201), (240, 201)])
    box(312, 216, 408, 262, "RG-A  garaż 1.15 (automatyka)", ["PS24-RG + DC-UPS (RG-Q37)", "SW-DIN-RG, IO1–IO3, GW-RG",
                                                               "K-ZRZUT, TR-NAW 24 V AC, SPD-ETH ×5", "→ ZRZUT 24 V (C447, C190)",
                                                               "uplinki C440/C441 → RACK"])
    conn([(300, 238), (312, 238)])
    # sekcje N / B1 (pasy)
    line(msp, (100, 182), (236, 182), "S-SZYNY", lineweight=70, color=L.BUS_COL["N"])
    line(msp, (236, 182), (400, 182), "S-SZYNY", lineweight=70, color=L.BUS_COL["N"])
    T("SZYNA N (sieć) — odbiory bez zasilania rezerwowego", 124, 183.6, 1.9, "OPIS-WB")
    line(msp, (100, 120), (400, 120), "S-SZYNY", lineweight=70, color=L.BUS_COL["B1"])
    T("SZYNA B1 (backup krytyczny: EPS / agregat / bypass)", 102, 121.6, 1.9, "OPIS-WB")
    conn([(120, 196), (120, 182)])
    conn([(202, 196), (202, 120)])
    T("QS-B1", 203.5, 176.6, 1.6, "OPIS-WB")
    # odbiory N
    nx = [(108, "R-AUT sekcja N", ["RG-Q01 C40 3P", "C449 YDY 5×10", "kuchnia, spiżarnia"]),
          (156, "RP1 sekcja N", ["RG-Q02 C20 3P [rev2]", "+ K-ZN1 (zrzut) [rev2]", "C451 YDY 5×4", "sauna W15 9 kW"]),
          (204, "Odbiory N z RG-E", ["W8 EV — DLB ≤ 22 kW [rev2]", "W6 + K-ZN2, JAC + K-ZN3 [rev2]", "pergola, teren, CEE W12"]),
          (252, "W10 GRID", ["RG-Q19 C32 3P", "C129 YDY 5×10"])]
    for x, t, ls in nx:
        conn([(x + 20, 182), (x + 20, 174)])
        box(x, 146, x + 44, 174, t, ls)
    # odbiory B1
    bx = [(30, "R-AUT sekcja B1", ["RG-Q32 C32 3P", "C450 YDY 5×10", "RA1–RA3 + RCBO"]),
          (80, "RPral (1.03)", ["RG-Q33 C25 3P", "C020 YDY 5×6, 18 m", "P1–P3; B2 przez K-B2"]),
          (130, "RP1 (2.07)", ["RG-Q34 C32 3P", "C188 YDY 5×10, 20 m", "R1–R3; B2 przez K-B2"]),
          (180, "RACK + UPS 2 kVA", ["RG-Q35 RCBO B16", "C196, 1.14"]),
          (226, "SATEL", ["RG-Q36 RCBO B6", "C341, 1.14"]),
          (272, "PC sprężarka W5", ["RG-Q31 C16 3P", "RCD typ B, C116"]),
          (318, "Oświetl. garażu, teren", ["RG-Q38, Q42", "bramy Q39–Q41"]),
          (364, "PS24-RG", ["RG-Q37 RCBO B6", "DC-UPS 24 V"])]
    for x, t, ls in bx:
        conn([(x + 20, 120), (x + 20, 110)])
        box(x, 84, x + 44, 110, t, ls)
    # B2
    T("B2 (komfort) — za stycznikami K-B2 w RPral i RP1: pralka, suszarka, AC-Z, W14, bieżnia", 30, 80, 1.7, "OPIS-WB")
    T("ZRZUT: K-B2 otwarte, gdy EPS-STATUS = wyspa i (SOC < 50 % lub falownik < 15 kW); linia 24 V fail-safe z RG/IO2.DO01.", 30, 77.4, 1.6)
    for k, ln in enumerate(L.wrap("[rev2] PMS 22 kW / 32 A (LM01 → GW-RG → RG/IO2, bez HA): BESS-ładowanie → EV (DLB) → OG/ŚW/RS-D2/DZ-P → K-ZN3 JAC → K-ZN2 W6 → K-ZN1 sauna → K-B2 (B2) → EVU PC; cewki 24 V fail-safe.", 1.6, 196, "OPIS-W")):
        T(ln, 30, 74.6 - k * 2.3, 1.6, lay="E-ZMIANY")
    bus_legend(msp, 92, 265.4)
    conn([(400, 216), (400, 120)], None, None, "S-STER")
    T("ZRZUT 24 V → K-B2", 368, 128, 1.6, "OPIS-WB")
    fn = L.OUT / "E10.1.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


if __name__ == "__main__":
    res = {}
    for fn, win in [build_structure(), build_rg_sources(), *build_rg_feeders(), *build_raut(), build_rpral(), build_rp1()]:
        res[fn.stem] = {"dxf": str(fn), "window": win, "paper": "A3", "scale": 1}
        print(fn.name)
    wf = L.OUT / "windows.json"
    old = json.loads(wf.read_text()) if wf.exists() else {}
    old.update(res)
    wf.write_text(json.dumps(old, indent=1))
