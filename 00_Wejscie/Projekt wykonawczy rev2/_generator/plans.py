# -*- coding: utf-8 -*-
"""Rzuty instalacji E02–E07 (A2, 1:50) na podkładach K01/K02 — rev2.

Na rzucie: symbol + ID (+ h niestandardowa, krótki znacznik obwodu „Q01”); kabel tylko na mostkach;
strzałki zbiorcze „→ RPral · 6 kabli”. Druga (i kolejne) strona: wykaz punktów po pomieszczeniach.
Dwa pliki: <kod>.dxf (kolory warstw wg rozdz. 3.0) i <kod>_print.dxf (monochromatyczny; kolor tylko [rev2]).
"""
import copy
import json
import math
import re
import sys
from collections import defaultdict, Counter

import ezdxf
from ezdxf.math import Vec2

import bglib as L
from bglib import Sheet, Placer, text, line, pline, rect, arrow, SPEC, ROOM_NAMES
import symbols

S = 50.0
HT = 2.5           # minimalna wysokość tekstu na wydruku A2 [mm]
RC = L.REV_COLOR
LED_SEG = json.loads((L.GEN / "led_segments_wyk.json").read_text())

BOARDS = {b["id"]: b for b in SPEC["boards"]}
BOARD_FLOOR = {bid: (1 if b["level"] == "1" else 0) for bid, b in BOARDS.items()}
BOARD_FLOOR.update({"RACK": 0, "SATEL": 0, "AUDIO-1.14": 0, "RG": 0, "GSU": 0})
BOARD_POS = {bid: b["xy"] for bid, b in BOARDS.items()}
BOARD_POS.update({"RG": BOARD_POS["RG-E"], "AUDIO-1.14": BOARD_POS["RACK"], "W10": (4400, -6515)})
PION = tuple(SPEC.get("pion", (2858.0, -8727.0)))
POINT_IDS = {p["id"] for p in SPEC["points"]}

BASE_STYLE = {
    "A_Sciany_PB": ((95, 95, 95), 25), "A_Kreskowanie": ((200, 200, 200), 9),
    "A_Stolarka": ((140, 140, 140), 13), "A_Schody": ((150, 150, 150), 13),
    "W_Meble": ((205, 205, 205), 9), "W_Sanitarne_AGD": ((190, 190, 190), 9),
    "W_Rezerwy": ((200, 200, 200), 9), "A_Osie": ((200, 200, 200), 9),
}
DROP_LAYERS = {"W_Tabele", "W_Numer_wyposazenia", "W_Numer_pomieszczenia", "TR-PION", "A_Wymiary",
               "REF-PION-W02", "A_Osie", "K_Infrastruktura"}
PLAN_BOARDS = {"RG-E", "RG-A", "GSU", "R-AUT", "RACK", "SATEL", "RPral", "RP1", "LZ-S", "LZ-J", "AUDIO-2.07"}


DOOR_114 = (770.0, -9880.0, 1790.0, -9420.0)   # otwór drzwi zewnętrznych 1.14 (x1, y1, x2, y2) — zamurowany [rev2]


def arch_changes(msp, floor):
    """Zmiany architektury uzgodnione z inwestorem (rysowane na kopii podkładu, plik PB bez zmian).
    2026-12-09: drzwi zewnętrzne z pom. 1.14 zlikwidowane — otwór zamurowany (warstwa nośna + ocieplenie)."""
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
    k = {"color": RC}
    line(msp, (790.0, -9420.0), (1770.0, -9420.0), "A_Sciany_PB", **k)            # lico wewnętrzne
    rect(msp, x1, -9680.0, x2, -9440.0, "A_Sciany_PB", **k)                     # warstwa nośna
    rect(msp, x1, y1, x2, -9680.0, "A_Sciany_PB", **k)                          # ocieplenie
    # kreskowanie warstwy nośnej liniami (jak w podkładzie), 45°, co 70 mm
    yb, yt = -9680.0, -9440.0
    d = 70.0
    c = x1 - (yt - yb)
    while c < x2:
        ax, ay = max(c, x1), yb + max(0.0, x1 - c)
        bx, by = min(c + (yt - yb), x2), yb + (min(c + (yt - yb), x2) - c)
        if bx > ax:
            line(msp, (ax, ay), (bx, by), "A_Kreskowanie", **k)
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
        if lay in DROP_LAYERS:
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
    symbols.define_plan_blocks(doc)
    walls = []
    for e in msp:
        if e.dxf.layer == "A_Sciany_PB" and e.dxftype() == "LWPOLYLINE":
            pts = [Vec2(p[0], p[1]) for p in e.get_points()]
            if e.closed and len(pts) > 2:
                pts.append(pts[0])
            walls.append(pts)
        elif e.dxf.layer == "A_Sciany_PB" and e.dxftype() == "LINE":
            walls.append([Vec2(e.dxf.start), Vec2(e.dxf.end)])
    return doc, msp, rooms, walls


def base_segments(msp):
    """Odcinki podkładu, na których nie wolno stawiać tekstu: ściany, kreskowanie ścian, stolarka."""
    out = []
    for e in msp:
        lay = e.dxf.layer
        if lay not in ("A_Sciany_PB", "A_Kreskowanie", "A_Stolarka"):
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


def point_in_poly(pt, poly):
    x, y = pt
    inside = False
    for i in range(len(poly) - 1):
        x1, y1 = poly[i].x, poly[i].y
        x2, y2 = poly[i + 1].x, poly[i + 1].y
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                inside = not inside
    return inside


def wall_normal(pt, walls, maxd=650.0):
    p = Vec2(pt)
    best = None
    for poly in walls:
        for a, b in zip(poly[:-1], poly[1:]):
            ab = b - a
            if ab.magnitude < 1e-6:
                continue
            t = max(0.0, min(1.0, (p - a).dot(ab) / ab.dot(ab)))
            q = a + ab * t
            d = (p - q).magnitude
            if best is None or d < best[0]:
                best = (d, q, ab)
    if best is None or best[0] > maxd:
        return None
    d, q, ab = best
    n = Vec2(-ab.y, ab.x).normalize()
    closed_polys = [w for w in walls if len(w) > 3]

    def in_wall(x):
        return any(point_in_poly((x.x, x.y), w) for w in closed_polys)
    c1, c2 = q + n * 160, q - n * 160
    if in_wall(c1) and not in_wall(c2):
        n = -n
    elif in_wall(c1) == in_wall(c2) and (p - q).magnitude > 1:
        n = (p - q).normalize()
    return n


DIMMED = {"SM1", "S1a", "S1b", "S2"}
KINKIETY = {"SM2", "SM3"}


