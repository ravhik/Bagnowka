# -*- coding: utf-8 -*-
"""E5 — rozwinięcia ścian 1:25. Silnik rysujący ścianę w układzie lokalnym (s wzdłuż ściany od lewej krawędzi widoku, z od posadzki)
+ definicje ścian. Zasady: moduły zabudowy z E2 rev. D doprecyzowane w E5 (siatka modułów, wysokości), wykończenia kodami E3,
gniazda / łączniki / przybory z wysokościami (rev2 + zmiany E4 + E5), oprawy E4 w osiach. Pilotaż: kuchnia 1.11 i spiżarnia 1.13."""
import math

import ezdxf
from shapely.geometry import LineString, Point, box

import e4c as D
import e4r as R4
import qa_overlap as QA
import src
import wlib as L

S = 25.0
LY = dict(wall="W-ROZW-KONTUR", furn="W-ROZW-MEBLE", app="W-ROZW-AGD", open="W-ROZW-OTWORY", fin="W-ROZW-OKLADZINY", inst="W-ROZW-INSTAL",
          osw="W-ROZW-OSW", dim="W-ROZW-WYMIARY", num="W-ROZW-NUMERY", hid="W-ROZW-UKRYTE", tab="S-TABELA", key="W-ROZW-KLUCZ")
H = 2800.0
PL, CB, CT, TALL, TOPU = 100.0, 890.0, 910.0, 2200.0, 2780.0      # cokół, korpus do, blat do, zabudowa wysoka, nadstawka do

# ---------------------------------------------------------------- punkty instalacji (rev2 → E4 → E5)
E5_PTS = {  # id: ((x, y), h [mm], opis, rejestr) — zmiany wynikające z rozwinięć
    "GN80": ((2650, -10370), 1100, "kącik kawowy: 2 × 2P+Z (ekspres, młynek) — w osi modułu ekspresu przy zlewie (K20)", "WE"),
    "GN20": ((2650, -11070), 500, "pod zlewem: filtr Aquaphor, czujnik zalania ZA05 — w osi zlewu", "WE"),
    "GN19": ((2650, -12220), 500, "zmywarka — gniazdo w sąsiedniej szafce 30 (dostęp bez wysuwania zmywarki)", "WE"),
    "GN23": ((2650, -12040), 1100, "blat: 2 × 2P+Z — między oknem a płytą (rev2 −11,82 wypadało w oknie O1)", "WE"),
    "W4": ((2650, -12670), 600, "płyta indukcyjna — puszka w osi płyty za szufladą", "WE"),
    "GN22": ((2650, -12670), 2200, "okap — gniazdo w kominie okapu, w osi płyty", "WE"),
    "GN18": ((4460, -8990), 2100, "lodówka — gniazdo nad lodówką we wnęce nadstawki (dostęp bez odsuwania)", "WE"),
    "GN21": ((3760, -8990), 500, "piekarnik — gniazdo w cokole słupka (bez zmian względem E4)", "—"),
    "GN25": ((5158, -12900), 750, "półwysep: 2 × 2P+Z + USB-C na tylnym panelu pod nawisem blatu", "WE"),
    "KL25": ((5710, -8990), 1050, "stacja 3-klaw. kuchni (Ku1/Ku2/Ku3) — po stronie kuchni obok PN4 (w rev2 y −8,70 = po stronie spiżarni)", "WE"),
    "GN28": ((6290, -7510), 1100, "spiżarnia, blat A (airfryer) — bez zmian", "—"),
    "GN29": ((6290, -8150), 1100, "spiżarnia, blat B (mikrofala, robot) — bez zmian", "—"),
}
LAYERS_PTS = ("E-GNIAZDA", "E-LAN", "E-OSW-STEROWANIE", "E-SILA", "E-HVAC")


def points_for(wall):
    """Punkty instalacji przy ścianie: (id, s, h, opis)."""
    out = {}
    for p in src.SPEC["points"]:
        if p["layer"] not in LAYERS_PTS or not p.get("xy") or not str(p["h"]).isdigit():
            continue
        if not p["room"].startswith(wall.get("floor_prefix", "1.")):
            continue
        out[p["id"]] = (tuple(p["xy"]), float(p["h"]) * 10.0, p["desc"])          # rev2: h w cm
    for pid, (xy, h, d, _) in E5_PTS.items():
        out[pid] = (xy, float(h), d)
    res = []
    (x0, y0), (x1, y1) = wall["p0"], wall["p1"]
    ux, uy = (x1 - x0) / wall["L"], (y1 - y0) / wall["L"]
    for pid, (xy, h, d) in out.items():
        dist = abs((xy[0] - x0) * uy - (xy[1] - y0) * ux)
        s = (xy[0] - x0) * ux + (xy[1] - y0) * uy
        if dist <= wall.get("ptol", 120) and -10 <= s <= wall["L"] + 10:
            res.append((pid, s, h, d))
    return res


def lights_for(wall, depth=1200):
    """Oprawy sufitowe E4 w pasie `depth` od lica ściany: (id, s, odległość od ściany, rodzaj)."""
    (x0, y0), (x1, y1) = wall["p0"], wall["p1"]
    ux, uy = (x1 - x0) / wall["L"], (y1 - y0) / wall["L"]
    res = []
    for l in D.LUM + [x for x in R4.LUM if x["floor"] == 0]:
        if l["kind"] not in ("DL", "SP", "LIN"):
            continue
        x, y = l["xy"]
        dist = (x - x0) * uy + (y - y0) * (-ux)          # w głąb pomieszczenia (normalna po prawej od kierunku p0 → p1)
        s = (x - x0) * ux + (y - y0) * uy
        if 0 < dist <= depth and 0 <= s <= wall["L"]:
            res.append((l["id"], s, dist, l["kind"]))
    return res


