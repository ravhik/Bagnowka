# -*- coding: utf-8 -*-
"""E6-04 — detale ogrodu (A2 poziomo): przekrój A-A krawędzi tarasu salonu ze stopniami i LED (1:25), przekrój B-B jacuzzi
zagłębionego w tarasie (1:25), widok ogrodzenia frontowego z bramą i furtką (1:50), widok pergoli od ogrodu (1:50)."""
import math

import ezdxf
from shapely.geometry import LineString, box
from shapely.ops import unary_union

import e6 as G
import src
import wlib as L
from e6_plan import fill as _fill, LAY, setup, C, MODE

S = 50.0
L.REV, L.DATE = "E6", "2026-12-11"
L.STADIUM = "Stadium: KONCEPCJA • E6 ogród • 2026-12-11"
MODE[0] = "full"
OUT = []


class D:
    """Detal: początek (px, py) w mm papieru, skala 1:den; współrzędne rzeczywiste [mm] (x w prawo, z w górę)."""

    def __init__(self, sh, msp, px, py, den):
        self.sh, self.msp, self.k = sh, msp, S / den
        self.o = sh.m(px, py)
        self.labels = []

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
            from shapely.geometry import Polygon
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

    def legend(self, px, py, notes, width):
        y = py
        for n, t in notes:
            lines = L.wrap(t, 1.55, width - 6)
            c = self.sh.m(px + 1.6, y - 1.2)
            self.msp.add_circle(c, 1.5 * S, dxfattribs={"layer": "W-DET-OPIS"})
            L.text(self.msp, str(n), c, 1.5 * S, "W-DET-OPIS", "OPIS-B", "MIDDLE_CENTER")
            for i, s_ in enumerate(lines):
                self.sh.t(s_, px + 4.5, y - 1.9 - i * 2.3, 1.55, "W-DET-OPIS")
            y -= 2.3 * len(lines) + 1.7
        return y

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
    t = min(x0, x1) - (z1 - z0)
    while t < max(x0, x1):
        l = LineString([(t, min(z0, z1)), (t + abs(z1 - z0) * 1.0, max(z0, z1))]).intersection(g)
        if not l.is_empty and l.geom_type == "LineString":
            d.line(l.coords[0], l.coords[-1], "W_DET_FAKT", true_color=ezdxf.colors.rgb2int(rgb))
        t += step


def ground(d, x0, x1, z, depth=350):
    d.rect(x0, z - depth, x1, z, (176, 150, 118), layer=None)
    hatch_lines(d, x0, z - depth, x1, z, step=90, rgb=(140, 110, 80))


