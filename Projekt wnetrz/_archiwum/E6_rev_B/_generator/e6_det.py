# -*- coding: utf-8 -*-
"""E6-04 — detale ogrodu (A2 poziomo): przekrój A-A tarasiku przy salonie ze stopniami i LED (1:25), przekrój B-B tarasu głównego
(grill, jacuzzi dmuchane, pergola) (1:25), widok ogrodzenia frontowego z bramą i furtką (1:50), widok pergoli od ogrodu (1:50)."""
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


# ---------------------------------------------------------------- A-A: tarasik 1,5 m przy salonie ze stopniami i LED (1:25)
def det_aa(sh, msp):
    d = D(sh, msp, 45, 230, 25)
    TD = 1500
    d.rect(-450, -1300, 0, 900, (205, 205, 205))
    hatch_lines(d, -450, -1300, 0, 900, 90)
    d.rect(-120, 0, 0, 900, (120, 170, 200))
    ground(d, 0, TD + 2300, -950, 350)
    d.rect(0, -950, TD - 250, -400, (214, 205, 184))
    d.rect(0, -400, TD - 150, -300, (196, 196, 196))
    hatch_lines(d, 0, -400, TD - 150, -300, 60)
    for x in range(250, TD - 200, 500):
        d.rect(x - 90, -300, x + 90, -40, (60, 60, 60), lw=13)
    d.rect(0, -40, TD, -20, C["terr"])
    d.rect(80, -40, 280, -260, (90, 90, 90))
    d.rect(TD - 250, -1250, TD + 200, -950, (190, 190, 190))
    hatch_lines(d, TD - 250, -1250, TD + 200, -950, 60)
    d.rect(TD - 150, -950, TD, -40, (180, 180, 180))
    d.poly([(TD, -950), (TD, -190), (TD + 400, -190), (TD + 400, -340), (TD + 800, -340), (TD + 800, -490), (TD + 1200, -490), (TD + 1200, -950)], (200, 200, 200))
    hatch_lines(d, TD, -950, TD + 1200, -490, 80)
    d.rect(TD - 20, -40, TD + 20, -20, C["step"])
    d.rect(TD, -190, TD + 420, -170, C["step"])
    d.rect(TD + 400, -340, TD + 820, -320, C["step"])
    for (x, z) in ((TD, -65), (TD + 400, -215), (TD + 800, -365)):
        d.rect(x - 60, z - 25, x - 10, z + 5, (230, 120, 0), lw=13)
    d.rect(TD + 800, -570, TD + 2300, -470, (110, 90, 66))
    d.line((TD + 800, -470), (TD + 2300, -480), lineweight=35, true_color=ezdxf.colors.rgb2int((90, 150, 60)))
    d.rect(300, -20, 1000, 430, (190, 186, 176))                     # krzesło na tarasiku
    d.level(TD + 1800, -470, "P153,53 (−0,47)")
    d.hdim(0, TD, -1400, "1,50")
    d.hdim(TD, TD + 800, -1400, "2 × 0,40")
    d.vdim(TD + 2500, -470, -20, "3 × 0,15")
    for n, x, z, bx, bz in ((9, 180, -150, 180, 1300), (2, 450, -170, 450, 1300), (1, 700, -30, 700, 1300), (3, 950, -350, 950, 1300),
                            (7, 1300, -30, 1300, 1300), (8, TD + 380, -205, TD + 380, 1300), (10, 3000, -520, 3000, 1300),
                            (4, 600, -700, 600, -1650), (6, TD - 75, -1100, TD - 75, -1650), (5, TD + 600, -700, TD + 600, -1650)):
        d.note(n, x, z, bx, bz)
    d.txt("A-A  Tarasik przy salonie (1,5 m) ze stopniami i LED  1:25", -450, 1650, 2.6, style="OPIS-B")
    sh.t("A-A", 405, 292, 2.0, "W-DET-OPIS", "OPIS-B")
    d.legend(405, 289, [
        (1, "gres 2 cm 60 × 120, R11, fuga otwarta 3 mm; poziom P153,98 (−0,02)"), (2, "wsporniki regulowane 30–300 mm z podkładkami gumowymi"),
        (3, "płyta betonowa C20/25 10 cm, spadek 1,5 % od budynku"), (4, "kruszywo łamane 0/31,5 — 20 cm zagęszczone, geowłóknina"),
        (5, "stopnie S1: prefabrykaty betonowe na podbudowie, okładzina gres, nosek 2 cm"),
        (6, "obrzeże tarasu: ściana z bloczków na ławie 45 × 30, izolacja przeciwwilgociowa"),
        (7, "krawędź = siedzisko h 45 cm nad trawnikiem — bez balustrady (< 50 cm)"),
        (8, "profil LED 24 V IP67 pod noskiem, 150 lm/m, 2700 K, światło w dół (OG2.S1)"),
        (9, "odwodnienie liniowe przed HS (ruszt szczelinowy) → kanalizacja deszczowa"),
        (10, "trawnik z rolki na 10 cm ziemi urodzajnej, spadek ≥ 1 % od tarasu"),
    ], 178)