# ---------------------------------------------------------------- rysowanie
class Elev:
    def __init__(self, sh, msp, wall, px, py):
        self.sh, self.msp, self.w = sh, msp, wall
        self.ox, self.oy = sh.m(px, py)
        self.px, self.py = px, py
        self.ents = []

    def T(self, s, z):
        return (self.ox + s, self.oy + z)

    def rect(self, s0, z0, s1, z1, lay, **kw):
        e = L.pline(self.msp, [self.T(s0, z0), self.T(s1, z0), self.T(s1, z1), self.T(s0, z1)], lay, close=True, **kw)
        self.ents.append(e)
        return e

    def line(self, a, b, lay, **kw):
        e = L.line(self.msp, self.T(*a), self.T(*b), lay, **kw)
        self.ents.append(e)
        return e

    def num(self, n, s, z):
        c = self.T(s, z)
        e = self.msp.add_circle(c, 2.3 * S, dxfattribs={"layer": LY["num"]})
        self.ents.append(e)
        L.text(self.msp, f"{n:02d}", c, 2.0 * S, LY["num"], "OPIS-B", "MIDDLE_CENTER")

    def label(self, s, z, txt, h=1.6, align="LEFT", lay=None):
        return L.text(self.msp, txt, self.T(s, z), h * S, lay or LY["dim"], "OPIS", align)


def draw_item(E, it):
    k = it["k"]
    s0, s1 = it["s"]
    if k == "base":                       # szafka dolna: cokół, front(y), blat osobno
        E.rect(s0, 0, s1, PL, LY["furn"])
        z = PL
        for zz in it.get("drawers", []) + [CB]:
            E.rect(s0 + 2, z + 2, s1 - 2, zz - 2, LY["furn"])
            z = zz
        for sd in it.get("vdiv", []):
            E.line((sd, it.get("vz", PL) + 2), (sd, CB - 2), LY["furn"])
    elif k == "tall":
        E.rect(s0, 0, s1, PL, LY["furn"])
        z = PL
        for zz in it.get("rows", [TALL, TOPU]):
            E.rect(s0 + 2, z + 2, s1 - 2, zz - 2, LY["furn"])
            z = zz
    elif k == "panel":
        E.rect(s0, it.get("z0", 0), s1, it.get("z1", TOPU), LY["furn"])
    elif k == "side":                     # bok mebla widziany z boku
        E.rect(s0, it.get("z0", 0), s1, it.get("z1", CB), LY["furn"])
        E.line((s0, PL), (s1 - 50, PL), LY["furn"])
    elif k == "counter":
        E.rect(s0, CB, s1, CT, LY["furn"], lineweight=35)
    elif k == "splash":
        z0, z1 = it["z"]
        E.rect(s0, z0, s1, z1, LY["fin"])
        for x in range(int(s0) + 150, int(s1), 300):
            E.line((x, z0), (min(x + (z1 - z0) * 0.6, s1), z1), LY["fin"], linetype="DASHED", ltscale=S * 0.3)
    elif k == "window":
        z0, z1 = it["z"]
        E.rect(s0, z0, s1, z1, LY["open"], lineweight=35)
        E.rect(s0 + 60, z0 + 60, s1 - 60, z1 - 60, LY["open"])
        E.line((s0 + 60, z0 + 60), ((s0 + s1) / 2, z1 - 60), LY["open"])
        E.line(((s0 + s1) / 2, z1 - 60), (s1 - 60, z0 + 60), LY["open"])
        E.rect(s0 - 20, z0 - 30, s1 + 20, z0, LY["fin"])          # parapet
    elif k == "door":
        z1 = it["z1"]
        E.rect(s0, 0, s1, z1, LY["open"], lineweight=35)
        if it.get("leaf", True):
            E.rect(s0 + 40, 0, s1 - 40, z1 - 40, LY["open"])
        if it.get("hinge"):                                       # oznaczenie strony zawiasów (trójkąt)
            hs = s0 + 40 if it["hinge"] == "L" else s1 - 40
            os_ = s1 - 40 if it["hinge"] == "L" else s0 + 40
            E.line((os_, 0), (hs, z1 / 2), LY["open"], linetype="DASHED", ltscale=S * 0.3)
            E.line((hs, z1 / 2), (os_, z1 - 40), LY["open"], linetype="DASHED", ltscale=S * 0.3)
    elif k == "oven":
        z0, z1 = it["z"]
        E.rect(s0 + 10, z0, s1 - 10, z1, LY["app"], lineweight=35)
        E.rect(s0 + 60, z0 + 80, s1 - 60, z1 - 140, LY["app"])
        E.line((s0 + 60, z1 - 70), (s1 - 60, z1 - 70), LY["app"])
    elif k == "fridge":
        z1 = it["z1"]
        E.rect(s0, 0, s1, z1, LY["app"], lineweight=35)
        E.line((s0, z1 * 0.62), (s1, z1 * 0.62), LY["app"])
        E.line((s1 - 60, z1 * 0.62 + 150), (s1 - 60, z1 * 0.62 + 450), LY["app"])
        E.line((s1 - 60, z1 * 0.62 - 150), (s1 - 60, z1 * 0.62 - 450), LY["app"])
    elif k == "hob":
        E.rect(s0 + 10, CT, s1 - 10, CT + 8, LY["app"], lineweight=35)
    elif k == "hood":
        zb = it["zb"]
        E.rect(s0, zb, s1, zb + 60, LY["app"], lineweight=35)
        cw = it.get("chim", 300)
        c = (s0 + s1) / 2
        E.rect(c - cw / 2, zb + 60, c + cw / 2, H, LY["app"])
    elif k == "sink":
        c = it["c"]
        bw = it.get("bw", 650)
        E.rect(c - bw / 2, CT - 200, c + bw / 2, CT, LY["hid"], linetype="DASHED", ltscale=S * 0.2)
        E.line((c, CT), (c, CT + 280), LY["app"], lineweight=35)                      # bateria
        E.line((c, CT + 280), (c - 180, CT + 260), LY["app"], lineweight=35)
    elif k == "shelves":
        for z in it["z"]:
            E.rect(s0, z - 9, s1, z + 9, LY["furn"])
        if it.get("sides", True):
            E.line((s0, it.get("zb", 0)), (s0, max(it["z"]) + 9), LY["furn"])
            E.line((s1, it.get("zb", 0)), (s1, max(it["z"]) + 9), LY["furn"])
    elif k == "appl":                      # urządzenie wolnostojące na blacie (przerywane)
        z0, z1 = it["z"]
        E.rect(s0, z0, s1, z1, LY["hid"], linetype="DASHED", ltscale=S * 0.2)
    elif k == "beam":
        z0 = it.get("z0", 2600)
        E.rect(s0, z0, s1, H, LY["wall"])
        for x in range(int(s0) - 200, int(s1), 60):
            a, b = max(x, s0), min(x + 200, s1)
            if b > a:
                E.line((a, z0 + (a - x) * (H - z0) / 200), (b, z0 + (b - x) * (H - z0) / 200), LY["wall"])
    elif k == "led":
        E.line((s0, it["z"]), (s1, it["z"]), LY["osw"], linetype="DASHED2", ltscale=S * 0.4, lineweight=50)
    elif k == "stool":
        c = it["c"]
        E.rect(c - 200, 620, c + 200, 650, LY["hid"], linetype="DASHED", ltscale=S * 0.2)
        E.line((c - 150, 0), (c - 120, 620), LY["hid"], linetype="DASHED", ltscale=S * 0.2)
        E.line((c + 150, 0), (c + 120, 620), LY["hid"], linetype="DASHED", ltscale=S * 0.2)
    elif k == "pendant":
        z = it["z"]
        E.rect(s0, z, s1, z + 40, LY["osw"], lineweight=35)
        for x in (s0 + 150, s1 - 150):
            E.line((x, z + 40), (x, H), LY["osw"])
    if it.get("n"):
        ts, tz = it.get("t", ((s0 + s1) / 2, (it.get("tz") or 500)))
        E.num(it["n"], ts, tz)