# ---------------------------------------------------------------- A-A: krawędź tarasu salonu, stopnie, LED (1:25)
def det_aa(sh, msp):
    d = D(sh, msp, 50, 188, 25)
    d.rect(-450, -1300, 0, 900, (205, 205, 205))
    hatch_lines(d, -450, -1300, 0, 900, 90)
    d.rect(-120, 0, 0, 900, (120, 170, 200))
    ground(d, 0, 4800, -950, 350)
    d.rect(0, -950, 2750, -400, (214, 205, 184))
    d.rect(0, -400, 2850, -300, (196, 196, 196))
    hatch_lines(d, 0, -400, 2850, -300, 60)
    for x in range(250, 2800, 600):
        d.rect(x - 90, -300, x + 90, -40, (60, 60, 60), lw=13)
    d.rect(0, -40, 3000, -20, C["terr"])
    d.rect(80, -40, 280, -260, (90, 90, 90))
    d.rect(2750, -1250, 3200, -950, (190, 190, 190))
    hatch_lines(d, 2750, -1250, 3200, -950, 60)
    d.rect(2850, -950, 3000, -40, (180, 180, 180))
    d.poly([(3000, -950), (3000, -190), (3400, -190), (3400, -340), (3800, -340), (3800, -490), (4200, -490), (4200, -950)], (200, 200, 200))
    hatch_lines(d, 3000, -950, 4200, -490, 80)
    d.rect(2980, -40, 3020, -20, C["step"])
    d.rect(3000, -190, 3420, -170, C["step"])
    d.rect(3400, -340, 3820, -320, C["step"])
    for (x, z) in ((3000, -65), (3400, -215), (3800, -365)):
        d.rect(x - 60, z - 25, x - 10, z + 5, (230, 120, 0), lw=13)
    d.rect(3800, -570, 4800, -470, (110, 90, 66))
    d.line((3800, -470), (4800, -480), lineweight=35, true_color=ezdxf.colors.rgb2int((90, 150, 60)))
    d.circ((800, -1150), 80, rgb=(140, 200, 140))
    d.level(2250, -20, "P153,98 (−0,02)")
    d.level(4550, -470, "P153,53 (−0,47)")
    d.hdim(0, 3000, 850, "3,00 — taras salonu")
    d.hdim(3000, 3800, 850, "2 × 0,40")
    d.vdim(5150, -470, -20, "3 × 0,15")
    for n, x, z, bx, bz in ((9, 180, -150, 180, 450), (2, 850, -170, 850, 450), (1, 1400, -30, 1400, 450), (3, 1950, -350, 1950, 450),
                            (7, 2930, -30, 2930, 450), (8, 3380, -205, 3450, 450), (10, 4300, -520, 4300, 450),
                            (11, 800, -1150, 800, -1650), (4, 1800, -700, 1800, -1650), (6, 2950, -1100, 2950, -1650), (5, 3600, -700, 3600, -1650)):
        d.note(n, x, z, bx, bz)
    d.txt("A-A  Krawędź tarasu salonu ze stopniami i LED  1:25", -450, 1250, 2.6, style="OPIS-B")
    d.legend(30, 112, [
        (1, "gres 2 cm 60 × 120, R11, rektyfikowany, fuga otwarta 3 mm"), (2, "wsporniki regulowane 30–300 mm z podkładkami gumowymi"),
        (3, "płyta betonowa C20/25 10 cm, spadek 1,5 % od budynku, siatka Ø6/15"), (4, "kruszywo łamane 0/31,5 — 20 cm, zagęszczone, na geowłókninie"),
        (5, "stopnie: prefabrykaty betonowe na podbudowie, okładzina gres, nosek 2 cm"),
        (6, "ściana oporowa z bloczków na ławie 45 × 30, izolacja przeciwwilgociowa"),
        (7, "krawędź tarasu = siedzisko h 45 cm nad trawnikiem (bez balustrady, < 50 cm)"),
        (8, "profil LED 24 V IP67 pod noskiem, 150 lm/m, 2700 K, światło w dół (OG2.S1)"),
        (9, "odwodnienie liniowe przed HS (ruszt szczelinowy) → kanalizacja deszczowa"),
        (10, "trawnik z rolki na 10 cm ziemi urodzajnej, spadek ≥ 1 % od tarasu"),
        (11, "kanalizacja deszczowa Ø160 (RAIN_S, PW IS); rewizje pod tarasem z klapą"),
    ], 205)


