# -*- coding: utf-8 -*-
"""E6-04 — detale ogrodu rev. G (A2 poziomo): C ogrodzenie frontowe (1:100), A-A tarasik przy salonie (1:25), E ogrodzenie boczne na
podmurówce oporowej (1:25), B-B taras główny pod pergolą: jacuzzi — stół — kanapa (1:50), F śmietnik i drewutnia (1:50),
G słupek z gniazdami i kranem (1:20), H LED w podsufitce wnęki wejściowej (1:20)."""
import math

import ezdxf
from shapely.geometry import LineString, box, Polygon
from shapely.ops import unary_union

import e6 as G
import src
import wlib as L
from e6_plan import fill as _fill, LAY, setup, C, MODE

S = 50.0
L.REV, L.DATE = f"E6 rev. {G.REV}", G.DATA
L.STADIUM = f"Stadium: KONCEPCJA • E6 ogród rev. {G.REV} • {G.DATA}"
MODE[0] = "full"
RGB = ezdxf.colors.rgb2int
SOIL, FILL_, STONE, CONC = (176, 150, 118), (226, 212, 172), (214, 205, 184), (196, 196, 196)


class D:
    """Detal: początek (px, py) w mm papieru, skala 1:den; współrzędne rzeczywiste [mm] (x w prawo, z w górę)."""

    def __init__(self, sh, msp, px, py, den):
        self.sh, self.msp, self.k = sh, msp, S / den
        self.o = sh.m(px, py)

    def p(self, x, z):
        return (self.o[0] + x * self.k, self.o[1] + z * self.k)

    def rect(self, x0, z0, x1, z1, rgb=None, layer="W_DET", lw=None):
        a, b = self.p(x0, z0), self.p(x1, z1)
        if rgb:
            _fill(self.msp, box(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), rgb, layer="W_DET_WYP", raw=True)
        if layer:
            kw = {"lineweight": lw} if lw else {}
            L.rect(self.msp, a[0], a[1], b[0], b[1], layer, **kw)

    def poly(self, pts, rgb=None, layer="W_DET", close=True, **kw):
        q = [self.p(*t) for t in pts]
        if rgb:
            _fill(self.msp, Polygon(q), rgb, layer="W_DET_WYP", raw=True)
        if layer:
            L.pline(self.msp, q, layer, close=close, **kw)

    def line(self, a, b, layer="W_DET", **kw):
        L.line(self.msp, self.p(*a), self.p(*b), layer, **kw)

    def circ(self, c, r, layer="W_DET", rgb=None):
        if rgb:
            h = self.msp.add_hatch(dxfattribs={"layer": "W_DET_WYP"})
            h.set_solid_fill(color=7, rgb=rgb)
            h.paths.add_edge_path().add_arc(self.p(*c), r * self.k, 0, 360)
        self.msp.add_circle(self.p(*c), r * self.k, dxfattribs={"layer": layer})

    def txt(self, s, x, z, h=1.8, align="LEFT", style="OPIS", rot=0, layer="W-DET-OPIS"):
        L.text(self.msp, s, self.p(x, z), h * S, layer, style, align, rot=rot)

    def note(self, n, x, z, bx, bz):
        """Odnośnik: kropka w punkcie (x, z), numer w białym kółku w (bx, bz), krótka linia."""
        a, c = self.p(x, z), self.p(bx, bz)
        r = 1.6 * S
        self.msp.add_circle(a, 0.35 * S, dxfattribs={"layer": "W-DET-ODN"})
        d = math.dist(a, c)
        if d > r:
            L.line(self.msp, a, (c[0] + (a[0] - c[0]) * r / d, c[1] + (a[1] - c[1]) * r / d), "W-DET-ODN", lineweight=13)
        h = self.msp.add_hatch(dxfattribs={"layer": "W-DET-OPIS"})
        h.set_solid_fill(color=7, rgb=(255, 255, 255))
        h.paths.add_edge_path().add_arc(c, r, 0, 360)
        self.msp.add_circle(c, r, dxfattribs={"layer": "W-DET-OPIS", "lineweight": 18})
        L.text(self.msp, str(n), c, 1.6 * S, "W-DET-OPIS", "OPIS-B", "MIDDLE_CENTER")

    def hdim(self, x0, x1, z, txt=None, h=1.6):
        a, b = self.p(x0, z), self.p(x1, z)
        L.line(self.msp, a, b, "W-DET-WYM")
        for q in (a, b):
            L.line(self.msp, (q[0] - 0.6 * S, q[1] - 0.6 * S), (q[0] + 0.6 * S, q[1] + 0.6 * S), "W-DET-WYM", lineweight=25)
        L.text(self.msp, txt or f"{abs(x1 - x0) / 1000:.2f}".replace(".", ","), ((a[0] + b[0]) / 2, a[1] + 0.5 * S), h * S, "W-DET-WYM", "OPIS", "BOTTOM_CENTER")

    def vdim(self, x, z0, z1, txt=None, h=1.6):
        a, b = self.p(x, z0), self.p(x, z1)
        L.line(self.msp, a, b, "W-DET-WYM")
        for q in (a, b):
            L.line(self.msp, (q[0] - 0.6 * S, q[1] - 0.6 * S), (q[0] + 0.6 * S, q[1] + 0.6 * S), "W-DET-WYM", lineweight=25)
        L.text(self.msp, txt or f"{abs(z1 - z0) / 1000:.2f}".replace(".", ","), (a[0] - 0.5 * S, (a[1] + b[1]) / 2), h * S, "W-DET-WYM", "OPIS",
               "BOTTOM_CENTER", rot=90)

    def level(self, x, z, txt, side=1):
        a = self.p(x, z)
        L.solid_tri(self.msp, a, (a[0] - 0.9 * S, a[1] + 1.4 * S), (a[0] + 0.9 * S, a[1] + 1.4 * S), "W-DET-OPIS")
        L.text(self.msp, txt, (a[0] + side * 1.3 * S, a[1] + 0.3 * S), 1.6 * S, "W-DET-OPIS", "OPIS", "LEFT" if side > 0 else "RIGHT")