def draw_wall(sh, msp, wall, px, py):
    E = Elev(sh, msp, wall, px, py)
    Lw = wall["L"]
    # obrys: posadzka, strop, krawędzie ścian (przekrój)
    E.line((-250, 0), (Lw + 250, 0), LY["wall"], lineweight=50)
    E.line((-250, H), (Lw + 250, H), LY["wall"], lineweight=50)
    for s_, sg in ((0, -1), (Lw, 1)):
        e = L.pline(msp, [E.T(s_, -100), E.T(s_ + sg * 200, -100), E.T(s_ + sg * 200, H + 220), E.T(s_, H + 220)], LY["wall"], close=True, lineweight=50)
        E.ents.append(e)
    E.rect(-250, H, Lw + 250, H + 220, LY["wall"])
    for it in wall["items"]:
        draw_item(E, it)
    # oprawy sufitowe (symbol pod stropem)
    for lid, s, dist, kind in lights_for(wall, wall.get("ldepth", 1200)):
        E.line((s - 60, H - 30), (s + 60, H - 30), LY["osw"], lineweight=50)
        E.line((s - 50, H - 30), (s - 160, H - 260), LY["osw"], linetype="DASHED", ltscale=S * 0.2)
        E.line((s + 50, H - 30), (s + 160, H - 260), LY["osw"], linetype="DASHED", ltscale=S * 0.2)
        E.label(s, H + 270, f"{lid} ({dist / 1000:.2f})".replace(".", ","), 1.4, "BOTTOM_CENTER", LY["osw"])
    # punkty instalacji
    pts = points_for(wall)
    for pid, s, h, d in pts:
        E.rect(s - 40, h - 40, s + 40, h + 40, LY["inst"])
        E.msp.add_circle(E.T(s, h), 25, dxfattribs={"layer": LY["inst"]})
    E.pts = pts
    return E


def chains(E, wall):
    """Łańcuchy wymiarowe: poziomy (moduły) pod posadzką, pionowy (wysokości) po lewej."""
    Lw = wall["L"]
    sv = []
    for v in sorted(set([0, Lw] + wall.get("sdims", []))):
        if not sv or v - sv[-1] >= 60 or v == Lw:
            if sv and v == Lw and v - sv[-1] < 60:
                sv.pop()
            sv.append(v)
    z = -420
    E.line((sv[0] - 100, z), (sv[-1] + 100, z), LY["dim"])
    for v in sv:
        E.line((v, z - 70), (v, z + 70), LY["dim"])
        E.line((v - 40, z - 40), (v + 40, z + 40), LY["dim"])
    for a, b in zip(sv[:-1], sv[1:]):
        E.label((a + b) / 2, z + 50, f"{(b - a) / 10:.1f}".replace(",0", "").replace(".0", "").replace(".", ","), 1.5, "BOTTOM_CENTER")
    z2 = -720
    E.line((-100, z2), (Lw + 100, z2), LY["dim"])
    for v in (0, Lw):
        E.line((v, z2 - 70), (v, z2 + 70), LY["dim"])
        E.line((v - 40, z2 - 40), (v + 40, z2 + 40), LY["dim"])
    E.label(Lw / 2, z2 + 50, f"{Lw / 10:.1f}".replace(".0", "").replace(".", ","), 1.5, "BOTTOM_CENTER")
    zv = []
    for v in sorted(set([0, H] + wall.get("zdims", []))):
        if not zv or v - zv[-1] >= 110:
            zv.append(v)
        elif v == H:
            zv[-1] = H
    sx = -560
    E.line((sx, zv[0] - 100), (sx, zv[-1] + 100), LY["dim"])
    for v in zv:
        E.line((sx - 70, v), (sx + 70, v), LY["dim"])
        E.line((sx - 40, v - 40), (sx + 40, v + 40), LY["dim"])
        E.label(sx - 90, v - 60, f"+{v / 1000:.2f}".replace(".", ","), 1.4, "RIGHT")


# ---------------------------------------------------------------- definicje ścian — kuchnia 1.11 (moduły E5)
def wall(p0, p1, **k):
    return dict(p0=p0, p1=p1, L=math.dist(p0, p1), **k)


