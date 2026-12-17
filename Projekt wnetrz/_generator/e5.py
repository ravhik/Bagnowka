# -*- coding: utf-8 -*-
"""E5 rev. B — rozwinięcia ścian 1:25 (poziom wykonawczy): przegrody w przekroju z kreskowaniem, fronty z fugami 3 mm i kierunkiem
otwierania, AGD w niszach, okładziny z podziałem płyt, punkty instalacji (symbole elektryczne i wod-kan) z łańcuchem położeń,
łańcuchy modułów i otworów, rzędne poziomów, oprawy E4; rzut zabudowy 1:25 z wymiarami i przekrój 1-1 przez ciąg roboczy 1:20.
Pilotaż: kuchnia 1.11 (+ witryna przy półwyspie) i spiżarnia 1.13. Uwagi inwestora 2026-12-10: moduły przy płycie 60, zlew 80,
narożna „ile wyjdzie”, okno O1 w osi zlewu, zabudowa do sufitu, witryna 35, O11 rozwierne z klamką dwustronną zlicowane z blatem,
chłodziarka bez zamrażalnika w spiżarni tuż za wejściem."""
import math

from shapely.geometry import box

import e4c as D
import e4r as R4
import e5art as A
import qa_overlap as QA
import src
import wlib as L

S = 25.0
LY = dict(wall="W-ROZW-KONTUR", sect="W-ROZW-PRZEKROJ", furn="W-ROZW-MEBLE", app="W-ROZW-AGD", open="W-ROZW-OTWORY", fin="W-ROZW-OKLADZINY",
          inst="W-ROZW-INSTAL", wod="W-ROZW-WODKAN", osw="W-ROZW-OSW", dim="W-ROZW-WYMIARY", num="W-ROZW-NUMERY", hid="W-ROZW-UKRYTE",
          tab="S-TABELA", key="W-ROZW-KLUCZ")
H = 2800.0
PL, CB, CT = 100.0, 890.0, 910.0          # cokół, spód blatu, wierzch blatu
TALL, TOPU = 2200.0, 2780.0               # podział zabudowy wysokiej, wierzch nadstawek (2 cm szczeliny pod stropem +2,80)
G = 1.5                                   # połowa fugi frontów (fuga 3 mm)
SPLASH = 1460.0                           # pas Ś7 do +1,46
# ---------------------------------------------------------------- układ kuchni E5 rev. B (współrzędne planu, mm)
YN, YS = -8980.0, -13190.0                # lica: ściana płn. kuchni, ściana płd. przy ciągu zach.
XW, XF = 2660.0, 3261.0                   # lico ściany zach., lico frontów ciągu zach. (blat 2640…3261)
YCOL = -9615.0                            # lico frontów zabudowy wysokiej (płn.)
MOD_A = [  # moduły ciągu zach. od płd.: (nazwa, szer., rodzaj)
    ("blenda", 20, "blenda"), ("M1", 600, "S3"), ("M2", 600, "S2"), ("M3", 600, "S3"), ("M4", 800, "DD"), ("M5", 600, "ZM"),
    ("M6", 335, "D"), ("fil", 20, "blenda")]
SA = {}
_s = 0.0
for _n, _w, _k in MOD_A:
    SA[_n] = (_s, _s + _w)
    _s += _w
SINK_Y = YS + (SA["M4"][0] + SA["M4"][1]) / 2          # oś zlewu −10,97
HOB_Y = YS + (SA["M2"][0] + SA["M2"][1]) / 2           # oś płyty −12,27
WIN = (SINK_Y - 850, SINK_Y + 850)                     # O1 1,70 w osi zlewu (było −11,92…−10,22)
XCOL = (3261.0, 3861.0)                                # słupek piekarnika (przesunięty 0,20 m na zach.)
XFR = (3861.0, 4661.0)                                 # wnęka lodówki 80
XD4 = (4720.0, 5520.0)                                 # drzwi ukryte D4 (otwór w SW05 bez zmian położenia)
YPEN = (-10780.0, -13180.0)                            # półwysep
XPEN = (4558.0, 5558.0)
YWIT = -12830.0                                        # witryna 35 na końcu półwyspu (−12,83…−13,18)
# spiżarnia
XP = (3760.0, 6320.0)
YP = (-7020.0, -8820.0)
FRIDGE_P = (3760.0, -8800.0, 4410.0, -8200.0)          # chłodziarka bez zamrażalnika 60 × 65 × 186
SHELF_W = (3760.0, -8200.0, 4160.0, -7520.0)
CNT_N = (3760.0, -7520.0, 5720.0, -7020.0)             # blat płn. pod oknem O11 (+0,91)
CNT_E = (5720.0, -8800.0, 6320.0, -7040.0)             # blat wsch.
O11 = (4680.0, 5600.0, 910.0, 2010.0)                  # okno wewn. do garażu: x, parapet = blat +0,91, nadproże +2,01

# ---------------------------------------------------------------- punkty instalacji (rev2 → E4 → E5)
E5_PTS = {  # id: ((x, y), h [mm], opis, rejestr, symbol)
    "GN23": ((2650, -12890), 1100, "blat przy płycie: 2 × 2P+Z, 30 cm od krawędzi płyty", "WE", "G2"),
    "GN80": ((2650, -9870), 1100, "kącik kawowy na blacie narożnym: 2 × 2P+Z (ekspres, młynek)", "WE", "G2"),
    "GN20": ((2650, -10970), 500, "pod zlewem: filtr Aquaphor, czujnik zalania ZA05 — w osi zlewu", "WE", "G1"),
    "GN19": ((2650, -9800), 500, "zmywarka — gniazdo w szafce narożnej obok (dostęp bez wysuwania zmywarki)", "WE", "G1"),
    "W4": ((2650, -12270), 600, "płyta indukcyjna 3F — puszka w osi płyty za szufladą", "WE", "3F"),
    "GN22": ((2650, -12270), 2200, "okap — gniazdo w kominie okapu, w osi płyty", "WE", "G1"),
    "GN18": ((4261, -8990), 2100, "lodówka — gniazdo w nadstawce nad lodówką (dostęp bez odsuwania)", "WE", "G1"),
    "GN21": ((3561, -8990), 500, "piekarnik — gniazdo za szufladą pod piekarnikiem, w osi słupka", "WE", "G1"),
    "KL25": ((5710, -8990), 1050, "stacja 3-klaw. kuchni (Ku1/Ku2/Ku3) — po stronie kuchni obok PN4 (w rev2 y −8,70 = strona spiżarni)", "WE", "KL"),
    "GN25": ((5158, -12700), 750, "półwysep: 2 × 2P+Z + USB-C na tylnym panelu pod nawisem", "WE", "G2"),
    "GN27": ((3770, -8500), 2000, "chłodziarka w spiżarni — gniazdo nad urządzeniem", "WE", "G1"),
    "GN28": ((6310, -7700), 1100, "spiżarnia, blat wsch. (airfryer) — poza narożnikiem", "WE", "G2"),
}
SYM = {"E-GNIAZDA": "G2", "E-LAN": "LAN", "E-OSW-STEROWANIE": "KL", "E-SILA": "3F", "E-HVAC": "T"}
WODKAN = [  # podejścia wod-kan (PW IS → E5): id, (x, y), h, symbol, opis
    ("Z1-ZW", (2660, SINK_Y - 100), 500, "ZW", "zlew: zimna woda (zawór kątowy + odejście do zmywarki)"),
    ("Z1-CW", (2660, SINK_Y + 100), 500, "CW", "zlew: ciepła woda (zawór kątowy)"),
    ("Z1-K", (2660, SINK_Y), 450, "K", "zlew: kanalizacja DN 50 (z odejściem dla zmywarki)"),
]


def points_for(wall):
    """Punkty instalacji przy ścianie: (id, s, h, symbol)."""
    out = {}
    for p in src.SPEC["points"]:
        if p["layer"] not in SYM or not p.get("xy") or not str(p["h"]).isdigit() or not p["room"].startswith(wall.get("floor_prefix", "1.")):
            continue
        out[p["id"]] = (tuple(p["xy"]), float(p["h"]) * 10.0, SYM[p["layer"]] if p["id"] != "PN4" else "PN")
    for pid, (xy, h, d, rg, sy) in E5_PTS.items():
        out[pid] = (xy, float(h), sy)
    for pid, xy, h, sy, d in WODKAN:
        out[pid] = (xy, float(h), sy)
    res = []
    (x0, y0), (x1, y1) = wall["p0"], wall["p1"]
    ux, uy = (x1 - x0) / wall["L"], (y1 - y0) / wall["L"]
    for pid, (xy, h, sy) in out.items():
        dist = abs((xy[0] - x0) * uy - (xy[1] - y0) * ux)
        s = (xy[0] - x0) * ux + (xy[1] - y0) * uy
        if dist <= wall.get("ptol", 150) and 0 <= s <= wall["L"]:
            res.append((pid, s, h, sy))
    return sorted(res, key=lambda r: r[1])


def lights_for(wall):
    (x0, y0), (x1, y1) = wall["p0"], wall["p1"]
    ux, uy = (x1 - x0) / wall["L"], (y1 - y0) / wall["L"]
    res = []
    fl = 1 if wall.get("floor_prefix") == "2." else 0
    for l in (D.LUM if fl == 0 else []) + [x for x in R4.LUM if x["floor"] == fl]:
        if l["kind"] not in ("DL", "SP", "LIN"):
            continue
        x, y = l["xy"]
        dist = (x - x0) * uy + (y - y0) * (-ux)
        s = (x - x0) * ux + (y - y0) * uy
        if 0 < dist <= wall.get("ldepth", 1200) and 0 <= s <= wall["L"]:
            res.append((l["id"], s, dist))
    return res