# ---------------------------------------------------------------- B-B: taras główny — grill, jacuzzi dmuchane, pergola (1:25)
def det_bb(sh, msp):
    d = D(sh, msp, 268, 205, 50)
    x0 = -2700
    X = lambda x: x - x0
    # tło: elewacja kuchni (płd.) za przekrojem, od x 2,13
    d.rect(X(2130), 0, X(2500), 2700, (236, 232, 226))
    ground(d, X(-2700), X(2500), -1000, 300)
    d.rect(X(-2700), -1000, X(-2400), -470, (214, 205, 184), layer=None)
    d.rect(X(-2700), -570, X(-2400), -470, (110, 90, 66))
    d.rect(X(-2400), -1000, X(2500), -400, (214, 205, 184))
    d.rect(X(-2400), -400, X(2500), -300, (196, 196, 196))
    d.rect(X(-900), -420, X(1300), -300, (170, 170, 170))                  # płyta wzmocniona 12 cm
    hatch_lines(d, X(-900), -420, X(1300), -300, 50)
    for x in list(range(-2200, -900, 500)) + list(range(-850, 1300, 300)) + list(range(1500, 2500, 500)):
        d.rect(X(x) - 70, -300, X(x) + 70, -40, (60, 60, 60), lw=13)
    d.rect(X(-2400), -40, X(2500), -20, C["terr"])
    d.rect(X(-2550), -1000, X(-2400), -40, (180, 180, 180))
    # grill na blacie
    d.rect(X(-2400), -20, X(-1700), 880, (190, 192, 196))
    d.poly([(X(-2350), 880), (X(-2350), 1150), (X(-1750), 1150), (X(-1750), 880)], (90, 90, 92))
    # jacuzzi dmuchane Ø 2,0, h 0,7
    d.poly([(X(-800), -20), (X(-800), 620), (X(-700), 680), (X(1100), 680), (X(1200), 620), (X(1200), -20)], (232, 232, 228))
    d.rect(X(-600), 40, X(1000), 530, C["water"])
    # pergola (dach z lamelami) i słup NW za przekrojem
    d.rect(X(-2000), 2400, X(2500), 2620, (80, 80, 84))
    for x in range(-1900, 2450, 200):
        d.line((X(x), 2420), (X(x + 120), 2600), "W_DET_FAKT")
    d.rect(X(-1960), -20, X(-1840), 2400, (150, 150, 152))
    d.line((X(-1900), 2380), (X(2450), 2380), "W_DET_FAKT", true_color=ezdxf.colors.rgb2int((230, 120, 0)), lineweight=50)
    # sieci pod tarasem
    d.circ((X(-1200), -950), 80, rgb=(140, 200, 140))
    for k in range(6):
        d.circ((X(1250 + (k % 3) * 100), -1000 + (k // 3) * 90), 25, rgb=(120, 190, 220))
    d.circ((X(2200), -750), 30, rgb=(90, 120, 220))
    d.level(X(-2650), -470, "−0,47", side=-1)
    d.level(X(400), -20, "−0,02", side=1)
    d.hdim(X(-800), X(1200), 1050, "Ø 2,00")
    d.hdim(X(-900), X(1300), -1250, "2,20 pole wzmocnione")
    d.vdim(X(-2900), -20, 2400, "2,40")
    for n, x, z, bx, bz in ((3, X(-2050), 1000, X(-2050), 3000), (4, X(-1000), 2510, X(-1000), 3000), (1, X(900), 300, X(900), 3000),
                            (5, X(2300), 1500, X(2300), 3000), (6, X(-1200), -950, X(-1200), -1500), (2, X(900), -360, X(900), -1500),
                            (7, X(1350), -960, X(1700), -1500), (8, X(2200), -750, X(2400), -1500)):
        d.note(n, x, z, bx, bz)
    d.txt("B-B  Taras główny: grill — jacuzzi — pergola  1:50", -600, 3500, 2.6, style="OPIS-B")
    sh.t("B-B", 405, 246, 2.0, "W-DET-OPIS", "OPIS-B")
    d.legend(405, 243, [
        (1, "jacuzzi dmuchane Ø 2,0 × 0,7, ok. 900 l; z osobami ok. 1,3 t (≈ 4 kN/m²); mata izolacyjna, pokrywa"),
        (2, "pole wzmocnione 2,2 × 2,2: płyta C20/25 12 cm zbrojona, wsporniki co 30 cm (≥ 5 kN/m²)"),
        (3, "grill gazowy na blacie 2,0 × 0,7, h 0,90, butla w szafce; przy grillowaniu lamele otwarte"),
        (4, "pergola bioklimatyczna alu RAL 7016, LED PG1 2700 K; nad stołem, jacuzzi i częścią grilla"),
        (5, "w tle elewacja kuchni; gniazdo GN-JAC 16 A IP44 na ścianie zach. kuchni, ≥ 2 m od jacuzzi (poza strefą 1), RCD 30 mA typ A"),
        (6, "kanalizacja deszczowa Ø160 (PW IS, bez zmian)"),
        (7, "pień solanki 6 × PE100-RC 40, gł. 1,2–1,4 m — ułożyć przed tarasem"),
        (8, "linia ogrodowa PE 32 (do kranu ZO2)"),
    ], 178)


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
        (7, "za ogrodzeniem: ZG (śmietnik, drewutnia, narzędzia) h 2,20 — dach zielony 0,6 m ponad przęsłem"),
    ], 188)


# ---------------------------------------------------------------- D: pergola — widok od ogrodu (1:50)
def det_perg(sh, msp):
    d = D(sh, msp, 30, 45, 50)
    x0 = -2700
    X = lambda x: x - x0
    d.rect(X(-420), 0, X(2130), 2900, (226, 222, 216))                  # 1.14 / garaż (dalej w tle)
    d.rect(X(2130), 0, X(8830), 2900, (236, 232, 226))
    for a, b in ((3340, 4340), (5820, 8820)):
        d.rect(X(a), 0, X(b), 2300, (170, 200, 220))
    d.rect(X(8830), 0, X(9300), 2900, (218, 214, 208))
    d.rect(X(-2700), -20, X(9300), 0, C["terr"])
    d.rect(X(-2700), -470, X(-2400), -20, (110, 90, 66))
    d.rect(X(-2400), -470, X(9300), -20, (200, 200, 200))
    d.rect(X(3000), -320, X(5400), -170, C["step"])
    d.rect(X(3000), -470, X(5400), -320, C["step"])
    d.rect(X(-2000), 2400, X(5900), 2620, (80, 80, 84))
    for p in G.PERG_POSTS[1:]:
        d.rect(X(p[0] - 60), 0, X(p[0] + 60), 2400, (80, 80, 84))
    d.line((X(-1940), 2380), (X(5840), 2380), "W_DET_FAKT", true_color=ezdxf.colors.rgb2int((230, 120, 0)), lineweight=50)
    d.rect(X(-2400), 0, X(-1700), 900, (190, 192, 196))
    d.poly([(X(-800), 0), (X(-800), 640), (X(-700), 700), (X(1100), 700), (X(1200), 640), (X(1200), 0)], (232, 232, 228))
    d.rect(X(2800), 0, X(5200), 750, (150, 118, 84))
    d.rect(X(7950), 0, X(8800), 800, (190, 186, 176))
    d.rect(X(6000), 0, X(6750), 750, (190, 186, 176))
    d.hdim(X(-2000), X(5900), 3000, "7,90")
    d.vdim(X(-2850), 0, 2400, "2,40")
    d.level(X(9150), 0, "±0,00 / P153,98", side=-1)
    d.level(X(9150), -470, "−0,47", side=-1)
    for n, x, z, bx, bz in ((1, X(1000), 2510, X(1000), 3600), (3, X(4500), 2380, X(4500), 3600), (2, X(5800), 1300, X(6600), 1900),
                            (4, X(-2050), 900, X(-2050), 1700), (5, X(4200), -400, X(4200), -1000), (6, X(200), 700, X(200), 1500),
                            (7, X(8375), 800, X(8375), 1500)):
        d.note(n, x, z, bx, bz)
    d.txt("D  Taras główny i pergola — widok od ogrodu  1:50", 0, 3900, 2.6, style="OPIS-B")
    d.legend(282, 118, [
        (1, "pergola bioklimatyczna 7,9 × 3,5, lamele obrotowe alu RAL 7016, odwodnienie w słupach; mocowana do ściany kuchni"),
        (2, "słupy 12 × 12 na stopach 40 × 40 × 90; ≥ 0,5 m od kanalizacji deszczowej i linii ogrodowej, ≥ 4 m od sond"),
        (3, "LED PG1 w belkach, 2700 K, ściemnialny — scena Kolacja"), (4, "grill na zach. końcu tarasu — częściowo pod pergolą"),
        (5, "stopnie S2 3 × 15 / 40 z LED"), (6, "jacuzzi dmuchane Ø 2,0 między grillem a stołem"), (7, "kanapa przy wyjściu z jadalni (HS O6)"),
    ], 122)


def main():
    doc = L.new_doc()
    setup(doc)
    for nm, aci, lw in (("W-DET", 7, 18), ("W-DET-OPIS", 7, 13), ("W-DET-ODN", 7, 13), ("W-DET-WYM", 7, 13), ("W_DET_WYP", 7, 0), ("W_DET_FAKT", 8, 9)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=aci, lineweight=lw)
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (0, 0), "E6-04", "Detale ogrodu",
                 "A-A tarasik przy salonie 1:25 • B-B taras główny: grill, jacuzzi dmuchane, pergola 1:50 • C ogrodzenie frontowe 1:50 • D taras główny 1:50")
    det_aa(sh, msp)
    det_bb(sh, msp)
    det_fence(sh, msp)
    det_perg(sh, msp)
    y = 352
    for t in ["Wymiary do weryfikacji po wyborze producenta pergoli, jacuzzi i bramy; konstrukcję pergoli, pola pod jacuzzi i obrzeży tarasu sprawdza konstruktor (PW K).",
              "Oprawy zewnętrzne 2700 K, IP65–67; LED w stopniach 24 V (zasilacz w szafce IP67 przy RG-Q12).",
              "Strefy sond PC r = 4 m (E6-03): bez fundamentów — stopy pergoli i obrzeża tarasu poza strefami."]:
        y = sh.para("• " + t, 392, y, 1.5, 188, "S-OPISY") - 0.4
    path = src.GEN / "out" / "E6-04.dxf"
    doc.saveas(str(path))
    print(path, sh.window)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