# A — ściana zach. (x 2,66), widok na zach.: lewa = płd. (−13,34), prawa = płn. (−8,98); s = y + 13 340
WIN = (1420, 3120)                                  # okno O1 (−11,92…−10,22), parapet +1,05 (K14), nadproże +2,28
KA = wall((2660, -13340), (2660, -8980), title="A  Kuchnia 1.11 — ściana zachodnia (ciąg roboczy, okno O1)", items=[
    dict(k="splash", s=(0, WIN[0]), z=(CT, 1460)), dict(k="splash", s=(WIN[0], WIN[1]), z=(CT, 1020)), dict(k="splash", s=(WIN[1], 3720), z=(CT, 1460)),
    dict(k="window", s=WIN, z=(1050, 2280), n=12, t=(2700, 1700)),
    dict(k="base", s=(0, 370), n=1, t=(185, 500)),                                         # cargo 37 przy płycie
    dict(k="base", s=(370, 970), drawers=[450], n=2, t=(520, 300)),                         # pod płytą 2 szuflady
    dict(k="base", s=(970, 1270), n=3, t=(1120, 760)),                                      # szafka 30 (tace)
    dict(k="base", s=(1270, 1870), n=4, t=(1570, 500)),                                     # zmywarka zintegrowana
    dict(k="base", s=(1870, 2670), vdiv=[2270], n=5, t=(2070, 500)),                        # zlewozmywak 80, 2 drzwi
    dict(k="base", s=(2670, 3270), drawers=[300, 590], n=6, t=(2970, 740)),                 # kącik kawowy 60 — 3 szuflady (K20)
    dict(k="base", s=(3270, 3720), n=7, t=(3495, 500)),                                     # narożna: front 45 + LeMans
    dict(k="panel", s=(3725, 4325), z0=0, z1=TOPU, n=8, t=(4025, 1500)),                    # bok słupka piekarnika (przed narożnikiem)
    dict(k="counter", s=(0, 3725)), dict(k="hob", s=(370, 970), n=9, t=(670, 1060)), dict(k="hood", s=(370, 970), zb=1560, n=10, t=(670, 1850)),
    dict(k="sink", s=(1870, 2670), c=2270, n=11, t=(2500, 810)),
    dict(k="led", s=(0, 3720), z=50),
    dict(k="appl", s=(2770, 3170), z=(CT, 1330)),                                           # ekspres (przerywany)
], sdims=[370, 970, 1270, 1870, 2270, 2670, 3270, 3720, 4325], zdims=[PL, CT, 1050, 1460, 1560, 2280], ptol=150)

# B — ściana płn. (y −8,98), widok na płn.: lewa = zach.; s = x − 2660
KB = wall((2660, -8980), (6480, -8980), title="B  Kuchnia 1.11 — ściana północna (zabudowa wysoka, drzwi do spiżarni)", items=[
    dict(k="side", s=(0, 601), z1=CB, n=13, t=(300, 500)),                                  # ciąg zach. w widoku z boku
    dict(k="counter", s=(0, 800)),
    dict(k="base", s=(601, 800), n=14, t=(700, 380)),                                       # cargo 20 (front na płd.)
    dict(k="splash", s=(0, 800), z=(CT, 1460)),
    dict(k="tall", s=(800, 1400), rows=[490, 880, 1500, TALL, TOPU], n=15, t=(1100, 1850)),      # słupek: szuflady / piekarnik / drzwi / nadstawka
    dict(k="oven", s=(800, 1400), z=(900, 1495), n=16, t=(1100, 1200)),
    dict(k="panel", s=(1400, 1420), z0=0, z1=TOPU), dict(k="panel", s=(2180, 2200), z0=0, z1=TOPU),
    dict(k="fridge", s=(1450, 2150), z1=1900, n=17, t=(1800, 900)),
    dict(k="tall", s=(1420, 2180), rows=[2000, TOPU], n=18, t=(1800, 2400)),               # nadstawka nad lodówką (cokół nieużyty)
    dict(k="door", s=(2200, 2950), z1=2050, leaf=True, hinge="L", n=19, t=(2575, 1000)),   # drzwi ukryte D4
    dict(k="panel", s=(2200, 2950), z0=2050, z1=TOPU, n=20, t=(2575, 2420)),
    dict(k="panel", s=(2950, 2970), z0=0, z1=TOPU),
], sdims=[601, 800, 1400, 2200, 2950], zdims=[PL, CT, 1495, 1900, 2050, TALL], ptol=150, ldepth=1200)

# C — ściana płd. (y −13,34), widok na płd.: lewa = wsch. (x 5,90); s = 5900 − x
KC = wall((5900, -13340), (2660, -13340), title="C  Kuchnia 1.11 — ściana południowa (drzwi tarasowe O7)", items=[
    dict(k="panel", s=(0, 342), z0=0, z1=H, n=21, t=(171, 1400)),                           # kieszeń GK zasłony (Z07 wariant A)
    dict(k="side", s=(342, 1342), z1=CB, n=22, t=(840, 500)),                               # półwysep — widok od czoła (przed ścianą)
    dict(k="counter", s=(342, 1342)),
    dict(k="door", s=(1560, 2560), z1=2300, leaf=True, n=23, t=(2060, 1300)),
    dict(k="side", s=(2639, 3240), z1=CB, n=24, t=(2940, 500)),                             # koniec ciągu zach. (bok cargo)
    dict(k="counter", s=(2639, 3240)),
    dict(k="splash", s=(2639, 3240), z=(CT, 1460)),
], sdims=[342, 1342, 1560, 2560, 2639], zdims=[PL, CT, 1460, 2300], ptol=150, ldepth=900)

# D — półwysep od strony przejścia (x 4,558), widok na wsch.: lewa = płn. (−10,78); s = −10780 − y
KD = wall((4558, -10780), (4558, -13180), title="D  Półwysep — od strony przejścia (szuflady)", items=[
    dict(k="base", s=(0, 800), drawers=[300, 590], n=25, t=(400, 740)),
    dict(k="base", s=(800, 1600), drawers=[300, 590], t=(1200, 740)),
    dict(k="base", s=(1600, 2400), drawers=[300, 590], t=(2000, 740)),
    dict(k="counter", s=(0, 2400), n=26, t=(1200, 1080)),
    dict(k="led", s=(20, 2370), z=50),
    dict(k="pendant", s=(400, 2000), z=1710, n=27, t=(1200, 2050)),
], sdims=[800, 1600, 400, 2000], zdims=[PL, 300, 590, CT, 1710], ptol=100, ldepth=600)