# ---------------------------------------------------------------- rysowanie
class Elev:
    def __init__(self, sh, msp, wall, px, py, k=1.0):
        self.sh, self.msp, self.w, self.k = sh, msp, wall, k
        self.ox, self.oy = sh.m(px, py)
        self.px, self.py = px, py

    def T(self, s, z):
        return (self.ox + s * self.k, self.oy + z * self.k)

    def rect(self, s0, z0, s1, z1, lay, **kw):
        return L.pline(self.msp, [self.T(s0, z0), self.T(s1, z0), self.T(s1, z1), self.T(s0, z1)], lay, close=True, **kw)

    def line(self, a, b, lay, **kw):
        return L.line(self.msp, self.T(*a), self.T(*b), lay, **kw)

    def poly(self, pts, lay, close=False, **kw):
        return L.pline(self.msp, [self.T(*p) for p in pts], lay, close=close, **kw)

    def hatch(self, pts, pattern="ANSI31", scale=1.0, lay=None, color=8):
        h = self.msp.add_hatch(color=color, dxfattribs={"layer": lay or LY["sect"]})
        h.set_pattern_fill(pattern, scale=scale * self.k)
        h.paths.add_polyline_path([self.T(*p) for p in pts], is_closed=True)
        return h

    def num(self, n, s, z):
        c = self.T(s, z)
        A.disc(self, s, z, 2.3 * S / self.k)
        self.msp.add_circle(c, 2.3 * S, dxfattribs={"layer": LY["num"]})
        L.text(self.msp, f"{n:02d}", c, 2.0 * S, LY["num"], "OPIS-B", "MIDDLE_CENTER")

    def label(self, s, z, txt, h=1.5, align="LEFT", lay=None, rot=0.0):
        return L.text(self.msp, txt, self.T(s, z), h * S, lay or LY["dim"], "OPIS", align, rot)