def sym_for(p):
    """(blok, litera w symbolu, ścienny)."""
    pid, lay, desc = p["id"], p["layer"], p["desc"]
    if lay == "E-OSW-PUNKTY":
        if pid.startswith(("KN", "LN")):
            return "PL_OSW_NOC", None, True
        if p["grp"] in ("A", "B", "C"):
            return "PL_LED", None, False
        if pid == "J1":
            return "PL_OSW_WISZACA", None, False
        if pid in DIMMED:
            return "PL_OSW_DIM", None, False
        if pid in KINKIETY:
            return "PL_KINKIET", None, True
        return "PL_OSW", None, False
    if lay == "E-OSW-STEROWANIE":
        if pid.startswith("KL"):
            m = re.search(r"(\d)-klaw", desc)
            return "PL_KL", (m.group(1) if m else "1"), True
        if pid.startswith("PNO"):
            return "PL_CZ_SCIANA", "N", True
        if pid.startswith("MW"):
            return "PL_CZ_SUF", "M", False
        if pid.startswith("CZ"):
            return "PL_CZ_SUF", "C", False
        if pid.startswith("PIR"):
            return "PL_CZ_SUF", "P", False
    if lay == "E-GNIAZDA":
        if pid.startswith(("PN", "HA")):
            return "PL_PANEL", None, True
        herm = bool(re.search(r"IP4|IP5|IP6", desc)) or pid.startswith("GZ")
        return ("PL_GN_H" if herm else "PL_GN"), None, True
    if lay == "E-SILA":
        if pid in ("W4", "W5", "W6", "W15", "W8", "W9", "W19"):
            return "PL_WYP_3F", None, True
        if pid in ("W12", "AGR"):
            return "PL_GN_3F", None, True
        if pid == "W10":
            return "PL_BOX", "INV", False
        if pid in ("AC-Z", "W2", "W3", "W17"):
            return "PL_BOX", "AC", False
        if pid in ("W16", "W18"):
            return "PL_BOX", {"W16": "STER", "W18": "TR"}[pid], False
        if pid == "W7":
            return "PL_BOX", "W7", False
        return "PL_WYP_1F", None, True
    if lay == "E-NAPEDY":
        if pid.startswith("KD"):
            return "PL_KD", None, True
        if pid == "N9":
            return "PL_BOX", "PDLC", False
        return "PL_NAPED", "M", True
    if lay == "E-HVAC":
        if pid.startswith("TS"):
            return "PL_TS", p.get("func", "S"), True
        if pid.startswith("TP"):
            return "PL_TP", None, False
        if pid.startswith("TH"):
            return "PL_TH", "TH", True
        if pid.startswith("LS"):
            return "PL_BOX", "LS", False
        if pid.startswith("CO"):
            return "PL_BOX", "CO", False
        if pid == "HV01":
            return "PL_BOX", "PC", False
        if pid == "HV02":
            return "PL_BOX", "AHU", False
        if pid == "TK01":
            return "PL_BOX", "TK", False
        if pid == "WM":
            return "PL_BOX", "WM", False
        return None, None, False
    if lay == "E-SATEL":
        if pid.startswith(("KT", "OKD", "BR")):
            return "PL_KT", None, False
        if pid.startswith("PIR"):
            return "PL_PIR", None, False
        if pid.startswith("DET"):
            heat = "ciepła" in desc or pid in ("DET01", "DET03", "DET04", "DET08")
            return "PL_DET", ("θ" if heat else "D"), False
        if pid.startswith("ZA"):
            return "PL_ZA", None, False
        if pid.startswith("MAN"):
            return "PL_MAN", None, True
        if pid.startswith("SY"):
            return "PL_SY", None, True
        return None, None, False
    if lay == "E-LAN":
        if pid.startswith(("AP", "ZB")):
            return "PL_AP", None, False
        if pid.startswith("LAN"):
            return "PL_RJ", None, True
        if pid.startswith("HD"):
            return "PL_HD", None, False
        if pid.startswith("CAM"):
            return "PL_CAM", None, False
        if pid.startswith("AU"):
            return "PL_AU", None, False
        if pid == "ISP01":
            return "PL_PRZEPUST", None, False
    return None, None, False


SKIP_IDS = {"W20", "SAT-AC", "PS24-RG", "PS24-RA", "PS24-RPral", "PS24-RP1", "ZRZUT-RPral", "ZRZUT-RP1",
            "SAT01", "SAT-ORS", "UP-RPral", "UP-RP1", "UP-RG", "C430", "C431", "K-OK", "JAC"}
KD_TO_TELE = {"KD01", "KD02"}
STD_H = {"KL": "105", "GN": "30", "PN": "145", "HA": "145", "TS": "150", "TH": "150", "MAN": "150", "LAN": "30"}


def std_h(p):
    for pre, h in STD_H.items():
        if p["id"].startswith(pre):
            return h
    return None


def short_circ(c):
    m = re.search(r"-(Q\d\d)$", c or "")
    return m.group(1) if m else ""


def label_parts(p):
    """(ID z ?, sufiks: h niestandardowa + znacznik obwodu)."""
    pid = p["id"] + ("?" if p.get("hold") else "")
    suf = []
    h = p["h"]
    if re.fullmatch(r"\d+", h or "") and h != std_h(p):
        suf.append(f"h{h}")
    if p["layer"] in ("E-OSW-PUNKTY", "E-GNIAZDA", "E-SILA", "E-NAPEDY") and p["circuit"] not in ("—", ""):
        q = short_circ(p["circuit"])
        if q:
            suf.append(q)
    return pid, " ".join(suf)


REMOVED_MARKS = {  # elementy usunięte w rev2: (warstwa, opis, położenie)
    "E04": [("E-NAPEDY", "N10 usunięty [rev2]", (14920.0, -3800.0 - 3.2 * S))],
    "E06": [("E-SATEL", "KT12 usunięty — drzwi 1.14 zlikwidowane [rev2]", (1600.0, -9230.0))],
}

SHEETS = {
    "E02": dict(floor=0, layers={"E-OSW-PUNKTY", "E-OSW-STEROWANIE"}, title="Rzut parteru — oświetlenie i sterowanie",
                sub="Wypusty oświetleniowe, taśmy LED (grupy A/B/C), przyciski 24 V, czujniki obecności • podkład K01"),
    "E03": dict(floor=1, layers={"E-OSW-PUNKTY", "E-OSW-STEROWANIE"}, title="Rzut piętra — oświetlenie i sterowanie",
                sub="Wypusty oświetleniowe, taśmy LED (grupy A/B), przyciski 24 V, czujniki obecności • podkład K02"),
    "E04": dict(floor=0, layers={"E-GNIAZDA", "E-SILA", "E-NAPEDY"}, title="Rzut parteru — gniazda, odbiory siłowe, napędy",
                sub="Gniazda 230 V, wypusty urządzeń 1F/3F, napędy osłon • podkład K01"),
    "E05": dict(floor=1, layers={"E-GNIAZDA", "E-SILA", "E-NAPEDY"}, title="Rzut piętra — gniazda, odbiory siłowe, napędy",
                sub="Gniazda 230 V, wypusty urządzeń 1F/3F, PDLC • podkład K02"),
    "E06": dict(floor=0, layers={"E-LAN", "E-SATEL", "E-HVAC"}, title="Rzut parteru — teletechnika, SATEL, HVAC",
                sub="LAN/PoE, Wi-Fi, CCTV, audio, SATEL, czujniki temperatury S/P i klimatu • podkład K01"),
    "E07": dict(floor=1, layers={"E-LAN", "E-SATEL", "E-HVAC"}, title="Rzut piętra — teletechnika, SATEL, HVAC",
                sub="LAN/PoE, Wi-Fi, audio, SATEL, czujniki temperatury S/P i klimatu • podkład K02"),
}