# ---------------------------------------------------------------- B-B: jacuzzi (1:25)
def det_bb(sh, msp):
    d = D(sh, msp, 270, 175, 25)
    x0 = -2900
    X = lambda x: x - x0
    ground(d, X(-2900), X(500), -1000, 350)
    d.rect(X(-2900), -1000, X(500), -670, (214, 205, 184))
    d.rect(X(-2550), -670, X(-50), -470, (196, 196, 196))
    hatch_lines(d, X(-2550), -670, X(-50), -470, 60)
    d.poly([(X(-2450), -470), (X(-2450), 430), (X(-150), 430), (X(-150), -470)], (238, 238, 236))
    d.poly([(X(-2250), -300), (X(-2250), 330), (X(-350), 330), (X(-350), -50), (X(-800), -50), (X(-800), -300)], C["water"])
    d.rect(X(-2450), 380, X(-150), 430, (200, 200, 200))
    for a, b in ((-2900, -2450), (-150, 500)):
        d.rect(X(a), -40, X(b), -20, C["wood"])
        d.rect(X(a), -110, X(b), -40, (150, 112, 76))
        for x in range(int(X(a)) + 120, int(X(b)), 400):
            d.rect(x - 40, -470, x + 40, -110, (70, 70, 70), lw=13)
    d.rect(X(-2600), -470, X(-2520), -20, (150, 112, 76))
    red = ezdxf.colors.rgb2int((200, 30, 30))
    d.line((X(500), -750), (X(-400), -750), true_color=red, lineweight=35)
    d.line((X(-400), -750), (X(-400), -300), true_color=red, lineweight=35)
    d.level(X(-1300), 430, "+0,43 brzeg wanny")
    d.level(X(250), -20, "−0,02 taras")
    d.level(X(-2750), -470, "−0,47", side=-1)
    d.vdim(X(-3100), -20, 430, "0,45")
    d.hdim(X(-2450), X(-150), 1000, "2,30")
    for n, x, z, bx, bz in ((1, X(-1800), 150, X(-1800), 700), (4, X(-2560), -250, X(-2560), 700), (5, X(250), -30, X(250), 700),
                            (2, X(-1300), -570, X(-1300), -1550), (3, X(-2000), -850, X(-2000), -1550), (6, X(200), -750, X(200), -1550),
                            (7, X(-600), -280, X(-600), -1550)):
        d.note(n, x, z, bx, bz)
    d.txt("B-B  Jacuzzi zagłębione w tarasie  1:25", 0, 1450, 2.6, style="OPIS-B")
    d.legend(262, 104, [
        (1, "jacuzzi 5-os. ok. 220 × 230 × 90, masa z wodą i osobami ok. 2,5 t; pokrywa termiczna"),
        (2, "płyta żelbetowa C25/30 20 cm, siatka Ø10/15 górą i dołem, P153,53"),
        (3, "kruszywo 0/31,5 — 30 cm, Is ≥ 0,98; najpierw zbiornik ZD, potem płyta (ZD ≥ 1,5 m)"),
        (4, "obudowa i siedzisko z deski dąb termo; panel serwisowy zdejmowany od zach."),
        (5, "taras gres na wspornikach (jak A-A), szczelina 10 mm przy obudowie"),
        (6, "kabel w rurze Ø50, gł. 0,7 m; rozłącznik IP65 na ścianie kuchni 2,8 m od wanny (strefa 2 = 1,5 m), RCD 30 mA typ A"),
        (7, "spust wężem na trawnik / do skrzynek RZ; napełnianie z kranu ZO3 (4 m), bez stałych rur (D13)"),
    ], 136)