# E — półwysep od strony hokerów (x 5,558), widok na zach.: lewa = płd. (−13,18); s = y + 13180
KE = wall((5558, -13180), (5558, -10780), title="E  Półwysep — od strony hokerów (nawis 40 cm)", items=[
    dict(k="panel", s=(0, 2400), z0=0, z1=CB, n=28, t=(1000, 300)),
    dict(k="counter", s=(0, 2400)),
    *[dict(k="stool", s=(c - 200, c + 200), c=c) for c in (677, 1352, 2014)],
    dict(k="pendant", s=(400, 2000), z=1710),
], sdims=[400, 2000], zdims=[PL, 650, CT, 1710], ptol=420, ldepth=600)

KITCHEN = [KA, KB, KC, KD, KE]
ITEMS_K = [  # nr, element, wymiary [cm] (szer. × głęb. × wys.), wykończenie (E3), uwagi
    (1, "Szafka cargo przy płycie (oleje, przyprawy)", "37 × 56 × 79", "F1, Z1", "wysuw pełny, 2 kosze"),
    (2, "Szafka pod płytą — 2 szuflady (garnki)", "60 × 56 × 79", "F1, Z1", "szuflada górna 35, dolna 44 cm"),
    (3, "Szafka 30 — tace i deski (pionowe przegrody)", "30 × 56 × 79", "F1", "w środku gniazdo zmywarki GN19 h 0,50"),
    (4, "Zmywarka 60 w pełni zintegrowana", "60 × 56 × 79", "front F1", "przy zlewie (ergonomia)"),
    (5, "Szafka zlewozmywakowa 80 — 2 drzwi; kosze do segregacji + filtr Aquaphor Morion", "80 × 56 × 79", "F1", "czujnik zalania ZA05; GN20 h 0,50"),
    (6, "Kącik kawowy: szafka 60 z 3 szufladami; ekspres Solis i młynek na blacie", "60 × 56 × 79", "F1, Z1", "tuż przy zlewie (K20); GN80 h 1,10"),
    (7, "Szafka narożna 109 (front 45) z mechanizmem LeMans", "109 × 56 × 79", "F1, Z1", "dostęp do martwego narożnika"),
    (8, "Bok słupka piekarnika (widoczny w narożu)", "60 × 230", "F2", "przed martwym narożnikiem blatu"),
    (9, "Płyta indukcyjna 60, 4 pola", "60 × 52", "—", "W4 h 0,60 w osi płyty"),
    (10, "Okap przyścienny 60, silnik zewn., komin do stropu", "60 × 50; komin 30", "stal / biały", "spód +1,56 (65 cm nad płytą); GN22 h 2,20 w kominie; LED okapu 2 × 250 lm"),
    (11, "Zlew BLANCO ETAGON 700-U podwieszany + bateria CATRIS-S Flexo Filter", "70 × 44", "A2", "oś zlewu = oś okna O1"),
    (12, "Okno O1 z parapetem z konglomeratu", "170 × 123", "B1 (parapet)", "parapet +1,05 (K14), nad baterią"),
    (13, "Ciąg zachodni w widoku z boku", "62 × 91", "F1", "blat B1 2 cm, cokół 10 cm z LED Ku3"),
    (14, "Cargo 20 (front na płd., w narożu)", "20 × 56 × 79", "F1, Z1", "przyprawy, ściereczki"),
    (15, "Słupek piekarnika: 2 szuflady, piekarnik, drzwi, nadstawka", "60 × 60 × 268", "F2, Z1", "piekarnik +0,90…+1,50 (wys. oczu)"),
    (16, "Piekarnik z pirolizą 60", "60 × 60", "—", "GN21 h 0,50 w cokole słupka"),
    (17, "Lodówka Haier 70 wolnostojąca (bez blendy)", "70 × 67 × 190", "—", "wnęka 80 z boczkami F2, wentylacja górą"),
    (18, "Nadstawka nad lodówką", "76 × 60 × 78", "F2", "GN18 h 2,10 w nadstawce (dostęp bez odsuwania)"),
    (19, "Drzwi ukryte do spiżarni D4 (front F2 licowany z zabudową)", "75 × 205", "F2, D4", "otwierane do spiżarni; otwór przesunięty o 14 cm (WK)"),
    (20, "Panel nad drzwiami", "75 × 73", "F2", "domyka linię zabudowy do +2,78"),
    (21, "Kieszeń GK zasłony przeszklenia (Z07, wariant A)", "34 × 28 × 280", "GK, Ś1", "do decyzji: wariant witryna 35"),
    (22, "Półwysep — widok od czoła", "100 × 91", "F2 (panel)", "zob. rozwinięcia D i E"),
    (23, "Drzwi tarasowe O7", "100 × 230", "—", "próg bezbarierowy"),
    (24, "Koniec ciągu zachodniego — bok", "62 × 91", "F1", "blenda boczna do ściany"),
    (25, "Półwysep: 3 × szafka 80 z 3 szufladami", "3 × 80 × 56 × 79", "F1, Z1", "cokół z LED Ku3 od strony przejścia"),
    (26, "Blat półwyspu z konglomeratu, nawis 40 cm od strony hokerów", "240 × 100 × 2", "B1", "+0,91"),
    (27, "Lampa liniowa Ku2 nad półwyspem", "160", "—", "spód +1,71 (80 cm nad blatem)"),
    (28, "Panel tylny półwyspu (cofnięty 40 cm pod nawisem)", "240 × 89", "F2", "GN25 h 0,75 + USB-C"),
]