def sheet_points(cfg):
    pts = []
    for p in SPEC["points"]:
        if p["id"] in SKIP_IDS or not p["xy"] or L.floor_of(p) != cfg["floor"]:
            continue
        lay = "E-SATEL" if p["id"] in KD_TO_TELE else p["layer"]
        if lay in cfg["layers"]:
            pts.append(p)
    return pts


def kw(p_or_flag):
    flag = p_or_flag.get("rev2") if isinstance(p_or_flag, dict) else p_or_flag
    return {"color": RC} if flag else {}


def put_text(msp, placer, s, x, y, h, layer, style="OPIS-W", r=0.0, color=None, prefer=None, step=None, leader=True):
    w = L.text_width(s, h, style) * S
    hh = h * 1.32 * S
    box, need, _ = placer.place(x, y, w + 0.4 * S, hh, r, step or 1.2 * S, rings=60, gap=0.4 * S,
                                prefer=prefer, leader_from=2)
    text(msp, s, (box[0] + 0.2 * S, box[1] + 0.22 * h * S), h * S, layer, style, "LEFT", color=color)
    if need and leader:
        p0, p1 = Placer.leader_pts(x, y, r, box)
        line(msp, p0, p1, layer, lineweight=13, **({"color": color} if color else {}))
    return box


def board_rects(floor, walls):
    out = []
    for bid, b in BOARDS.items():
        if BOARD_FLOOR.get(bid) != floor or not b["xy"] or bid not in PLAN_BOARDS:
            continue
        if b.get("plan_rect"):
            x1, y1, x2, y2 = b["plan_rect"]
        else:
            x, y = b["xy"]
            m = re.match(r"\s*(\d+)\s*×\s*(\d+)\s*×\s*(\d+)", b["dims"] or "")
            w, dep = (float(m.group(1)), float(m.group(3))) if m else (400.0, 200.0)
            n = wall_normal((x, y), walls, 900)
            if n is not None and abs(n.x) > abs(n.y):
                x1, x2 = sorted((x, x + dep * (1 if n.x > 0 else -1)))
                y1, y2 = y - w / 2, y + w / 2
            elif n is not None:
                y1, y2 = sorted((y, y + dep * (1 if n.y > 0 else -1)))
                x1, x2 = x - w / 2, x + w / 2
            else:
                x1, x2, y1, y2 = x - w / 2, x + w / 2, y - dep / 2, y + dep / 2
        x1, x2 = sorted((x1, x2))
        y1, y2 = sorted((y1, y2))
        out.append((bid, b, x1, y1, x2, y2))
    return out


def draw_boards(msp, floor, placer, walls):
    labels = []
    for bid, b, x1, y1, x2, y2 in board_rects(floor, walls):
        k = kw(b)
        if b.get("under"):  # element pod inną obudową (np. GSU pod RG-E) — obrys niewidoczny, linią przerywaną
            pl = rect(msp, x1, y1, x2, y2, "E-ROZDZIELNICE", linetype="DASHED2", **k)
            pl.dxf.ltscale = S * 0.4
            labels.append((f"{bid} pod {b['under']}, h {b['h'].split(' ')[0]}", (x1 + x2) / 2, (y1 + y2) / 2,
                           math.hypot(x2 - x1, y2 - y1) / 2, k.get("color")))
            continue
        rect(msp, x1, y1, x2, y2, "E-ROZDZIELNICE", **k)
        hh = msp.add_hatch(dxfattribs={"layer": "E-ROZDZIELNICE", **k})
        hh.paths.add_polyline_path([(x1, y1), (x2, y1), (x2, y2)], is_closed=True)
        hh.set_solid_fill()
        placer.add_obstacle(x1 - 0.2 * S, y1 - 0.2 * S, x2 + 0.2 * S, y2 + 0.2 * S)
        labels.append((bid + ("?" if b.get("hold") else ""), (x1 + x2) / 2, (y1 + y2) / 2,
                       math.hypot(x2 - x1, y2 - y1) / 2, k.get("color")))
    return labels


def draw_board_labels(msp, placer, labels):
    for lab, x, y, r, col in labels:
        put_text(msp, placer, lab, x, y, 2.8, "E-ROZDZIELNICE", "OPIS-B", r=r, color=col)


def draw_pion(msp, placer):
    msp.add_blockref("PL_PION", PION, dxfattribs={"layer": "E-PION", "xscale": S, "yscale": S})
    placer.add_obstacle(PION[0] - 3.4 * S, PION[1] - 3.4 * S, PION[0] + 3.4 * S, PION[1] + 3.4 * S)
    put_text(msp, placer, "PION", PION[0], PION[1], HT, "E-PION", "OPIS-WB", r=3.4 * S)


def find_led_seg(p, floor):
    if p["id"] in SPEC.get("led_segments", {}):
        return SPEC["led_segments"][p["id"]]
    x, y = p["xy"]
    best = None
    for s in LED_SEG.get(str(floor), []):
        (sx, sy), (ex, ey) = s
        if math.hypot(ex - sx, ey - sy) < 250:
            continue
        d = math.hypot(sx - x, sy - y)
        if d < 60 and (best is None or d < best[0]):
            best = (d, s)
    return best[1] if best else None


def cable_label(cid, ctype):
    t = ctype.replace(" (24 V DC)", " 24V").replace(" (24 V, mostek)", " 24V").replace(" (24 V lokalnie)", " 24V")
    return f"{cid} {t}"


VIS_R = {"PL_LED": 1.1, "PL_KD": 2.4, "PL_TS": 2.9, "PL_TH": 3.0}


def trim_pt(c, toward, blk):
    """Punkt na obrysie symbolu (środek c) w kierunku punktu toward."""
    dx, dy = toward[0] - c[0], toward[1] - c[1]
    d = math.hypot(dx, dy)
    if d < 1e-6:
        return c
    ux, uy = dx / d, dy / d
    if blk == "PL_BOX":
        t = min(5.2 * S / abs(ux) if abs(ux) > 1e-9 else 1e18, 2.0 * S / abs(uy) if abs(uy) > 1e-9 else 1e18)
    else:
        t = VIS_R.get(blk, 2.6) * S
    t = min(t, d * 0.45)
    return (c[0] + ux * t, c[1] + uy * t)