def hatch_lines(d, x0, z0, x1, z1, step=60, rgb=(110, 110, 110)):
    g = box(min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1))
    t = min(x0, x1) - abs(z1 - z0)
    while t < max(x0, x1):
        l = LineString([(t, min(z0, z1)), (t + abs(z1 - z0), max(z0, z1))]).intersection(g)
        if not l.is_empty and l.geom_type == "LineString":
            d.line(l.coords[0], l.coords[-1], "W_DET_FAKT", true_color=RGB(rgb))
        t += step


def dots(d, x0, z0, x1, z1, step, rgb=(170, 150, 100)):
    k = 0
    z = z0 + step / 2
    while z < z1:
        x = x0 + step / 2 + (step / 2 if k % 2 else 0)
        while x < x1:
            d.circ((x, z), step * 0.08, layer="W_DET_FAKT")
            x += step
        z += step * 0.8
        k += 1


def soil(d, x0, x1, ztop, zbot, step=110):
    d.rect(x0, zbot, x1, ztop, SOIL, layer=None)
    hatch_lines(d, x0, zbot, x1, ztop, step=step, rgb=(140, 110, 80))


def fill_sand(d, x0, x1, ztop, zbot, step=160):
    d.rect(x0, zbot, x1, ztop, FILL_, layer=None)
    dots(d, x0, zbot, x1, ztop, step)


def grass(d, x0, x1, z):
    d.line((x0, z), (x1, z), lineweight=35, true_color=RGB((90, 150, 60)))
    x = x0 + 40
    while x < x1 - 20:
        d.line((x, z), (x + 25, z + 70), "W_DET_FAKT", true_color=RGB((90, 150, 60)))
        x += 90


def column_tree(d, x, z0, w, h, cut=None):
    """Grab / sosna kolumnowa (ugałęzione od ziemi): krótki pień, korona od 0,4 m, zaokrąglony wierzchołek; cut — urwanie korony."""
    zb = z0 + 400
    d.rect(x - 40, z0, x + 40, zb + 200, (110, 90, 66))
    zw = zb + min(900, 0.15 * h)
    pts = [(x - w / 2 * 0.6, zb), (x - w / 2, zw)]
    if cut:
        pts += [(x - w / 2, cut), (x + w / 2, cut)]
    else:
        zt = z0 + h - w / 2
        pts.append((x - w / 2, zt))
        for k in range(20, 161, 20):
            a = math.radians(180 - k)
            pts.append((x + w / 2 * math.cos(a), zt + w / 2 * math.sin(a)))
        pts.append((x + w / 2, zt))
    pts += [(x + w / 2, zw), (x + w / 2 * 0.6, zb)]
    d.poly(pts, (150, 185, 120), layer="W_DET_FAKT")
    if cut:
        d.line((x - w / 2 - 80, cut), (x + w / 2 + 80, cut), "W_DET_FAKT", linetype="DASHED", ltscale=S * 0.1)


def legend(sh, msp, px, py, title, notes, width):
    sh.t(title, px, py, 2.0, "W-DET-OPIS", "OPIS-B")
    y = py - 3.0
    for n, t in notes:
        lines = L.wrap(t, 1.5, width - 6)
        c = sh.m(px + 1.6, y - 1.1)
        msp.add_circle(c, 1.45 * S, dxfattribs={"layer": "W-DET-OPIS"})
        L.text(msp, str(n), c, 1.4 * S, "W-DET-OPIS", "OPIS-B", "MIDDLE_CENTER")
        for i, s_ in enumerate(lines):
            sh.t(s_, px + 4.3, y - 1.8 - i * 2.2, 1.5, "W-DET-OPIS")
        y -= 2.2 * len(lines) + 1.5
    return y