def front(E, s0, z0, s1, z1, hinge=None, mat="F1"):
    """Front z fugą 3 mm (F1 lakier / F2 dąb z usłojeniem / GL szkło); hinge 'L'/'R' — linie otwierania (wierzchołek przy zawiasach),
    'U' — klapa do góry; None — szuflada."""
    a, b, c, d = s0 + G, z0 + G, s1 - G, z1 - G
    A.rfill(E, a, b, c, d, A.C["oak"] if mat == "F2" else A.C["glass"] if mat == "GL" else A.C["front"])
    if mat == "F2":
        A.grain(E, a, b, c, d)
    E.rect(a, b, c, d, LY["furn"])
    if hinge in ("L", "R"):
        hs, os_ = (a, c) if hinge == "L" else (c, a)
        E.line((os_, b), (hs, (b + d) / 2), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
        E.line((hs, (b + d) / 2), (os_, d), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
    elif hinge == "U":
        E.line((a, b), ((a + c) / 2, d), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
        E.line(((a + c) / 2, d), (c, b), LY["hid"], linetype="DASHED", ltscale=S * 0.15)


BASE_SCHEMES = {"S3": [(PL, 268), (268, 579), (579, CB)], "S2": [(PL, 495), (495, CB)]}


def base(E, s0, s1, scheme, hinge="R", mat="F1"):
    A.rfill(E, s0, 0, s1, PL - 2, (120, 116, 110))
    E.rect(s0, 0, s1, PL - 2, LY["furn"])                                # cokół (cofnięty 50 mm)
    if scheme == "DD":
        m = (s0 + s1) / 2
        front(E, s0, PL, m, CB, "L", mat)
        front(E, m, PL, s1, CB, "R", mat)
    elif scheme == "ZM":
        front(E, s0, PL, s1, CB, "U", mat)
    elif scheme == "D":
        front(E, s0, PL, s1, CB, hinge, mat)
    else:
        for z0, z1 in BASE_SCHEMES[scheme]:
            front(E, s0, z0, s1, z1, None, mat)


def counter(E, s0, s1, z=CT):
    A.rfill(E, s0, z - 20, s1, z, A.C["stone"])
    E.rect(s0, z - 20, s1, z, LY["furn"], lineweight=35)


def splash(E, s0, s1, z0, z1, joints=()):
    A.rfill(E, s0, z0, s1, z1, A.C["stone"])
    E.rect(s0, z0, s1, z1, LY["fin"])
    for j in joints:
        E.line((j, z0), (j, z1), LY["fin"], lineweight=25)


def window(E, s0, s1, z0, z1, kind="RU", sill=True):
    """Okno w świetle ościeży: rama 70, skrzydło, znaki otwierania (RU — rozwierno-uchylne, R — rozwierne), klamka, parapet."""
    E.rect(s0, z0, s1, z1, LY["open"], lineweight=35)
    E.rect(s0 + 70, z0 + 70, s1 - 70, z1 - 70, LY["open"])
    a, b, c, d = s0 + 120, z0 + 120, s1 - 120, z1 - 120
    E.rect(a, b, c, d, LY["open"])
    if kind == "RU":
        E.line((a, b), ((a + c) / 2, d), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
        E.line(((a + c) / 2, d), (c, b), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
    E.line((a, b), (c, (b + d) / 2), LY["hid"], linetype="DASHED", ltscale=S * 0.15)      # zawiasy po prawej
    E.line((c, (b + d) / 2), (a, d), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
    E.rect(a + 15, (b + d) / 2 - 70, a + 40, (b + d) / 2 + 70, LY["open"])                # klamka
    if sill:
        E.rect(s0 - 20, z0 - 20, s1 + 20, z0, LY["fin"], lineweight=35)


def door(E, s0, s1, z1, hinge="L", leaf=True):
    E.rect(s0, 0, s1, z1, LY["open"], lineweight=35)
    if leaf:
        a, c, d = s0 + 40, s1 - 40, z1 - 40
        E.rect(a, 10, c, d, LY["open"])
        hs, os_ = (a, c) if hinge == "L" else (c, a)
        E.line((os_, 10), (hs, d / 2), LY["hid"], linetype="DASHED", ltscale=S * 0.15)
        E.line((hs, d / 2), (os_, d), LY["hid"], linetype="DASHED", ltscale=S * 0.15)


def oven(E, s0, s1, z0, z1):
    return A.oven(E, s0, s1, z0, z1)


def _oven_old(E, s0, s1, z0, z1):
    E.rect(s0 + 3, z0, s1 - 3, z1, LY["app"], lineweight=35)
    E.rect(s0 + 50, z0 + 60, s1 - 50, z1 - 130, LY["app"])
    E.line((s0 + 3, z1 - 100), (s1 - 3, z1 - 100), LY["app"])
    E.line((s0 + 200, z1 - 160), (s1 - 200, z1 - 160), LY["app"])


def hood(E, s0, s1, zb, chim=300):
    c = (s0 + s1) / 2
    E.poly([(s0, zb), (s1, zb), (s1, zb + 40), (c + chim / 2 + 60, zb + 260), (c - chim / 2 - 60, zb + 260), (s0, zb + 40)],
           LY["app"], close=True, lineweight=35)
    E.rect(c - chim / 2, zb + 260, c + chim / 2, TOPU + 20, LY["app"])
    E.line((c - chim / 2, 2200), (c + chim / 2, 2200), LY["app"])


def sink(E, c, bw=650):
    E.rect(c - bw / 2, CT - 220, c + bw / 2, CT - 20, LY["hid"], linetype="DASHED", ltscale=S * 0.15)
    E.poly([(c - 25, CT), (c - 25, CT + 330), (c - 150, CT + 380), (c - 230, CT + 300)], LY["app"], lineweight=35)
    E.line((c + 25, CT), (c + 25, CT + 330), LY["app"], lineweight=35)


def fridge(E, s0, s1, z1, split=0.62):
    return A.fridge_cube(E, s0, s1, z1) if split else A.fridge_single(E, s0, s1, z1)


def _fridge_old(E, s0, s1, z1, split=0.62):
    E.rect(s0, 10, s1, z1, LY["app"], lineweight=35)
    if split:
        E.line((s0, z1 * split), (s1, z1 * split), LY["app"])
    E.line((s1 - 60, z1 * 0.55), (s1 - 60, z1 * 0.85), LY["app"], lineweight=35)


def shelves(E, s0, s1, zs, zb=0, sides=True, t=18):
    for z in zs:
        A.rfill(E, s0, z - t / 2, s1, z + t / 2, A.C["oak"])
        E.rect(s0, z - t / 2, s1, z + t / 2, LY["furn"])
    if sides:
        E.rect(s0 - t, zb, s0, max(zs) + t / 2, LY["furn"])
        E.rect(s1, zb, s1 + t, max(zs) + t / 2, LY["furn"])


def symbol(E, s, h, sy):
    """Symbole w widoku: G1/G2 gniazdo pojedyncze/podwójne, 3F, KL łącznik/stacja, LAN, T czujnik temp., PN panel, ZW/CW/K wod-kan."""
    m, lay = E.msp, LY["inst"]
    if sy in ("ZW", "CW", "K"):
        lay = LY["wod"]
        r = 35 if sy != "K" else 45
        m.add_circle(E.T(s, h), r * E.k, dxfattribs={"layer": lay})
        if sy == "K":
            E.line((s - r * 0.7, h - r * 0.7), (s + r * 0.7, h + r * 0.7), lay)
            E.line((s - r * 0.7, h + r * 0.7), (s + r * 0.7, h - r * 0.7), lay)
        else:
            E.line((s - r, h), (s + r, h), lay)
        return
    if sy == "G2":
        for ds in (-40, 40):
            m.add_circle(E.T(s + ds, h), 32 * E.k, dxfattribs={"layer": lay})
            E.line((s + ds - 32, h), (s + ds + 32, h), lay)
        E.rect(s - 85, h - 45, s + 85, h + 45, lay)
    elif sy in ("G1", "3F", "T"):
        m.add_circle(E.T(s, h), 32 * E.k, dxfattribs={"layer": lay})
        E.rect(s - 45, h - 45, s + 45, h + 45, lay)
        if sy == "3F":
            for dz in (-15, 0, 15):
                E.line((s - 20, h + dz), (s + 20, h + dz), lay)
        elif sy == "G1":
            E.line((s - 32, h), (s + 32, h), lay)
        else:
            E.line((s, h - 25), (s, h + 15), lay)
            E.line((s - 18, h + 15), (s + 18, h + 15), lay)
    elif sy == "KL":
        E.rect(s - 45, h - 45, s + 45, h + 45, lay)
        E.line((s - 45, h - 45), (s + 45, h + 45), lay)
    elif sy == "PN":
        E.rect(s - 110, h - 75, s + 110, h + 75, lay)
        E.rect(s - 90, h - 55, s + 90, h + 55, lay)
    else:
        E.rect(s - 45, h - 45, s + 45, h + 45, lay)


def level_mark(E, s, z, txt):
    E.poly([(s, z), (s + 60, z + 90), (s - 60, z + 90)], LY["dim"], close=True)
    E.line((s - 160, z), (s + 160, z), LY["dim"])
    E.label(s + 90, z + 30, txt, 1.4)


def section_wall(E, s_face, side, thick, zt=H + 220):
    """Przegroda w przekroju na krawędzi rozwinięcia: side −1 lewa / +1 prawa; thick = (mur, ocieplenie) [mm]."""
    mur, ins = thick
    if not mur:
        return s_face
    b = s_face + side * mur
    pts = [(s_face, -150), (b, -150), (b, zt), (s_face, zt)]
    E.poly(pts, LY["sect"], close=True, lineweight=50)
    E.hatch(pts, "ANSI31", 16)
    if ins:
        c = b + side * ins
        E.poly([(b, -150), (c, -150), (c, zt), (b, zt)], LY["sect"], close=True)
        z, zz = -150, []
        while z < zt - 60:
            zz += [(b + side * ins * 0.2, z), (b + side * ins * 0.8, z + 60)]
            z += 120
        E.poly(zz, LY["sect"])
        return c
    return b


def slab_and_floor(E, s0, s1):
    a, b = min(s0, s1), max(s0, s1)
    E.poly([(a, H), (b, H), (b, H + 220), (a, H + 220)], LY["sect"], close=True, lineweight=50)
    E.hatch([(a, H), (b, H), (b, H + 220), (a, H + 220)], "AR-CONC", 8)
    E.line((a, 0), (b, 0), LY["sect"], lineweight=50)
    E.line((a, -120), (b, -120), LY["sect"])
    E.hatch([(a, -120), (b, -120), (b, 0), (a, 0)], "AR-SAND", 20, LY["sect"])


def ceil_at(wall, s):
    prof = wall.get("ceil")
    if not prof:
        return wall.get("H", H)
    for (a, za), (b, zb) in zip(prof[:-1], prof[1:]):
        if a <= s <= b:
            return za + (zb - za) * (s - a) / (b - a) if b > a else za
    return prof[-1][1] if s > prof[-1][0] else prof[0][1]


def draw_wall(sh, msp, wall, px, py):
    E = Elev(sh, msp, wall, px, py)
    Lw = wall["L"]
    prof = wall.get("ceil")
    if not prof:
        A.rfill(E, 0, 0, Lw, wall.get("H", H), A.C["wall"])
        el = section_wall(E, 0, -1, wall.get("lwall", (120, 0)), wall.get("H", H) + 220)
        er = section_wall(E, Lw, 1, wall.get("rwall", (120, 0)), wall.get("H", H) + 220)
        if wall.get("H", H) == H:
            slab_and_floor(E, min(el, -150), max(er, Lw + 150))
        else:                                                                # sufit GK pod dachem / stropem
            hh = wall["H"]
            E.poly([(min(el, -150), hh), (max(er, Lw + 150), hh)], LY["sect"], lineweight=50)
            E.poly([(min(el, -150), hh + 300), (max(er, Lw + 150), hh + 300)], LY["sect"])
            E.hatch([(min(el, -150), hh), (max(er, Lw + 150), hh), (max(er, Lw + 150), hh + 300), (min(el, -150), hh + 300)], "ANSI37", 40)
            E.line((min(el, -150), 0), (max(er, Lw + 150), 0), LY["sect"], lineweight=50)
            E.line((min(el, -150), -120), (max(er, Lw + 150), -120), LY["sect"])
    else:                                                                    # profil sufitu (skosy)
        A.fill(E, [(0, 0), (Lw, 0)] + [(s_, z_) for s_, z_ in reversed(prof)], A.C["wall"])
        top = max(z for _, z in prof) + 300
        el = section_wall(E, 0, -1, wall.get("lwall", (120, 0)), prof[0][1] + 300)
        er = section_wall(E, Lw, 1, wall.get("rwall", (120, 0)), prof[-1][1] + 300)
        E.poly(prof, LY["sect"], lineweight=50)
        E.poly([(s_, z_ + 300) for s_, z_ in prof], LY["sect"])
        E.hatch(list(prof) + [(s_, z_ + 300) for s_, z_ in reversed(prof)], "ANSI37", 40)
        E.line((min(el, -150), 0), (max(er, Lw + 150), 0), LY["sect"], lineweight=50)
        E.line((min(el, -150), -120), (max(er, Lw + 150), -120), LY["sect"])
    for it in wall["items"]:
        it[0](E)
    for lid, s, dist in lights_for(wall):
        hc = ceil_at(wall, s)
        E.rect(s - 45, hc - 25, s + 45, hc, LY["osw"], lineweight=35)
        E.line((s - 40, hc - 25), (s - 200, hc - 330), LY["osw"], linetype="DASHED", ltscale=S * 0.15)
        E.line((s + 40, hc - 25), (s + 200, hc - 330), LY["osw"], linetype="DASHED", ltscale=S * 0.15)
        E.label(s, max(ceil_at(wall, s), wall.get("H", H)) + 380, f"{lid} ({dist / 1000:.2f})".replace(".", ","), 1.35, "BOTTOM_CENTER", LY["osw"])
    E.pts = points_for(wall)
    for pid, s, h, sy in E.pts:
        symbol(E, s, h, sy)
    E.nums = list(wall.get("nums", []))
    return E


def _chain_h(E, z, vals, minseg=15):
    vals = sorted(set(round(v) for v in vals))
    sv = [vals[0]]
    for v in vals[1:]:
        if v - sv[-1] >= minseg:
            sv.append(v)
    E.line((sv[0] - 100, z), (sv[-1] + 100, z), LY["dim"])
    for v in sv:
        E.line((v, z - 70), (v, z + 70), LY["dim"])
        E.line((v - 40, z - 40), (v + 40, z + 40), LY["dim"])
    last_end = -1e9
    for a, b in zip(sv[:-1], sv[1:]):
        t = f"{(b - a) / 10:.1f}".replace(".0", "").replace(".", ",")
        x = (a + b) / 2
        w = len(t) * 1.5 * S * 0.62
        if x - w / 2 > last_end + 30 and b - a > w + 50:
            E.label(x, z + 45, t, 1.5, "BOTTOM_CENTER")
            last_end = x + w / 2
        else:                                     # mały odcinek — opis nad linią za znacznikiem albo pod linią
            x1 = max(b + 70, last_end + 30)
            nxt = next((v for v in sv if v > b), None)
            if nxt is not None and x1 + w + 40 > nxt:
                E.label(x, z - 95 - 1.5 * S, t, 1.5, "BOTTOM_CENTER")
            else:
                E.label(x1, z + 45, t, 1.5, "LEFT")
                last_end = x1 + w


def chains(E, wall):
    Lw = wall["L"]
    _chain_h(E, -300, [0, Lw] + wall.get("sdims", []))
    rows = [-300]
    pts = [p[1] for p in E.pts]
    if pts:
        rows.append(rows[-1] - 300)
        _chain_h(E, rows[-1], [0, Lw] + pts)
        E.label(-130, rows[-1] - 35, "punkty", 1.3, "RIGHT")
    rows.append(rows[-1] - 300)
    _chain_h(E, rows[-1], [0, Lw] + wall.get("odims", []))
    if wall.get("odims"):
        E.label(-130, rows[-1] - 35, "otwory", 1.3, "RIGHT")
    zv = sorted(set([0, wall.get("H", H)] + wall.get("zdims", [])))
    sx = -640 if wall.get("lwall", (120, 0))[0] else -260
    E.line((sx, zv[0] - 100), (sx, zv[-1] + 100), LY["dim"])
    for v in zv:
        E.line((sx - 70, v), (sx + 70, v), LY["dim"])
        E.line((sx - 40, v - 40), (sx + 40, v + 40), LY["dim"])
    for a, b in zip(zv[:-1], zv[1:]):
        if b - a >= 70:
            E.label(sx - 50, (a + b) / 2, f"{(b - a) / 10:.1f}".replace(".0", "").replace(".", ","), 1.4, "BOTTOM_CENTER", rot=90)
    xr = Lw + (sum(wall.get("rwall", (120, 0))) or 0) + 260
    for z, t in wall.get("levels", []):
        level_mark(E, xr, z, t)
    return rows[-1]


# ---------------------------------------------------------------- definicje ścian — kuchnia
def wall(p0, p1, **k):
    return dict(p0=p0, p1=p1, L=math.dist(p0, p1), **k)


def _a_items():
    it = []
    for n, (s0, s1) in SA.items():
        k = next(m[2] for m in MOD_A if m[0] == n)
        if k == "blenda":
            it.append((lambda E, a=s0, b=s1: E.rect(a, 0, b, CB, LY["furn"]),))
        else:
            it.append((lambda E, a=s0, b=s1, kk=k: base(E, a, b, kk, "L" if kk == "D" else "R"),))
    w0, w1 = WIN[0] - YS, WIN[1] - YS
    return it + [
        (lambda E: counter(E, 0, 3575),),
        (lambda E: (A.rfill(E, 3575, 0, 4210, TOPU, A.C["oak"]), A.grain(E, 3575, 0, 4210, TOPU), E.rect(3575, 0, 4210, TOPU, LY["furn"])),),
        (lambda E: splash(E, 0, w0, CT, SPLASH, [SA["M3"][0]]),),
        (lambda E: splash(E, w1, 3575, CT, SPLASH),),
        (lambda E: A.window_fix(E, w0, w1, CT, 2280),),
        (lambda E: A.hob(E, SA["M2"][0], SA["M2"][1], CT),),
        (lambda E: A.hood(E, SA["M2"][0], SA["M2"][1], 1560, TOPU + 20),),
        (lambda E: A.sink_tap(E, (SA["M4"][0] + SA["M4"][1]) / 2, CT),),
        (lambda E: A.coffee(E, SA["M6"][0] + 15, CT),),
        (lambda E: E.line((20, 50), (3555, 50), LY["osw"], linetype="DASHED2", ltscale=S * 0.4, lineweight=50),),
    ]


KA = wall((XW, YS), (XW, YN), title="A  Kuchnia 1.11 — ściana zachodnia (ciąg roboczy, okno O1), widok na zach.", items=_a_items(),
          lwall=(240, 200), rwall=(120, 0), ptol=150,
          sdims=[SA[n][1] for n in SA], odims=[WIN[0] - YS, WIN[1] - YS],
          zdims=[PL, CB, CT, SPLASH, 1560, 2280, TOPU],
          levels=[(0, "±0,00"), (CT, "+0,91 blat = parapet O1"), (1560, "+1,56"), (2280, "+2,28"), (H, "+2,80")],
          nums=[(1, 320, 420), (2, 920, 300), (3, 1520, 420), (4, 2340, 300), (5, 2920, 330), (6, 3455, 620), (7, 920, 1950), (8, 2470, 1250),
                (9, 1700, 1700), (10, 3892, 1500), (11, 300, 1250)])

_cx0, _cx1 = XCOL[0] - XW, XCOL[1] - XW
_fx0, _fx1 = XFR[0] - XW, XFR[1] - XW
_d0, _d1 = XD4[0] - XW, XD4[1] - XW


def _b_items():
    return [
        (lambda E: (E.rect(0, 0, _cx0, CB, LY["furn"]), E.line((0, PL), (_cx0 - 50, PL), LY["furn"])),),
        (lambda E: counter(E, 0, _cx0),),
        (lambda E: splash(E, 0, _cx0, CT, SPLASH),),
        (lambda E: (E.rect(_cx0, 0, _cx1, PL - 2, LY["furn"]), front(E, _cx0, PL, _cx1, 495, None, "F2"), front(E, _cx0, 495, _cx1, 893, None, "F2"),
                    oven(E, _cx0, _cx1, 893, 1488), front(E, _cx0, 1488, _cx1, TALL, "U", "F2"), front(E, _cx0, TALL, _cx1, TOPU, "U", "F2")),),
        (lambda E: (E.rect(_fx0, 0, _fx0 + 20, TOPU, LY["furn"]), E.rect(_fx1 - 20, 0, _fx1, TOPU, LY["furn"]),
                    fridge(E, _fx0 + 50, _fx1 - 50, 1900), front(E, _fx0 + 20, 2000, _fx1 - 20, TOPU, "U", "F2")),),
        (lambda E: E.rect(_fx1, 0, _d0, TOPU, LY["furn"]),),
        (lambda E: (front(E, _d0, 0, _d1, TALL, "L", "F2"), front(E, _d0, TALL, _d1, TOPU, "U", "F2")),),
        (lambda E: E.rect(_d1, 0, _d1 + 20, TOPU, LY["furn"]),),
        (lambda E: E.rect(_d1 + 20, 0, 3820, 80, LY["fin"]),),
    ]


KB = wall((XW, YN), (6480, YN), title="B  Kuchnia 1.11 — ściana północna (zabudowa wysoka, drzwi ukryte D4), widok na płn.", items=_b_items(),
          lwall=(240, 200), rwall=(0, 0), ptol=150, ldepth=1200,
          sdims=[_cx0, _cx1, _fx0, _fx1, _d0, _d1, _d1 + 20], odims=[_d0, _d1],
          zdims=[PL, 495, CB, CT, 1488, 1900, 2000, TALL, TOPU],
          levels=[(0, "±0,00"), (CT, "+0,91"), (TALL, "+2,20"), (TOPU, "+2,78")],
          nums=[(12, 300, 450), (13, (_cx0 + _cx1) / 2, 1850), (14, (_cx0 + _cx1) / 2, 1190), (15, (_fx0 + _fx1) / 2, 900),
                (16, (_fx0 + _fx1) / 2, 2490), (17, _d0 + 0.7 * (_d1 - _d0), 1100), (18, (_d0 + _d1) / 2, 2490)])

_wit0, _wit1 = 6480 - XPEN[1], 6480 - XPEN[0]
KC = wall((6480, -13190), (XW, -13190), title="C  Kuchnia 1.11 — ściana południowa (drzwi tarasowe O7, witryna), widok na płd.", items=[
    (lambda E: (E.rect(0, 0, 640, 2300, LY["open"], lineweight=35), E.label(320, 1150, "HS 1.10", 1.4, "MIDDLE_CENTER", LY["open"])),),
    (lambda E: (E.rect(_wit0, 0, _wit1, CB, LY["furn"]), counter(E, _wit0, _wit1)),),
    (lambda E: (E.rect(_wit0, CT, _wit1, TOPU, LY["furn"]),
                front(E, _wit0 + 20, CT + 20, (_wit0 + _wit1) / 2, TOPU - 20, "L", "GL"), front(E, (_wit0 + _wit1) / 2, CT + 20, _wit1 - 20, TOPU - 20, "R", "GL")),),
    (lambda E: A.window_open(E, 6480 - 4320, 6480 - 3380, 0, 2300, "RU", "R"),),
    (lambda E: (E.rect(6480 - XF, 0, 3820, CB, LY["furn"]), counter(E, 6480 - XF, 3820), splash(E, 6480 - XF, 3820, CT, SPLASH)),),
    (lambda E: E.poly([(6480 - 3160, 1560), (3820, 1560), (3820, TOPU + 20), (3820 - 300, TOPU + 20), (3820 - 300, 1820), (6480 - 3160, 1600)],
                      LY["hid"], close=True, linetype="DASHED", ltscale=S * 0.15),),
], lwall=(0, 0), rwall=(240, 200), ptol=150, ldepth=700,
    sdims=[640, _wit0, _wit1, 6480 - 4320, 6480 - 3380, 6480 - XF], odims=[640, 6480 - 4320, 6480 - 3380],
    zdims=[CT, 2300, TOPU], levels=[(0, "±0,00"), (CT, "+0,91"), (2300, "+2,30"), (TOPU, "+2,78")],
    nums=[(19, _wit0 + 0.36 * (_wit1 - _wit0), 1850), (20, (_wit0 + _wit1) / 2, 450), (21, (6480 - 4320 + 6480 - 3380) / 2, 1300), (22, 3540, 450)])

_wd = -10780 - YWIT
KD = wall((XPEN[0], YPEN[0]), (XPEN[0], YPEN[1]), title="D  Półwysep — od strony przejścia (szuflady, bok witryny), widok na wsch.", items=[
    (lambda E: base(E, 0, 800, "S3"),), (lambda E: base(E, 800, 1600, "S3"),), (lambda E: base(E, 1600, 2400, "S3"),),
    (lambda E: counter(E, 0, 2400),),
    (lambda E: E.rect(_wd, CT, 2400, TOPU, LY["furn"]),),
    (lambda E: E.line((20, 50), (2380, 50), LY["osw"], linetype="DASHED2", ltscale=S * 0.4, lineweight=50),),
    (lambda E: A.pendant(E, 225, 1825, 1710, H),),
], lwall=(0, 0), rwall=(0, 0), ptol=100, ldepth=600,
    sdims=[800, 1600, 225, 1825, _wd], zdims=[PL, 268, 579, CB, CT, 1710, TOPU],
    levels=[(0, "±0,00"), (CT, "+0,91"), (1710, "+1,71"), (TOPU, "+2,78")],
    nums=[(23, 400, 420), (24, 1200, 1080), (25, 1025, 2050), (26, (_wd + 2400) / 2, 1700)])

KE = wall((XPEN[1], YPEN[1]), (XPEN[1], YPEN[0]), title="E  Półwysep — od strony hokerów (nawis 40 cm), widok na zach.", items=[
    (lambda E: (E.rect(0, 0, 2400, CB, LY["furn"]), E.line((0, PL), (2400, PL), LY["furn"])),),
    (lambda E: counter(E, 0, 2400),),
    (lambda E: E.rect(0, CT, YWIT + 13180, TOPU, LY["furn"]),),
    *[(lambda E, c=c: A.stool(E, c),) for c in (730, 1380, 2030)],
    (lambda E: A.pendant(E, 575, 2175, 1710, H),),
], lwall=(0, 0), rwall=(0, 0), ptol=420, ldepth=600,
    sdims=[YWIT + 13180, 730, 1380, 2030], zdims=[650, CB, CT, 1710, TOPU], levels=[(0, "±0,00"), (650, "+0,65"), (CT, "+0,91")],
    nums=[(27, 1050, 300), (28, 175, 1700)])

KF = wall((XPEN[1], YWIT), (XPEN[0], YWIT), title="F  Witryna 35 — front, widok na płd.", items=[
    (lambda E: counter(E, 0, 1000),),
    (lambda E: (A.rfill(E, 0, CT, 1000, TOPU, A.C["oak"]), E.rect(0, CT, 1000, TOPU, LY["furn"]), front(E, 20, CT + 20, 500, TOPU - 20, "L", "GL"),
                front(E, 500, CT + 20, 980, TOPU - 20, "R", "GL"),
                [E.line((60, z), (940, z), LY["furn"]) for z in (1350, 1800, 2250)],
                E.line((45, CT + 40), (45, TOPU - 40), LY["osw"], linetype="DASHED2", ltscale=S * 0.4, lineweight=50),
                E.line((955, CT + 40), (955, TOPU - 40), LY["osw"], linetype="DASHED2", ltscale=S * 0.4, lineweight=50)),),
], lwall=(0, 0), rwall=(0, 0), ptol=50, ldepth=10, sdims=[500], zdims=[CT, 1350, 1800, 2250, TOPU], levels=[(CT, "+0,91"), (TOPU, "+2,78")],
    nums=[(29, 250, 1575)])

ITEMS_K = [
    (1, "Szafka 60 przy płycie (płd.) — 3 szuflady 17 / 31 / 31", "60 × 56 × 79", "F1, Z1", "blenda 2 cm przy ścianie płd.; nad blatem GN23"),
    (2, "Szafka 60 pod płytą — 2 szuflady 39,5 / 39,5", "60 × 56 × 79", "F1, Z1", "W4 (3F) h 0,60 w osi płyty"),
    (3, "Szafka 60 przy płycie (płn.) — 3 szuflady 17 / 31 / 31", "60 × 56 × 79", "F1, Z1", "blat roboczy między płytą a zlewem"),
    (4, "Szafka zlewozmywakowa 80 — 2 drzwi; kosze, filtr Aquaphor Morion", "80 × 56 × 79", "F1", "ZW / CW h 0,50, K DN50 h 0,45; GN20; ZA05"),
    (5, "Zmywarka 60 w pełni zintegrowana", "60 × 56 × 79", "F1", "przy zlewie; podłączenie pod zlewem"),
    (6, "Szafka narożna 33,5 + martwy narożnik (półki)", "33,5 + 64 × 56 × 79", "F1", "GN19 (zmywarka) h 0,50 w środku"),
    (7, "Okap przyścienny 60, silnik zewn., komin do sufitu", "60 × 50", "stal / biały", "spód +1,56; GN22 h 2,20 w kominie; LED 2 × 250 lm"),
    (8, "Zlew BLANCO ETAGON 700-U podwieszany + bateria CATRIS-S Flexo Filter", "70 × 44", "A2", "oś zlewu = oś okna O1"),
    (9, "Okno O1 FIX (stałe), szyba od blatu — blat jest parapetem", "170 × 137", "rama jak okna (dąb)", "przesunięte 10 cm na płn., dół do +0,91 (WK)"),
    (10, "Bok słupka piekarnika (przed martwym narożnikiem)", "64 × 278", "F2", "blat narożny dochodzi do boku słupka"),
    (11, "Pas nad blatem Ś7 z konglomeratu (styk płyt przy płycie)", "h 55", "Ś7 = B1", "przerwany oknem O1 (blat dochodzi do szyby)"),
    (12, "Ciąg zachodni w widoku z boku / blat narożny (kącik kawowy)", "62 × 91", "F1, B1", "ekspres na blacie narożnym; GN24 h 1,10"),
    (13, "Słupek piekarnika: 2 szuflady, piekarnik, klapa, nadstawka", "60 × 60 × 278", "F2, Z1", "przesunięty 20 cm na zach. (lico ciągu)"),
    (14, "Piekarnik z pirolizą 60 (oś +1,19)", "60 × 60", "—", "GN21 h 0,50 za szufladą"),
    (15, "Lodówka Haier 70 wolnostojąca we wnęce 80 z boczkami", "70 × 67 × 190", "F2 (boczki)", "wentylacja górą; wnęka 3,86–4,66"),
    (16, "Nadstawka nad lodówką", "76 × 60 × 78", "F2", "GN18 h 2,10 w środku"),
    (17, "Drzwi ukryte D4 w linii frontów (zawiasy ukryte, push), do spiżarni", "80 × 220", "F2", "otwór w SW05 bez przesunięcia; nadproże do +2,22 (WK)"),
    (18, "Panel nad drzwiami D4", "80 × 58", "F2", "styk w linii nadstawek +2,20"),
    (19, "Witryna 35 na końcu półwyspu — 2 drzwi szklane, półki szklane", "100 × 35 × 187", "F2 + szkło", "LED Ku5: 2 pionowe profile; stoi na blacie"),
    (20, "Półwysep od czoła", "100 × 91", "F2 (panel)", "zob. D, E"),
    (21, "Drzwi tarasowe O7", "94 × 230", "—", "bez zmian (PB)"),
    (22, "Koniec ciągu zachodniego (blenda przy ścianie płd.)", "62 × 91", "F1", "okap widoczny z boku"),
    (23, "Półwysep: 3 × szafka 80 — 3 szuflady 17 / 31 / 31", "3 × 80 × 56 × 79", "F1, Z1", "cokół z LED Ku3 od przejścia"),
    (24, "Blat półwyspu, nawis 40 cm od hokerów", "240 × 100 × 2", "B1", "+0,91; użytkowy do witryny 205 cm"),
    (25, "Lampa liniowa Ku2", "160", "—", "spód +1,71; nad środkiem blatu użytkowego"),
    (26, "Bok witryny", "35 × 187", "F2", ""),
    (27, "Panel tylny półwyspu pod nawisem", "240 × 89", "F2", "GN25 h 0,75 + USB-C"),
    (28, "Bok witryny od strony hokerów", "35 × 187", "F2", ""),
    (29, "Witryna — front: 2 drzwi szklane w ramie F2, 3 półki szklane", "100 × 187", "F2 + szkło", "LED Ku5 pionowo przy krawędziach"),
]

# ---------------------------------------------------------------- spiżarnia
PA = wall((XP[0], YP[1]), (XP[0], YP[0]), title="P-A  Spiżarnia 1.13 — ściana zachodnia (chłodziarka, regał), widok na zach.", items=[
    (lambda E: fridge(E, 20, 620, 1860, 0),),
    (lambda E: shelves(E, 638, 1300, [400, 750, 1100, 1450, 1800, 2150], 0),),
    (lambda E: (E.rect(1318, 0, 1800, CB, LY["furn"]), counter(E, 1318, 1800), shelves(E, 1318, 1800, [1400, 1750, 2100], sides=False)),),
    (lambda E: (E.rect(260, 2600, 500, H, LY["sect"]), E.hatch([(260, 2600), (500, 2600), (500, H), (260, H)], "ANSI31", 16)),),
], lwall=(120, 0), rwall=(240, 100), ptol=150, ldepth=900, sdims=[20, 620, 1300], zdims=[400, 750, 1100, 1450, 1800, 1860, 2150, 2600],
    levels=[(0, "±0,00"), (CT, "+0,91"), (1860, "+1,86"), (2600, "+2,60")],
    nums=[(31, 320, 900), (32, 970, 1630), (33, 1560, 450)])
PB = wall((XP[0], YP[0]), (XP[1], YP[0]), title="P-B  Spiżarnia 1.13 — ściana północna (okno O11 do garażu, blat w U), widok na płn.", items=[
    (lambda E: shelves(E, 0, 400, [400, 750, 1100, 1450, 1800, 2150], 0, sides=False),),
    (lambda E: (E.rect(400, 0, 2560, CB, LY["furn"]), counter(E, 0, 2560)),),
    (lambda E: [E.rect(s, 60, s + 380, 360, LY["hid"], linetype="DASHED", ltscale=S * 0.15) for s in (520, 1000, 1480)],),
    (lambda E: window(E, O11[0] - XP[0], O11[1] - XP[0], CT, O11[3], "R", False),),
    (lambda E: shelves(E, 420, 880, [1400, 1750, 2100], sides=False),),
    (lambda E: shelves(E, 1880, 2560, [1400, 1750, 2100], sides=False),),
], lwall=(120, 0), rwall=(240, 0), ptol=150, ldepth=700, sdims=[400, O11[0] - XP[0], O11[1] - XP[0], 1960], odims=[O11[0] - XP[0], O11[1] - XP[0]],
    zdims=[CB, CT, 1400, 1750, O11[3], 2100], levels=[(0, "±0,00"), (CT, "+0,91 = parapet O11"), (O11[3], "+2,01")],
    nums=[(34, 1380, 1450), (35, 1240, 450), (36, 650, 1600)])
PC = wall((XP[1], -7040), (XP[1], -8800), title="P-C  Spiżarnia 1.13 — ściana wschodnia (blat na AGD), widok na wsch.", items=[
    (lambda E: E.rect(0, 0, 480, CB, LY["furn"]),),
    (lambda E: base(E, 480, 1080, "D", "L"),), (lambda E: base(E, 1080, 1680, "D", "R"),), (lambda E: E.rect(1680, 0, 1760, CB, LY["furn"]),),
    (lambda E: counter(E, 0, 1760),),
    (lambda E: shelves(E, 0, 1760, [1400, 1750, 2100], sides=False),),
    (lambda E: E.line((0, 1370), (1760, 1370), LY["osw"], linetype="DASHED2", ltscale=S * 0.4, lineweight=50),),
    (lambda E: (A.airfryer(E, 560, CT), A.microwave(E, 1150, CT), A.robot(E, 180, CT)),),
    (lambda E: (E.rect(1280, 2600, 1520, H, LY["sect"]), E.hatch([(1280, 2600), (1520, 2600), (1520, H), (1280, H)], "ANSI31", 16)),),
], lwall=(240, 0), rwall=(120, 0), ptol=150, ldepth=900, sdims=[480, 1080, 1680], zdims=[PL, CB, CT, 1370, 1750, 2100, 2600],
    levels=[(0, "±0,00"), (CT, "+0,91"), (2600, "+2,60")],
    nums=[(37, 900, 495), (38, 880, 1950), (39, 240, 450)])
PD = wall((XP[1], -8820), (XP[0], -8820), title="P-D  Spiżarnia 1.13 — ściana południowa (wejście z kuchni, podciąg), widok na płd.", items=[
    (lambda E: (E.rect(0, 0, 600, CB, LY["furn"]), counter(E, 0, 600)),),
    (lambda E: door(E, XP[1] - XD4[1], XP[1] - XD4[0], 2220, "R", leaf=False),),
    (lambda E: (A.rfill(E, XP[1] - 4410, 10, 2560, 1860, A.C["white"]), E.rect(XP[1] - 4410, 10, 2560, 1860, LY["app"], lineweight=35)),),
    (lambda E: (E.rect(-120, 2600, 2680, H, LY["sect"]), E.hatch([(-120, 2600), (2680, 2600), (2680, H), (-120, H)], "ANSI31", 16)),),
], lwall=(240, 0), rwall=(120, 0), ptol=150, ldepth=700, sdims=[600, XP[1] - XD4[1], XP[1] - XD4[0], XP[1] - 4410], odims=[XP[1] - XD4[1], XP[1] - XD4[0]],
    zdims=[CT, 1860, 2220, 2600], levels=[(0, "±0,00"), (2220, "+2,22"), (2600, "+2,60")],
    nums=[(40, (XP[1] - XD4[1] + XP[1] - XD4[0]) / 2, 1100), (41, 2235, 900)])
ITEMS_P = [
    (31, "Chłodziarka bez zamrażalnika, wolnostojąca — tuż za wejściem", "60 × 65 × 186", "—", "zawiasy od płn.; GN27 h 2,00 nad nią"),
    (32, "Regał, półki co 35 cm (najniższa +0,40)", "68 × 40 × 216", "półki lakier.", ""),
    (33, "Blat płn. w widoku z boku", "50 × 91", "B1 / laminat", ""),
    (34, "Okno O11 do garażu: rozwierne, klamka dwustronna, szklenie bezpieczne", "92 × 110", "—", "parapet = blat +0,91 (zlicowany); w garażu półka na tej samej wysokości"),
    (35, "Blat w U pod oknem (płn. + wsch.), pod spodem skrzynki", "196 × 50 / 176 × 60", "B1 lub laminat", "odkładanie zakupów podanych z garażu"),
    (36, "Półki otwarte nad blatem, gł. 30, LED Sp2b pod najniższą", "gł. 30", "dąb F2", "+1,40 / +1,75 / +2,10"),
    (37, "Szafki 2 × 60 pod blatem wsch.", "120 × 56 × 79", "F1", "martwy narożnik 48 cm"),
    (38, "Półki otwarte nad blatem wsch., LED Sp2a pod najniższą", "176 × 30", "dąb F2", "airfryer, mikrofala, robot; GN28 / GN29 h 1,10"),
    (39, "Martwy narożnik blatu w U", "48 × 60", "—", ""),
    (40, "Otwór z kuchni (drzwi D4 w linii frontów kuchni)", "80 × 222", "—", "nadproże podniesione z +2,05 do +2,22 (WK)"),
    (41, "Chłodziarka — widok z boku", "65 × 186", "—", ""),
]


# ---------------------------------------------------------------- przekrój 1-1 przez ciąg zachodni w osi zlewu (1:20)
SECTION_NOTES = []


def section_11(sh, msp, px, py):
    k = 25.0 / 20.0
    E = Elev(sh, msp, dict(L=1000), px, py, k)
    lay = LY["sect"]
    for z0, z1 in ((-150, CB), (2280, H + 220)):
        pts = [(-440, z0), (-200, z0), (-200, z1), (-440, z1)]
        E.poly(pts, lay, close=True, lineweight=50)
        E.hatch(pts, "ANSI31", 13)
        E.poly([(-200, z0), (0, z0), (0, z1), (-200, z1)], lay, close=True)
    A.rfill(E, -330, CT, -250, 2280, A.C["oak"])
    E.rect(-330, CT, -250, 2280, LY["open"], lineweight=35)
    E.line((-290, CT + 40), (-290, 2240), LY["open"])
    E.rect(-470, CB - 20, -330, CT - 20, LY["open"])
    E.poly([(-440, H), (1500, H), (1500, H + 220), (-440, H + 220)], lay, close=True, lineweight=50)
    E.hatch([(-200, H), (1500, H), (1500, H + 220), (-200, H + 220)], "AR-CONC", 7)
    E.line((0, 0), (1500, 0), lay, lineweight=50)
    E.line((0, -120), (1500, -120), lay)
    E.hatch([(0, -120), (1500, -120), (1500, 0), (0, 0)], "AR-SAND", 18, lay)
    E.rect(0, PL, 560, CB, LY["furn"])
    E.rect(560, PL + G, 579, CB - G, LY["furn"])
    E.rect(0, 0, 529, PL - 2, LY["furn"])
    E.rect(531, 4, 547, 20, LY["osw"])
    A.rfill(E, -250, CB, 601, CT, A.C["stone"])
    E.rect(-250, CB, 601, CT, LY["furn"], lineweight=35)
    E.rect(100, CT - 220, 540, CT - 20, LY["hid"], linetype="DASHED", ltscale=S * 0.1)
    E.poly([(150, CT), (150, CT + 330), (280, CT + 380), (360, CT + 300)], LY["app"], lineweight=35)
    E.rect(30, 420, 90, 480, LY["wod"])
    E.line((300, 300), (300, 690), LY["hid"])
    E.rect(300, H - 30, 380, H, LY["osw"], lineweight=35)
    E.line((320, H - 30), (150, CT + 600), LY["osw"], linetype="DASHED", ltscale=S * 0.1)
    E.line((360, H - 30), (560, CT + 600), LY["osw"], linetype="DASHED", ltscale=S * 0.1)
    notes = [(1, 700, 2650, "strop żelbetowy; puszka wtapiana oprawy Ku1c, 34 cm od lica ściany"), (2, -400, 1650, "okno O1 FIX (stałe) w osi zlewu, szyba od blatu"),
             (3, -120, 1150, "blat wchodzi w ościeże do ramy: blat = parapet +0,91"), (4, -110, 770, "styk blatu z ramą: uszczelnienie + listwa"),
             (5, 700, 960, "blat B1 2 cm, nawis 2,1 cm, +0,91"), (6, 280, 400, "korpus 56 cm, front F1 1,9 cm, szafka zlewowa"),
             (7, 680, 120, "cokół 10 cm cofnięty 5 cm; profil LED Ku3 na posadzkę"), (8, -110, 450, "K DN50 h 0,45; ZW / CW h 0,50"),
             (9, 900, -60, "posadzka P1 gres 120 × 60 na wylewce z ogrzewaniem")]
    for n, x, z, t in notes:
        cx, cy = E.T(x, z)
        msp.add_circle((cx, cy), 1.9 * S, dxfattribs={"layer": LY["num"]})
        L.text(msp, str(n), (cx, cy), 1.6 * S, LY["num"], "OPIS-B", "MIDDLE_CENTER")
    SECTION_NOTES[:] = [f"{n}  {t}" for n, x, z, t in notes]
    for v0, v1, zz in ((0, 601, -300), (-440, 0, -300)):
        E.line((v0, zz), (v1, zz), LY["dim"])
        for v in (v0, v1):
            E.line((v - 30, zz - 30), (v + 30, zz + 30), LY["dim"])
        E.label((v0 + v1) / 2, zz + 40, f"{(v1 - v0) / 10:.1f}".replace(".0", "").replace(".", ","), 1.4, "BOTTOM_CENTER")
    for z, t in ((0, "±0,00"), (CT, "+0,91"), (2280, "+2,28"), (H, "+2,80")):
        level_mark(E, 1700, z, t)
    sh.t("1-1  Przekrój przez ciąg zachodni w osi zlewu, widok na płn.  1:20", px - 22, py + (H + 420) * k / S, 2.0, "S-OPISY", "OPIS-B")


# ---------------------------------------------------------------- rzut zabudowy 1:25 (kuchnia + spiżarnia)
PLAN = [
    *[(XW, YS + a, 3220, YS + b, "furn") for n, (a, b) in SA.items() if n not in ("blenda", "fil")],
    (XW, YCOL, 3220, YN, "furn"), (XCOL[0], YCOL, XCOL[1], YN - 35, "furn"), (XFR[0], YCOL, XFR[1], YN - 35, "furn"),
    (XFR[1], YCOL, XD4[0], YN, "furn"), (XD4[1], YCOL, XD4[1] + 20, YN, "furn"),
    (XPEN[0], -11580, XPEN[0] + 560, YPEN[0], "furn"), (XPEN[0], -12380, XPEN[0] + 560, -11580, "furn"), (XPEN[0], YWIT, XPEN[0] + 560, -12380, "furn"),
    (XPEN[0], YPEN[1], XPEN[1], YWIT, "furn"),
    (*FRIDGE_P, "app"), (*SHELF_W, "furn"), (*CNT_N, "furn"), (*CNT_E, "furn"),
]


def _o1y(x, y):
    """Okno O1 przesunięte o 10 cm na płn. (oś zlewu): wierzchołki ościeży w ścianie zach. y −11,92/−11,90 i −10,24/−10,22 → +0,10."""
    if 2100 <= x <= 2700 and (-11960 <= y <= -11870 or -10270 <= y <= -10190):
        return y + (WIN[1] - (-10220))
    return y


def _shift_o1(e):
    t = e.dxftype()
    if t == "LWPOLYLINE":
        pts = [(q[0], _o1y(q[0], q[1]), *q[2:]) for q in e.get_points()]
        e.set_points(pts)
    elif t == "LINE":
        e.dxf.start = (e.dxf.start.x, _o1y(e.dxf.start.x, e.dxf.start.y))
        e.dxf.end = (e.dxf.end.x, _o1y(e.dxf.end.x, e.dxf.end.y))


def plan(sh, msp, px, py):
    ox, oy = sh.m(px, py)
    x0, y0 = 2160.0, -13700.0
    T = lambda x, y: (ox + x - x0, oy + y - y0)
    # ściany i stolarka z podkładu E2 (PB), w obszarze rzutu
    import e2c
    from ezdxf import bbox as _bb
    doc2, msp2 = e2c.load(0)
    reg = box(x0, y0, 6800, -6600)
    for e in msp2:
        if not e.dxf.layer.startswith(("A_Sciany", "A_Stolarka")) or e.dxftype() not in ("LINE", "LWPOLYLINE", "HATCH", "ARC"):
            continue
        b = _bb.extents([e])
        if not b.has_data or not reg.contains(box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)):
            continue
        if e.dxftype() == "ARC" and e.dxf.center.y > -9000 and 4600 < e.dxf.center.x < 5600:
            continue                                                     # łuk drzwi spiżarni z PB — zastąpiony D4
        c = e.copy()
        _shift_o1(c)
        c.translate(ox - x0, oy - y0, 0)
        c.dxf.layer = LY["sect"] if e.dxf.layer.startswith("A_Sciany") else LY["open"]
        msp.add_entity(c)
    for (x1, y1, x2, y2) in ((2640, YS, XF, YN), (XPEN[0], YPEN[1], XPEN[1], YPEN[0])):
        L.pline(msp, [T(x1, y1), T(x2, y1), T(x2, y2), T(x1, y2)], LY["furn"], close=True, lineweight=35)
    L.pline(msp, [T(c[0], _o1y(c[0], c[1])) for c in src.room_polys(0)["1.11"].exterior.coords], LY["key"])
    L.pline(msp, [T(*c) for c in src.room_polys(0)["1.13"].exterior.coords], LY["key"])
    for x1, y1, x2, y2, lay in PLAN:
        L.pline(msp, [T(x1, y1), T(x2, y1), T(x2, y2), T(x1, y2)], LY[lay], close=True)
    nums = [(1, 2940, YS + 320), (2, 2940, HOB_Y), (3, 2940, YS + 1520), (4, 2940, SINK_Y), (5, 2940, YS + 2920), (6, 2940, YS + 3387),
            (12, 2950, -9300), (13, 3561, -9300), (15, 4261, -9300), (17, 5120, -9300), (23, 4858, -11180), (19, 5058, -13005),
            (31, 4085, -8500), (32, 3960, -7860), (35, 4800, -7270), (38, 6020, -8000)]
    for n, x, y in nums:
        c = T(x, y)
        msp.add_circle(c, 2.3 * S, dxfattribs={"layer": LY["num"]})
        L.text(msp, f"{n:02d}", c, 2.0 * S, LY["num"], "OPIS-B", "MIDDLE_CENTER")
    L.line(msp, T(O11[1], -6840), T(O11[1], -6840 + 920), LY["open"])                         # O11 rozwierne do garażu, zawiasy wsch.
    msp.add_arc(T(O11[1], -6840), 920, 90, 180, dxfattribs={"layer": LY["open"]})
    L.line(msp, T(XD4[0], YCOL), T(XD4[0], YCOL + 800), LY["open"])
    msp.add_arc(T(XD4[0], YCOL), 800, 0, 90, dxfattribs={"layer": LY["open"]})
    L.pline(msp, [T(2700, HOB_Y - 280), T(3180, HOB_Y - 280), T(3180, HOB_Y + 280), T(2700, HOB_Y + 280)], LY["app"], close=True)
    L.pline(msp, [T(2730, SINK_Y - 350), T(3150, SINK_Y - 350), T(3150, SINK_Y + 350), T(2730, SINK_Y + 350)], LY["hid"], close=True, linetype="DASHED",
            ltscale=S * 0.15)
    L.line(msp, T(5058, -11005), T(5058, -12605), LY["osw"], lineweight=50)

    def ch(axis, fixed, vals, side=1):
        vals = sorted(set(round(v) for v in vals))
        if axis == "y":
            L.line(msp, T(fixed, vals[0] - 100), T(fixed, vals[-1] + 100), LY["dim"])
            for v in vals:
                L.line(msp, T(fixed - 40, v - 40), T(fixed + 40, v + 40), LY["dim"])
            for a, b in zip(vals[:-1], vals[1:]):
                if b - a >= 40:
                    L.text(msp, f"{(b - a) / 10:.1f}".replace(".0", "").replace(".", ","), T(fixed - side * 50, (a + b) / 2), 1.4 * S, LY["dim"], "OPIS",
                           "BOTTOM_CENTER", rot=90)
        else:
            L.line(msp, T(vals[0] - 100, fixed), T(vals[-1] + 100, fixed), LY["dim"])
            for v in vals:
                L.line(msp, T(v - 40, fixed - 40), T(v + 40, fixed + 40), LY["dim"])
            last = -1e9
            for a, b in zip(vals[:-1], vals[1:]):
                if b - a < 40:
                    continue
                t = f"{(b - a) / 10:.1f}".replace(".0", "").replace(".", ",")
                w = len(t) * 1.4 * S * 0.62
                if b - a > w + 60 and (a + b) / 2 - w / 2 > last + 30:
                    L.text(msp, t, T((a + b) / 2, fixed + side * 50 + (0 if side > 0 else -1.4 * S * 1.2)), 1.4 * S, LY["dim"], "OPIS", "BOTTOM_CENTER")
                    last = (a + b) / 2 + w / 2
                else:
                    xx = max(b + 70, last + 30)
                    L.text(msp, t, T(xx, fixed + side * 50 + (0 if side > 0 else -1.4 * S * 1.2)), 1.4 * S, LY["dim"], "OPIS", "LEFT")
                    last = xx + w
    ch("y", 2000, [YS] + [YS + SA[n][1] for n in SA if n != "fil"] + [YN])
    ch("y", 1700, [YS, WIN[0], WIN[1], YN])
    ch("x", -9850, [XW, XCOL[0], XCOL[1], XFR[0], XFR[1], XD4[0], XD4[1], 6480], -1)
    ch("y", 5900, [YPEN[1], YWIT, -12605, -11005, YPEN[0]], -1)
    ch("x", -13900, [XW, XF, 3380, 4320, XPEN[0], XPEN[1], 5840, 6480], -1)
    ch("x", -6420, [XP[0], SHELF_W[2], FRIDGE_P[2], O11[0], O11[1], CNT_E[0], XP[1]])
    ch("y", 6650, [YP[1], -8200, CNT_N[1], YP[0]], -1)
    for lab, (x, y), ang in (("A", (3700, SINK_Y), 180), ("B", (4300, -10250), 90), ("C", (4100, -12750), 270), ("D", (4100, -11900), 0),
                             ("E", (6150, -11900), 180), ("F", (5330, -12600), 270), ("P-A", (4650, -7950), 180), ("P-B", (5000, -7750), 90),
                             ("P-C", (5450, -8150), 0), ("P-D", (5000, -8480), 270)):
        cx, cy = T(x, y)
        r_ = (3.0 if len(lab) == 1 else 2.6) * S
        msp.add_circle((cx, cy), r_, dxfattribs={"layer": LY["key"]})
        a = math.radians(ang)
        tip = (cx + math.cos(a) * r_ * 1.7, cy + math.sin(a) * r_ * 1.7)
        L.pline(msp, [(cx + math.cos(a + 1.1) * r_, cy + math.sin(a + 1.1) * r_), tip, (cx + math.cos(a - 1.1) * r_, cy + math.sin(a - 1.1) * r_)], LY["key"])
        L.text(msp, lab, (cx, cy), (2.5 if len(lab) == 1 else 1.5) * S, LY["key"], "OPIS-B", "MIDDLE_CENTER")
    for xx in (2280, 3420):
        L.line(msp, T(xx - 120, SINK_Y), T(xx + 120, SINK_Y), LY["key"], lineweight=50)
    L.text(msp, "1", T(3560, SINK_Y + 60), 2.2 * S, LY["key"], "OPIS-B", "LEFT")
    sh.t("RZUT ZABUDOWY KUCHNI I SPIŻARNI  1:25", px - 10, py + (-6000 - y0) / S + 4, 2.2, "S-OPISY", "OPIS-B")


# ---------------------------------------------------------------- arkusze
def item_table(sh, x0, y0, rows, title):
    import e4c_sheet as CS
    sh.t(title, x0, y0, 2.3, "S-OPISY", "OPIS-B")
    return CS.table(sh, x0, y0 - 3, [("Nr", 8), ("Element", 62), ("Wymiary [cm]", 24), ("Wykończenie", 20), ("Uwagi", 50)],
                    [[f"{r[0]:02d}", r[1], r[2], r[3], r[4]] for r in rows], h=1.3, pad=0.5, lead=1.25)


LEGEND = [("G2", "gniazdo podwójne 2P+Z"), ("G1", "gniazdo pojedyncze 2P+Z"), ("3F", "puszka / gniazdo siłowe 3F"), ("KL", "łącznik / stacja przycisków"),
          ("PN", "panel / tablet PoE"), ("T", "czujnik temperatury"), ("ZW", "podejście wody ZW / CW (zawór)"), ("K", "podejście kanalizacyjne")]


def legend(sh, msp, x0, y0):
    sh.t("OZNACZENIA I ZASADY", x0, y0, 2.0, "S-OPISY", "OPIS-B")
    for i, (sy, t) in enumerate(LEGEND):
        col, row = i % 2, i // 2
        px, py = x0 + 4 + col * 84, y0 - 6 - row * 5.5
        symbol(Elev(sh, msp, dict(L=0), px, py), 0, 0, sy)
        sh.t(t, px + 6, py - 0.7, 1.3, "S-OPISY")
    yy = y0 - 6 - 4 * 5.5 - 1
    rules = ["Fronty z fugą 3 mm; linie przerywane — kierunek otwierania (wierzchołek przy zawiasach), szuflady bez oznaczeń; bezuchwytowe (frez / push).",
             "Wysokości od posadzki gotowej ±0,00; h = oś puszki. Łańcuch „punkty” — położenie puszek od lewego lica ściany widoku; „otwory” — ościeża.",
             "Cokół 10 cm cofnięty 5 cm; blat B1 2 cm (+0,89…+0,91); zabudowa wysoka i nadstawki do +2,78, szczelina 2 cm pod stropem +2,80.",
             "▬ oprawa E4 pod stropem — ID (odległość od lica ściany, m); - - - LED (cokół Ku3, witryna Ku5, półki Sp2).",
             "Przegrody w przekroju: mur / ocieplenie wg PB. Wymiary zabudowy potwierdzić pomiarem po tynkach przed zamówieniem mebli."]
    for r in rules:
        for w_ in L.wrap(r, 1.3, 166):
            sh.t(w_, x0, yy, 1.3, "S-OPISY")
            yy -= 2.3
        yy -= 0.3
    return yy


def build(num, title, sub, walls, layout, items, extras=(), nums_extra=()):
    L.REV, L.STADIUM = "E5-B", "Stadium: KONCEPCJA • E5 rev. B rozwinięcia ścian 1:25 • 2026-12-10"
    doc = L.new_doc()
    msp = doc.modelspace()
    for nm, (col, lw) in {LY["wall"]: (7, 50), LY["sect"]: (7, 50), LY["furn"]: (7, 25), LY["app"]: (250, 25), LY["open"]: (7, 25), LY["fin"]: (8, 13),
                          LY["inst"]: (1, 18), LY["wod"]: (4, 18), LY["osw"]: (1, 25), LY["dim"]: (7, 13), LY["num"]: (7, 18), LY["hid"]: (8, 13),
                          LY["tab"]: (7, 13), LY["key"]: (7, 18), "W-ROZW-WYPELNIENIA": (8, 0)}.items():
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    sh = L.Sheet(msp, "A2", S, (0.0, 0.0), num, title, sub)
    X0 = 418.0
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(X0 - 3, 402)), cell=250.0)
    els = []
    for w, (px, py) in zip(walls, layout):
        E = draw_wall(sh, msp, w, px, py)
        chains(E, w)
        sh.t(w["title"] + "  1:25", px - 32, py + (H + 700) / S, 2.0, "S-OPISY", "OPIS-B")
        els.append(E)
    for fn, args in extras:
        fn(sh, msp, *args)
    for e in msp:
        if e.dxf.layer.startswith("W-ROZW") and e.dxftype() in ("LINE", "LWPOLYLINE"):
            pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)] if e.dxftype() == "LINE" else [(p[0], p[1]) for p in e.get_points()] + (
                [tuple(e.get_points()[0][:2])] if e.closed else [])
            placer.add_polyline(pts)
        if e.dxftype() == "TEXT":
            placer.add_obstacle(*QA.text_box(e))
        if e.dxftype() in ("CIRCLE", "ARC"):
            c, r = e.dxf.center, e.dxf.radius
            placer.add_obstacle(c.x - r, c.y - r, c.x + r, c.y + r)
    import math as _m
    r = 2.45 * S
    for E in els:                                   # numery pozycji: najbliższe wolne miejsce wokół punktu bazowego
        for n, s0, z0 in E.nums:
            best = None
            for ring in range(0, 14):
                cands = [(0.0, 0.0)] if ring == 0 else [(ring * 70 * _m.cos(a), ring * 70 * _m.sin(a)) for a in [k * _m.pi / (4 + ring) for k in range(8 + 2 * ring)]]
                for ds, dz in cands:
                    x, y = E.T(s0 + ds, z0 + dz)
                    if placer.free((x - r, y - r, x + r, y + r), pad=0.0):
                        best = (s0 + ds, z0 + dz)
                        break
                if best:
                    break
            best = best or (s0, z0)
            E.num(n, *best)
            x, y = E.T(*best)
            placer.add_obstacle(x - r, y - r, x + r, y + r)
    for E in els:
        for pid, s, h, sy in E.pts:
            x, y = E.T(s, h)
            L.put_lines(msp, placer, [(f"{pid} h{h / 10:.0f}", 1.35, "OPIS-WB")], x, y, 70, S, color=1 if sy not in ("ZW", "CW", "K") else 4, rings=45)
    used = {n for w in walls for n, *_ in w.get("nums", [])} | set(nums_extra)
    y = item_table(sh, X0, 398, [r for r in items if r[0] in used], "ZESTAWIENIE ELEMENTÓW (numery na rysunkach)")
    yy = legend(sh, msp, X0, y - 6)
    if any(fn is section_11 for fn, _ in extras):
        sh.t("PRZEKRÓJ 1-1 — OPISY", X0, yy - 3, 2.0, "S-OPISY", "OPIS-B")
        yy -= 7
        for t in SECTION_NOTES:
            sh.t(t, X0, yy, 1.35, "S-OPISY")
            yy -= 2.5
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path, sh.window


# ---------------------------------------------------------------- E2 → E5: podkład rysunków E4
BLOCK_SHIFT = {"W111-07_Slupek_piekarnik": (-199, 0), "W111-01_Lodowka_Haier_70_wneka_80": (-199, 0),
               "W111-03_Zlew_i_blat": (0, SINK_Y + 11207), "W111-02_Zmywarka_60": (0, YS + 2920 + 11924),
               "W111-xx_Plyta_indukcyjna_okap": (0, HOB_Y + 12629), "W111-04_Blat_ekspres_Aquaphor": (0, -9300 + 10548)}
DROP_BLOCKS = ("W111-xx_Kieszen_GK_zaslona", "W111-xx_Blat_narozny")


def apply_e5(msp):
    from ezdxf import bbox as _bb
    for e in list(msp.query("INSERT")):
        if e.dxf.name in DROP_BLOCKS:
            msp.delete_entity(e)
            continue
        d = BLOCK_SHIFT.get(e.dxf.name)
        if d:
            e.translate(d[0], d[1], 0)
    pant = box(XP[0] - 30, YP[1] - 30, XP[1] + 30, YP[0] + 30)
    for e in list(msp.query("LWPOLYLINE LINE")):
        if e.dxf.layer == "W_Meble":
            b = _bb.extents([e])
            if b.has_data and pant.contains(box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)):
                msp.delete_entity(e)
    for rc, lay in (((XW - 20, YCOL - 20, XF, YN), "W_Meble"), ((XPEN[0], YPEN[1], XPEN[1], YWIT), "W_Meble"), (FRIDGE_P, "W_Sanitarne_AGD"),
                    (SHELF_W, "W_Meble"), (CNT_N, "W_Meble"), (CNT_E, "W_Meble")):
        L.rect(msp, *rc, lay)


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    out = [build("E5-01", "Rozwinięcia — kuchnia 1.11 (1/3)", "Ściana zachodnia A (ciąg roboczy, okno O1) i północna B (zabudowa wysoka, drzwi D4)",
                 [KA, KB], [(66, 240), (66, 56)], ITEMS_K),
           build("E5-02", "Rozwinięcia — kuchnia 1.11 (2/3)", "Ściana południowa C, półwysep D i E, witryna F, przekrój 1-1 przez ciąg roboczy 1:20",
                 [KC, KD, KE, KF], [(66, 240), (290, 240), (66, 56), (352, 56)], ITEMS_K, extras=[(section_11, (238, 62))]),
           build("E5-03", "Rzut zabudowy — kuchnia 1.11 i spiżarnia 1.13", "Moduły, blaty, otwory, wymiary ciągów, oznaczenie widoków i przekroju",
                 [], [], ITEMS_K + ITEMS_P, extras=[(plan, (105, 40))],
                 nums_extra=(1, 2, 3, 4, 5, 6, 12, 13, 15, 17, 19, 23, 31, 32, 35, 38)),
           build("E5-04", "Rozwinięcia — spiżarnia 1.13", "Ściany P-A … P-D: chłodziarka za wejściem, blat w U pod oknem O11, podciąg Poz-0.5",
                 [PA, PB, PC, PD], [(66, 240), (222, 240), (66, 56), (222, 56)], ITEMS_P)]
    for p, w in out:
        print(p, [[round(v) for v in x] for x in w])


if __name__ == "__main__":
    main()