def route_bridge(placer, A, B, sym_list, ida, idb):
    """Wybiera przebieg mostka (prosty, L, Z) omijający inne symbole."""
    (x1, y1), (x2, y2) = A, B
    cands = []
    if abs(x1 - x2) < 1 or abs(y1 - y2) < 1:
        cands.append([(x1, y1), (x2, y2)])
    else:
        cands += [[(x1, y1), (x2, y1), (x2, y2)], [(x1, y1), (x1, y2), (x2, y2)]]
    for k in (4.5, -4.5, 7.0, -7.0, 10.0, -10.0):
        o = k * S
        if abs(x1 - x2) >= abs(y1 - y2):
            cands.append([(x1, y1), (x1, y1 + o), (x2, y1 + o), (x2, y2)])
        else:
            cands.append([(x1, y1), (x1 + o, y1), (x1 + o, y2), (x2, y2)])

    def need(blk, p, q):
        dx, dy = abs(q[0] - p[0]), abs(q[1] - p[1])
        if blk == "PL_BOX":
            return (5.2 if dx >= dy else 2.0) * S * 1.3
        return VIS_R.get(blk, 2.6) * S * 1.3

    def hits(pts):
        n = 0
        if math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) < need(sym_list[ida][3], pts[0], pts[1]):
            n += 1
        if math.hypot(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]) < need(sym_list[idb][3], pts[-1], pts[-2]):
            n += 1
        for sid, (cx, cy, r, blk) in sym_list.items():
            if sid in (ida, idb):
                continue
            rr = r * 0.75
            box = (cx - rr, cy - rr, cx + rr, cy + rr)
            for p, q in zip(pts[:-1], pts[1:]):
                if Placer.seg_hits_box((p[0], p[1], q[0], q[1], 0.0), box):
                    n += 1
                    break
        return n
    best = None
    for i, c in enumerate(cands):
        h = hits(c)
        if best is None or h < best[0]:
            best = (h, c)
        if h == 0:
            break
    return best[1]