# ---------------------------------------------------------------- C: ogrodzenie frontowe (1:50), widok od ulicy
def det_fence(sh, msp):
    d = D(sh, msp, 42, 318, 50)
    xL, xR = 11600, G.NW[0]
    X = lambda x: xL - x
    d.rect(X(xL), -300, X(xR), 0, (190, 175, 150))
    front = LineString([(xR, 0), (xL, 0)])
    cuts = unary_union([box(G.GATE[0], -1, G.GATE[1], 1), box(G.WICKET[0], -1, G.WICKET[1], 1)])
    fr = front.difference(cuts)
    posts = []
    for sgm in getattr(fr, "geoms", [fr]):
        a0, a1 = sgm.coords[0][0], sgm.coords[-1][0]
        if abs(a1 - xL) < 1:
            posts += [a0]
            continue
        n = max(1, round(abs(a1 - a0) / 2400))
        xs = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for a, b in zip(xs[:-1], xs[1:]):
            d.rect(X(max(a, b) - 150), 60, X(min(a, b) + 150), 1600, (40, 40, 42))
            z = 170
            while z < 1600:
                d.line((X(max(a, b) - 150), z), (X(min(a, b) + 150), z), "W_DET_FAKT", true_color=ezdxf.colors.rgb2int((95, 95, 98)))
                z += 110
        posts += xs
    for x in sorted(set(round(p_) for p_ in posts)):
        w = 800 if abs(x - xR) < 10 else 300
        xa = x if abs(x - xR) < 10 else x - 150
        d.rect(X(xa + w), 0, X(xa), 1700, (120, 120, 122))
        for z in range(200, 1700, 200):
            d.line((X(xa + w), z), (X(xa), z), "W_DET_FAKT")
        if w == 800:
            d.rect(X(xa + 700), 700, X(xa + 100), 1500, (90, 90, 92))
    for a, b in (G.GATE, G.WICKET):
        d.rect(X(b), 60, X(a), 1600, (36, 36, 38))
        z = 170
        while z < 1600:
            d.line((X(b), z), (X(a), z), "W_DET_FAKT", true_color=ezdxf.colors.rgb2int((95, 95, 98)))
            z += 110
    xp = G.WICKET[0] - 150
    d.rect(X(xp) - 70, 1250, X(xp) + 70, 1520, (205, 205, 210))
    d.rect(X(xp) - 110, 950, X(xp) + 110, 1010, (205, 205, 210))
    d.poly([(X(300), 1600), (X(300), 2200), (X(-1700), 2200), (X(-1700), 1600)], layer="W_DET_FAKT", close=False, linetype="DASHED", ltscale=S * 0.2)
    d.hdim(X(G.GATE[1]), X(G.GATE[0]), -800, "4,50 — brama")
    d.hdim(X(G.WICKET[1]), X(G.WICKET[0]), -800, "1,00")
    d.vdim(X(xL) - 600, 0, 1600, "1,60")
    for n, x, z, bx, bz in ((1, X(3150), 1100, X(3150), 2600), (2, X(10900), 1100, X(10900), 2600), (3, X(xp), 1380, X(xp), 2600),
                            (4, X(xp), 980, X(xp) + 900, -800), (5, X(xR + 400), 1100, X(xR + 400), 2600), (6, X(-2100), 1650, X(-2100), 2600),
                            (7, X(-700), 2200, X(-700), 2600)):
        d.note(n, x, z, bx, bz)
    d.txt("C  Ogrodzenie frontowe z bramą i furtką — widok od ulicy  1:50", 0, 3300, 2.6, style="OPIS-B")
    d.legend(392, 386, [
        (1, "brama przesuwna samonośna 4,50; skrzydło odjeżdża na zach. (6,3 m z przeciwwagą); napęd BW + fotokomórki"),
        (2, "furtka 1,00, zamek elektromagnetyczny FT-Z, samozamykacz"),
        (3, "wideodomofon (stacja zewn.) h 1,40 w słupku, podświetlany numer"), (4, "wrzutnik listów (LIST) h 1,00, skrzynka od strony posesji"),
        (5, "słupek narożny 0,80 z szafkami ZK (OSD) i FO — dostęp od ulicy"),
        (6, "słupki z bloczków architektonicznych grafit 30 × 30, h 1,70, co ok. 2,4 m; przęsła z lameli alu czarnych h 1,60, pełne"),
        (7, "za ogrodzeniem: ZG (śmietnik + drewutnia) h 2,20 — dach zielony 0,6 m ponad przęsłem"),
    ], 188)


