# -*- coding: utf-8 -*-
"""Silnik rysunków: model 1:1 w mm (osie budynku), arkusz w przestrzeni papieru z rzutniami w skali, prawdziwe wymiary (DIMENSION),
bloki z atrybutami, warstwy i pisma ze szablony/standard.yaml. DXF (ezdxf) → CADCraft → DWG + PDF."""
import math
from functools import lru_cache

import ezdxf
import yaml
from ezdxf.enums import TextEntityAlignment as TA
from PIL import ImageFont
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

from . import sciezki as S

STD = yaml.safe_load((S.SZABL / "standard.yaml").read_text(encoding="utf-8"))
AL = {"L": TA.LEFT, "C": TA.CENTER, "R": TA.RIGHT, "ML": TA.MIDDLE_LEFT, "MC": TA.MIDDLE_CENTER, "MR": TA.MIDDLE_RIGHT, "TL": TA.TOP_LEFT, "TC": TA.TOP_CENTER, "TR": TA.TOP_RIGHT,
      "BL": TA.BOTTOM_LEFT, "BC": TA.BOTTOM_CENTER, "BR": TA.BOTTOM_RIGHT}


@lru_cache(None)
def _font(gr):
    return ImageFont.truetype("arialbd.ttf" if gr else "arial.ttf", 1000)


@lru_cache(None)
def szer(t, h, gr=False):
    """Szerokość napisu [jednostki h]; h — wysokość wersalika (Arial: 0,716 em)."""
    return _font(gr).getlength(t) / 1000 / 0.716 * h


def zawin(t, h, w, gr=False):
    out, cur = [], ""
    for s in str(t).split():
        p = (cur + " " + s).strip()
        if szer(p, h, gr) > w and cur:
            out.append(cur)
            cur = s
        else:
            cur = p
    return out + [cur] if cur else out or [""]


def num(v, j="cm"):
    """Liczba na rysunku: cm z przecinkiem (bez zbędnego zera) lub mm."""
    if j == "mm":
        return f"{v:.0f}"
    s = f"{v / 10:.1f}"
    return (s[:-2] if s.endswith(".0") else s).replace(".", ",")


def rzedna(z):
    return ("±0,00" if abs(z) < 0.5 else f"{z / 1000:+.2f}").replace(".", ",").replace("-", "−")


