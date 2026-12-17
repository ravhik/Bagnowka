# -*- coding: utf-8 -*-
"""E6-04 — detale ogrodu rev. C (A2 poziomo): A-A tarasik przy salonie w poziomie trawnika (1:25), E ogrodzenie boczne na podmurówce
oporowej (1:25), B-B taras główny: grill — jacuzzi — stół pod pergolą (1:50), D widok tarasu od ogrodu (1:100), C ogrodzenie frontowe (1:100).
Ogród nawieziony do poziomu tarasów (decyzja inwestora 2026-12-11): bez stopni i skarp."""
import math

import ezdxf
from shapely.geometry import LineString, box, Polygon
from shapely.ops import unary_union

import e6 as G
import src
import wlib as L
from e6_plan import fill as _fill, LAY, setup, C, MODE

S = 50.0
L.REV, L.DATE = "E6 rev. C", "2026-12-11"
L.STADIUM = "Stadium: KONCEPCJA • E6 ogród rev. C • 2026-12-11"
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


AA_NOTES = [(1, "gres 2 cm 60 × 120, R11, fuga 3 mm; P153,98 (−0,02)"), (2, "wsporniki regulowane z podkładkami gumowymi"),
            (3, "płyta betonowa C20/25 10 cm, spadek 1,5 % od budynku"), (4, "kruszywo łamane 0/31,5 — 20 cm na nasypie zagęszczonym (Is ≥ 0,97)"),
            (5, "obrzeże stalowe 3 mm w poziomie trawnika — przejazd robota, bez krawędzi do potknięcia"),
            (6, "trawnik na 15 cm ziemi urodzajnej, 3 cm poniżej tarasu, spadek 0,5 % od domu"),
            (7, "nasyp piaszczysty ok. 0,45 m, warstwy 30 cm zagęszczane (pod trawnikiem Is ≥ 0,92)"),
            (8, "grunt rodzimy (piaski / gliny); woda gruntowa 1,0–1,4 m p.p.t."),
            (9, "odwodnienie liniowe przed HS → kanalizacja deszczowa"),
            (10, "izolacja przeciwwodna cokołu i XPS min. 0,30 ponad nowy teren (rejestr WK)")]


# ---------------------------------------------------------------- E: ogrodzenie boczne / tylne na podmurówce oporowej (1:25)
def det_e(sh, msp):
    d = D(sh, msp, 262, 225, 25)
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
    # rabata: trawy + grab kolumnowy 1,1 m od granicy (korona ≤ 2,0 m — w obrysie)
    for x in (550, 1600, 2050):
        for a in (-25, -10, 0, 10, 25):
            ang = math.radians(90 + a)
            d.line((x, 0), (x + 650 * math.cos(ang), 650 * math.sin(ang)), "W_DET_FAKT", true_color=RGB((150, 140, 90)))
    column_tree(d, 1100, 0, 1900, 8000, cut=2000)
    d.txt("korona dalej do ok. 8 m", 1100, 2080, 1.4, "BOTTOM_CENTER")
    d.level(XN + 80, -500, "sąsiad (bez zmian)", side=1)
    d.level(XR - 150, 0, "ogród P153,88–153,95", side=-1)
    d.vdim(-130, -500, 60, "0,55")
    d.vdim(-330, -500, 1590, "2,08 < 2,20")
    d.vdim(250, 60, 1590, "1,53")
    d.hdim(0, 1100, -1450, "1,10")
    d.line((0, -1450), (0, 2150), "W_DET_FAKT", linetype="PHANTOM", ltscale=S * 0.1)
    d.txt("granica", -60, 2150, 1.5, "BOTTOM_RIGHT")
    for n, x, z, bx, bz in ((1, 60, 1300, -700, 1700), (2, 60, -300, -700, 600), (3, 700, -1140, 2550, -1150), (4, 270, -800, 2550, -800),
                            (5, 1400, -420, 2550, -450), (6, 1600, -150, 2550, -150), (7, 1100, 1300, 2550, 1300), (8, -700, -800, -700, -1500)):
        d.note(n, x, z, bx, bz)
    d.txt("E  Ogrodzenie boczne / tylne na podmurówce oporowej  1:25", -1000, 2450, 2.4, style="OPIS-B")