# ---------------------------------------------------------------- A-A: tarasik przy salonie w poziomie trawnika (1:25)
def det_aa(sh, msp):
    d = D(sh, msp, 45, 258, 25)
    TD = 1500
    XR = 4300
    # budynek: ściana fundamentowa i parter, HS, izolacja cokołu
    d.rect(-450, -1300, 0, 900, (205, 205, 205))
    hatch_lines(d, -450, -1300, 0, 900, 90)
    d.rect(-120, 0, 0, 900, (120, 170, 200))
    d.rect(0, -1300, 60, 300, (60, 60, 64), lw=25)                      # izolacja cokołu + XPS do +0,30
    # grunt rodzimy, nasyp, humus
    soil(d, 60, XR, -500, -1300)
    d.line((60, -500), (XR, -500), "W_DET_FAKT", linetype="DASHED", ltscale=S * 0.1, lineweight=25)
    fill_sand(d, TD, XR, -200, -500)
    d.rect(TD, -200, XR, -50, (110, 90, 66), layer=None)               # ziemia urodzajna 15 cm
    grass(d, TD + 20, XR, -50)
    # taras: odwodnienie liniowe, płyta, kruszywo, wsporniki, gres
    fill_sand(d, 60, TD, -600, -500)
    d.rect(60, -600, TD, -400, STONE)
    hatch_lines(d, 60, -600, TD, -400, 70, (150, 140, 120))
    d.rect(60, -400, TD, -300, CONC)
    hatch_lines(d, 60, -400, TD, -300, 50)
    for x in range(330, TD - 100, 500):
        d.rect(x - 70, -300, x + 70, -40, (60, 60, 60), lw=13)
    d.rect(60, -40, TD, -20, C["terr"])
    d.rect(80, -260, 240, -40, (90, 90, 90))                              # odwodnienie liniowe przed HS
    d.rect(TD, -190, TD + 6, -20, (60, 60, 64), lw=25)                    # obrzeże stalowe
    d.rect(300, -20, 1000, 430, (190, 186, 176))                          # krzesło
    d.level(XR - 300, -50, "−0,05 / P153,95 trawnik", side=-1)
    d.level(1150, -20, "−0,02", side=1)
    d.level(XR - 300, -500, "teren pierwotny ok. P153,4–153,5", side=-1)
    d.level(-300, 0, "±0,00", side=-1)
    d.hdim(0, TD, -1450, "1,50")
    d.vdim(XR + 150, -500, -50, "≈ 0,45 nasyp")
    for n, x, z, bx, bz in ((9, 160, -150, 160, 1250), (1, 600, -30, 600, 1250), (2, 830, -170, 1050, 1250), (5, TD + 3, -100, 1500, 1250),
                            (6, 2300, -120, 2300, 1250), (10, 30, 200, -250, 1250), (3, 1100, -350, 1100, -1650), (4, 700, -500, 700, -1650),
                            (7, 2700, -350, 2700, -1650), (8, 3400, -800, 3400, -1650)):
        d.note(n, x, z, bx, bz)
    d.txt("A-A  Tarasik przy salonie — w poziomie trawnika, bez stopni  1:25", -450, 1700, 2.4, style="OPIS-B")


AA_NOTES = [(1, "gres 2 cm 60 × 120, R11, fuga 3 mm; P153,98 (−0,02); wariant: deska kompozytowa 23 mm na legarach alu 30 mm — te same wsporniki, ten sam poziom"), (2, "wsporniki regulowane z podkładkami gumowymi"),
            (3, "płyta betonowa C20/25 10 cm, spadek 1,5 % od budynku"), (4, "kruszywo łamane 0/31,5 — 20 cm na nasypie zagęszczonym (Is ≥ 0,97)"),
            (5, "obrzeże stalowe 3 mm w poziomie trawnika — przejazd robota, bez krawędzi do potknięcia"),
            (6, "trawnik na 15 cm ziemi urodzajnej, 3 cm poniżej tarasu, spadek 0,5 % od domu"),
            (7, "nasyp piaszczysty ok. 0,45 m, warstwy 30 cm zagęszczane (pod trawnikiem Is ≥ 0,92)"),
            (8, "grunt rodzimy (piaski / gliny); woda gruntowa 1,0–1,4 m p.p.t."),
            (9, "odwodnienie liniowe przed HS → kanalizacja deszczowa"),
            (10, "izolacja przeciwwodna cokołu i XPS min. 0,30 ponad nowy teren (rejestr WK)")]


# ---------------------------------------------------------------- E: ogrodzenie boczne / tylne na podmurówce oporowej (1:25)
def det_e(sh, msp):
    d = D(sh, msp, 300, 225, 25)
    XN, XR = -1000, 2200
    # grunt sąsiada (bez zmian), nasyp po naszej stronie
    soil(d, XN, 0, -500, -1200)
    soil(d, 120, XR, -500, -1200)
    d.line((120, -500), (XR, -500), "W_DET_FAKT", linetype="DASHED", ltscale=S * 0.1, lineweight=25)
    grass(d, XN, -10, -500)
    fill_sand(d, 420, XR, -300, -500)
    d.rect(120, -1200, 420, -300, (200, 200, 196))                       # żwir 16/32 + geowłóknina za ścianką
    dots(d, 120, -1200, 420, -300, 90, (120, 120, 120))
    d.rect(420, -300, XR, 0, (110, 90, 66), layer=None)                   # ziemia rabaty 30 cm + kora
    d.rect(420, -40, XR, 0, (150, 110, 70), layer=None)
    # prefabrykat L (ścianka 12 cm, stopa 60 cm) na chudym betonie
    d.poly([(0, -1100), (0, 60), (120, 60), (120, -980), (700, -980), (700, -1100)], CONC, lineweight=25)
    hatch_lines(d, 0, -1100, 120, 60, 45)
    d.rect(-60, -1180, 760, -1100, (170, 170, 170))
    # panel 3D na słupku
    d.rect(30, 60, 90, 1590, (40, 40, 42))
    for z in range(200, 1590, 200):
        d.line((10, z), (110, z), "W_DET_FAKT", true_color=RGB((60, 60, 60)))
    # rabata: sesleria + grab kolumnowy 1,2 m od granicy
    for x in (550, 1600, 2050):
        for a in (-25, -10, 0, 10, 25):
            ang = math.radians(90 + a)
            d.line((x, 0), (x + 650 * math.cos(ang), 650 * math.sin(ang)), "W_DET_FAKT", true_color=RGB((150, 140, 90)))
    column_tree(d, 1200, 0, 1700, 8000, cut=2000)
    d.txt("korona dalej do ok. 8 m", 1200, 2080, 1.4, "BOTTOM_CENTER")
    d.level(XN + 80, -500, "sąsiad (bez zmian)", side=1)
    d.level(XR - 150, 0, "ogród P153,88–153,95", side=-1)
    d.vdim(-130, -500, 60, "0,55")
    d.vdim(-330, -500, 1590, "2,08 < 2,20")
    d.vdim(250, 60, 1590, "1,53")
    d.hdim(0, 1200, -1300, "1,20")
    d.line((0, -1300), (0, 2150), "W_DET_FAKT", linetype="PHANTOM", ltscale=S * 0.1)
    d.txt("granica", -60, 2150, 1.5, "BOTTOM_RIGHT")
    for n, x, z, bx, bz in ((1, 60, 1300, -700, 1700), (2, 60, -300, -700, 600), (3, 700, -1140, 2550, -1150), (4, 270, -800, 2550, -800),
                            (5, 1400, -420, 2550, -450), (6, 1600, -150, 2550, -150), (7, 1200, 1300, 2550, 1300), (8, -700, -800, -1150, -950)):
        d.note(n, x, z, bx, bz)
    d.txt("E  Ogrodzenie boczne / tylne na podmurówce oporowej  1:25", -1000, 2450, 2.4, style="OPIS-B")