class Rys:
    """Dokument jednego arkusza. Współrzędne modelu: mm w osiach budynku (dodatkowe widoki odsunięte w wolne miejsce modelu)."""

    def __init__(self, format, nr, tytul, podtytul, branza, skala_txt, model, stadium="PILOTAŻ"):
        self.d = ezdxf.new("R2018", setup=False)
        self.fmt, (self.W, self.Hp) = format, STD["arkusze"][format]
        self.nr, self.tytul, self.model = nr, tytul, model
        h = self.d.header
        h["$INSUNITS"], h["$MEASUREMENT"], h["$LWDISPLAY"], h["$LTSCALE"], h["$PSLTSCALE"] = 4, 1, 1, 1, 1
        for n, w in STD["linie"].items():
            self.d.linetypes.add(n, pattern=w, description=n)
        for n, (c, lw, lt, op) in STD["warstwy"].items():
            x = self.d.layers.add(n, color=c, lineweight=lw, linetype=lt if lt != "CONTINUOUS" else "Continuous")
            x.description = op
        self.d.layers.get("X-RZUTNIA").dxf.plot = 0
        self.d.styles.add("OPIS", font=STD["pismo"]["zwykle"])
        self.d.styles.add("OPIS-B", font=STD["pismo"]["grube"])
        for s in STD["skale"]:
            for j in ("cm", "mm"):
                self._dimstyle(s, j)
        self.m = self.d.modelspace()
        self.p = self.d.layouts.new(nr)
        self.d.layouts.delete("Layout1")
        self.p.page_setup(size=(self.W, self.Hp), margins=(0, 0, 0, 0), units="mm")
        self.zajete = []                                                  # prostokąty napisów w modelu (unikanie kolizji)
        self._ramka(nr, tytul, podtytul, branza, skala_txt, stadium)

    # ------------------------------------------------------------ style
    def _dimstyle(self, s, j):
        d = self.d.dimstyles.new(f"{'ARCH' if j == 'cm' else 'WARSZTAT'}-{s}")
        for k, v in dict(dimtxsty="OPIS", dimtxt=STD["pismo"]["wys_wymiar"], dimscale=s, dimasz=0, dimtsz=1.0, dimexe=1.2, dimexo=1.5, dimgap=0.7, dimlfac=0.1 if j == "cm" else 1.0, dimdec=1 if j == "cm" else 0,
                         dimdsep=ord(","), dimtad=1, dimzin=8, dimlwd=13, dimlwe=9, dimtih=0, dimtoh=0, dimclrd=7, dimclre=8, dimclrt=7, dimtmove=2, dimtofl=1, dimatfit=1, dimdle=1.0,
                         dimrnd=0.1 if j == "cm" else 1).items():
            d.dxf.set(k, v)

    # ------------------------------------------------------------ ramka i tabelka (papier)
    def _ramka(self, nr, tytul, podtytul, branza, skala, stadium):
        p, W, H = self.p, self.W, self.Hp
        R = {"layer": "X-RAMKA"}
        p.add_lwpolyline([(0, 0), (W, 0), (W, H), (0, H)], close=True, dxfattribs={"layer": "X-RAMKA", "lineweight": 13})
        p.add_lwpolyline([(20, 10), (W - 10, 10), (W - 10, H - 10), (20, H - 10)], close=True, dxfattribs={**R, "lineweight": 70})
        for a, b in (((W / 2, 0), (W / 2, 10)), ((W / 2, H - 10), (W / 2, H)), ((0, H / 2), (20, H / 2)), ((W - 10, H / 2), (W, H / 2))):     # znaki centrujące PN-EN ISO 5457
            p.add_line(a, b, dxfattribs={**R, "lineweight": 35})
        b = self.d.blocks.new("TABELKA")
        ln = lambda x0, y0, x1, y1, w=18: b.add_line((x0, y0), (x1, y1), dxfattribs={"layer": "X-RAMKA", "lineweight": w})
        b.add_lwpolyline([(0, 0), (180, 0), (180, 56), (0, 56)], close=True, dxfattribs={"layer": "X-RAMKA", "lineweight": 50})
        for y in (46, 36, 28, 12):
            ln(0, y, 180, y)
        for x in (90,):
            ln(x, 28, x, 46)
        for x in (44, 74, 104, 134):
            ln(x, 0, x, 12)
        op = lambda t, x, y: b.add_text(t, height=1.8, dxfattribs={"layer": "X-OPISY", "style": "OPIS"}).set_placement((x, y))
        for t, x, y in (("Inwestor", 2, 53), ("Obiekt, adres", 92, 53), ("Branża", 2, 43), ("Stadium", 92, 43), ("Projektant, nr upr., podpis:", 2, 33), ("Sprawdzający, nr upr., podpis:", 92, 33),
                        ("Tytuł rysunku", 2, 25), ("Nr rysunku", 2, 9), ("Rewizja", 46, 9), ("Skala", 76, 9), ("Data", 106, 9), ("Format", 136, 9)):
            op(t, x, y)
        ln(90, 46, 90, 56)
        pr = self.model.pr["projekt"]
        pola = dict(INWESTOR=(pr["inwestor"], 2, 48, 2.5), OBIEKT=(pr["nazwa"], 92, 49.6, 2.2), ADRES=(pr["adres"], 92, 46.9, 1.8), BRANZA=(branza, 2, 38.2, 2.2), STADIUM=(stadium if "—" in stadium else stadium + " — strefa dzienna, nie do realizacji", 92, 38.2, 2.2),
                    TYTUL=(tytul, 2, 16, 4.0), NR=(nr, 2, 2.4, 4.2), REW=(pr["rewizja"], 46, 2.6, 3.5), SKALA=(skala, 76, 2.8, 3.0), DATA=(pr["data"], 106, 2.8, 3.0), FORMAT=(self.fmt, 136, 2.8, 3.0))
        for k, (t, x, y, h) in pola.items():
            while szer(t, h, k in ("TYTUL", "NR", "INWESTOR")) > (176 if k == "TYTUL" else 86 if y > 12 else 60) and h > 1.8:
                h -= .1
            b.add_attdef(k, (x, y), dxfattribs={"height": h, "layer": "X-OPISY", "style": "OPIS-B" if k in ("TYTUL", "NR", "INWESTOR", "OBIEKT") else "OPIS"})
        t = p.add_blockref("TABELKA", (W - 190, 10), dxfattribs={"layer": "X-RAMKA"})
        t.add_auto_attribs({k: v[0] for k, v in pola.items()})
        self.pt(f"{nr}  {tytul}", 26, H - 20, 5.0, "L", gr=True)
        self.pt(podtytul, 26, H - 26, 2.5)

    # ------------------------------------------------------------ papier
    def pt(self, t, x, y, h=2.0, al="L", gr=False, warstwa="X-OPISY", kolor=None):
        e = self.p.add_text(t, height=h, dxfattribs={"layer": warstwa, "style": "OPIS-B" if gr else "OPIS"})
        e.set_placement((x, y), align=AL[al])
        if kolor:
            e.dxf.color = kolor
        return e

    def pakapit(self, t, x, y, w, h=2.0, gr=False, inter=1.5):
        for ln in zawin(t, h, w, gr):
            self.pt(ln, x, y - h, h, gr=gr)
            y -= h * inter
        return y

    def tabela(self, x, y, kol, wiersze, h=1.8, pad=0.8, tytul=None):
        """Tabela z zawijaniem; kol = [(nagłówek, szerokość)…]; zwraca y dolnej krawędzi."""
        if tytul:
            self.pt(tytul, x, y - 3, 2.5, gr=True)
            y -= 6
        W = sum(k[1] for k in kol)
        L = lambda a, b, w=13: self.p.add_line(a, b, dxfattribs={"layer": "X-TABELA", "lineweight": w})
        y0 = y
        L((x, y), (x + W, y), 25)
        for i, r in enumerate([[k[0] for k in kol]] + [list(map(str, r)) for r in wiersze]):
            ln = [zawin(c, h, k[1] - 2 * pad, i == 0) for c, k in zip(r, kol)]
            hh = max(len(q) for q in ln) * h * 1.45 + 2 * pad - h * .45
            xx = x
            for q, k in zip(ln, kol):
                yy = y - pad
                for s in q:
                    self.pt(s, xx + pad, yy - h, h, gr=i == 0, warstwa="X-TABELA")
                    yy -= h * 1.45
                xx += k[1]
            y -= hh
            L((x, y), (x + W, y), 25 if i == 0 else 13)
        xx = x
        for k in [(0, 0)] + kol:
            xx += k[1]
            L((xx, y0), (xx, y), 25 if xx in (x, x + W) else 13)
        return y

    def rzutnia(self, x, y, w, h, srodek, skala):
        """Rzutnia w papierze: lewy dolny narożnik (x, y), wymiary w × h mm; srodek — punkt modelu w środku rzutni."""
        v = self.p.add_viewport(center=(x + w / 2, y + h / 2), size=(w, h), view_center_point=srodek, view_height=h * skala, status=2)
        v.dxf.layer = "X-RZUTNIA"
        self.rz = getattr(self, "rz", []) + [(x, y, w, h, srodek, skala)]
        return v

    def polnoc(self, x, y, r=7):
        p = self.p
        p.add_circle((x, y), r, dxfattribs={"layer": "X-OPISY"})
        h = p.add_hatch(color=7, dxfattribs={"layer": "X-OPISY"})
        h.set_solid_fill()
        h.paths.add_polyline_path([(x, y + r), (x - r * .35, y - r * .7), (x, y - r * .35)], is_closed=True)
        p.add_lwpolyline([(x, y + r), (x - r * .35, y - r * .7), (x, y - r * .35), (x + r * .35, y - r * .7)], close=True, dxfattribs={"layer": "X-OPISY"})
        self.pt("N", x, y + r + 1.5, 3, "C", gr=True)

    def podzialka(self, x, y, skala, dl_m=4):
        s = 1000 / skala
        for i in range(dl_m * 2):
            a = x + i * s / 2
            self.p.add_lwpolyline([(a, y), (a + s / 2, y), (a + s / 2, y + 1.5), (a, y + 1.5)], close=True, dxfattribs={"layer": "X-OPISY"})
            if i % 2 == 0:
                h = self.p.add_hatch(color=7, dxfattribs={"layer": "X-OPISY"})
                h.set_solid_fill()
                h.paths.add_polyline_path([(a, y), (a + s / 2, y), (a + s / 2, y + 1.5), (a, y + 1.5)], is_closed=True)
        for i in range(dl_m + 1):
            self.pt(f"{i}", x + i * s, y + 2.5, 1.8, "C")
        self.pt("m", x + dl_m * s + 3, y + 2.5, 1.8)

    # ------------------------------------------------------------ model: geometria
    def linia(self, a, b, w, **k):
        return self.m.add_line(a, b, dxfattribs={"layer": w, **k})

    def lam(self, pts, w, zam=False, **k):
        return self.m.add_lwpolyline([(p[0], p[1]) for p in pts], close=zam, dxfattribs={"layer": w, **k})

    def wielokat(self, g, w, **k):
        for q in _wiel(g):
            for r in [q.exterior, *q.interiors]:
                self.lam(list(r.coords)[:-1], w, True, **k)

    def linie(self, g, w, cel=None, **k):
        for q in (g.geoms if hasattr(g, "geoms") else [g]):
            if q.geom_type in ("LineString", "LinearRing") and q.length > .5:
                (cel if cel is not None else self.m).add_lwpolyline(list(q.coords), dxfattribs={"layer": w, **k})
            elif q.geom_type.startswith("Multi") or q.geom_type == "GeometryCollection":
                self.linie(q, w, cel, **k)

    def wypelnij(self, g, rgb=None, w="W-WYPELNIENIE", desen=None, skala=1.0, kat=0, cel=None, kolor=None, min_pole=5):
        cel = cel if cel is not None else self.m
        for q in _wiel(g):
            if q.area < min_pole:
                continue
            h = cel.add_hatch(dxfattribs={"layer": w})
            if desen:
                h.set_pattern_fill(desen, scale=skala, angle=kat, color=kolor or 256)
            else:
                h.set_solid_fill(rgb=tuple(rgb))
            h.paths.add_polyline_path(list(q.exterior.coords)[:-1], is_closed=True, flags=1)
            for r in q.interiors:
                h.paths.add_polyline_path(list(r.coords)[:-1], is_closed=True, flags=16)

    def kreskuj(self, g, mat, skala):
        """Kreskowanie materiału w przekroju — odstępy w mm papieru."""
        s = skala
        if mat == "EPS":
            for q in _wiel(g):                                              # EPS: krzyżowe pod 45°
                self.wypelnij(q, desen="ANSI37", skala=.55 * s, w="A-SCIANA-KRESK")
        elif mat == "WELNA":
            self.wypelnij(g, desen="ANSI37", skala=.4 * s, kat=45, w="A-SCIANA-KRESK")
        elif mat == "ZELBET":
            self.wypelnij(g, desen="ANSI31", skala=.5 * s, w="A-SCIANA-KRESK")
            self.wypelnij(g, desen="ANSI32", skala=1.2 * s, w="A-SCIANA-KRESK")
        elif mat in ("PLYTA",):
            self.wypelnij(g, desen="ANSI31", skala=.18 * s, w="A-SCIANA-KRESK")
        else:
            self.wypelnij(g, desen="ANSI31", skala=.55 * s, w="A-SCIANA-KRESK")

    # ------------------------------------------------------------ model: napisy
    def tekst(self, t, p, h, skala, al="MC", w="X-OPISY", gr=False, rot=0, kolor=None, tlo=False, rejestruj=True):
        """Napis w modelu: h w mm papieru."""
        H = h * skala
        if tlo:
            self.wypelnij(self._pole(t, p, H, al, gr, rot).buffer(.5 * skala, join_style="mitre"), (255, 255, 255), w="W-WYPELNIENIE")
        e = self.m.add_text(t, height=H, rotation=rot, dxfattribs={"layer": w, "style": "OPIS-B" if gr else "OPIS"})
        e.set_placement(p, align=AL[al])
        if kolor:
            e.dxf.color = kolor
        if rejestruj:
            self.zajete.append(self._pole(t, p, H, al, gr, rot))
        return e

    @staticmethod
    def _pole(t, p, H, al, gr=False, rot=0):
        w = szer(t, H, gr)
        hx = {"L": 0, "C": -.5, "R": -1}[al[-1]]
        vy = {"M": -.5, "T": -1, "B": 0}.get(al[0] if len(al) == 2 else "x", 0)
        b = box(p[0] + hx * w, p[1] + vy * H, p[0] + (hx + 1) * w, p[1] + (vy + 1) * H)
        if len(al) == 1 or al[0] == "B":
            b = box(b.bounds[0], b.bounds[1] - .22 * H, b.bounds[2], b.bounds[3])
        return affinity.rotate(b, rot, origin=tuple(p)) if rot else b

    def opis(self, linie, p, skala, h=1.8, w="X-OPISY", promien=4.0, przeszkody=None, gr1=True, ramka=False, kolor=None, kier=None, tlo=True, maxr=40, pole=None):
        """Opis z odnośnikiem rozmieszczany automatycznie: szuka najbliższego wolnego miejsca wokół punktu p (bez nakładania na napisy i przeszkody)."""
        linie = [linie] if isinstance(linie, str) else linie
        H = h * skala
        ww = max(szer(t, H, gr1 and i == 0) for i, t in enumerate(linie))
        hh = len(linie) * H * 1.4 - .4 * H
        tree = STRtree(self.zajete) if self.zajete else None
        prz = przeszkody
        r = promien * skala
        naj = None
        while r < maxr * skala:
            for k in (kier or range(0, 360, 15)):
                a = math.radians(k)
                cx, cy = p[0] + math.cos(a) * (r + ww / 2 * abs(math.cos(a))), p[1] + math.sin(a) * (r + hh / 2 * abs(math.sin(a)))
                b = box(cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2).buffer(.55 * skala, join_style="mitre")
                if tree is not None and any(self.zajete[i].intersects(b) for i in tree.query(b)):
                    continue
                if pole is not None and not pole.contains(b.centroid):
                    continue
                if prz is not None and prz.intersects(b):
                    if naj is None:
                        naj = (cx, cy, b)
                    continue
                naj = (cx, cy, b)
                r = None
                break
            if r is None:
                break
            r += 1.5 * skala
        if naj is None:
            naj = (p[0] + promien * skala + ww / 2, p[1], box(0, 0, 1, 1))
        cx, cy, b = naj
        if tlo:
            self.wypelnij(b, (255, 255, 255))
        y = cy + hh / 2 - H
        for i, t in enumerate(linie):
            self.tekst(t, (cx - ww / 2, y), h, skala, "L", w, gr=gr1 and i == 0, kolor=kolor, rejestruj=False)
            y -= 1.4 * H
        self.zajete.append(b)
        q = LineString([p, (cx, cy)]).intersection(b.boundary)
        if not q.is_empty and math.dist(p, (cx, cy)) > (promien * skala + max(ww, hh) / 2) * 1.02:
            k = q if q.geom_type == "Point" else q.geoms[0]
            if math.dist(p, (k.x, k.y)) > 2.2 * skala:
                e = self.linia(p, (k.x, k.y), w, lineweight=9)
                if kolor:
                    e.dxf.color = kolor
        return cx, cy

    def odnosnik(self, p, q, t, skala, h=1.8, w="X-OPISY"):
        """Odnośnik z kropką w punkcie p, półką i napisem w q (napis w stronę od p)."""
        s = 1 if q[0] >= p[0] else -1
        self.wypelnij(Polygon([(p[0] + .45 * skala * math.cos(a / 6 * math.pi), p[1] + .45 * skala * math.sin(a / 6 * math.pi)) for a in range(12)]), (0, 0, 0), w=w)
        self.linia(p, (q[0] - s * 3 * skala, q[1]), w, lineweight=9)
        self.linia((q[0] - s * 3 * skala, q[1]), (q[0] - s * .6 * skala, q[1]), w, lineweight=9)
        self.tekst(t, q, h, skala, "ML" if s > 0 else "MR", w)

    def numer(self, t, p, skala, r=2.6, h=2.2, w="W-NUMER", tlo=True):
        if tlo:
            self.wypelnij(Polygon([(p[0] + r * skala * math.cos(a / 16 * math.pi), p[1] + r * skala * math.sin(a / 16 * math.pi)) for a in range(32)]), (255, 255, 255))
        self.m.add_circle(p, r * skala, dxfattribs={"layer": w})
        self.tekst(t, p, h, skala, "MC", w, gr=True)
        self.zajete.append(box(p[0] - r * skala, p[1] - r * skala, p[0] + r * skala, p[1] + r * skala))

    # ------------------------------------------------------------ wymiary
    def wymiary(self, war, baza, skala, kier="x", odn=None, j="cm", strona=1, minseg=2.0):
        """Łańcuch wymiarowy (encje DIMENSION). war — położenia wzdłuż osi, baza — położenie linii wymiarowej, odn — skąd linie pomocnicze."""
        v = sorted(set(round(x, 1) for x in war))
        q = [v[0]]
        for x in v[1:]:
            if x - q[-1] >= minseg:
                q.append(x)
        st = f"{'ARCH' if j == 'cm' else 'WARSZTAT'}-{skala}"
        odn = baza if odn is None else odn
        H = STD["pismo"]["wys_wymiar"] * skala
        gora = False
        for a, b in zip(q[:-1], q[1:]):
            t = num(b - a, j)
            w = szer(t, H)
            kw = {}
            if w > (b - a) - .6 * skala:                                    # krótki odcinek: liczba nad łańcuchem, naprzemiennie w dwóch rzędach
                c = (a + b) / 2
                dy = (H * 1.9 if not gora else H * 3.2) * strona + (0 if strona > 0 else -H * .0)
                kw["location"] = (c, baza + dy) if kier == "x" else (baza - dy, c)
                gora = not gora
            else:
                gora = False
            if kier == "x":
                d = self.m.add_linear_dim(base=(a, baza), p1=(a, odn), p2=(b, odn), dimstyle=st, dxfattribs={"layer": "X-WYMIARY"}, **kw)
            else:
                d = self.m.add_linear_dim(base=(baza, a), p1=(odn, a), p2=(odn, b), angle=90, dimstyle=st, dxfattribs={"layer": "X-WYMIARY"}, **kw)
            d.render()
            c = (a + b) / 2
            if kw:
                px = kw["location"]
            else:
                px = (c, baza + H * .85) if kier == "x" else (baza - H * .85, c)
            self.zajete.append(box(px[0] - w / 2, px[1] - H * .6, px[0] + w / 2, px[1] + H * .6) if kier == "x" else box(px[0] - H * .6, px[1] - w / 2, px[0] + H * .6, px[1] + w / 2))
        return q

    def rzedne(self, x, poz, skala, strona=1):
        for z, t in poz:
            s = 1.6 * skala
            self.lam([(x, z), (x + s * .8, z + s), (x - s * .8, z + s)], "X-WYMIARY", True)
            self.linia((x - 2 * s, z), (x + 2.2 * s, z), "X-WYMIARY")
            self.tekst(t, (x + s * 1.2 * strona, z + s * .35), 1.8, skala, "L" if strona > 0 else "R", "X-WYMIARY")

    # ------------------------------------------------------------ znaki
    def znak_widoku(self, t, p, kat, skala, r=3.6):
        a = math.radians(kat)
        R = r * skala
        self.m.add_circle(p, R, dxfattribs={"layer": "X-PRZEKROJ", "linetype": "Continuous", "lineweight": 25})
        tip = (p[0] + math.cos(a) * R * 1.75, p[1] + math.sin(a) * R * 1.75)
        b = [(p[0] + math.cos(a + s) * R, p[1] + math.sin(a + s) * R) for s in (.75, -.75)]
        h = self.m.add_hatch(color=7, dxfattribs={"layer": "X-PRZEKROJ"})
        h.set_solid_fill()
        h.paths.add_polyline_path([b[0], tip, b[1]], is_closed=True)
        self.wypelnij(Polygon([(p[0] + R * .97 * math.cos(q / 16 * math.pi), p[1] + R * .97 * math.sin(q / 16 * math.pi)) for q in range(32)]), (255, 255, 255))
        self.tekst(t, p, 2.6, skala, "MC", "X-PRZEKROJ", gr=True)

    def znak_przekroju(self, t, a, b, kat, skala):
        """Linia przekroju a→b: grube odcinki na końcach, strzałki w kierunku patrzenia kat, litery."""
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        k = (math.cos(math.radians(kat)), math.sin(math.radians(kat)))
        for p, s in ((a, 1), (b, -1)):
            q = (p[0] + u[0] * s * 8 * skala, p[1] + u[1] * s * 8 * skala)
            self.linia(p, q, "X-PRZEKROJ", lineweight=70, linetype="Continuous")
            e = (p[0] + k[0] * 6 * skala, p[1] + k[1] * 6 * skala)
            self.linia(p, e, "X-PRZEKROJ", linetype="Continuous", lineweight=25)
            h = self.m.add_hatch(color=7, dxfattribs={"layer": "X-PRZEKROJ"})
            h.set_solid_fill()
            n = (-k[1], k[0])
            h.paths.add_polyline_path([e, (e[0] - k[0] * 2.5 * skala + n[0] * .9 * skala, e[1] - k[1] * 2.5 * skala + n[1] * .9 * skala), (e[0] - k[0] * 2.5 * skala - n[0] * .9 * skala, e[1] - k[1] * 2.5 * skala - n[1] * .9 * skala)], is_closed=True)
            self.tekst(t, (p[0] - u[0] * s * 3.2 * skala + k[0] * 3 * skala, p[1] - u[1] * s * 3.2 * skala + k[1] * 3 * skala), 3.5, skala, "MC", "X-PRZEKROJ", gr=True)
        self.linia(a, b, "X-PRZEKROJ", lineweight=13)

    def obraz(self, plik, x, y, w, h):
        """Obraz rastrowy w papierze (lewy dolny róg x, y; wymiary w mm); ścieżka względna wobec DXF i DWG nie jest gwarantowana — PDF składa `pdf_obraz.py`."""
        from PIL import Image
        im = Image.open(plik)
        d = self.d.add_image_def(filename=str(plik), size_in_pixel=im.size)
        e = self.p.add_image(d, insert=(x, y), size_in_units=(w, h), dxfattribs={"layer": "X-OBRAZ"})
        self.obrazy = getattr(self, "obrazy", []) + [(str(plik), x, y, w, h)]
        return e

    def zapisz(self):
        S.katalogi()
        f = S.WYJ["dxf"] / f"{self.nr}.dxf"
        self.d.saveas(f)
        return f


def _wiel(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    return [q for q in getattr(g, "geoms", []) if isinstance(q, Polygon)] + [z for q in getattr(g, "geoms", []) if isinstance(q, MultiPolygon) for z in q.geoms]