E_NOTES = [(1, "panel 3D h 1,53 RAL 9005 na słupkach 60 × 40, mocowanych do ścianki"),
           (2, "podmurówka oporowa: prefabrykat L h 1,15 (ścianka 12 cm), 0,5–0,6 nad terenem sąsiada; razem z panelem ≤ 2,20 — bez zgłoszenia"),
           (3, "chudy beton 8 cm na zagęszczonej podsypce"), (4, "żwir 16/32 w geowłókninie za ścianką — odciążenie i odwodnienie, bez spływu do sąsiada"),
           (5, "nasyp piaszczysty zagęszczany warstwami 30 cm"), (6, "rabata: ziemia 30 cm + kora 5–7 cm; trawy"),
           (7, "grab kolumnowy 1,1 m od granicy — korona ≤ 2,0 m mieści się w działce"),
           (8, "teren sąsiada bez zmian (PB: bez zmian rzędnych na granicy) — zmianę po naszej stronie uzgodnić z projektantem PB")]


# ---------------------------------------------------------------- B-B: taras główny — grill, jacuzzi, stół pod pergolą (1:50)
def det_bb(sh, msp):
    d = D(sh, msp, 40, 98, 50)
    x0 = -4600
    X = lambda x: x - x0
    xe = 5600
    # tło: ściana płd. bryły garażu (daleko, y −9,87) i ściana kuchni (y −13,79) z drzwiami O7
    d.rect(X(-420), 0, X(2130), 2800, (232, 232, 230))
    d.rect(X(2130), 0, X(xe), 2900, (236, 232, 226))
    d.rect(X(3340), 0, X(4340), 2200, (170, 200, 220))
    d.rect(X(2390), 940, X(2510), 1060, (200, 30, 30), lw=13)            # GN-JAC
    # grunt rodzimy, nasyp, nawierzchnie
    soil(d, X(-4600), X(xe), -500, -2100)
    d.line((X(-4600), -500), (X(xe), -500), "W_DET_FAKT", linetype="DASHED", ltscale=S * 0.15, lineweight=25)
    fill_sand(d, X(-4600), X(-3000), -200, -500, 220)
    d.rect(X(-4600), -200, X(-3000), -50, (110, 90, 66), layer=None)
    grass(d, X(-3890), X(-3000), -50)
    d.rect(X(-4600), -80, X(-3890), -50, (150, 110, 70), layer=None)     # kora w rabacie
    fill_sand(d, X(-3000), X(xe), -600, -500, 220)
    d.rect(X(-3000), -600, X(xe), -400, STONE)
    d.rect(X(-3000), -400, X(xe), -300, CONC)
    d.rect(X(-800), -420, X(1400), -300, (170, 170, 170))                  # płyta wzmocniona pod jacuzzi
    hatch_lines(d, X(-800), -420, X(1400), -300, 50)
    for x in list(range(-2700, -800, 500)) + list(range(-650, 1400, 300)) + list(range(1700, xe, 500)):
        d.rect(X(x) - 60, -300, X(x) + 60, -40, (60, 60, 60), lw=13)
    d.rect(X(-3000), -40, X(xe), -20, C["terr"])
    d.rect(X(-3000), -190, X(-2994), -20, (60, 60, 64), lw=25)
    # grab kolumnowy G4 (za płaszczyzną przekroju)
    column_tree(d, X(-4390), -50, 1900, 8000, cut=3400)
    # grill gazowy wolnostojący (palniki poza dachem)
    d.rect(X(-2950), -20, X(-2350), 880, (190, 192, 196))
    d.poly([(X(-2900), 880), (X(-2900), 1120), (X(-2400), 1120), (X(-2400), 880)], (90, 90, 92))
    d.rect(X(-2350), 820, X(-2050), 860, (190, 192, 196))                  # półka boczna
    # pergola: belka, lamele, słup płn. za przekrojem, LED
    d.rect(X(-2250), 2400, X(xe), 2620, (70, 70, 74))
    for x in range(-2150, xe - 100, 200):
        d.line((X(x), 2420), (X(x + 120), 2600), "W_DET_FAKT")
    d.rect(X(-2250), -20, X(-2130), 2400, (150, 150, 152))
    d.line((X(-2150), 2380), (X(xe), 2380), "W_DET_FAKT", true_color=RGB((230, 120, 0)), lineweight=50)
    # jacuzzi dmuchane Ø 2,0 × 0,7
    d.poly([(X(-700), -20), (X(-700), 620), (X(-600), 700), (X(1200), 700), (X(1300), 620), (X(1300), -20)], (232, 232, 228))
    d.rect(X(-500), 60, X(1100), 560, C["water"])
    # stół i krzesła
    d.rect(X(3100), 700, X(5100), 750, (150, 118, 84))
    for x in (3250, 4950):
        d.rect(X(x - 40), -20, X(x + 40), 700, (150, 118, 84))
    for xa, xb in ((2400, 2850), (5350, xe)):
        d.rect(X(xa), 430, X(xb), 470, (190, 186, 176))
        d.rect(X(xa), -20, X(xa + 40), 900, (190, 186, 176))
    # sieci w gruncie
    d.circ((X(-1200), -1500), 80, rgb=(140, 200, 140))
    for k in range(6):
        d.circ((X(1300 + (k % 3) * 100), -1850 + (k // 3) * 90), 25, rgb=(120, 190, 220))
    d.circ((X(2200), -1400), 30, rgb=(90, 120, 220))
    d.level(X(-4300), -50, "−0,05", side=1)
    d.level(X(2700), -20, "−0,02 / P153,98", side=1)
    d.level(X(5300), -500, "teren pierwotny", side=-1)
    d.hdim(X(-700), X(1300), 1000, "Ø 2,00")
    d.hdim(X(-2350), X(-700), 1350, "≥ 1,6")
    d.vdim(X(xe) + 300, -20, 2400, "2,40")
    for n, x, z, bx, bz in ((9, X(-4390), 2000, X(-4390), 3700), (3, X(-2650), 1000, X(-2650), 3700), (4, X(-500), 2510, X(-500), 3700),
                            (1, X(500), 300, X(800), 3700), (5, X(2450), 1000, X(2450), 3700), (6, X(4100), 725, X(4100), 3700),
                            (10, X(-3600), -350, X(-3600), -2900), (7, X(-1200), -1500, X(-1800), -2900), (2, X(300), -360, X(500), -2900),
                            (8, X(1400), -1800, X(1500), -2900), (11, X(2200), -1400, X(3000), -2900)):
        d.note(n, x, z, bx, bz)
    d.txt("B-B  Taras główny: grill — jacuzzi — stół pod pergolą  1:50", 0, 4200, 2.4, style="OPIS-B")


BB_NOTES = [(1, "jacuzzi dmuchane Ø 2,0 × 0,7, ok. 900 l; z osobami ok. 1,3 t (≈ 4 kN/m²); mata izolacyjna, pokrywa; zimą spuszczone i schowane"),
            (2, "pole wzmocnione 2,2 × 2,2: płyta C20/25 12 cm zbrojona, wsporniki co 30 cm"),
            (3, "grill gazowy wolnostojący (zimą w garażu): palniki poza dachem pergoli, ≥ 1,6 m od jacuzzi"),
            (4, "pergola bioklimatyczna RAL 7024, lamele obrotowe, LED PG1 2700 K; przy grillowaniu lamele otwarte"),
            (5, "w tle ściana kuchni: drzwi O7, gniazdo GN-JAC 16 A IP44 h 1,0 — 2,8 m od brzegu (poza strefą 1), RCD 30 mA typ A"),
            (6, "stół 200 × 100 na 6–8 osób przed drzwiami kuchni"),
            (7, "kanalizacja deszczowa Ø160 (PW IS, przedłużona do przesuniętego ZD)"),
            (8, "pień solanki 6 × PE100-RC 40 — ułożyć przed nasypem i tarasem"), (9, "grab kolumnowy G4 w rabacie zach. (osłona tarasu i jacuzzi)"),
            (10, "trawnik i rabata na nasypie — w poziomie tarasu"), (11, "linia ogrodowa PE 32 (do kranu ZO2)")]


# ---------------------------------------------------------------- D: widok tarasu od ogrodu (1:100)
def det_perg(sh, msp):
    d = D(sh, msp, 262, 108, 100)
    x0 = -4800
    X = lambda x: x - x0
    d.rect(X(-420), 0, X(2130), 2800, (226, 222, 216))
    d.rect(X(2130), 0, X(8830), 2900, (236, 232, 226))
    for a, b, h in ((3340, 4340, 2200), (5820, 8820, 2300)):
        d.rect(X(a), 0, X(b), h, (170, 200, 220))
    d.rect(X(8830), 0, X(9500), 2900, (218, 214, 208))
    soil(d, X(-4800), X(9500), -500, -900, 160)
    fill_sand(d, X(-4800), X(9500), -50, -500, 260)
    d.rect(X(-3000), -40, X(9500), -20, C["terr"])
    grass(d, X(-4800), X(-3000), -50)
    column_tree(d, X(-4390), -50, 1900, 8000, cut=3300)
    d.rect(X(-2250), 2400, X(5800), 2620, (70, 70, 74))
    for p in G.PERG_POSTS[1:]:
        d.rect(X(p[0] - 60), -20, X(p[0] + 60), 2400, (70, 70, 74))
    d.line((X(-2150), 2380), (X(5700), 2380), "W_DET_FAKT", true_color=RGB((230, 120, 0)), lineweight=50)
    d.rect(X(-2950), -20, X(-2350), 880, (190, 192, 196))
    d.poly([(X(-700), -20), (X(-700), 640), (X(-600), 700), (X(1200), 700), (X(1300), 640), (X(1300), -20)], (232, 232, 228))
    d.rect(X(3100), -20, X(5100), 750, (150, 118, 84))
    d.rect(X(6900), -20, X(7700), 750, (190, 186, 176))
    d.rect(X(7950), -20, X(8800), 800, (190, 186, 176))
    d.hdim(X(-2250), X(5800), 3200, "8,05")
    d.level(X(9300), -20, "−0,02", side=-1)
    for n, x, z, bx, bz in ((1, X(1500), 2510, X(1500), 4300), (2, X(2900), 1200, X(2900), 4300), (4, X(-2650), 880, X(-2650), 4300),
                            (5, X(300), 600, X(300), 4300), (6, X(4100), 750, X(4100), 4300), (7, X(8375), 800, X(8375), 4300),
                            (8, X(-4390), 3300, X(-4390), 4300), (9, X(-3900), -50, X(-3900), -1600), (3, X(4500), 2380, X(6500), 4300)):
        d.note(n, x, z, bx, bz)
    d.txt("D  Taras główny — widok od ogrodu  1:100", 0, 5300, 2.4, style="OPIS-B")


D_NOTES = [(1, "pergola bioklimatyczna 8,05 × 4,1, h 2,60, alu RAL 7024 (jak obróbki dachu); mocowana do ściany kuchni"),
           (2, "słupy 12 × 12 na stopach 40 × 40 × 90; ≥ 0,5 m od sieci, ≥ 4 m od sond"), (3, "LED PG1 w belkach, 2700 K, ściemnialny — scena Kolacja"),
           (4, "grill gazowy wolnostojący na zach. końcu"), (5, "jacuzzi dmuchane Ø 2,0 między grillem a stołem"), (6, "stół 200 × 100 przed kuchnią"),
           (7, "kanapa i fotele przy HS jadalni (przed HS 1,5 m wolne)"), (8, "graby kolumnowe w rabacie zach. (osłona)"), (9, "trawnik w poziomie tarasu")]


# ---------------------------------------------------------------- C: ogrodzenie frontowe — widok od ulicy (1:100)
def det_fence(sh, msp):
    d = D(sh, msp, 30, 352, 100)
    xL, xR = G.NE[0], G.NW[0]
    X = lambda x: xL - x
    d.rect(X(xL), -300, X(xR), 0, (190, 175, 150))
    # sosny kolumnowe za ogrodzeniem (po ok. 10 latach h ok. 4 m) i ZG
    for p in G.CONIF[:5]:
        x = X(p[0])
        column_tree(d, x, 0, 900, 2600)
    zx0, zx1 = G.ZG.bounds[0], G.ZG.bounds[2]
    d.poly([(X(zx0), 1600), (X(zx0), 2400), (X(zx1), 2400), (X(zx1), 1600)], layer="W_DET_FAKT", close=False, linetype="DASHED", ltscale=S * 0.2)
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
                            (7, X(zx0 + 600), 2400, X(zx0 + 600) - 1300, 3000), (8, X(15400), 2300, X(15400), 3000)):
        d.note(n, x, z, bx, bz)
    d.txt("C  Ogrodzenie frontowe z bramą i furtką — widok od ulicy  1:100", 0, 3700, 2.4, style="OPIS-B")


C_NOTES = [(1, "brama przesuwna samonośna 4,00; skrzydło + przeciwwaga 1,6 odjeżdżają na zach. do x −4,2 (przed słupkiem ZK); napęd BW + fotokomórki"),
           (2, "furtka 1,00, zamek FT-Z, samozamykacz"), (3, "wideodomofon h 1,40 w słupku, podświetlany numer"), (4, "wrzutnik listów h 1,00"),
           (5, "słupek narożny 0,80 z szafkami ZK (OSD) i FO — dostęp od ulicy"),
           (6, "słupki z bloczków grafit 30 × 30 h 1,70 co ok. 2,4 m; przęsła z lameli alu czarnych h 1,60, pełne"),
           (7, "za ogrodzeniem: ZG przy granicy zach. (h 2,4, dach zielony)"), (8, "za ogrodzeniem: sosny kolumnowe (model inwestora)")]


def main():
    doc = L.new_doc()
    setup(doc)
    for nm, aci, lw in (("W-DET", 7, 18), ("W-DET-OPIS", 7, 13), ("W-DET-ODN", 7, 13), ("W-DET-WYM", 7, 13), ("W_DET_WYP", 7, 0), ("W_DET_FAKT", 8, 9)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=aci, lineweight=lw)
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (0, 0), "E6-04", "Detale ogrodu",
                 "Rev. C • A-A tarasik 1:25 • E ogrodzenie na podmurówce oporowej 1:25 • B-B taras główny 1:50 • D widok tarasu 1:100 • C ogrodzenie frontowe 1:100",
                 scale_txt="1:25–1:100")
    det_fence(sh, msp)
    det_aa(sh, msp)
    det_e(sh, msp)
    det_bb(sh, msp)
    det_perg(sh, msp)
    legend(sh, msp, 330, 390, "C", C_NOTES, 118)
    legend(sh, msp, 452, 362, "A-A", AA_NOTES, 128)
    legend(sh, msp, 452, 300, "E", E_NOTES, 128)
    legend(sh, msp, 412, 168, "B-B", BB_NOTES, 168)
    legend(sh, msp, 262, 84, "D", D_NOTES, 140)
    y = 390
    for t in ["Rzędne: ±0,00 = 154,00 m n.p.m.; tarasy P153,98; ogród nawieziony do P153,88–153,95 (decyzja inwestora) — bez stopni i skarp.",
              "Wymiary do weryfikacji po wyborze producenta pergoli, jacuzzi, bramy i prefabrykatów L; konstrukcję pergoli, pola pod jacuzzi i podmurówki sprawdza konstruktor (PW K).",
              "Strefy sond PC r = 4 m (E6-03): bez fundamentów i drzew; nawierzchnie w nasypie bez ław dopuszczalne ≥ 2 m od głowicy."]:
        y = sh.para("• " + t, 452, y, 1.5, 128, "S-OPISY") - 0.4
    path = src.GEN / "out" / "E6-04.dxf"
    doc.saveas(str(path))
    print(path, sh.window)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
