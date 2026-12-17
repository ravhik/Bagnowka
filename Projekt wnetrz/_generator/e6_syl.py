# -*- coding: utf-8 -*-
"""E6 — wspólne narzędzia arkuszy szczegółowych rev. G (E6-09…E6-12): wycinek planu w dowolnym oknie i przesunięciu, przekroje z sylwetkami roślin
w rozmiarze wg e6_ros.GROWTH. Rośliny, rabaty, żywopłot i sieci zawsze z modelu e6.py."""
import math
import random

import ezdxf
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import e6 as G
import e6_naw as N
import e6_osw as O
import e6_plan as PL
import e6_ros as RO
import wlib as L

tc = ezdxf.colors.rgb2int
C = PL.C
fz = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")


class Zone:
    """Wycinek planu: okno win [mm, układ działki] narysowane z przesunięciem (dx, dy) w jednostkach modelu."""

    def __init__(self, msp, win, dx=0.0, dy=0.0):
        self.msp, self.win, self.dx, self.dy = msp, win, dx, dy

    def T(self, p):
        return (p[0] + self.dx, p[1] + self.dy)

    def g(self, g):
        return affinity.translate(g.intersection(self.win), self.dx, self.dy)

    def fill(self, g, rgb, layer="W_OGR_WYP"):
        PL.fill(self.msp, self.g(g), rgb, layer=layer, raw=True)

    def out(self, g, layer="W-OGR-NAW", **kw):
        q = self.g(g)
        if q.is_empty:
            return
        for s in (q.geoms if hasattr(q, "geoms") else [q]):
            if s.geom_type == "Polygon":
                PL.ol(self.msp, s, layer, **kw)
            elif s.geom_type == "LineString" and s.length > 1:
                PL.ol(self.msp, list(s.coords), layer, close=False, **kw)

    def line(self, pts, layer="W_OGR_FAKT", **kw):
        self.out(LineString(pts), layer, **kw)

    def base(self, play="plac"):
        hard, beds, hedges, lawn = G.surfaces()
        self.fill(self.win, (236, 236, 232))
        self.fill(G.PLOT, C["gravel"])
        self.fill(lawn, (200, 221, 168))
        self.fill(beds, (186, 168, 146))
        self.fill(G.VINE_STRIP, (204, 198, 186))
        for s in G.VINE_STEPS:
            self.fill(s, C["path"])
            self.out(s, "W-OGR-NAW")
        self.fill(unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT), C["drive"])
        self.fill(G.TERR, C["terr"])
        band = G.PLOT.difference(G.PLOT.buffer(-120, join_style=2))
        self.fill(band, (120, 120, 118))
        self.fill(G.PLAY, C["bark"] if play == "plac" else C["gravel"])
        self.out(G.PLAY)
        self.out(beds.difference(unary_union(G.RAISED + [G.STRAW])), "W-OGR-NAW", lineweight=35)
        v = unary_union([G.VEG, G.TECH, G.VEG2])
        self.out(v, "W-OGR-NAW")
        self.line(G.PLOT.exterior.coords, "W-OGR-OGRODZ", lineweight=50)
        self.fill(G.BLD, C["bld"])
        self.out(G.BLD, "W-OGR-BUD")

    def hedge(self, plants=True):
        self.fill(G.HEDGE_FREE.difference(G.HEDGE_POLY).intersection(unary_union(list(G.BEDS.values()))).difference(G.HEDGE_POLY), (206, 190, 168))
        self.fill(G.HEDGE_POLY, (96, 132, 96))
        self.out(G.HEDGE_POLY, "W-OGR-NAW", lineweight=25)
        sv = G.HEDGE_FREE.intersection(unary_union([G.GROVE, G.GROVE_S, G.RS]))
        self.out(sv, "W_OGR_FAKT", linetype="DASHED2", ltscale=PL.S * .1)
        if plants:
            for c, p, b in G.plantings():
                if c == "Z1" and self.win.contains(Point(p)):
                    self.msp.add_circle(self.T(p), 70, dxfattribs={"layer": "W_OGR_ROSL", "true_color": tc((30, 56, 34)), "lineweight": 18})
                    PL.disc_fill(self.msp, self.T(p), 26, (30, 56, 34), raw=True)

    def plants(self, year=10, bounds=True, skip=(), crown20=True):
        for code, p, bed in sorted(G.plantings(), key=lambda q: (G.PLANTS[q[0]][4], q[0])):
            if code in ("Z1", "V1") or code in skip:
                continue
            h, w = RO.size(code, year)
            if code[0] == "D":
                for y_, lt in ((year, None),) + (((20, "DASHED"),) if crown20 and year < 20 else ()):
                    r = RO.size(code, y_)[1] * 500
                    if self.win.intersects(Point(p).buffer(r)):
                        self.line(Point(p).buffer(r, 40).exterior.coords, "W_OGR_ROSL", true_color=tc((70, 110, 60)), lineweight=30 if not lt else 13, **({"linetype": lt, "ltscale": PL.S * .2} if lt else {}))
                if self.win.contains(Point(p)):
                    if code == "D1":
                        for k in range(4):
                            a = math.radians(40 + 90 * k)
                            PL.disc_fill(self.msp, self.T((p[0] + 130 * math.cos(a), p[1] + 130 * math.sin(a))), 60, (250, 250, 246), raw=True)
                            self.msp.add_circle(self.T((p[0] + 130 * math.cos(a), p[1] + 130 * math.sin(a))), 60, dxfattribs={"layer": "W_OGR_ROSL"})
                    else:
                        PL.disc_fill(self.msp, self.T(p), 80, (110, 90, 70), raw=True)
                continue
            r = PL.plant_r(code, year)
            g = Point(p).buffer(r, 24)
            if not self.win.intersects(g):
                continue
            rgb = G.PLANTS[code][10]
            self.fill(g, rgb, "W_OGR_ROSL")
            self.line(g.exterior.coords, "W_OGR_ROSL", true_color=tc(PL.dark(rgb)))
            if self.win.contains(Point(p)):
                PL.disc_fill(self.msp, self.T(p), 18, PL.dark(rgb, .45), raw=True)
        PL.draw_trellis(self.msp, self.T, self.win)
        if bounds:
            for (code, bed), gs in PL.clusters().items():
                if code in skip:
                    continue
                for q, ps in gs:
                    self.line(q.exterior.coords, "W_OGR_ROSL", true_color=tc(PL.dark(G.PLANTS[code][10], .45)), lineweight=40)

    def play(self):
        for nm, g, z in G.EQUIP:
            x0, y0, x1, y1 = g.bounds
            self.line(z.exterior.coords, "W_OGR_FAKT", linetype="DASHED", ltscale=PL.S * .2)
            if nm.startswith("wieża"):
                self.fill(g, C["wood"])
                self.out(g, "W-OGR-MALA")
                self.line([(x0, y0), (x1, y1)], "W_OGR_FAKT")
                self.line([(x0, y1), (x1, y0)], "W_OGR_FAKT")
            elif "huśtawka" in nm:
                sx, (a, b) = G.SWING_X, G.SWING_Y
                self.fill(box(sx - 50, a, sx + 50, b), C["wood"])
                self.out(box(sx - 900, a, sx + 900, a + 90), "W-OGR-MALA")
                c = Point(sx, (a + b) / 2).buffer(500, 24)
                self.fill(c, (226, 206, 160))
                self.out(c, "W-OGR-MALA")
            else:
                self.fill(g, (150, 168, 176))
                self.out(g, "W-OGR-MALA")
        for p in G.LOGS:
            self.fill(Point(p).buffer(190), (190, 150, 104))
            self.out(Point(p).buffer(190, 16), "W-OGR-MALA")

    def fire(self):
        from e6_fire import SEATS
        fx, fy = G.FIRE_C
        self.fill(Point(fx, fy).buffer(2000, 40), (226, 214, 190))
        self.line(Point(fx, fy).buffer(2000, 40).exterior.coords, "W_OGR_FAKT", linetype="DASHED2", ltscale=PL.S * .15)
        self.fill(Point(fx, fy).buffer(400), (70, 66, 62))
        self.fill(Point(fx, fy).buffer(280), (236, 130, 40))
        self.out(Point(fx, fy).buffer(400, 24), "W-OGR-MALA")
        for a, k in SEATS:
            c = (fx + 1900 * math.cos(math.radians(a)), fy + 1900 * math.sin(math.radians(a)))
            b = box(c[0] - 220, c[1] - 850, c[0] + 220, c[1] + 850) if k == "ława" else box(c[0] - 350, c[1] - 350, c[0] + 350, c[1] + 350)
            g = affinity.rotate(b, a, origin=c)
            self.fill(g, C["wood"] if k == "ława" else (190, 186, 176))
            self.out(g, "W-OGR-MEBLE")

    def nets(self, drip=True, lamps=True):
        if drip:
            for k in ("S3", "S4", "S5", "S6"):
                for path in N.mains()[k]:
                    self.line(path, "W_OGR_FAKT", true_color=tc(PL.SEC_LINE[k]), lineweight=25, linetype="DASHDOT", ltscale=PL.S * .15)
        for k, path in G.CABLES.items():
            self.line(path, "W_OGR_FAKT", true_color=tc((200, 30, 30)), linetype="DASHDOT", ltscale=PL.S * .15)
        for path in [G.RAIN_A, G.RAIN_B, G.RAIN_OVER] + G.RAIN_BR:
            self.line(path, "W_OGR_FAKT", true_color=tc((60, 150, 60)), linetype="DASHED", ltscale=PL.S * .25, lineweight=25)
        self.line(G.DOL_LINE, "W_OGR_FAKT", true_color=tc((90, 160, 230)), linetype="DASHED2", ltscale=PL.S * .2)
        for path in G.BRINE:
            self.line(path, "W_OGR_FAKT", true_color=tc((0, 150, 180)), linetype="DASHED", ltscale=PL.S * .25, lineweight=25)
        self.line(G.CRATES.exterior.coords, "W_OGR_FAKT", true_color=tc((60, 150, 60)), linetype="DASHED", ltscale=PL.S * .25, lineweight=25)
        if lamps:
            for l in O.PTS:
                if self.win.contains(Point(l["xy"])):
                    q = self.T(l["xy"])
                    PL.disc_fill(self.msp, q, 1.1 * PL.S, (230, 120, 0), raw=True)
                    if l["az"] is not None:
                        a = math.radians(l["az"])
                        e = (q[0] + 7 * PL.S * math.cos(a), q[1] + 7 * PL.S * math.sin(a))
                        L.arrow(self.msp, q, e, 1.6 * PL.S, "W-OGR-OSW")
                        PL.SEGS.append((q, e))
            for k, v in G.SLUPKI.items():
                if self.win.contains(Point(v["xy"])):
                    x, y = self.T(v["xy"])
                    PL.fill(self.msp, box(x - 90, y - 90, x + 90, y + 90), (200, 30, 30), raw=True)

    def frame(self):
        b = affinity.translate(self.win, self.dx, self.dy).bounds
        L.rect(self.msp, *b, "W-OGR-NUM")