def draw_bridge_line(msp, placer, sym_list, ida, idb, p):
    """Rysuje linię mostka; zwraca dane do etykiety (lub None)."""
    if ida not in sym_list or idb not in sym_list:
        return None
    xa, ya, ra, ba = sym_list[ida]
    xb, yb, rb, bb = sym_list[idb]
    if p["room"].startswith("elew") or p["from"] in ("AC-Z", "LS01", "LS02", "LS03", "BW"):
        return None
    L0 = math.hypot(xb - xa, yb - ya)
    if L0 > 6000 or L0 < 1.0 * S:
        return None
    pts = route_bridge(placer, (xa, ya), (xb, yb), sym_list, ida, idb)
    pts[0] = trim_pt(pts[0], pts[1], ba)
    pts[-1] = trim_pt(pts[-1], pts[-2], bb)
    lay = "E-SATEL" if p["id"] in KD_TO_TELE else p["layer"]
    msp.add_lwpolyline(pts, dxfattribs={"layer": lay, "lineweight": 18, **kw(p)})
    placer.add_polyline(pts, pad=0.15 * S)
    segs = list(zip(pts[:-1], pts[1:]))
    (ax, ay), (bx, by) = max(segs, key=lambda s: math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
    return ((ax + bx) / 2, (ay + by) / 2, lay)


def draw_bridge_label(msp, placer, mid, p, cab, ctype):
    mx, my, lay = mid
    put_text(msp, placer, cable_label(cab, ctype), mx, my, HT, lay, "OPIS-W", r=0.3 * S,
             color=kw(p).get("color"), step=0.8 * S)


def density(p, pts):
    x, y = p["xy"]
    return sum(1 for q in pts if q is not p and math.hypot(q["xy"][0] - x, q["xy"][1] - y) < 1500)


def draw_point_label(msp, placer, p, cx, cy, r, layer):
    pid, suf = label_parts(p)
    col = kw(p).get("color")
    w1 = L.text_width(pid, HT, "OPIS-WB") * S
    w2 = (L.text_width(" " + suf, HT, "OPIS-W") * S) if suf else 0
    hh = HT * 1.32 * S
    box, need, _ = placer.place(cx, cy, w1 + w2 + 0.4 * S, hh, r, 1.3 * S, rings=60, gap=0.45 * S, leader_from=3)
    x0, y0 = box[0] + 0.2 * S, box[1] + 0.22 * HT * S
    text(msp, pid, (x0, y0), HT * S, layer, "OPIS-WB", "LEFT", color=col)
    if suf:
        text(msp, " " + suf, (x0 + w1, y0), HT * S, layer, "OPIS-W", "LEFT", color=col)
    if need:
        p0, p1 = Placer.leader_pts(cx, cy, r, box)
        line(msp, p0, p1, layer, lineweight=13, **({"color": col} if col else {}))


SRC_NAMES = {"RPral", "R-AUT", "RG", "RP1", "RACK", "SATEL", "LS01", "LS02", "LS03", "AUDIO-1.14", "AUDIO-2.07",
             "LZ-S", "LZ-J", "GSU", "W10"}
SRC_ROOM = {"RPral": "1.03", "LS02": "1.03", "R-AUT": "1.14", "RACK": "1.14", "SATEL": "1.14", "AUDIO-1.14": "1.14",
            "LS01": "1.14", "RG": "1.15", "GSU": "1.15", "W10": "1.15", "RP1": "2.07", "AUDIO-2.07": "2.07",
            "LS03": "2.07", "LZ-S": "1.09", "LZ-J": "1.10"}


def draw_room_bundles(msp, placer, pts, rooms, floor):
    room_pos = {rid: pos for rid, pos in rooms}
    agg = defaultdict(Counter)
    for p in pts:
        for src, cab in [(p["from"], p["cable"])] + [(e["from"], e["cable"]) for e in p["extra_cables"]]:
            if src in SRC_NAMES and cab and cab != "—" and SRC_ROOM.get(src) != p["room"]:
                agg[p["room"]][src] += 1
    for room, cnt in agg.items():
        if room not in room_pos:
            continue
        rx, ry = room_pos[room]
        lines = []
        for src, n in sorted(cnt.items(), key=lambda kv: -kv[1]):
            other = BOARD_FLOOR.get(src, 0) != floor
            lines.append(f"→ {src} · {L.plural_kabel(n)}" + (" (pion)" if other else ""))
        h = HT
        w = max(L.text_width(s, h, "OPIS-W") for s in lines) * S
        hh = len(lines) * h * 1.32 * S
        box, _, _ = placer.place(rx, ry - 1.6 * S, w + 0.4 * S, hh, 0.5 * S, 0.9 * S, rings=70,
                                 prefer=[(0, -1), (1, -1), (-1, -1), (1, 0), (-1, 0), (0, 1)])
        yy = box[3]
        for s in lines:
            yy -= h * 1.32 * S
            text(msp, s, (box[0] + 0.2 * S, yy + 0.22 * h * S), h * S, "E-OPISY", "OPIS-W", color=8)
        main = cnt.most_common(1)[0][0]
        tgt = BOARD_POS.get(main) if BOARD_FLOOR.get(main, 0) == floor else PION
        ax, ay = box[0] - 0.3 * S, (box[1] + box[3]) / 2
        if tgt:
            # strzałka od krawędzi tekstu (lewej / prawej / górnej / dolnej — najbliższej celu)
            cxb, cyb = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            ang = math.atan2(tgt[1] - cyb, tgt[0] - cxb)
            dist = math.hypot(tgt[0] - cxb, tgt[1] - cyb)
            ca, sa = math.cos(ang), math.sin(ang)
            hw, hh2 = (box[2] - box[0]) / 2 + 0.3 * S, (box[3] - box[1]) / 2 + 0.3 * S
            tt = min(hw / abs(ca) if abs(ca) > 1e-9 else 1e18, hh2 / abs(sa) if abs(sa) > 1e-9 else 1e18)
            ax, ay = cxb + tt * ca, cyb + tt * sa
            if dist - tt > 900:
                for ln in (10 * S, 8 * S, 6 * S, 4.5 * S):
                    ln = min(ln, dist - tt - 400)
                    if ln < 3.5 * S:
                        break
                    bx, by = ax + ln * ca, ay + ln * sa
                    if placer.path_clear((ax, ay), (bx, by), ignore_pt=None, shrink=0.05 * S):
                        arrow(msp, (ax, ay), (bx, by), 1.6 * S, "E-OPISY", color=8, lineweight=18)
                        placer.add_segment((ax, ay), (bx, by), pad=0.2 * S)
                        break


LEGEND_TEXT = {
    "PL_OSW": "Wypust oświetleniowy sufitowy (oprawa 230 V)",
    "PL_OSW_DIM": "Oprawa ściemniana 230 V (TE)",
    "PL_OSW_WISZACA": "Oprawa wisząca (zaczep ≥ 10 kg), ściemniana",
    "PL_KINKIET": "Kinkiet (wypust ścienny)",
    "PL_OSW_NOC": "Oprawa nocna dopuszkowa 230 V Ø60 (KN, LN)",
    "PL_LED": "Taśma LED 24 V — punkt zasilania, odcinek orientacyjny",
    "PL_LED_GR": "Grupa LED A / C (A: PWM + LZ; C: repeater LZ-S/LZ-J)",
    "PL_PSU": "Grupa LED B — zasilacz lokalny",
    "PL_KL": "Stacja przycisków 24 V (cyfra = liczba klawiszy)",
    "PL_CZ_SUF": "Czujnik sufitowy: M mmWave, C PIR/HF, P PIR",
    "PL_CZ_SCIANA": "Czujnik ruchu przypodłogowy (N), h 20",
    "PL_PANEL": "Tablet PoE w puszce głębokiej",
    "PL_GN": "Gniazdo 2P+Z 16 A",
    "PL_GN_H": "Gniazdo hermetyczne IP44 / IP55",
    "PL_GN_3F": "Gniazdo CEE 3F (W12, AGR)",
    "PL_WYP_1F": "Wypust / puszka urządzenia 230 V",
    "PL_WYP_3F": "Wypust trójfazowy 400 V",
    "PL_NAPED": "Napęd osłony 230 V ↑↓",
    "PL_BOX": "Urządzenie (kod w symbolu)",
    "PL_TS": "Czujnik temperatury ukryty: S sterujący strefę, P pomiarowy",
    "PL_TH": "Czujnik klimatu Modbus (CO₂/RH/T)",
    "PL_TP": "Czujnik podłogowy NTC w rurce Ø16",
    "PL_KT": "Kontaktron SATEL",
    "PL_PIR": "Czujka ruchu SATEL",
    "PL_DET": "Czujka pożarowa: D dymu, θ ciepła",
    "PL_ZA": "Czujnik zalania (→ zawór W7)",
    "PL_SY": "Sygnalizator SATEL",
    "PL_MAN": "Manipulator SATEL",
    "PL_KD": "Czytnik / zamek Dz1",
    "PL_RJ": "Gniazdo RJ45 Cat.6",
    "PL_AP": "Punkt dostępowy Wi-Fi / Zigbee",
    "PL_CAM": "Kamera IP PoE",
    "PL_AU": "Głośnik strefy audio",
    "PL_HD": "Przepust HDMI (Ø50 z pilotem)",
    "PL_PRZEPUST": "Przepust / wejście światłowodu",
    "PL_USUNIETY": "Element usunięty w rev2",
}
WALL_SYMS = ("PL_GN", "PL_GN_H", "PL_GN_3F", "PL_KL", "PL_PANEL", "PL_WYP_1F", "PL_WYP_3F", "PL_NAPED", "PL_TS",
             "PL_TH", "PL_RJ", "PL_KINKIET", "PL_OSW_NOC", "PL_CZ_SCIANA")

NOTES = {
    "E02": ["Odcinki taśm LED orientacyjne — długości wg projektu wnętrz (U11).",
            "Grupa A: PWM w rozdzielnicy + zasilacz w LZ; B: 230 V z DO + zasilacz lokalny; C: repeater LZ-S / LZ-J (?).",
            "Światła nocne KN, LN: oprawy 230 V Ø60 z wyjść DO [rev2]."],
    "E03": ["Światła nocne KN, LN: oprawy 230 V Ø60 z wyjść DO [rev2].",
            "Sauna: Sa1 IP67 ≤ 90 °C, zasilacz poza kabiną, w kabinie SiHF."],
    "E04": ["Napędy N1–N8: YDYp 4×1,5 (L↑, L↓, N, PE), ZAŁ + KIER [rev2].",
            "Lustro i mata na osobnych wyjściach — do puszki za lustrem YDYp 4×1,5 [rev2].",
            "Pokój 1.04 bez karniszy — N10 usunięty [rev2].",
            "1.14: drzwi zewnętrzne zlikwidowane (wejście z garażu, D1); W7 w zestawie wodomierzowym [rev2]."],
    "E05": ["Lustro ŁP2.03.04 i mata W13 na osobnych wyjściach — YDYp 4×1,5 [rev2].",
            "Sauna W15: sekcja N RP1, zrzut K-ZN1 w RG-E [rev2]."],
    "E06": ["S — czujnik sterujący strefę LS, P — pomiarowy; bez lokalnej nastawy [rev2].",
            "1.14: drzwi zewnętrzne zlikwidowane — KT12 usunięty; przyłącze wody i kolektor sond — ZA08 (Z41) [rev2].",
            "Przydział stref do potwierdzenia wg projektu IS (U2)."],
    "E07": ["S — czujnik sterujący strefę LS03, P — pomiarowy (hol 2.01) [rev2].",
            "Przydział stref do potwierdzenia wg projektu IS (U2)."],
}


def draw_side_panel(sh, code, used):
    msp = sh.msp
    x0, y = 413.0, 391.0
    sh.t("LEGENDA", x0, y, 3.2, "E-OPISY", "OPIS-B")
    y -= 7.0
    order = list(LEGEND_TEXT)
    for blk in order:
        if blk not in used:
            continue
        cy = y - 1.2
        dy = 2.4 if blk in WALL_SYMS else 0.0
        msp.add_blockref(blk, sh.m(x0 + 5, cy - dy), dxfattribs={"layer": "E-OPISY", "xscale": S * 0.8, "yscale": S * 0.8})
        lines = L.wrap(LEGEND_TEXT[blk], HT, 150, "OPIS-W")
        for i, ln in enumerate(lines):
            sh.t(ln, x0 + 13, y - 2.6 - i * 3.4, HT, "E-OPISY", "OPIS-W")
        y -= max(6.2, 3.4 * len(lines) + 2.4)
    sh.rc(x0 + 2, y - 4.2, x0 + 8, y - 1.2, "E-ROZDZIELNICE")
    sh.t("Rozdzielnica / szafa (obrys w skali)", x0 + 13, y - 4.0, HT, "E-OPISY", "OPIS-W")
    y -= 6.6
    msp.add_blockref("PL_PION", sh.m(x0 + 5, y - 1.8), dxfattribs={"layer": "E-PION", "xscale": S * 0.6, "yscale": S * 0.6})
    sh.t("Oś pionu 1.14 ↔ 2.07", x0 + 13, y - 3.0, HT, "E-OPISY", "OPIS-W")
    y -= 7.0
    sh.t("OPIS PUNKTU", x0, y, 2.8, "E-OPISY", "OPIS-B")
    y -= 4.6
    sh.t("GN53 h30 Q08", x0, y, HT, "E-OPISY", "OPIS-WB")
    sh.t("ID, h gdy niestandardowa, obwód", x0 + 38, y, HT, "E-OPISY", "OPIS-W")
    y -= 4.0
    sh.t("DET07?", x0, y, HT, "E-OPISY", "OPIS-WB")
    sh.t("? — do potwierdzenia przez inwestora", x0 + 38, y, HT, "E-OPISY", "OPIS-W")
    y -= 4.0
    sh.t("[rev2]", x0, y, HT, "E-OPISY", "OPIS-WB", )
    text(msp, "kolor — zmiana rev2", sh.m(x0 + 38, y), HT * S, "E-OPISY", "OPIS-W", color=RC)
    y -= 4.0
    sh.t("C346 YDYp 3×1,5", x0, y, HT, "E-OPISY", "OPIS-W")
    sh.t("kabel mostka / pętli", x0 + 38, y, HT, "E-OPISY", "OPIS-W")
    y -= 4.0
    sh.t("→ RPral · 6 kabli", x0, y, HT, "E-OPISY", "OPIS-W")
    sh.t("kable home-run z pomieszczenia", x0 + 38, y, HT, "E-OPISY", "OPIS-W")
    y -= 6.0
    sh.t("UWAGI", x0, y, 2.8, "E-OPISY", "OPIS-B")
    y -= 4.4
    for n in NOTES[code] + ["Wysokości h [cm] od posadzki wykończonej do osi puszki; dane, adresy i kable — wykaz punktów (str. 2) i część opisowa."]:
        lines = L.wrap(n, HT, 166, "OPIS-W")
        if y - 3.4 * len(lines) < 92:
            break
        for i, ln in enumerate(lines):
            col = RC if "[rev2]" in n else None
            text(msp, ("• " if i == 0 else "   ") + ln, sh.m(x0, y), HT * S, "E-OPISY", "OPIS-W", color=col)
            y -= 3.4
        y -= 0.8


# ------------------------------------------------------------------ wykaz punktów (strony 2…)
WCOLS = [("ID", 26), ("Opis", 122), ("h", 22), ("Obwód", 36), ("Kabel", 72)]


def cable_rows(p):
    out = []
    for cab, typ, src in [(p["cable"], p["type"], p["from"])] + [(e["cable"], e["type"], e["from"]) for e in p["extra_cables"]]:
        if not cab or cab == "—":
            continue
        rel = (f"← {src}" if src in POINT_IDS else (f"→ {src}" if src and src != "—" else ""))
        out.append(f"{cab} {typ} {rel}".strip())
    return out or ["—"]


def wykaz_pages(msp, code, cfg, pts, x_base):
    """Rysuje strony wykazu w modelu, zaczynając od x_base. Zwraca listę okien."""
    rooms = defaultdict(list)
    order_layers = ["E-OSW-PUNKTY", "E-OSW-STEROWANIE", "E-GNIAZDA", "E-SILA", "E-NAPEDY", "E-LAN", "E-SATEL", "E-HVAC"]
    for p in pts:
        rooms[p["room"]].append(p)
    for r in rooms:
        rooms[r].sort(key=lambda p: (order_layers.index(p["layer"]) if p["layer"] in order_layers else 9, p["id"]))
    room_keys = sorted(rooms, key=lambda r: (r.startswith("elew"), r))
    blocks = []
    for r in room_keys:
        name = ROOM_NAMES.get(r, "elewacja" if r.startswith("elew") else r)
        rows = []
        for p in rooms[r]:
            desc = p["desc"]
            if p.get("hold"):
                desc += " — do potwierdzenia przez inwestora"
            dl = L.wrap(desc, HT, WCOLS[1][1] - 2, "OPIS-W")
            kl = []
            for c in cable_rows(p):
                kl += L.wrap(c, HT, WCOLS[4][1] - 2, "OPIS-W")
            hv = (p["h"] or "—") + ("?" if p.get("hold") and re.fullmatch(r"\d+", p["h"] or "") else "")
            hl = L.wrap(hv, HT, WCOLS[2][1] - 2, "OPIS-W")
            ov = p["circuit"] if p["circuit"] not in ("", "—") else "—"
            ol = L.wrap(ov, HT, WCOLS[3][1] - 2, "OPIS-W")
            n = max(len(dl), len(kl), len(hl), len(ol), 1)
            rows.append((p, dl, hl, ol, kl, n))
        blocks.append((f"{r}  {name}", rows))
    windows = []
    page = 0
    lh = HT * 1.36
    colw = sum(w for _, w in WCOLS)
    while blocks:
        page += 1
        X0 = x_base + (page - 1) * (594 + 40) * S
        sh = Sheet(msp, "A2", S, (X0, -19100.0), code, f"{cfg['title']} — wykaz punktów ({page + 1}/…)",
                   "ID · opis · h [cm] · obwód · kabel (typ, zakończenie: → rozdzielnica / ← mostek od punktu) • kolor: zmiana rev2 • ? do potwierdzenia")
        cols = [(22.0, 392.0, 14.0), (22.0 + colw + 8, 392.0, 92.0)]
        ci = 0
        x, y, ymin = cols[0]

        def header(x, y):
            xx = x
            for name, w in WCOLS:
                sh.t(name, xx + 1, y - HT - 0.6, HT, "E-OPISY", "OPIS-WB")
                xx += w
            sh.ln((x, y - HT - 2.0), (x + colw, y - HT - 2.0), "E-RAMKA-CIENKA")
            return y - HT - 3.2
        y = header(x, y)
        while blocks:
            title, rows = blocks[0]
            need_title = HT * 1.5 + 2
            if not rows:
                blocks.pop(0)
                continue
            first_h = rows[0][5] * lh + 1.2
            if y - need_title - first_h < ymin:
                ci += 1
                if ci >= len(cols):
                    break
                x, y, ymin = cols[ci]
                y = header(x, y)
            sh.t(title, x + 1, y - HT - 0.4, 2.8, "E-OPISY", "OPIS-B")
            y -= need_title + 1.0
            while rows:
                p, dl, hl, ol, kl, n = rows[0]
                hrow = n * lh + 1.2
                if y - hrow < ymin:
                    break
                col = kw(p).get("color")
                vals = [[p["id"] + ("?" if p.get("hold") else "")], dl, hl, ol, kl]
                xx = x
                for (name, w), lines in zip(WCOLS, vals):
                    for i, ln in enumerate(lines):
                        text(msp, ln, sh.m(xx + 1, y - (i + 1) * lh + 0.6), HT * S, "E-OPISY",
                             "OPIS-WB" if name == "ID" else "OPIS-W", "LEFT", color=col)
                    xx += w
                y -= hrow
                sh.ln((x, y + 0.3), (x + colw, y + 0.3), "E-RAMKA-CIENKA")
                rows.pop(0)
            if rows:
                ci += 1
                if ci >= len(cols):
                    break
                x, y, ymin = cols[ci]
                y = header(x, y)
                blocks[0] = (title + " (cd.)", rows)
            else:
                blocks.pop(0)
        windows.append(sh.window)
    return windows


# ------------------------------------------------------------------ arkusz
def build_plan(code):
    cfg = SHEETS[code]
    floor = cfg["floor"]
    doc, msp, rooms, walls = load_base(floor)
    X0 = -2250.0 if floor == 0 else -2050.0
    Y0 = -19100.0
    sh = Sheet(msp, "A2", S, (X0, Y0), code, cfg["title"] + " (1/…)", cfg["sub"])
    placer = Placer(bounds=(sh.m(21, 11)[0], sh.m(21, 11)[1], sh.m(408, 0)[0], sh.m(0, 391)[1]))
    placer.add_obstacle(*sh.m(20, 391), *sh.m(410, 410))
    placer.add_obstacle(*sh.m(409, 11), *sh.m(585, 410))
    for seg in base_segments(msp):
        placer.add_segment(*seg, pad=0.15 * S)
    tb = sh.tb
    placer.add_obstacle(*sh.m(tb[0] - 2, tb[1]), *sh.m(tb[2], tb[3] + 2))
    pts = sheet_points(cfg)
    byid = {p["id"]: p for p in pts}
    used = Counter()
    sym_boxes = {}
    # symbole: pozycje, rozsunięcie nakładających się, potem przeszkody
    pre = []
    for p in pts:
        blk, inner, wall = sym_for(p)
        if not blk:
            continue
        x, y = p["xy"]
        n = wall_normal((x, y), walls) if wall else None
        rot = math.degrees(math.atan2(n.y, n.x)) - 90.0 if n is not None else 0.0
        off = (n.x * 2.8 * S, n.y * 2.8 * S) if (wall and n is not None and blk in WALL_SYMS) else (0.0, 0.0)
        r = (2.0 if blk == "PL_LED" else 5.4 if blk == "PL_BOX" else 3.6) * S
        pre.append({"p": p, "blk": blk, "inner": inner, "wall": wall and n is not None, "rot": rot, "n": n,
                    "ins": [x, y], "c": [x + off[0], y + off[1]], "r": r, "moved": False})
    brs = [(x1, y1, x2, y2) for bid, b, x1, y1, x2, y2 in board_rects(floor, walls) if not b.get("under")]

    def hits_board(cx, cy, r):
        m = 0.3 * S
        return any(cx + r > x1 - m and cx - r < x2 + m and cy + r > y1 - m and cy - r < y2 + m for x1, y1, x2, y2 in brs)
    for q in pre:
        cx, cy = q["c"]
        if not hits_board(cx, cy, q["r"]):
            continue
        best = None
        n = q["n"] if q["wall"] else wall_normal((cx, cy), walls, 900)
        dirs = []
        if n is not None:  # najpierw w głąb pomieszczenia, potem wzdłuż ściany
            dirs += [(n.x, n.y), (-n.y, n.x), (n.y, -n.x)]
        dirs += [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (0.7, -0.7), (-0.7, 0.7), (-0.7, -0.7)]
        for ux, uy in dirs:
            for k in range(1, 41):
                d = k * 0.5 * S
                if not hits_board(cx + ux * d, cy + uy * d, q["r"]):
                    best = (ux * d, uy * d)
                    break
            if best:
                break
        if best:
            for key in ("c", "ins"):
                q[key][0] += best[0]
                q[key][1] += best[1]
            q["moved"] = True
    for _ in range(8):
        moved = False
        for i in range(len(pre)):
            for j in range(i + 1, len(pre)):
                a, b = pre[i], pre[j]
                dx, dy = b["c"][0] - a["c"][0], b["c"][1] - a["c"][1]
                d = math.hypot(dx, dy)
                need = a["r"] + b["r"] + 0.3 * S
                if d >= need:
                    continue
                mv = b if (not b["wall"] or a["wall"]) else a
                other = a if mv is b else b
                ux, uy = ((mv["c"][0] - other["c"][0]) / d, (mv["c"][1] - other["c"][1]) / d) if d > 1 else (1.0, 0.0)
                if mv["wall"]:
                    tx, ty = -mv["n"].y, mv["n"].x
                    sgn = 1.0 if (ux * tx + uy * ty) >= 0 else -1.0
                    ux, uy = tx * sgn, ty * sgn
                step = need - d + 0.1 * S
                for key in ("c", "ins"):
                    mv[key][0] += ux * step
                    mv[key][1] += uy * step
                mv["moved"] = True
                moved = True
        if not moved:
            break
    sym_boxes = {}
    sym_list = {}
    for q in pre:
        p = q["p"]
        cx, cy = q["c"]
        sym_boxes[p["id"]] = (cx, cy, q["r"])
        sym_list[p["id"]] = (cx, cy, q["r"], q["blk"])
        placer.add_obstacle(cx - q["r"], cy - q["r"], cx + q["r"], cy + q["r"])
        if q["moved"]:
            x0, y0 = p["xy"]
            msp.add_circle((x0, y0), 0.45 * S, dxfattribs={"layer": p["layer"], **kw(p)})
            ang = math.atan2(cy - y0, cx - x0)
            ex, ey = cx - q["r"] * 0.8 * math.cos(ang), cy - q["r"] * 0.8 * math.sin(ang)
            line(msp, (x0, y0), (ex, ey), p["layer"], lineweight=13, **kw(p))
            placer.add_segment((x0, y0), (ex, ey), pad=0.15 * S)
            placer.add_obstacle(x0 - 0.6 * S, y0 - 0.6 * S, x0 + 0.6 * S, y0 + 0.6 * S)
    pre = [(q["p"], q["blk"], q["inner"], q["wall"], q["rot"], q["ins"]) for q in pre]
    # obrysy rozdzielnic (przeszkody) i linie mostków — przed etykietami i znacznikami grup
    board_labels = draw_boards(msp, floor, placer, walls)
    bridge_labels = []
    for p in pts:
        if p["id"] not in sym_boxes:
            continue
        links = []
        if p["from"] in byid:
            links.append((p["from"], p["cable"], p["type"]))
        links += [(e["from"], e["cable"], e["type"]) for e in p["extra_cables"] if e["from"] in byid]
        for src, cab, typ in links:
            mid = draw_bridge_line(msp, placer, sym_list, src, p["id"], p)
            if mid:
                bridge_labels.append((mid, p, cab, typ))
    for p, blk, inner, wall, rot, ins in pre:
        x, y = ins
        lay = "E-SATEL" if p["id"] in KD_TO_TELE else p["layer"]
        k = kw(p)
        ref = msp.add_blockref(blk, (x, y), dxfattribs={"layer": lay, "xscale": S, "yscale": S, "rotation": rot, **k})
        ref.add_auto_attribs({"ID": p["id"], "POM": p["room"], "H": p["h"], "ROZDZ": p["board"], "ADRES": p["ctrl"],
                              "OBWOD": p["circuit"], "KABEL": " ".join([p["cable"]] + [e["cable"] for e in p["extra_cables"]]),
                              "GR": p["grp"], "OPIS": p["desc"][:250]})
        used[blk] += 1
        cx, cy, r = sym_boxes[p["id"]]
        if inner:
            text(msp, inner, (cx, cy), HT * S, lay, "OPIS-B", "MIDDLE_CENTER", color=k.get("color"))
        if blk == "PL_LED":
            seg = find_led_seg(p, floor)
            if seg:
                (sx, sy), (ex, ey) = seg
                pl = msp.add_lwpolyline([(x, y), (ex, ey)], dxfattribs={"layer": lay, "const_width": 0.45 * S, **k})
                pl.dxf.linetype = "DASHED2"
                pl.dxf.ltscale = S * 0.6
                placer.add_segment((x, y), (ex, ey), pad=0.5 * S)
            if p["grp"] == "B" and p["from"] not in POINT_IDS:
                bx = placer.place(x, y, 4.0 * S, 4.0 * S, 1.9 * S, 0.6 * S, rings=40, gap=0.2 * S,
                                  prefer=[(1, -1), (1, 1), (-1, -1), (-1, 1), (1, 0), (-1, 0)])[0]
                ox, oy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
                msp.add_blockref("PL_PSU", (ox, oy), dxfattribs={"layer": lay, "xscale": S, "yscale": S, **k})
                used["PL_PSU"] += 1
            if p["grp"] in ("A", "C"):
                bx = placer.place(x, y, 4.6 * S, 4.6 * S, 1.9 * S, 0.6 * S, rings=40, gap=0.2 * S,
                                  prefer=[(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 1), (0, -1)])[0]
                gx, gy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
                msp.add_blockref("PL_LED_GR", (gx, gy), dxfattribs={"layer": lay, "xscale": S, "yscale": S, **k})
                text(msp, p["grp"], (gx, gy), HT * S, lay, "OPIS-B", "MIDDLE_CENTER", color=k.get("color"))
                used["PL_LED_GR"] += 1
    # rozdzielnice, pion
    draw_board_labels(msp, placer, board_labels)
    draw_pion(msp, placer)
    # element usunięty (N10) — tylko E04
    for lay_r, lab, (x, y) in REMOVED_MARKS.get(code, []):
        msp.add_blockref("PL_USUNIETY", (x, y), dxfattribs={"layer": lay_r, "xscale": S, "yscale": S, "color": RC})
        placer.add_obstacle(x - 2.8 * S, y - 2.8 * S, x + 2.8 * S, y + 2.8 * S)
        put_text(msp, placer, lab, x, y, HT, lay_r, "OPIS-WB", r=2.8 * S, color=RC)
        used["PL_USUNIETY"] += 1
    if floor == 0 and code != "E06":   # zamurowany otwór drzwi 1.14 (na E06 opisany przy KT12)
        put_text(msp, placer, "drzwi zlikwidowane — ściana [rev2]", 1280.0, -9650.0, HT, "E-OPISY", "OPIS-W", r=6.0 * S, color=RC)
    # nazwy pomieszczeń
    for rid, (rx, ry) in rooms:
        put_text(msp, placer, f"{rid} {ROOM_NAMES.get(rid, '')}", rx, ry, HT, "E-OPISY", "OPIS", r=0, color=8,
                 prefer=[(0, 0.01), (0, 1), (0, -1), (1, 0), (-1, 0)], leader=False)
    # opisy mostków
    for mid, p, cab, typ in bridge_labels:
        draw_bridge_label(msp, placer, mid, p, cab, typ)
    # etykiety punktów
    for p in sorted(pts, key=lambda p: -density(p, pts)):
        if p["id"] not in sym_boxes:
            continue
        cx, cy, r = sym_boxes[p["id"]]
        draw_point_label(msp, placer, p, cx, cy, r, "E-SATEL" if p["id"] in KD_TO_TELE else p["layer"])
    draw_room_bundles(msp, placer, pts, rooms, floor)
    draw_side_panel(sh, code, used)
    windows = [sh.window] + wykaz_pages(msp, code, cfg, pts, X0 + (594 + 40) * S)
    # numeracja stron w nagłówkach („1/…” → „1/n”)
    n = len(windows)
    for t in msp.query("TEXT"):
        if "/…)" in t.dxf.text:
            t.dxf.text = t.dxf.text.replace("/…)", f"/{n})")
    fn = L.OUT / f"{code}.dxf"
    doc.saveas(str(fn))
    # wersja do wydruku: pióra czarne i szare wg warstw, kolor tylko rev2
    for lay in doc.layers:
        nm = lay.dxf.name
        if nm.startswith(("E-", "S-")):
            lay.color = 8 if nm in ("E-OPISY", "E-TRASY", "E-TRASY-SYG", "E-RAMKA-CIENKA") else 7
            if lay.dxf.hasattr("true_color"):
                lay.dxf.discard("true_color")
    doc.saveas(str(L.OUT / f"{code}_print.dxf"))
    return fn, windows, len(pts)


if __name__ == "__main__":
    codes = sys.argv[1:] or list(SHEETS)
    wf = L.OUT / "windows.json"
    res = json.loads(wf.read_text()) if wf.exists() else {}
    for c in codes:
        fn, wins, n = build_plan(c)
        res[c] = {"dxf": str(fn), "print": str(L.OUT / f"{c}_print.dxf"), "pages": wins, "paper": "A2", "scale": 50}
        print(c, n, "punktów,", len(wins), "str.")
    wf.write_text(json.dumps(res, indent=1))