# ---------------------------------------------------------------- spiżarnia 1.13
PA = wall((3760, -8820), (3760, -7020), title="P-A  Spiżarnia 1.13 — ściana zachodnia (zamrażarka, regały)", items=[
    dict(k="shelves", s=(0, 650), z=[400, 750, 1100, 1450, 1800, 2150], n=31, t=(325, 1630)),
    dict(k="fridge", s=(650, 1250), z1=1850, n=32, t=(950, 900)),
    dict(k="shelves", s=(1250, 1800), z=[400, 750, 1100, 1450, 1800, 2150], t=(1525, 1630)),
    dict(k="shelves", s=(650, 1250), z=[2150], sides=False),
    dict(k="led", s=(1250, 1800), z=2120), dict(k="beam", s=(260, 500)),
], sdims=[260, 500, 650, 1250], zdims=[400, 750, 1100, 1450, 1800, 1850, 2150, 2600], ptol=150, ldepth=800)
PB = wall((3760, -7020), (6320, -7020), title="P-B  Spiżarnia 1.13 — ściana północna (okno wewnętrzne O11)", items=[
    dict(k="side", s=(0, 765), z1=2160, n=33, t=(380, 1200)),
    dict(k="window", s=(920, 1840), z=(1100, 2000), n=34, t=(1380, 1550)),
    dict(k="side", s=(1854, 2560), z1=CB, n=35, t=(2200, 500)), dict(k="counter", s=(1854, 2560)),
    dict(k="shelves", s=(2260, 2560), z=[1400, 1750, 2100], sides=False),
], sdims=[765, 920, 1840], zdims=[CT, 1100, 2000], ptol=150, ldepth=700)
PC = wall((6320, -7020), (6320, -8820), title="P-C  Spiżarnia 1.13 — ściana wschodnia (blat pomocniczy)", items=[
    dict(k="base", s=(0, 1800), vdiv=[600, 1200], n=36, t=(300, 500)),
    dict(k="counter", s=(0, 1800), n=37, t=(900, 1020)),
    dict(k="shelves", s=(0, 1800), z=[1400, 1750, 2100], n=38, t=(900, 1900)),
    dict(k="led", s=(0, 1800), z=1370),
    dict(k="appl", s=(250, 600), z=(CT, 1250)), dict(k="appl", s=(850, 1400), z=(CT, 1230)),
    dict(k="beam", s=(1300, 1540)),
], sdims=[600, 1200, 1300, 1540], zdims=[PL, CT, 1400, 1750, 2100, 2600], ptol=150, ldepth=800)
PD = wall((6320, -8820), (3760, -8820), title="P-D  Spiżarnia 1.13 — ściana południowa (drzwi z kuchni, podciąg)", items=[
    dict(k="side", s=(0, 706), z1=CB, t=(350, 500)), dict(k="counter", s=(0, 706)),
    dict(k="door", s=(710, 1460), z1=2050, leaf=True, hinge="R", n=39, t=(1085, 1000)),
    dict(k="side", s=(1795, 2560), z1=2160, t=(2180, 1200)),
    dict(k="beam", s=(-200, 2760), z0=2600),
], sdims=[710, 1460, 1795], zdims=[CT, 2050, 2600], ptol=150, ldepth=700)
PANTRY = [PA, PB, PC, PD]
ITEMS_P = [
    (31, "Regał stalowy / sklejka, półki co 35 cm", "65 i 55 × 40 × 216", "półki lakierowane", "najniższa półka +0,40 (skrzynki pod spodem)"),
    (32, "Zamrażarka / druga lodówka wolnostojąca", "60 × 65 × 185", "—", "GN27 h 0,50; nad nią półka +2,15"),
    (33, "Regał zachodni — widok z boku", "78 × 216", "—", ""),
    (34, "Okno wewnętrzne O11 (PB) do garażu", "92 × 90 (przyjęto)", "—", "do wyjaśnienia z autorem PB: wysokość, szkło stałe EI, szczelność od garażu"),
    (35, "Blat pomocniczy — widok z boku", "69 × 91", "B1 / laminat", ""),
    (36, "Szafki pod blatem pomocniczym 3 × 60", "180 × 56 × 79", "F1", "zapasy, AGD rzadko używane"),
    (37, "Blat pomocniczy (airfryer, mikrofala, robot)", "180 × 69 × 2", "B1 lub laminat", "GN28 / GN29 h 1,10"),
    (38, "Półki otwarte nad blatem, głęb. 30, LED Sp2a pod najniższą", "180 × 30", "dąb F2", "+1,40 / +1,75 / +2,10"),
    (39, "Drzwi z kuchni D4 (od strony spiżarni)", "75 × 205", "D4", "otwierane do środka; czujnik CZ4 na spodzie podciągu"),
]


def item_table(sh, x0, y0, rows, title):
    import e4c_sheet as CS
    sh.t(title, x0, y0, 2.3, "S-OPISY", "OPIS-B")
    return CS.table(sh, x0, y0 - 3, [("Nr", 8), ("Element", 64), ("Wymiary [cm]", 24), ("Wykończenie", 20), ("Uwagi", 48)],
                    [[f"{r[0]:02d}", r[1], r[2], r[3], r[4]] for r in rows], h=1.35, pad=0.55, lead=1.25)