E_NOTES = [(1, "panel 3D h 1,53 RAL 9005 na słupkach 60 × 40, mocowanych do ścianki"),
           (2, "podmurówka oporowa: prefabrykat L h 1,15 (ścianka 12 cm), 0,5–0,6 nad terenem sąsiada; razem z panelem ≤ 2,20 — bez zgłoszenia"),
           (3, "chudy beton 8 cm na zagęszczonej podsypce"), (4, "żwir 16/32 w geowłókninie za ścianką — odciążenie i odwodnienie, bez spływu do sąsiada"),
           (5, "nasyp piaszczysty zagęszczany warstwami 30 cm"), (6, "rabata: ziemia 30 cm + ciemna kora kompostowana 5 cm; sesleria"),
           (7, "grab 'Frans Fontaine' 1,2 m od granicy — korona 1,7 m po 10 i 2,5 m po 20 latach mieści się w działce"),
           (8, "teren sąsiada bez zmian (PB: bez zmian rzędnych na granicy) — zmianę po naszej stronie uzgodnić z projektantem PB")]


# ---------------------------------------------------------------- B-B: taras główny pod pergolą — jacuzzi, stół, kanapa (1:50)
LAM = (176, 132, 88)


def det_bb(sh, msp):
    d = D(sh, msp, 42, 80, 50)
    x0 = -4600
    X = lambda x: x - x0
    xe = 9350
    # tło: garaż (dalej), ściana kuchni i jadalni: drzwi O7, lamele, HS O6; ściana salonu w przekroju
    d.rect(X(G.X_GW), 0, X(G.X_KW), 3530, (226, 226, 224))
    d.rect(X(G.X_KW), 0, X(G.X_SW), 3530, (240, 238, 234))
    d.line((X(G.X_KW), 2300), (X(G.X_SW), 2300), "W_DET_FAKT")
    d.rect(X(3340), 0, X(4340), 2300, (170, 200, 220))
    d.rect(X(4340), 0, X(5820), 2300, LAM)
    for x in range(4400, 5820, 90):
        d.line((X(x), 0), (X(x), 2300), "W_DET_FAKT", true_color=RGB((120, 84, 52)))
    d.rect(X(5040), 1880, X(5120), 2060, (60, 62, 66))          # kinkiet EL3
    d.poly([(X(5040), 1880), (X(5120), 1880), (X(5420), 900), (X(4740), 900)], (236, 206, 150), layer="W_DET_FAKT", close=True)
    d.rect(X(5820), 0, X(8820), 2300, (170, 200, 220))
    d.line((X(7320), 0), (X(7320), 2300), "W_DET_FAKT")
    d.rect(X(G.X_SW), -700, X(xe), 3530, (205, 205, 205))
    hatch_lines(d, X(G.X_SW), -700, X(xe), 3530, 90)
    # grunt, nasyp, nawierzchnie
    soil(d, X(-4600), X(xe), -500, -2100)
    d.line((X(-4600), -500), (X(xe), -500), "W_DET_FAKT", linetype="DASHED", ltscale=S * 0.15, lineweight=25)
    fill_sand(d, X(-4600), X(-1420), -200, -500, 220)
    d.rect(X(-4600), -200, X(-1420), -50, (110, 90, 66), layer=None)
    grass(d, X(-3890), X(-1420), -50)
    d.rect(X(-4600), -80, X(-3890), -50, (150, 110, 70), layer=None)
    fill_sand(d, X(-1420), X(G.X_SW), -600, -500, 220)
    d.rect(X(-1420), -600, X(G.X_SW), -400, STONE)
    d.rect(X(-1420), -400, X(G.X_SW), -300, CONC)
    d.rect(X(-1200), -420, X(1000), -300, (170, 170, 170))
    hatch_lines(d, X(-1200), -420, X(1000), -300, 50)
    for x in list(range(-1100, 1000, 300)) + list(range(1250, 8800, 500)):
        d.rect(X(x) - 60, -300, X(x) + 60, -40, (60, 60, 60), lw=13)
    d.rect(X(-1420), -40, X(G.X_SW), -20, C["terr"])
    d.rect(X(-1420), -190, X(-1414), -20, (60, 60, 64), lw=25)
    column_tree(d, X(-4400), -50, 1900, 8000, cut=3500)
    # grill i słupek SL3 w tle
    d.rect(X(450), -20, X(1850), 860, (206, 208, 212))
    d.rect(X(780), 860, X(1520), 1180, (110, 110, 114))
    d.rect(X(40), -20, X(160), 600, (70, 72, 76))
    # pergola: belka, lamele, słupy, belki między modułami, roleta ZIP zach.
    zb, zt = G.PERG_H
    d.rect(X(-1420), zb, X(G.X_SW), zt, (70, 70, 74))
    for x in range(-1320, 8700, 200):
        d.line((X(x), zb + 30), (X(x + 110), zt - 30), "W_DET_FAKT", true_color=RGB((150, 150, 152)))
    d.rect(X(-1420), -20, X(-1300), zb, (70, 70, 74))
    for x in (2500, 5700):
        d.rect(X(x - 60), zb - 40, X(x + 60), zb, (70, 70, 74))
    d.rect(X(-1300), 1250, X(-1270), zb, (190, 186, 176))
    d.line((X(-1260), zb - 20), (X(8780), zb - 20), "W_DET_FAKT", true_color=RGB((230, 120, 0)), lineweight=50)
    # girlanda
    for a, b in ((-1200, 2500), (2500, 5700), (5700, 8750)):
        pts = [(X(a + (b - a) * t / 12), zb - 60 - 4 * 260 * (t / 12) * (1 - t / 12)) for t in range(13)]
        d.poly(pts, layer="W_DET_FAKT", close=False)
        for q in pts[1:-1]:
            d.circ(q, 28, layer="W_DET_FAKT", rgb=(250, 200, 90))
    # promiennik na belce x 5,70; reflektor stołu x 2,50
    d.rect(X(5740), zb - 170, X(6260), zb - 90, (40, 40, 42))
    d.rect(X(2440), zb - 170, X(2560), zb - 40, (40, 40, 42))
    d.poly([(X(2560), zb - 150), (X(3150), 760), (X(4900), 760)], layer="W_DET_FAKT", close=False, linetype="DASHED", ltscale=S * 0.1)
    # jacuzzi, stół, krzesła, stolik, kanapa
    cx = G.TUB_C[0]
    d.poly([(X(cx - 1000), -20), (X(cx - 1000), 620), (X(cx - 900), 700), (X(cx + 900), 700), (X(cx + 1000), 620), (X(cx + 1000), -20)], (232, 232, 228))
    d.rect(X(cx - 800), 60, X(cx + 800), 560, C["water"])
    d.rect(X(3100), 700, X(5100), 750, (150, 118, 84))
    for x in (3250, 4950):
        d.rect(X(x - 40), -20, X(x + 40), 700, (150, 118, 84))
    for x in (3225, 3875, 4525):
        d.rect(X(x), 430, X(x + 450), 880, (206, 202, 192))
    d.rect(X(7050), 330, X(7650), 380, (150, 118, 84))
    d.rect(X(7320), -20, X(7380), 330, (150, 118, 84))
    d.rect(X(7950), 80, X(8800), 430, (190, 186, 176))
    d.rect(X(8560), 430, X(8800), 820, (190, 186, 176))
    d.rect(X(5020), 1040, X(5140), 1160, (200, 30, 30), lw=13)
    # sieci
    d.circ((X(-2100), -800), 80, rgb=(140, 200, 140))
    d.circ((X(-2400), -750), 25, rgb=(140, 180, 230))
    d.circ((X(-2700), -750), 55, rgb=(220, 120, 120))
    for k in range(6):
        d.circ((X(1300 + (k % 3) * 100), -1850 + (k // 3) * 90), 25, rgb=(120, 190, 220))
    d.level(X(-3700), -50, "−0,05", side=1)
    d.level(X(6250), -20, "−0,02 / P153,98", side=1)
    d.level(X(8700), -500, "teren pierwotny", side=-1)
    d.hdim(X(cx - 1000), X(cx + 1000), 1010, "Ø 2,00")
    d.hdim(X(-1420), X(G.X_SW), 3800, f"{(G.X_SW + 1420) / 1000:.2f}".replace(".", ","))
    d.vdim(X(-1650), -20, zb, "2,57")
    for n, x, z, bx, bz in ((9, X(-4400), 2400, X(-4400), 4100), (4, X(-500), zt - 100, X(-500), 4100), (12, X(-1285), 1800, X(-2500), 4100), (3, X(1150), 1000, X(1150), 4100),
                            (13, X(2500), zb - 100, X(2500), 4100), (6, X(4100), 725, X(4300), 4100), (5, X(5080), 1980, X(5080), 4100), (14, X(6000), zb - 130, X(6200), 4100),
                            (15, X(7200), zb - 315, X(7300), 4100), (8, X(8400), 400, X(8400), 4100),
                            (1, X(cx - 400), 300, X(-1900), -2900), (2, X(cx + 500), -360, X(500), -2900), (7, X(1400), -1800, X(1700), -2900),
                            (10, X(-2100), -800, X(-3000), -2900), (11, X(4500), -350, X(4500), -2900)):
        d.note(n, x, z, bx, bz)
    d.txt("B-B  Taras główny pod pergolą: jacuzzi — stół — kanapa  1:50", 0, 4500, 2.4, style="OPIS-B")


BB_NOTES = [(1, "jacuzzi dmuchane Ø 2,0 × 0,7, ok. 900 l; z osobami ok. 1,3 t (≈ 4 kN/m²); pokrywa; zimą spuszczone i schowane"),
            (2, "pole wzmocnione 2,2 × 2,2: płyta C20/25 12 cm zbrojona, wsporniki co 30 cm"),
            (3, "grill gazowy pod pergolą (w tle), 1,47 m od jacuzzi; przy grillowaniu lamele otwarte; obok słupek SL3: gniazda, kran, osobne gniazdo jacuzzi"),
            (4, "pergola bioklimatyczna 10,25 × 4,11, spód belki 2,57 nad tarasem, RAL 7024, LED PG1 w belkach"),
            (5, "gniazdo GN-T h 1,10, nad nim kinkiet EL3 h 2,00 — w osi pola lameli między oknami kuchni i jadalni"), (6, "stół 200 × 100 na 6–8 osób"),
            (7, "pień solanki 6 × PE100-RC 40 — ułożyć przed nasypem i tarasem"), (8, "kanapa przy ścianie salonu, gniazda GN-K1 i GN-K2 po obu stronach"),
            (9, "grab kolumnowy w rabacie zach. (osłona jacuzzi)"), (10, "korytarz zachodni: deszczówka Ø160, dolewka PE 25, kable w rurach osłonowych"),
            (11, "gres lub deska kompozytowa na wspornikach, płyta 10 cm, kruszywo 20 cm"), (12, "roleta ZIP od zachodu (24 V); dwie od południa przy jacuzzi i stole"),
            (13, "reflektory stołu PG2 w belkach — światło z boku, nie w oczy"), (14, "promiennik 2 kW między stołem a kanapą"), (15, "girlanda 2200 K — scena Przyjęcie")]


# ---------------------------------------------------------------- F: śmietnik i drewutnia — widok od placu gospodarczego (1:50)
def det_f(sh, msp):
    d = D(sh, msp, 436, 176, 50)
    # widok na zachód: z lewej (płd.) narzędzia, drewno, z prawej (płn., od bramy) pojemniki
    y0 = G.ZG_TOOLS.bounds[1]
    X = lambda y: y - y0
    d.rect(-300, -250, X(G.YN), 0, (170, 170, 172))
    # ogrodzenie w tle
    d.rect(-300, 0, X(G.YN), 60, (196, 196, 192))
    for k in range(int((X(G.YN) + 300) / 250)):
        d.line((-300 + k * 250, 60), (-300 + k * 250, 1590), "W_DET_FAKT", true_color=RGB((150, 150, 150)))
    tx0, tx1, wx0, wx1, bx0, bx1 = X(G.ZG_TOOLS.bounds[1]), X(G.ZG_TOOLS.bounds[3]), X(G.ZG_WOOD.bounds[1]), X(G.ZG_WOOD.bounds[3]), X(G.ZG_BINS.bounds[1]), X(G.ZG_BINS.bounds[3])
    # narzędzia
    d.rect(tx0, 0, tx1, 2200, (46, 46, 48))
    for x in range(int(tx0) + 80, int(tx1), 80):
        d.line((x, 40), (x, 2060), "W_DET_FAKT", true_color=RGB((100, 100, 104)))
    tm = (tx0 + tx1) / 2                                       # drzwi dwuskrzydłowe 1,40
    for x in (tm - 700, tm, tm + 700):
        d.line((x, 40), (x, 2060), lineweight=35, true_color=RGB((190, 190, 196)))
    for x in (tm - 70, tm + 35):
        d.rect(x, 1000, x + 35, 1160, (200, 200, 204))
    # drewno
    d.rect(wx0, 0, wx1, 2200, (70, 60, 52))
    import random
    rnd = random.Random(5)
    z = 130
    while z < 1900:
        x = wx0 + 130
        while x < wx1 - 80:
            r = rnd.uniform(62, 88)
            d.circ((x + rnd.uniform(-8, 8), z), r, layer="W_DET_FAKT", rgb=rnd.choice([(206, 168, 120), (190, 150, 104), (214, 182, 138)]))
            x += 175
        z += 165
    for x in (wx0, wx1 - 80):
        d.rect(x, 0, x + 80, 2200, (46, 46, 48))
    # pojemniki
    d.rect(bx0, 0, bx1, 1450, (46, 46, 48))
    n = 3
    cols = [(150, 150, 154), (50, 100, 170), (214, 180, 40)]        # zmieszane, papier, plastik i metal
    for i in range(n):
        a = bx0 + 60 + i * (bx1 - bx0 - 120) / n
        b = bx0 + 60 + (i + 1) * (bx1 - bx0 - 120) / n
        d.rect(a + 15, 60, b - 15, 1300, (64, 64, 68))
        for zz in range(140, 1260, 120):
            d.line((a + 30, zz), (b - 30, zz), "W_DET_FAKT", true_color=RGB((110, 110, 114)))
        d.rect((a + b) / 2 - 110, 1080, (a + b) / 2 + 110, 1200, cols[i])
    # dachy zielone
    for a, b, h in ((tx0 - 60, wx1 + 20, 2200), (bx0 + 20, bx1 + 60, 1450)):
        d.rect(a, h, b, h + 90, (60, 60, 62))
        d.rect(a + 40, h + 90, b - 40, h + 160, (140, 170, 96))
    d.hdim(tx0, tx1, -450, "2,05")
    d.hdim(wx0, wx1, -450, "2,20")
    d.hdim(bx0, bx1, -450, "2,00")
    d.vdim(-500, 0, 2200, "2,20")
    d.vdim(X(G.YN) + 150, 0, 1450, "1,45")
    for k, x, zz, bx, bz in ((1, (bx0 + bx1) / 2, 900, (bx0 + bx1) / 2, 2650), (2, (wx0 + wx1) / 2, 1000, (wx0 + wx1) / 2, 2650), (3, (tx0 + tx1) / 2, 1700, (tx0 + tx1) / 2, 2650)):
        d.note(k, x, zz, bx, bz)
    d.txt("F  Domek gospodarczy, drewutnia, śmietnik — widok od placu  1:50", -300, 3050, 2.4, style="OPIS-B")


# ---------------------------------------------------------------- G: słupek ogrodowy z gniazdami i kranem (1:20)
def det_g(sh, msp):
    d = D(sh, msp, 352, 66, 20)
    soil(d, -350, 450, -50, -800, 90)
    d.rect(-350, -50, 450, 0, (150, 110, 70), layer=None)
    d.rect(-150, -550, 150, -50, CONC)
    hatch_lines(d, -150, -550, 150, -50, 50)
    d.rect(-60, -50, 60, 600, (70, 72, 76), lw=35)
    for z in (330, 450):
        d.rect(-42, z, 42, z + 90, (205, 205, 210))
        d.circ((0, z + 45), 24, rgb=(60, 60, 62))
    d.rect(60, 210, 130, 240, (205, 205, 210))
    d.rect(105, 150, 130, 210, (205, 205, 210))
    d.rect(70, 240, 100, 275, (40, 70, 210))
    d.line((0, -550), (0, -700), lineweight=35, true_color=RGB((200, 30, 30)))
    d.line((0, -700), (-350, -700), lineweight=35, true_color=RGB((200, 30, 30)))
    d.line((45, 200), (45, -640), lineweight=35, true_color=RGB((40, 70, 210)))
    d.line((45, -640), (450, -640), lineweight=35, true_color=RGB((40, 70, 210)))
    d.rect(130, -300, 420, -50, (206, 206, 206), layer=None)
    dots(d, 130, -300, 420, -50, 60)
    d.vdim(-230, 0, 600, "0,60")
    for n, x, z, bx, bz in ((4, 0, 495, 420, 620), (5, 115, 180, 420, 380), (6, 280, -180, 620, -180), (7, -250, -700, -500, -500), (8, 300, -640, 620, -640)):
        d.note(n, x, z, bx, bz)
    d.txt("G  Słupek SL 1:20", -420, 780, 2.2, style="OPIS-B")


# ---------------------------------------------------------------- H: LED w podsufitce wnęki wejściowej (1:20)
def det_h(sh, msp):
    d = D(sh, msp, 338, 121, 20)
    # przekrój prostopadły do elewacji: z lewej ściana z lamelami, z prawej krawędź pasa tynku
    d.rect(-250, 0, 0, 720, (205, 205, 205))
    hatch_lines(d, -250, 0, 0, 720, 60)
    d.rect(0, 0, 40, 460, LAM)
    d.rect(0, 500, 1110, 720, (226, 226, 224))
    hatch_lines(d, 0, 500, 1110, 720, 90, (190, 190, 190))
    d.rect(960, 440, 1110, 720, (240, 238, 234))
    d.rect(40, 460, 960, 500, (214, 205, 184))
    d.rect(100, 462, 140, 500, (60, 60, 62))
    d.rect(104, 458, 136, 466, (250, 200, 90))
    d.poly([(120, 458), (42, 0), (420, 0)], layer="W_DET_FAKT", close=False, linetype="DASHED", ltscale=S * 0.1)
    d.hdim(0, 120, -110, "0,12")
    d.level(800, 460, "+2,30", side=1)
    for n, x, z, bx, bz in ((9, 120, 462, 330, 250), (10, 20, 200, 620, 120)):
        d.note(n, x, z, bx, bz)
    d.txt("H  LED wnęki 1:20", -250, 800, 2.2, style="OPIS-B")


F_NOTES = [(1, "wiata na 3 pojemniki do 240 l (zmieszane, papier, plastik i metal): drzwiczki z lameli alu, klapy na siłownikach; od bramy ok. 8 m po równym"),
           (2, "drewutnia 4,0 mp: tył i boki ażurowe (drewno schnie), chodnikiem przy garażu prosto na taras i do salonu"),
           (3, "domek gospodarczy 2,05 × 1,2 m, drzwi 1,40: narzędzia, kosiarka, zimą robot i poduchy, półka na szkło; całość 6,25 m przy granicy (≤ 6,5 m), dach zielony, wkręty gruntowe"),
           (4, "2 gniazda 230 V IP54 z klapką (SL3: dodatkowo gniazdo jacuzzi); w komorze pod gniazdami zasilacz 24 V IP67 40–60 W i wzmacniacz PWM (sygnał Cat.6 z RG, 230 V z RG-Q12) — reguła D2"), (5, "kran ogrodowy z szybkozłączką (SL1, SL3, SL4)"),
           (6, "żwir pod kranem — woda wsiąka"), (7, "kable w rurze osłonowej, gł. 0,7"), (8, "woda PE 32, gł. 0,6–0,8, spadek do studzienki SO"),
           (9, "profil LED 2700 K wpuszczony w podsufitkę, 12 cm od lameli; nad bramą garażową taki sam w nadprożu"), (10, "drewniane lamele przy drzwiach — światło po skosie")]


# ---------------------------------------------------------------- C: ogrodzenie frontowe — widok od ulicy (1:100)
def det_fence(sh, msp):
    d = D(sh, msp, 30, 352, 100)
    xL, xR = G.NE[0], G.NW[0]
    X = lambda x: xL - x
    d.rect(X(xL), -300, X(xR), 0, (190, 175, 150))
    # graby kolumnowe za ogrodzeniem (po posadzeniu h ok. 3 m) i ZG
    for code, p, tid in G.TREES:
        if tid[0] == "F":
            column_tree(d, X(p[0]), 0, 900, 2800)
    zx0, zx1 = G.ZG_WOOD.bounds[0], G.ZG_WOOD.bounds[2]
    d.poly([(X(zx0), 1600), (X(zx0), 2200), (X(zx1), 2200), (X(zx1), 1600)], layer="W_DET_FAKT", close=False, linetype="DASHED", ltscale=S * 0.2)
    front = LineString([(xR, 0), (xL, 0)])
    cuts = unary_union([box(G.GATE[0], -1, G.GATE[1], 1), box(G.WICKET[0], -1, G.WICKET[1], 1)])
    fr = front.difference(cuts)
    posts = []
    for sgm in getattr(fr, "geoms", [fr]):
        a0, a1 = sorted((sgm.coords[0][0], sgm.coords[-1][0]))
        n = max(1, round((a1 - a0) / 2400))
        xs = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for a, b in zip(xs[:-1], xs[1:]):
            d.rect(X(b - 150), 60, X(a + 150), 1600, (40, 40, 42))
        posts += xs
    for x in sorted(set(round(p_) for p_ in posts)):
        if abs(x - xR) < 10:
            d.rect(X(x + 800), 0, X(x), 1700, (120, 120, 122))
            d.rect(X(x + 700), 700, X(x + 100), 1500, (90, 90, 92))
        else:
            d.rect(X(x + 150), 0, X(x - 150), 1700, (120, 120, 122))
    for a, b in (G.GATE, G.WICKET):
        d.rect(X(b), 60, X(a), 1600, (28, 28, 30))
    d.line((X(G.GATE[0]), 30), (X(G.GATE[0] - 5600), 30), "W_DET_FAKT", linetype="DASHED", ltscale=S * 0.2)
    xp = G.WICKET[0] - 150
    d.rect(X(xp) - 70, 1250, X(xp) + 70, 1500, (205, 205, 210))
    d.rect(X(xp) - 110, 950, X(xp) + 110, 1010, (205, 205, 210))
    d.hdim(X(G.GATE[1]), X(G.GATE[0]), -1000, "4,00")
    d.hdim(X(G.WICKET[1]), X(G.WICKET[0]), -1000, "1,00")
    d.hdim(X(xL), X(xR), -2200, "28,0")
    d.vdim(X(xL) - 700, 0, 1600, "1,60")
    for n, x, z, bx, bz in ((1, X(3400), 1100, X(3400), 3000), (2, X(10675), 1100, X(10675), 3000), (3, X(xp), 1380, X(xp) + 1300, 3000),
                            (4, X(xp), 980, X(xp) - 1300, 3000), (5, X(xR + 400), 1100, X(xR + 400), 3000), (6, X(7300), 1650, X(7300), 3000),
                            (7, X(zx0 + 600), 2200, X(zx0 + 600) - 1300, 3000), (8, X(14350), 2300, X(14350) - 1500, 3000)):
        d.note(n, x, z, bx, bz)
    d.txt("C  Ogrodzenie frontowe z bramą i furtką — widok od ulicy  1:100", 0, 3700, 2.4, style="OPIS-B")


C_NOTES = [(1, "brama przesuwna samonośna 4,00; skrzydło + przeciwwaga 1,6 odjeżdżają na zach. do x −4,2 (przed słupkiem ZK); napęd BW + fotokomórki"),
           (2, "furtka 1,00, zamek FT-Z, samozamykacz"), (3, "wideodomofon h 1,40 w słupku, podświetlany numer"), (4, "wrzutnik listów h 1,00"),
           (5, "słupek narożny 0,80 z szafkami ZK (OSD) i FO — dostęp od ulicy"),
           (6, "słupki z bloczków grafit 30 × 30 h 1,70 co ok. 2,4 m; przęsła z lameli alu czarnych h 1,60, pełne"),
           (7, "za ogrodzeniem: śmietnik (h 1,45, niewidoczny z ulicy) i drewutnia h 2,2 — detal F"), (8, "za ogrodzeniem: 3 graby kolumnowe 'Frans Fontaine' (E6-08), po posadzeniu 2,8 m")]


def main():
    doc = L.new_doc()
    setup(doc)
    for nm, aci, lw in (("W-DET", 7, 18), ("W-DET-OPIS", 7, 13), ("W-DET-ODN", 7, 13), ("W-DET-WYM", 7, 13), ("W_DET_WYP", 7, 0), ("W_DET_FAKT", 8, 9)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=aci, lineweight=lw)
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (0, 0), "E6-04", "Detale ogrodu",
                 "Rev. I: lico domu wg PW K (pergola 10,22 × 4,12); rev. J: zasilacz LED i wzmacniacz PWM w słupku • obrzeża i żywopłot: E6-09 • C ogrodzenie frontowe 1:100 • A-A tarasik 1:25 • E ogrodzenie boczne 1:25 • B-B taras pod pergolą 1:50 • F śmietnik i drewutnia 1:50 • G słupek 1:20 • H LED wnęki 1:20",
                 scale_txt="1:20–1:100")
    det_fence(sh, msp)
    det_aa(sh, msp)
    det_e(sh, msp)
    det_bb(sh, msp)
    det_f(sh, msp)
    det_g(sh, msp)
    det_h(sh, msp)
    legend(sh, msp, 330, 390, "C", C_NOTES, 118)
    legend(sh, msp, 452, 373, "A-A", AA_NOTES, 128)
    legend(sh, msp, 452, 327, "E", E_NOTES, 128)
    legend(sh, msp, 412, 160, "B-B", BB_NOTES, 168)
    legend(sh, msp, 452, 288, "F, G, H", F_NOTES, 128)
    y = 390
    for t in ["Rzędne: ±0,00 = 154,00 m n.p.m.; tarasy P153,98; ogród nawieziony do P153,88–153,95 (decyzja inwestora) — bez stopni i skarp.",
              "Wymiary do weryfikacji po wyborze producenta pergoli, jacuzzi, bramy i prefabrykatów L; pergolę, pole pod jacuzzi i podmurówkę sprawdza konstruktor (PW K).",
              "Strefy sond PC r = 4 m (E6-03): bez fundamentów i drzew; nawierzchnie w nasypie bez ław dopuszczalne ≥ 2 m od głowicy."]:
        y = sh.para("• " + t, 452, y, 1.5, 128, "S-OPISY") - 0.4
    path = src.OUT / "E6-04.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    print(path, sh.window)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