# ---------------------------------------------------------------- D: pergola — widok od ogrodu (1:50)
def det_perg(sh, msp):
    d = D(sh, msp, 402, 218, 50)
    x0 = 1600
    X = lambda x: x - x0
    d.rect(X(1800), 0, X(8830), 2900, (236, 232, 226))
    for a, b in ((3340, 4340), (5820, 8820)):
        d.rect(X(a), 0, X(b), 2300, (170, 200, 220))
    d.rect(X(8830), 0, X(9600), 2900, (226, 222, 216))
    d.rect(X(1600), -20, X(9600), 0, C["terr"])
    d.rect(X(1600), -470, X(9600), -20, (200, 200, 200))
    d.rect(X(2800), -320, X(5200), -170, C["step"])
    d.rect(X(2800), -470, X(5200), -320, C["step"])
    d.rect(X(2500), 2400, X(8830), 2620, (80, 80, 84))
    for p in G.PERG_POSTS:
        d.rect(X(p[0] - 60), 0, X(p[0] + 60), 2400, (80, 80, 84))
    d.line((X(2560), 2380), (X(8770), 2380), "W_DET_FAKT", true_color=ezdxf.colors.rgb2int((230, 120, 0)), lineweight=50)
    d.rect(X(4300), 0, X(6700), 750, (150, 118, 84))
    d.rect(X(6000), 0, X(8400), 900, (190, 192, 196))
    d.hdim(X(2500), X(8830), 3000, "6,33")
    d.vdim(X(1450), 0, 2400, "2,40")
    d.level(X(9650), 0, "±0,00 / P153,98")
    d.level(X(9650), -470, "−0,47")
    for n, x, z, bx, bz in ((1, X(3400), 2510, X(3400), 3600), (3, X(7600), 2380, X(7600), 3600), (2, X(2600), 1300, X(2000), 1900),
                            (4, X(7200), 900, X(7200), 1600), (5, X(4000), -400, X(4000), -1000)):
        d.note(n, x, z, bx, bz)
    d.txt("D  Pergola bioklimatyczna — widok od ogrodu  1:50", 0, 4300, 2.6, style="OPIS-B")
    d.legend(402, 196, [
        (1, "dach z lamelami obrotowymi alu RAL 7016, odwodnienie w słupach do kanalizacji deszczowej"),
        (2, "2 słupy 12 × 12 na stopach 40 × 40 × 90 (≥ 4,2 m od SG1, 0,6 m od RAIN_S); belki ścienne na kotwach"),
        (3, "LED PG1 w belkach, 2700 K, ściemnialny — scena Kolacja"), (4, "stanowisko grilla poza zadaszeniem, blat spiek h 0,90"),
        (5, "stopnie S2 3 × 15 / 40 z LED"),
    ], 176)


def main():
    doc = L.new_doc()
    setup(doc)
    for nm, aci, lw in (("W-DET", 7, 18), ("W-DET-OPIS", 7, 13), ("W-DET-ODN", 7, 13), ("W-DET-WYM", 7, 13), ("W_DET_WYP", 7, 0), ("W_DET_FAKT", 8, 9)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=aci, lineweight=lw)
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (0, 0), "E6-04", "Detale ogrodu",
                 "A-A taras salonu ze stopniami i LED 1:25 • B-B jacuzzi w tarasie 1:25 • C ogrodzenie frontowe 1:50 • D pergola 1:50")
    det_aa(sh, msp)
    det_bb(sh, msp)
    det_fence(sh, msp)
    det_perg(sh, msp)
    y = 34
    for t in ["Wymiary i rzędne do weryfikacji po wyborze producenta jacuzzi, pergoli i bramy; konstrukcję pergoli, płyty jacuzzi i ściany oporowej "
              "sprawdza konstruktor (PW K) — tu założenia koncepcyjne.",
              "Wszystkie oprawy zewnętrzne 2700 K, IP65–67; zasilanie 24 V dla LED w stopniach (zasilacz w szafce IP67 przy RG-Q12).",
              "Strefy sond PC r = 4 m — bez fundamentów (E6-03): stopy pergoli, płyta jacuzzi, ściana oporowa i stopnie poza strefami lub bez wykopów > 0,4 m."]:
        y = sh.para("• " + t, 24, y, 1.5, 378, "S-OPISY") - 0.4
    path = src.GEN / "out" / "E6-04.dxf"
    doc.saveas(str(path))
    print(path, sh.window)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