def key_plan(sh, msp, px, py, rooms, marks, scale=100.0, title=None):
    """Rzut klucza: obrysy pomieszczeń, meble E2 i znaczniki widoków."""
    k = S / scale
    polys = src.room_polys(0)
    xs = [c[0] for r in rooms for c in polys[r].exterior.coords]
    ys = [c[1] for r in rooms for c in polys[r].exterior.coords]
    x0, y0 = min(xs), min(ys)
    ox, oy = sh.m(px, py)
    T = lambda x, y: (ox + (x - x0) * k, oy + (y - y0) * k)
    for r in rooms:
        L.pline(msp, [T(*c) for c in polys[r].exterior.coords], LY["key"], lineweight=35)
        c = polys[r].representative_point()
    import e2c
    import e2d
    from ezdxf import bbox as _bb
    doc2, msp2 = e2c.load(0)
    e2d.apply(0, doc2, msp2)
    apply_e5(msp2)
    U = None
    for r in rooms:
        U = polys[r] if U is None else U.union(polys[r])
    for e in msp2:
        if e.dxf.layer in ("W_Meble", "W_Sanitarne_AGD") and e.dxftype() in ("INSERT", "LWPOLYLINE"):
            b = _bb.extents([e])
            if b.has_data and U.buffer(50).contains(box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)):
                L.rect(msp, *T(b.extmin.x, b.extmin.y), *T(b.extmax.x, b.extmax.y), LY["key"])
    for lab, (x, y), ang in marks:
        cx, cy = T(x, y)
        r_ = (3.2 if len(lab) == 1 else 2.6) * S
        msp.add_circle((cx, cy), r_, dxfattribs={"layer": LY["key"]})
        a = math.radians(ang)
        tip = (cx + math.cos(a) * r_ * 1.7, cy + math.sin(a) * r_ * 1.7)
        L.pline(msp, [(cx + math.cos(a + 1.1) * r_, cy + math.sin(a + 1.1) * r_), tip, (cx + math.cos(a - 1.1) * r_, cy + math.sin(a - 1.1) * r_)], LY["key"])
        L.text(msp, lab, (cx, cy), (2.6 if len(lab) == 1 else 1.6) * S, LY["key"], "OPIS-B", "MIDDLE_CENTER")
    sh.t(title or f"KLUCZ ROZWINIĘĆ  1:{scale:.0f}", px, py + (max(ys) - y0) * k / S + 4, 2.0, "S-OPISY", "OPIS-B")


def build(num, title, sub, walls, layout, items, key, keypos):
    L.REV, L.STADIUM = "E5", "Stadium: KONCEPCJA • E5 rozwinięcia ścian 1:25 • 2026-12-10"
    doc = L.new_doc()
    msp = doc.modelspace()
    for nm, (col, lw) in {LY["wall"]: (7, 50), LY["furn"]: (7, 25), LY["app"]: (5, 25), LY["open"]: (7, 25), LY["fin"]: (8, 13), LY["inst"]: (1, 18),
                          LY["osw"]: (1, 25), LY["dim"]: (7, 13), LY["num"]: (7, 18), LY["hid"]: (8, 13), LY["tab"]: (7, 13), LY["key"]: (7, 18)}.items():
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    sh = L.Sheet(msp, "A2", S, (0.0, 0.0), num, title, sub)
    X0 = 418.0
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(X0 - 3, 402)), cell=250.0)
    els = []
    for w, (px, py) in zip(walls, layout):
        E = draw_wall(sh, msp, w, px, py)
        chains(E, w)
        sh.t(w["title"] + "  1:25", px - 28, py + (H + 600) / S, 2.0, "S-OPISY", "OPIS-B")
        els.append(E)
    # przeszkody dla opisów punktów
    for e in msp:
        if e.dxf.layer.startswith("W-ROZW") and e.dxftype() in ("LINE", "LWPOLYLINE"):
            pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)] if e.dxftype() == "LINE" else [(p[0], p[1]) for p in e.get_points()] + (
                [tuple(e.get_points()[0][:2])] if e.closed else [])
            placer.add_polyline(pts)
        if e.dxftype() == "TEXT":
            b = QA.text_box(e)
            placer.add_obstacle(*b)
        if e.dxftype() == "CIRCLE":
            c, r = e.dxf.center, e.dxf.radius
            placer.add_obstacle(c.x - r, c.y - r, c.x + r, c.y + r)
    for E in els:
        for pid, s, h, d in E.pts:
            x, y = E.T(s, h)
            L.put_lines(msp, placer, [(f"{pid} h{h / 10:.0f}", 1.4, "OPIS-WB")], x, y, 60, S, color=1, rings=40)
    used = {it["n"] for w in walls for it in w["items"] if it.get("n")}
    y = item_table(sh, X0, 398, [r for r in items if r[0] in used], "ZESTAWIENIE ELEMENTÓW (numery na rozwinięciach)")
    key(sh, msp, *keypos)
    yy = y - 8
    sh.t("OZNACZENIA I ZASADY", X0, yy, 2.0, "S-OPISY", "OPIS-B")
    rules = ["□ punkt instalacji (ID wg PW elektryki rev2 / E4, h = oś puszki od posadzki gotowej, cm); czerwone opisy — punkty sprawdzone w E5.",
             "▬ oprawa sufitowa E4 w pasie przy ścianie — w nawiasie odległość od lica ściany [m]; - - - LED (cokół Ku3, półki).",
             "Wysokości od posadzki gotowej ±0,00: cokół 10 cm, blat +0,91 (konglomerat B1 2 cm), zabudowa wysoka i nadstawki do +2,78 (2 cm szczeliny pod stropem +2,80).",
             "Fronty: F1 — MDF lakier mat (dolne), F2 — okleina dąb (wysoka zabudowa, panele, drzwi D4); okucia Z1 (pełny wysuw, cichy domyk); bez uchwytów — frezy / push.",
             "Pas nad blatem Ś7 — konglomerat jak blat, wys. 55 cm (bez fug); pod oknem do parapetu +1,05.",
             "Wymiary w cm; wymiary zabudowy do sprawdzenia z pomiaru po tynkach przed zamówieniem mebli."]
    yy -= 4.5
    for r in rules:
        for w_ in L.wrap(r, 1.35, 166):
            sh.t(w_, X0, yy, 1.35, "S-OPISY")
            yy -= 2.4
        yy -= 0.3
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path, sh.window


PLAN_K = [  # moduły w rzucie (x1, y1, x2, y2, nr)
    (2660, -13340, 3220, -12970, 1), (2660, -12970, 3220, -12370, 2), (2660, -12370, 3220, -12070, 3), (2660, -12070, 3220, -11470, 4),
    (2660, -11470, 3220, -10670, 5), (2660, -10670, 3220, -10070, 6), (2660, -10070, 3220, -9620, 7), (2660, -9620, 3220, -8980, None),
    (3261, -9540, 3460, -8980, 14), (3460, -9615, 4060, -8980, 15), (4060, -9615, 4860, -8980, 17), (4860, -9615, 5630, -8980, 19),
    (4558, -11580, 5158, -10780, 25), (4558, -12380, 5158, -11580, None), (4558, -13180, 5158, -12380, None), (5558, -13180, 5900, -12900, 21)]