# ---------------------------------------------------------------- przekroje i widoki
class Sec:
    """Przekrój w skali 1:den na arkuszu o skali S: u [m] w prawo, z [m] w górę (z = 0 to poziom gruntu rabaty, jeśli nie podano inaczej)."""

    def __init__(self, sh, msp, px, py, den, u0=0.0):
        self.sh, self.msp, self.k, self.px, self.py, self.u0 = sh, msp, 1000.0 / den, px, py, u0
        self.S = sh.S

    def p(self, u, z):
        return self.sh.m(self.px + (u - self.u0) * self.k, self.py + z * self.k)

    def poly(self, pts, rgb=None, layer="W_OGR_FAKT", close=True, **kw):
        q = [self.p(*t) for t in pts]
        if rgb:
            PL.fill(self.msp, Polygon(q).buffer(0), rgb, raw=True)
        if layer:
            L.pline(self.msp, q, layer, close=close, **kw)

    def rect(self, u0, z0, u1, z1, rgb=None, layer="W_OGR_FAKT", **kw):
        self.poly([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], rgb, layer, **kw)

    def line(self, a, b, layer="W_OGR_FAKT", **kw):
        L.line(self.msp, self.p(*a), self.p(*b), layer, **kw)

    def disc(self, u, z, r, rgb):
        PL.disc_fill(self.msp, self.p(u, z), r * self.k * self.S, rgb, raw=True)

    def txt(self, s, u, z, h=1.8, style="OPIS", align="BOTTOM_CENTER", rot=0, layer="W-OGR-OPIS"):
        L.text(self.msp, s, self.p(u, z), h * self.S, layer, style, align, rot=rot)

    def hdim(self, u0, u1, z, txt=None, h=1.6):
        a, b = self.p(u0, z), self.p(u1, z)
        L.line(self.msp, a, b, "W-OGR-WYM")
        t = .6 * self.S
        for q in (a, b):
            L.line(self.msp, (q[0] - t, q[1] - t), (q[0] + t, q[1] + t), "W-OGR-WYM", lineweight=25)
        L.text(self.msp, txt or fz(abs(u1 - u0)), ((a[0] + b[0]) / 2, a[1] + .5 * self.S), h * self.S, "W-OGR-WYM", "OPIS", "BOTTOM_CENTER")

    def vdim(self, u, z0, z1, txt=None, h=1.6):
        a, b = self.p(u, z0), self.p(u, z1)
        L.line(self.msp, a, b, "W-OGR-WYM")
        t = .6 * self.S
        for q in (a, b):
            L.line(self.msp, (q[0] - t, q[1] - t), (q[0] + t, q[1] + t), "W-OGR-WYM", lineweight=25)
        L.text(self.msp, txt or fz(abs(z1 - z0)), (a[0] - .5 * self.S, (a[1] + b[1]) / 2), h * self.S, "W-OGR-WYM", "OPIS", "BOTTOM_CENTER", rot=90)

    # ---- grunt
    def ground(self, pts, depth=.55, soil=.30):
        """pts: [(u, z)] powierzchnia terenu; ziemia urodzajna i nasyp pod spodem."""
        self.poly(list(pts) + [(pts[-1][0], pts[-1][1] - depth), (pts[0][0], pts[0][1] - depth)], (226, 212, 172), None)
        self.poly(list(pts) + [(u, z - soil) for u, z in reversed(pts)], (150, 122, 94), None)
        self.poly(pts, None, "W-OGR-NAW", close=False, lineweight=50)

    # ---- sylwetki
    def plant(self, code, u, year=10, z=0.0, seed=1, season="lato", size=None):
        h, w = size or RO.size(code, year)
        rnd = random.Random(seed * 31 + sum(map(ord, code)))
        rgb = G.PLANTS[code][10]
        dk = PL.dark
        win = season == "zima"
        if code == "Z1":
            b = .06
            self.poly([(u - w / 2, z), (u + w / 2, z), (u + w / 2 - b, z + h), (u - w / 2 + b, z + h)], (70, 106, 74), "W_OGR_ROSL", true_color=tc((34, 60, 38)), lineweight=25)
            for _ in range(int(60 * w * h)):
                uu, zz = u + rnd.uniform(-w / 2 + .08, w / 2 - .08), z + rnd.uniform(.05, h - .05)
                self.line((uu, zz), (uu + rnd.uniform(-.05, .05), zz + .06), "W_OGR_FAKT", true_color=tc((44, 76, 48)))
        elif code == "D1":
            zb = min(2.2, .33 * h)
            if not win:
                pts = [(u + w / 2 * math.sin(t) * (1 + .05 * math.sin(9 * t)), z + (zb + h) / 2 + (h - zb) / 2 * math.cos(t) * (1 + .03 * math.cos(7 * t))) for t in [i * math.pi / 30 for i in range(60)]]
                self.poly(pts, (206, 222, 178), "W_OGR_ROSL", true_color=tc((110, 146, 84)))
            for k, lean in enumerate((-.14, -.05, .05, .13)):
                top = (u + lean * h, z + h * (.93 - .04 * abs(k - 1.5)))
                a = self.p(u + lean * .6, z)
                b = self.p(*top)
                d = .07 * self.k * self.S * max(.6, h / 9)
                PL.fill(self.msp, Polygon([(a[0] - d, a[1]), (a[0] + d, a[1]), (b[0] + d * .2, b[1]), (b[0] - d * .2, b[1])]), (250, 250, 246), raw=True)
                L.pline(self.msp, [(a[0] - d, a[1]), (b[0], b[1]), (a[0] + d, a[1])], "W_OGR_ROSL", true_color=tc((130, 124, 116)))
                for i in range(int(h * 2.4)):
                    t = (i + .5) / (h * 2.4)
                    q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    L.line(self.msp, (q[0] - d * .6 * (1 - t), q[1]), (q[0] + d * .2 * (1 - t), q[1]), "W_OGR_FAKT", true_color=tc((80, 72, 66)))
                for i in range(5):
                    t = .35 + .12 * i
                    s = 1 if (i + k) % 2 else -1
                    q = (u + lean * .6 + (top[0] - u - lean * .6) * t, z + (top[1] - z) * t)
                    self.line(q, (q[0] + s * w * .22, q[1] + h * .09), "W_OGR_ROSL", true_color=tc((150, 142, 132)))
        elif code == "D3":
            from e6_wej import column_pts
            self.line((u, z), (u, z + .4), "W_OGR_ROSL", lineweight=50, true_color=tc((110, 92, 74)))
            self.poly([(u + a, z + b) for a, b in column_pts(w, h)], (150, 184, 118) if not win else (196, 170, 130), "W_OGR_ROSL", true_color=tc((70, 104, 56)))
            for _ in range(int(16 * w * h)):
                t = rnd.uniform(.08, .92)
                uu = u + rnd.uniform(-.40, .40) * w * min(1, 1.6 * (1 - t) + .3)
                self.line((uu, z + t * h), (uu + rnd.uniform(-.04, .04), z + t * h + .14), "W_OGR_FAKT", true_color=tc((104, 142, 78)))
        elif code in ("D4", "D6"):
            zb = .28 * h
            pts = [(u + w / 2 * math.sin(t) * (1 + .05 * math.sin(8 * t)), z + (zb + h) / 2 + (h - zb) / 2 * math.cos(t)) for t in [i * math.pi / 28 for i in range(56)]]
            self.poly(pts, dk(rgb, 1.0), "W_OGR_ROSL", true_color=tc((90, 124, 70)))
            for s in (-1, -.5, 0, .5, 1):
                self.line((u + s * .06 * w, z), (u + s * .30 * w, z + h * .62), "W_OGR_ROSL", lineweight=35, true_color=tc((110, 92, 76)))
        elif code == "V1":                                      # winorośl w szpalerze, widok wzdłuż rzędu
            self.line((u, z), (u, z + .62), "W_OGR_ROSL", lineweight=40, true_color=tc((110, 84, 62)))
            self.poly([(u - .06, z + .62), (u + .06, z + .62), (u + w / 2, z + .95), (u + w * .46, z + h), (u - w * .46, z + h), (u - w / 2, z + .95)], (150, 176, 100), "W_OGR_ROSL", true_color=tc((96, 124, 60)))
            for k in (-1, 1):
                self.poly([(u + k * .10 - .04, z + .86), (u + k * .10 + .04, z + .86), (u + k * .10, z + .70)], (204, 206, 124), "W_OGR_FAKT", true_color=tc((140, 140, 70)))
        elif code in ("KR1", "KR2", "KR3", "KR4", "O1"):
            z1 = z + (1.0 if code == "KR4" else 0)
            hh = h - (1.0 if code == "KR4" else 0)
            if code == "KR4":
                self.line((u, z), (u, z1 + .1), "W_OGR_ROSL", lineweight=40, true_color=tc((110, 92, 74)))
            if win and code in ("KR1", "KR2"):
                for k in range(9):
                    a = (k - 4) / 4
                    e = (u + a * w * .45, z + hh * (.95 - .25 * a * a))
                    self.line((u + a * .08, z), e, "W_OGR_ROSL", true_color=tc((130, 100, 74)))
                    self.disc(e[0], e[1], .055, (190, 160, 120))
                return
            pts = [(u + w / 2 * math.cos(t) * (1 + .04 * math.sin(7 * t)), max(z, z1 + hh * (.46 + .54 * math.sin(t)))) for t in [i * math.pi / 24 for i in range(48)]]
            g = {"KR1": (126, 156, 92), "KR2": (136, 164, 102), "KR3": (134, 160, 108), "KR4": (134, 160, 108), "O1": (134, 160, 112)}[code]
            self.poly(pts, g, "W_OGR_ROSL", true_color=tc(dk(g, .6)))
            if code in ("KR1", "KR2"):
                for k in range(int(26 * w)):
                    t = math.radians(rnd.uniform(5, 175))
                    r = rnd.uniform(.55, .96)
                    uu, zz = u + w / 2 * r * math.cos(t), z + hh * (.46 + .54 * r * math.sin(t))
                    if code == "KR1":
                        self.poly([(uu - .06, zz - .06), (uu + .06, zz - .06), (uu + .01, zz + .13), (uu - .01, zz + .13)], (246, 248, 224), "W_OGR_FAKT", true_color=tc((180, 190, 140)))
                    else:
                        self.disc(uu, zz, .085, (250, 250, 244))
                        self.msp.add_circle(self.p(uu, zz), .085 * self.k * self.S, dxfattribs={"layer": "W_OGR_FAKT", "true_color": tc((190, 196, 176))})
            elif code == "O1":
                for k in range(14):
                    t = math.radians(rnd.uniform(5, 175))
                    self.disc(u + w / 2 * .8 * math.cos(t), z + hh * (.46 + .48 * math.sin(t)), .03, (84, 96, 150))
        elif code in ("K3", "K4"):
            pts = [(u + w / 2 * math.cos(t) * (1 + .05 * math.sin(11 * t)), z + h * math.sin(t) ** .8) for t in [i * math.pi / 22 for i in range(23)]]
            self.poly(pts, rgb, "W_OGR_ROSL", true_color=tc(dk(rgb, .6)))
            for k in range(int(40 * w)):
                t = math.radians(rnd.uniform(8, 172))
                r = rnd.uniform(.4, .98)
                q = (u + w / 2 * r * math.cos(t), z + h * r * math.sin(t))
                self.line(q, (q[0] + .02 * math.cos(t), q[1] + .07), "W_OGR_FAKT", true_color=tc((130, 162, 118)))
        elif code == "O3":                                      # truskawka: trójlistki na ogonkach, owoce przy krawędzi
            for k in range(9):
                a = (k + .5) / 9 * 2 - 1
                e = (u + a * w * .48, z + h * (1 - .45 * abs(a)))
                self.line((u + a * .02, z), e, "W_OGR_ROSL", true_color=tc((110, 140, 70)))
                for dx, dz in ((-.028, 0), (.028, 0), (0, .03)):
                    self.disc(e[0] + dx, e[1] + dz, .024, (92, 140, 66))
            for a in (-.42, .3):
                self.disc(u + a * w, z + .02, .02, (206, 40, 40))
        else:                                                   # trawy, byliny, zioła
            n = {"T2": 30, "T5": 16, "T6": 18, "T7": 24}.get(code, 14)
            c = dk(rgb, .82) if not win else (190, 168, 120)
            for k in range(n):
                a = (k + .5) / n * 2 - 1
                hh = h * (.95 if code == "T2" else 1.0) * rnd.uniform(.75, 1.0)
                e = u + a * w / 2
                q = [(u + a * .05 * w, z), (u + a * .30 * w, z + hh * .62), (e, z + hh * (1 - .42 * abs(a)))]
                self.poly(q, None, "W_OGR_ROSL", close=False, true_color=tc(c), lineweight=18 if code == "T2" else 13)
                if code == "T2" and k % 3 == 1:
                    q = (u + a * .30 * w, z + h * rnd.uniform(.92, 1.06))
                    self.line((u + a * .05 * w, z), q, "W_OGR_FAKT", true_color=tc((170, 150, 110)))
                    for j in (-1, 0, 1):
                        self.line((q[0], q[1] - .12), (q[0] + j * .035, q[1] + .05), "W_OGR_ROSL", true_color=tc((214, 190, 170)), lineweight=25)
                if code in ("B1", "B2", "L1") and not win and k % 2 == 0:
                    self.line((e * .6 + u * .4, z + hh * .55), (e * .7 + u * .3, z + hh * 1.0), "W_OGR_ROSL", lineweight=40, true_color=tc(rgb))