def plan_kitchen(sh, msp, px, py):
    """Rzut zabudowy kuchni 1:25 (skala arkusza): moduły z numerami jak na rozwinięciach, blaty, otwory, znaczniki widoków."""
    ox, oy = sh.m(px, py)
    x0, y0 = 2460.0, -13340.0
    T = lambda x, y: (ox + x - x0, oy + y - y0)
    poly = src.room_polys(0)["1.11"]
    L.pline(msp, [T(*c) for c in poly.exterior.coords], LY["key"], lineweight=50)
    for x1, y1, x2, y2 in ((2640, -13340, 3261, -8980), (3261, -9638, 3460, -8980), (4558, -13180, 5558, -10780)):     # blaty
        L.pline(msp, [T(x1, y1), T(x2, y1), T(x2, y2), T(x1, y2)], LY["furn"], close=True, lineweight=35)
    for x1, y1, x2, y2, n in PLAN_K:
        e = L.pline(msp, [T(x1, y1), T(x2, y1), T(x2, y2), T(x1, y2)], LY["key"], close=True)
        if n:
            c = T((x1 + x2) / 2, (y1 + y2) / 2)
            msp.add_circle(c, 2.3 * S, dxfattribs={"layer": LY["num"]})
            L.text(msp, f"{n:02d}", c, 2.0 * S, LY["num"], "OPIS-B", "MIDDLE_CENTER")
    L.pline(msp, [T(2560, -12370), T(2560, -12970)], LY["app"], lineweight=35)
    for (x1, y1, x2, y2), lab in (((2460, -11920, 2660, -10220), "O1"), ((3340, -13440, 4340, -13340), "O7"), ((4860, -8980, 5610, -8900), "D4")):
        L.pline(msp, [T(x1, y1), T(x2, y1), T(x2, y2), T(x1, y2)], LY["open"], close=True, lineweight=35)
    # zlew, płyta, okap (oś), lampa Ku2
    L.pline(msp, [T(2730, -11395), T(3170, -11395), T(3170, -10745), T(2730, -10745)], LY["hid"], close=True, linetype="DASHED", ltscale=S * 0.2)
    L.pline(msp, [T(2700, -12950), T(3180, -12950), T(3180, -12390), T(2700, -12390)], LY["app"], close=True)
    L.line(msp, T(5058, -11180), T(5058, -12780), LY["osw"], lineweight=50)
    for lab, (x, y), ang in (("A", (3700, -11070), 180), ("B", (4300, -10250), 90), ("C", (4100, -12750), 270), ("D", (4080, -12000), 0), ("E", (6200, -11950), 180)):
        cx, cy = T(x, y)
        r_ = 3.2 * S
        msp.add_circle((cx, cy), r_, dxfattribs={"layer": LY["key"]})
        a = math.radians(ang)
        tip = (cx + math.cos(a) * r_ * 1.8, cy + math.sin(a) * r_ * 1.8)
        L.pline(msp, [(cx + math.cos(a + 1.1) * r_, cy + math.sin(a + 1.1) * r_), tip, (cx + math.cos(a - 1.1) * r_, cy + math.sin(a - 1.1) * r_)], LY["key"])
        L.text(msp, lab, (cx, cy), 2.6 * S, LY["key"], "OPIS-B", "MIDDLE_CENTER")
    sh.t("RZUT ZABUDOWY KUCHNI  1:25 (numery jak na rozwinięciach; A–E — widoki)", px, py + 4440 / S + 5, 2.0, "S-OPISY", "OPIS-B")


BLOCK_SHIFT = {  # bloki E2 rev. D przesunięte do siatki modułów E5 (dy w mm): zlew w osi okna, ekspres przy zlewie, zmywarka, płyta
    "W111-03_Zlew_i_blat": 137, "W111-04_Blat_ekspres_Aquaphor": 178, "W111-02_Zmywarka_60": 154, "W111-xx_Plyta_indukcyjna_okap": -41}


def apply_e5(msp):
    """Przenosi bloki kuchni z E2 rev. D do położeń z rozwinięć E5 (rysunki E4 / klucze)."""
    n = 0
    for e in msp.query("INSERT"):
        dy = BLOCK_SHIFT.get(e.dxf.name)
        if dy:
            e.translate(0, dy, 0)
            n += 1
    return n


def key_kitchen(sh, msp, px, py):
    key_plan(sh, msp, px, py, ["1.11", "1.13"], [("A", (3700, -11070), 180), ("B", (4300, -10200), 90), ("C", (4100, -12700), 270),
                                                 ("D", (4000, -12000), 0), ("E", (6150, -11950), 180)])


def key_pantry(sh, msp, px, py):
    key_plan(sh, msp, px, py, ["1.13"], [("P-A", (4650, -7900), 180), ("P-B", (5070, -7350), 90), ("P-C", (5500, -7900), 0),
                                         ("P-D", (5070, -8550), 270)], scale=50.0)


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    p1 = build("E5-01", "Rozwinięcia — kuchnia 1.11 (1/2)", "Ściana zachodnia A, północna B, półwysep D — moduły zabudowy, wysokości, punkty instalacji, oprawy E4",
               [KA, KB, KD], [(56, 222), (56, 48), (270, 48)], ITEMS_K, key_kitchen, (290, 255))
    p2 = build("E5-02", "Rozwinięcia — kuchnia 1.11 (2/2)", "Ściana południowa C, półwysep od strony hokerów E, rzut zabudowy kuchni 1:25",
               [KC, KE], [(56, 222), (56, 48)], ITEMS_K, plan_kitchen, (238, 190))
    p3 = build("E5-03", "Rozwinięcia — spiżarnia 1.13", "Ściany P-A … P-D — regały, blat pomocniczy, drzwi z kuchni, podciąg Poz-0.5",
               PANTRY, [(56, 222), (178, 222), (56, 48), (178, 48)], ITEMS_P, key_pantry, (320, 255))
    for p, w in (p1, p2, p3):
        print(p, [[round(v) for v in x] for x in w])


if __name__ == "__main__":
    main()