def sheet(num, title, sub, S, win, px0, py0, scale_txt):
    """Nowy arkusz A2 poziomo; lewy górny róg okna `win` [mm działki] w punkcie (px0, py0) papieru."""
    PL.SEGS.clear()
    X0, Y0 = win.bounds[0] - px0 * S, win.bounds[3] - py0 * S
    doc = L.new_doc()
    PL.setup(doc)
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (X0, Y0), num, title, sub, scale_txt=scale_txt)
    PL.MODE[0] = "full"
    PL.S = S
    return doc, msp, sh


def placer(msp, sh, x0, y0, x1, y1, cell=600.0):
    from e6_wej import reg_segments
    P = L.Placer(bounds=(*sh.m(x0, y0), *sh.m(x1, y1)), cell=cell)
    reg_segments(P, msp)
    return P


def edging(sh, msp, px, py, den=10):
    """Detal brzegu rabaty: obrzeże stalowe 3 mm w poziomie trawnika."""
    s = Sec(sh, msp, px, py, den)
    s.rect(-.45, -.42, .45, 0, (226, 212, 172), None)
    s.rect(-.45, -.15, 0, 0, (150, 122, 94), None)
    s.rect(0, -.30, .45, -.03, (150, 122, 94), None)
    s.rect(0, -.08, .45, -.03, (92, 72, 56), None)
    s.rect(-.0015, -.15, .0045, .0, (50, 52, 56), "W-OGR-MALA")
    s.rect(.0, -.34, .012, -.02, (50, 52, 56), "W_OGR_FAKT")
    for i in range(22):
        u = -.44 + i * .02
        s.line((u, 0), (u + .006, .035), "W_OGR_ROSL", true_color=tc((90, 150, 60)))
    s.poly([(-.45, 0), (0, 0)], None, "W-OGR-NAW", close=False, lineweight=35)
    s.poly([(0, -.03), (.45, -.03)], None, "W-OGR-NAW", close=False, lineweight=35)
    s.txt("trawnik", -.24, .05, 1.5)
    s.txt("rabata", .25, .05, 1.5)
    return s
