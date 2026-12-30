# -*- coding: utf-8 -*-
"""Model strefy z danych nadrzędnych: lista elementów z bryłami w osiach budynku. Używany przez rysunki, IFC, wizualizacje, zestawienia i kontrole."""
import math
import os
from functools import cached_property

import numpy as np
import yaml
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from . import obiekty, sciezki as S, zabudowa
from .ksztalt import Obiekt, pudlo, rotm, rura, walec, wyciag


def _y(p):
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def scal(cel, nak):
    """Nakłada wariant na dane: słowniki rekurencyjnie (null usuwa klucz), listy obiektów z id przez usun / zmien / dodaj."""
    for k, v in nak.items():
        if v is None:
            cel.pop(k, None)
        elif isinstance(cel.get(k), list) and isinstance(v, dict):
            cel[k] = scal_liste(cel[k], v)
        elif isinstance(v, dict) and isinstance(cel.get(k), dict):
            scal(cel[k], v)
        else:
            cel[k] = v
    return cel


def scal_liste(l, v):
    l = [x for x in l if x["id"] not in v.get("usun", [])]
    for i, z in v.get("zmien", {}).items():
        next(x for x in l if x["id"] == i).update(z)                        # brak obiektu = błąd wariantu
    return l + v.get("dodaj", [])


class Element:
    """Element modelu: id, grupa (architektura/stolarka/zabudowa/wyposazenie/instalacja/oswietlenie/tlo), klasa IFC, części w osiach budynku."""

    def __init__(self, id, grupa, nazwa, czesci, ifc, pom="", typ="", nr="", meta=None, rot=0, xyz=(0, 0, 0)):
        self.id, self.grupa, self.nazwa, self.ifc, self.pom, self.typ, self.nr = id, grupa, nazwa, ifc, pom, typ, nr
        self.ob, self.meta, self.rot, self.xyz = Obiekt(czesci), meta or {}, rot, tuple(xyz)

    @property
    def czesci(self):
        return self.ob.czesci

    def bbox(self):
        return self.ob.bbox()


def swiat(czesci, xyz, rot):
    M = rotm("z", rot)
    return [c.T(M).T(None, xyz) for c in czesci]


def strefa(b, xyz, rot):
    """Strefa użytkowa/serwisowa [x0, y0, z0, x1, y1, z1] → (wielokąt w rzucie, z0, z1) w osiach budynku."""
    p = affinity.translate(affinity.rotate(box(b[0], b[1], b[3], b[4]), rot, origin=(0, 0)), xyz[0], xyz[1])
    return p, b[2] + xyz[2], b[5] + xyz[2]


class Model:
    def __init__(self, dane=S.DANE, stan=None, nadpisz=None, wariant=None):
        """wariant — "W1" (dane nadrzędne) albo nazwa nakładki dane/wariant_<nazwa>.yaml; domyślnie zmienna BAG_WARIANT.
        stan — otwarte fronty (zob. zabudowa.Ciag.otworz); nadpisz — funkcja (model) zmieniająca dane wariantu przed zbudowaniem brył."""
        self.stan = stan or {}
        self.pr, self.ar, self.mat = _y(dane / "projekt.yaml"), _y(dane / "architektura.yaml"), _y(dane / "materialy.yaml")
        self.wy, self.zb, self.inst = _y(dane / "wyposazenie.yaml"), _y(dane / "zabudowy.yaml"), _y(dane / "instalacje.yaml")
        self.kat = _y(S.BIBL / "katalog.yaml")
        self.H = self.pr["kondygnacje"]["0"]["wys_swietle"]
        self.tynk = self.ar["warstwy"]["tynk_wewn"]
        self._kesz = {}
        bazowy = self.pr["projekt"].get("wariant_bazowy", "W1")
        self.wariant = wariant or os.environ.get("BAG_WARIANT", bazowy)
        for v in self.wariant.split("+"):                                     # np. "W3+B": kolejne nakładki dane/wariant_<nazwa>.yaml
            f = dane / f"wariant_{v}.yaml"
            if f.exists():
                w = _y(f)
                scal(self.ar, w.get("architektura", {}))
                scal(self.zb, w.get("zabudowy", {}))
                self.wy = scal_liste(self.wy, w.get("wyposazenie", {}))
                scal(self.inst, w.get("instalacje", {}))
                for k_, s_ in w.get("stan", {}).items():                      # nakładka może też ustawić stan zabudowy (np. moduł uniwersalny jako miejsce psa)
                    self.stan = {**self.stan, k_: {**s_, **self.stan.get(k_, {})}}
            elif v != bazowy:
                raise FileNotFoundError(f)
        if nadpisz:
            nadpisz(self)

    # ------------------------------------------------------------ geometria płaska
    @cached_property
    def pom(self):
        return {k: Polygon(v["poly"]).buffer(0) for k, v in self.ar["pomieszczenia"].items()}

    @cached_property
    def strefa_poly(self):
        return unary_union(list(self.pom.values()) + [Polygon(v["poly"]).buffer(0) for v in self.ar["kontekst"].values()]).buffer(20, join_style="mitre").buffer(-20, join_style="mitre")

    def mury(self, z=None, rodz="rdzen"):
        """Suma prostokątów murów; z — poziom cięcia (otwory czynne na tym poziomie wycięte, pozostałe zamurowane)."""
        g = unary_union([box(*r) for s in self.ar["sciany"].values() for r in s[rodz]])
        if z is None:
            return g
        for o in self.ar["otwory"].values():
            if o["z"][0] - o.get("podciecie", 0) <= z < o["z"][1]:
                g = g.difference(self.otwor_pelny(o))                       # otwór czynny na tym poziomie
                continue
            if rodz == "rdzen":
                g = g.union(box(*o["rect"]))
            elif o["strona"] in ("W", "S") and o["typ"] not in ("otwor", "drzwi", "okno_wewn"):
                g = g.union(self.otwor_pelny(o).intersection(self.pas_ocieplenia))
        return g

    def otwor_pelny(self, o):
        x0, y0, x1, y1 = o["rect"]
        return {"W": box(x0 - 250, y0, x1, y1), "S": box(x0, y0 - 260, x1, y1), "N": box(x0, y0, x1, y1 + 120)}[o["strona"]]

    @cached_property
    def pas_ocieplenia(self):
        """Pas izolacji ciągły przez otwory (do nadproży i podokienników)."""
        return unary_union([box(2180, -11920, 2380, -10120), box(3340, -13640, 4340, -13440), box(5820, -13640, 8820, -13440), box(10105, -17760, 12860, -17560)])

    def obrys_scian(self, z=1100):
        """Ściany wykończone na poziomie z: mur + tynk wewn. + ocieplenie + wyprawa."""
        r = self.mury(z).buffer(self.tynk, join_style="mitre")
        o = self.mury(z, "ociep").buffer(self.ar["warstwy"]["tynk_zewn"], join_style="mitre")
        return unary_union([r, o]).difference(unary_union(list(self.pom.values())).buffer(-0.5))

    # ------------------------------------------------------------ elementy
    @cached_property
    def elementy(self):
        e = []
        for f in (self._sciany, self._plyty, self._otwory, self._schody, self._kominek, self._karnisze, self._listwy, self._zabudowy, self._wyposazenie, self._instalacje, self._oswietlenie):
            e += f()
        ids = [x.id for x in e]
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            raise ValueError(f"powtórzone identyfikatory: {dup}")
        return e

    def el(self, id):
        return next(e for e in self.elementy if e.id == id)

    def _sciany(self):
        """Ściany do wizualizacji i widoków: bryła ciągła w pasmach wysokości (IFC buduje ściany osobno — ifc.py)."""
        poz = sorted({0, self.H} | {v for o in self.ar["otwory"].values() for v in (o["z"][0] - o.get("podciecie", 0), o["z"][1]) if 0 < v < self.H})
        out = []
        for a, b in zip(poz[:-1], poz[1:]):
            g = self.obrys_scian((a + b) / 2)
            out.append(wyciag(g, a, b, "Ś1", nazwa=f"ściany {a}–{b}", plan=False))
        return [Element("SCIANY", "architektura", "Ściany strefy dziennej", out, ("IfcWall", "SOLIDWALL"), meta=dict(zbiorczy=True))]

    @cached_property
    def sciany_kawalki(self):
        """Ściany jako osobne, wypukłe bryły (mur × pasmo wysokości) — do widoków i przekrojów, żeby zasłanianie liczyło się poprawnie."""
        poz = sorted({0, self.H} | {v for o in self.ar["otwory"].values() for v in (o["z"][0] - o.get("podciecie", 0), o["z"][1]) if 0 < v < self.H})
        pr = [box(*q).buffer(21, join_style="mitre") for w in self.ar["sciany"].values() for q in w["rdzen"] + w["ociep"]] + [self.otwor_pelny(o).buffer(21, join_style="mitre") for o in self.ar["otwory"].values()]
        out = []
        for a, b in zip(poz[:-1], poz[1:]):
            g = self.obrys_scian((a + b) / 2)
            for q in pr:
                k = g.intersection(q)
                for w in getattr(k, "geoms", [k]):
                    if w.geom_type == "Polygon" and w.area > 500:
                        out.append(wyciag(w, a, b, "Ś1", nazwa="sciana"))
        return out

    def _plyty(self):
        w = self.strefa_poly.buffer(400, join_style="mitre")
        st = self.ar["schody"]["otwor_strop"]
        strop = w.difference(box(*st))
        gr = self.ar["posadzki"]["P2"]["granica_y"]
        sal = self.pom["1.09"]
        p2 = sal.intersection(box(0, -20000, 20000, gr))
        otw = unary_union([box(*o["rect"]).buffer(20) for k, o in self.ar["otwory"].items() if o["z"][0] == 0])
        p1 = unary_union([self.strefa_poly, otw.intersection(box(0, -13440, 20000, 0))]).difference(p2).difference(box(9275, -17600, 13460, gr))
        p2 = unary_union([p2, box(10105, -17480, 12860, -17300)])
        out = [Element("STROP", "architektura", "Strop żelbetowy 20 cm (malowany)", [wyciag(strop, self.H, self.H + 200, "Ś1", plan=False)], ("IfcSlab", "FLOOR")),
               Element("PODLOGA-P1", "architektura", self.mat["P1"]["nazwa"], [wyciag(p1, -20, 0, "P1", plan=False, widok=False)], ("IfcCovering", "FLOORING")),
               Element("PODLOGA-P2", "architektura", self.mat["P2"]["nazwa"], [wyciag(p2, -20, 0, "P2", plan=False, widok=False)], ("IfcCovering", "FLOORING")),
               Element("PLYTA-GRUNT", "architektura", "Wylewka, EPS 20 cm, chudy beton", [wyciag(w, -391, -20, "ZELBET", plan=False, widok=False)], ("IfcSlab", "BASESLAB"))]
        for k, b in self.ar["belki"].items():
            if b["z"][0] < self.H:
                x0, y0, x1, y1 = b["rect"]
                out.append(Element(k, "architektura", b["rodzaj"], [pudlo(x0, x1, y0, y1, b["z"][0], b["z"][1], "Ś1", plan=False)], ("IfcBeam", "BEAM")))
        return out

    def _otwory(self):
        out = []
        for k, o in self.ar["otwory"].items():
            if o["typ"] in ("otwor",):
                continue
            x0, y0, x1, y1 = o["rect"]
            z0, z1 = o["z"]
            if o["typ"] == "drzwi":
                z = o["skrzydlo"]
                h = z["zawias"]
                cz = [pudlo(x0 + 15, x1 - 15, -9914, -9874, 5, z1 - 45, "F1", r=1, nazwa="skrzydło"), pudlo(x0 + 15, x0 + 55, y0 - 15, y1 + 15, 0, z1, "F1", nazwa="ościeżnica"), pudlo(x1 - 55, x1 - 15, y0 - 15, y1 + 15, 0, z1, "F1", nazwa="ościeżnica")]
                out.append(Element(k, "stolarka", "Drzwi 80 × 205 (tło)", cz, ("IfcDoor", "DOOR"), o["pom"], meta=o))
                continue
            pion = o["strona"] == "W"
            a, b = (y0, y1) if pion else (x0, x1)
            f0, f1 = o["rama"]
            zd = z0 + (0 if z0 else 0)
            cz = []

            def bx(u0, u1, zz0, zz1, d0, d1, mat, n, **kw):
                cz.append(pudlo(d0, d1, u0, u1, zz0, zz1, mat, nazwa=n, **kw) if pion else pudlo(u0, u1, d0, d1, zz0, zz1, mat, nazwa=n, **kw))
            u = a + 15
            dl = b - a - 30
            for i, p in enumerate(o["podzial"]):
                w0, w1 = u, u + dl * p
                u = w1
                r = 62 if o["podtyp"] != "FIX" else 70
                for (q0, q1), (zz0, zz1) in (((w0, w0 + r), (zd, z1 - 15)), ((w1 - r, w1), (zd, z1 - 15)), ((w0 + r, w1 - r), (zd, zd + r)), ((w0 + r, w1 - r), (z1 - 15 - r, z1 - 15))):
                    bx(q0, q1, zz0, zz1, f0 + 4 * i, f1 - 4 * i, "WOODEC", "rama", r=2)
                m = (f0 + f1) / 2
                bx(w0 + r - 12, w1 - r + 12, zd + r - 12, z1 - 15 - r + 12, m - 14, m + 14, "SZKLO", "pakiet szybowy", plan=True)
                if o["podtyp"] in ("RU", "HS", "R") or (o["podtyp"] == "FIX + RU" and i == 1):
                    q = w1 - r / 2 - 9 if i == 0 and o.get("zawias") != "E" else w0 + r / 2 - 9      # klamka po stronie przeciwnej do zawiasu
                    d = f1 if not pion else f1
                    zk = 1050 if z0 == 0 else (z0 + z1) / 2
                    bx(q, q + 18, zk - 70, zk + 70, d, d + 40 if o["strona"] != "N" else d - 40, "CZARNY", "klamka", r=4, plan=False)
            out.append(Element(k, "stolarka", f"{o['typ'].replace('_', ' ')} {k} {round((b - a) / 10)} × {round((z1 - z0) / 10)} ({o['podtyp']})", cz,
                               ("IfcDoor", "DOOR") if z0 == 0 else ("IfcWindow", "WINDOW"), o["pom"], meta=o))
        return out

    def _schody(self):
        s = self.ar["schody"]
        x0, y0, x1, y1 = s["rect"]
        n, h, g, t = s["stopnie"], s["wys"], s["gl"], s["plyta"]
        cz = []
        for i in range(n - 1):
            xa, z = x1 - i * g, (i + 1) * h
            cz.append(pudlo(xa - g - 30, xa + 30, y0 - 0, y1, z - 40, z, "DAB_LITY", r=3, nazwa="stopień"))
            cz.append(pudlo(xa - 2, xa + 10, y0 + 20, y1, z - h, z - 40, "BIEL", nazwa="podstopnica", plan=False))
            cz.append(pudlo(xa + 14, xa + 26, y0 + 60, y1 - 60, z - 44, z - 40, "LED", nazwa="LED J2", plan=False, widok=False))
        a = math.hypot(h, g)
        dz = t * a / g                                                      # pionowa grubość płyty biegu
        L = (n - 1) * g
        prof = [(x1, 0), (x1, h - 40)]
        for i in range(n - 1):
            prof += [(x1 - i * g, (i + 1) * h - 40), (x1 - (i + 1) * g, (i + 1) * h - 40)]
        prof += [(x0, (n - 1) * h - dz - 40 + 0), (x1 - (dz + 40) * g / h, 0)]                     # spód płyty równoległy do biegu
        cz.append(wyciag(Polygon(prof).buffer(0), y0 + 20, y1, "F1", "xz", nazwa="bieg żelbetowy w okładzinie", plan=False))
        pg = Polygon(prof).buffer(0)
        kaw = [c for c in cz]
        kaw.pop()
        for i in range(n - 1):
            q = pg.intersection(box(x1 - (i + 1) * g, -10, x1 - i * g, 4000))
            for w in getattr(q, "geoms", [q]):
                if w.geom_type == "Polygon" and w.area > 100:
                    kaw.append(wyciag(w, y0 + 20, y1, "F1", "xz", nazwa="bieg (plaster)"))
        bl, hb = s["balustrada"], s["balustrada"]["wys"]
        yb = y0 + 12
        for i in range(n - 1):
            for q in (g * .25, g * .75):
                xx, z = x1 - i * g - q, (i + 1) * h
                top = (x1 - xx) / g * h + h * .5 + hb
                if z < 2720:
                    cz.append(pudlo(xx - 6, xx + 6, yb - 6, yb + 6, z, min(top, 2790), "CZARNY", nazwa="szczebel", plan=False))
        cz.append(rura([(x1 + 40, yb, h * .5 + hb), (x1 - 2790 / h * g + g * 1.9 + hb / h * g, yb, 2790)], 21, "DAB_LITY", nazwa="pochwyt", plan=False))
        cz.append(pudlo(x1 + 20, x1 + 60, yb - 20, yb + 20, 0, h * .5 + hb, "CZARNY", nazwa="słupek"))
        return [Element("SCHODY", "architektura", f"Schody żelbetowe {n} × {h}/{g}, stopnie dąb, balustrada", cz, ("IfcStair", "STRAIGHT_RUN_STAIR"), "1.10", meta=dict(kolizja=kaw))]

    def _kominek(self):
        k = self.ar["kominek"]
        x0, y0, x1, y1 = k["zabudowa"]
        wx0, wy0, wx1, wy1 = k["wklad"]["rect"]
        z0, z1 = k["wklad"]["z"]
        dx0, dy0, dx1, dy1 = k["drewno"]["rect"]
        p0, p1 = k["polka"]["z"]
        pel = box(x0, y0, x1, y1)
        hx0, hy0, hx1, hy1 = k["schowek"]["rect"]
        q = self.ar["sciany"]["SW20"]["rdzen"][0]
        kx, ky = q[0] - self.tynk, q[1] - self.tynk                          # komin 36 × 50 (z tynkiem) — obudowa dochodzi do niego od frontu i z boku
        kom = box(kx, ky, x1, y1)
        wz, wg = k["wneka"]["z"][1], k["wneka"]["gl"]                        # P-287: wnęka przy posadzce od S i W
        cz = [pudlo(x0, kx, y0, y1, wz, z0, "B1", nazwa="ława z konglomeratu"), pudlo(hx1, x1, y0, ky, wz, z0, "B1", nazwa="ława z konglomeratu"),
              pudlo(x0 + wg, kx, y0 + wg, y1, 0, wz, "B1", nazwa="cokół cofnięty"), pudlo(kx, x1, y0 + wg, ky, 0, wz, "B1", nazwa="cokół cofnięty"),
              pudlo(x0, kx, wy1, y1, z0, z1, "Ś1", nazwa="obudowa — tył"), pudlo(wx1, dx0, y0, wy1, z0, z1, "Ś1", nazwa="obudowa"),
              pudlo(dx0, dx1, dy1, wy1, z0, z1, "Ś1", nazwa="obudowa za drewnem"), pudlo(dx1, x1, y0, ky, z0, z1, "Ś1", nazwa="obudowa"), pudlo(dx1, kx, ky, wy1, z0, z1, "Ś1", nazwa="obudowa"),
              wyciag(pel.difference(kom), z1, self.H, "Ś1", nazwa="obudowa górna", plan=False),
              wyciag(box(x0 - k["polka"]["wysuniecie"], y0 - k["polka"]["wysuniecie"], x1, y1).difference(kom), p0, p1, "B1", nazwa="ława / parapet przypaleniskowy")]
        sx, sx_z = k["schowek"]["rect"], k["schowek"]["z"][0]
        cz.append(pudlo(sx[0] + 2, sx[2] - 2, y0, y0 + 18, sx_z + 4, z0 - 4, "B1", nazwa="schowek — front na klik", plan=False))
        # wkład: szyby S i W, rama, palenisko, drewno
        cz += [pudlo(wx0 + 20, wx1, wy0 + 20, wy1, z0, z0 + 30, "GRAFIT", nazwa="dno wkładu"), pudlo(wx0 + 20, wx1, wy0 + 20, wy1, z1 - 60, z1, "GRAFIT", nazwa="góra wkładu", plan=False),
               pudlo(wx1 - 20, wx1, wy0 + 20, wy1, z0, z1, "GRAFIT", nazwa="ścianka wkładu"), pudlo(wx0 + 20, wx1, wy1 - 20, wy1, z0, z1, "GRAFIT", nazwa="ścianka wkładu")]
        cz += [pudlo(wx0 + 2, wx1 - 2, wy0 + 2, wy0 + 10, z0 + 22, z1 - 22, "SZKLO", nazwa="szyba S"), pudlo(wx0 + 2, wx0 + 10, wy0 + 10, wy1 - 2, z0 + 22, z1 - 22, "SZKLO", nazwa="szyba W")]
        cz += [pudlo(wx0, wx1, wy0, wy0 + 14, a, b, "CZARNY", nazwa="rama") for a, b in ((z0, z0 + 24), (z1 - 24, z1))] + [pudlo(wx0, wx0 + 14, wy0, wy1, a, b, "CZARNY", nazwa="rama") for a, b in ((z0, z0 + 24), (z1 - 24, z1))]
        cx, cy = (wx0 + wx1) / 2, (wy0 + wy1) / 2 + 30
        cz += [rura([(cx - 170, cy - 40 + 50 * i, z0 + 75 + 8 * i), (cx + 170, cy - 10 + 40 * i, z0 + 78 + 6 * i)], 38, "KORA", nazwa="polano", plan=False) for i in (0, 1, 2)]
        rnd = np.random.RandomState(4)
        yy, zz = z0 + 48, []
        for r in range(6):
            for c in range(6):
                R = 40 + rnd.uniform(-4, 4)
                xx = dx0 + 55 + c * 97 + (44 if r % 2 else 0)
                if xx + R < dx1:
                    cz.append(rura([(xx, dy0 + 25 + rnd.uniform(0, 25), z0 + 46 + r * 92), (xx, dy1 - 8, z0 + 46 + r * 92)], R, "KORA", n=10, nazwa="drewno", plan=False))
        return [Element("KOMINEK", "zabudowa", "Kominek narożny 75 × 57 w zabudowie na szerokość ściany WC (v3)", cz, ("IfcFurniture", "USERDEFINED"), "1.10", nr="11", meta=k)]

    def _karnisze(self):
        out = []
        for k, v in self.ar["karnisze"].items():
            x0, y0, x1, y1 = v["rect"]
            z0, z1 = v["z"]
            cz = [pudlo(x0, x1, y1 - 25, y1, z0, z1, "Ś1", nazwa="maskownica D1", plan=True), pudlo(x0 + 30, x1 - 30, y0 + 60, y0 + 80, z1 - 14, z1, "ALU", nazwa="szyna Wave", plan=False, widok=False),
                  pudlo(x0 + 30, x1 - 30, y1 - 45, y1 - 30, z0 + 8, z0 + 16, "LED", nazwa=f"LED {v['led']}", plan=False, widok=False)]
            zs = v["zaslona"]
            od = v.get("maskownica_od")                                      # część zasłony w kieszeni za ścianką: maskownica dopiero od światła okna
            if od:
                cz[0] = pudlo(od, x1, y1 - 25, y1, z0, z1, "Ś1", nazwa="maskownica D1", plan=True)
            zas = self.stan.get(k, {}).get("zasunieta")
            odc = [(zs.get("okno_od", zs["od"]), zs["do"])] if zas else [(zs["od"], zs["od"] + zs["pakiet_l"]), (zs["do"] - zs["pakiet_p"], zs["do"])]
            for a, b in odc:
                if b - a < 10:
                    continue
                t = obiekty.zaslona(b - a, z1 - 30, pakiet=1.5 if zas else 0.62, gl=zs.get("gl", 100))
                cz.append(t.T(None, ((a + b) / 2, y0 + zs.get("os", 72), 12)))
            out.append(Element(k, "wyposazenie", f"Karnisz w maskownicy D1 15 × 15 z zasłoną Wave i LED {v['led']}", cz, ("IfcShadingDevice", "SHUTTER"), v["pom"], nr="12", meta=v))
        return out

    def _listwy(self):
        out = []
        prz = unary_union([box(*r) for r in self._przeszkody_listew()])
        for k, v in self.ar["listwy"].items():
            for p in v["pom"]:
                pas = self.pom[p].difference(self.pom[p].buffer(-v["grub"], join_style="mitre"))
                sc = self.obrys_scian(50).buffer(v["grub"] + 2, join_style="mitre")
                g = pas.intersection(sc).difference(prz)
                g = unary_union([q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 400])
                if not g.is_empty:
                    out.append(Element(f"{k}-{p}", "architektura", f"Listwa {k} h {v['wys']}", [wyciag(g, 0, v["wys"], "Ś1" if k == "L1" else "P1", plan=False)], ("IfcCovering", "SKIRTINGBOARD"), p))
        return out

    def _przeszkody_listew(self):
        r = [[2600, -13200, 3261, -8900], [3261, -9615, 6480, -8900], [4558, -13200, 5558, -12800], self.ar["kominek"]["zabudowa"], [6455, -9620, 9900, -8500]]
        return r + [[o["rect"][0], o["rect"][1] - 40, o["rect"][2], o["rect"][3] + 40] for o in self.ar["otwory"].values() if o["z"][0] == 0]

    @cached_property
    def ciagi(self):
        return zabudowa.zbuduj(self.zb, self.stan)

    def _zabudowy(self):
        out = []
        for k, c in self.ciagi.items():
            d = c.c
            opis = {m["id"]: m for m in d["moduly"]}
            for mid, cz in c.czesci.items():
                m = opis.get(mid, {})
                out.append(Element(mid, "zabudowa", m.get("opis", f"{d['nazwa']} — {cz[0].nazwa}"), swiat(cz, (*d["pocz"], 0), d["rot"]), tuple(m.get("ifc", ("IfcFurniture", "USERDEFINED"))), d["pom"], nr=m.get("nr", ""),
                                   meta=dict(ciag=k, **m), rot=d["rot"], xyz=(*d["pocz"], 0)))
        for k, b in self.zb["blaty"].items():
            g = Polygon(b["poly"])
            if b.get("wnika_w"):
                o = self.ar["otwory"][b["wnika_w"]]
                g = g.union(box(o["rama"][1], o["rect"][1] + 15, 2640, o["rect"][3] - 15))
            for w in b.get("wyciecia", []):
                q = next(i for i in self.wy if i["id"] == w)
                od = self.kat[q["typ"]]["odst"]["wyciecie"]
                r = box(-od[0] / 2, -od[1] / 2, od[0] / 2, od[1] / 2)
                if "ZLEW" in q["typ"]:
                    r = r.buffer(-20).buffer(20)
                g = g.difference(affinity.translate(affinity.rotate(r, q["rot"], origin=(0, 0)), *q["xy"]))
            out.append(Element(k, "zabudowa", b["opis"], [wyciag(g, *b["z"], b["mat"], nazwa="blat")], ("IfcFurniture", "USERDEFINED"), b["pom"], meta=b))
        for k, o in self.zb["okladziny"].items():
            x0, y0, x1, y1 = o["rect"]
            out.append(Element(k, "zabudowa", o["opis"], [pudlo(x0, x1, y0, y1, *o["z"], o["mat"], nazwa="okładzina")], ("IfcCovering", "CLADDING"), o["pom"], meta=o))
        for k, p in self.zb["polki"].items():
            if "poly" in p:
                g = Polygon(p["poly"])
                out.append(Element(k, "zabudowa", p.get("opis", "Półka otwarta narożna L"), [wyciag(g, z, z + p["grub"], p["mat"], nazwa="półka", plan=z == p["z"][-1]) for z in p["z"]], ("IfcFurniture", "SHELF"), p["pom"], nr=p.get("nr", "32"), meta=p))
            else:
                x0, y0, x1, y1 = p["rect"]
                out.append(Element(k, "zabudowa", p.get("opis", "Półki otwarte gł. 30"), [pudlo(x0, x1, y0, y1, z, z + p["grub"], p["mat"], r=1, nazwa="półka", plan=z == p["z"][-1]) for z in p["z"]], ("IfcFurniture", "SHELF"), p["pom"], nr=p.get("nr", "38"), meta=p))
        for i, p in enumerate(self.zb["skrzynki"]):
            x0, y0, x1, y1 = p["rect"]
            out.append(Element(f"SKRZ{i + 1}", "wyposazenie", "Skrzynka pod blatem", [wyciag(box(x0, y0, x1, y1).difference(box(x0 + 12, y0 + 12, x1 - 12, y1 - 12)), *p["z"], "DAB_LITY", plan=False), pudlo(x0, x1, y0, y1, p["z"][0], p["z"][0] + 10, "DAB_LITY", plan=False)],
                               ("IfcFurniture", "USERDEFINED"), p["pom"]))
        return out

    def _wyposazenie(self):
        out = []
        for i in self.wy:
            k = self.kat[i["typ"]]
            st = {q: v for q, v in self.stan.get(i["id"], {}).items() if isinstance(q, str)}      # stan urządzenia, np. {"K-LOD": {"drzwi": 100}}
            cz = [c for c in obiekty.zbuduj(i["typ"], **{**i.get("par", {}), **{q: v for q, v in st.items() if q not in ("xy", "rot")}}).czesci]
            i = {**i, **{q: v for q, v in st.items() if q in ("xy", "rot")}}
            xyz = (*i["xy"], i.get("z", 0))
            if i.get("ruch") and i["ruch"][1] in self.stan.get(i["ruch"][0], {}):      # wkład jedzie razem z szufladą
                r, q = math.radians(i["rot"]), self.stan[i["ruch"][0]][i["ruch"][1]]
                xyz = (xyz[0] + math.sin(r) * q, xyz[1] - math.cos(r) * q, xyz[2])
            out.append(Element(i["id"], "wyposazenie", k["nazwa"], swiat(cz, xyz, i["rot"]), tuple(k["ifc"]), i["pom"], i["typ"], i.get("nr", ""), meta=dict(**i, kat=k), rot=i["rot"], xyz=xyz))
            for a, b in zip(cz, out[-1].czesci):
                if getattr(a, "symbol", False):
                    b.symbol = True
        return out

    def _instalacje(self):
        out = []
        for g in ("punkty", "wentylacja", "wodkan"):
            for p in self.inst[g]:
                k = self.kat[p["typ"]]
                z = p["z"]
                xyz = (*p["xy"], z)
                cz = obiekty.zbuduj(p["typ"], **p.get("par", {})).czesci
                out.append(Element(p["id"], "instalacja", p.get("opis", k["nazwa"]), swiat(cz, xyz, p.get("rot", 0)), tuple(k["ifc"]), p["pom"], p["typ"], meta=dict(**p, kat=k, branza=g), rot=p.get("rot", 0), xyz=xyz))
        return out

    def _oswietlenie(self):
        out = []
        for o in self.inst["oprawy"]:
            k = self.kat[o["typ"]]
            xyz = (*o["xy"], o["z"])
            cz = swiat(obiekty.zbuduj(o["typ"]).czesci, xyz, o["rot"])
            if o.get("zwis"):
                dl = k["wym"][0] / 2 - 120
                u = (math.cos(math.radians(o["rot"])), math.sin(math.radians(o["rot"])))
                for s in (0,) if "KLOSZ" in o["typ"] else (-1, 1):
                    x, y = o["xy"][0] + s * dl * u[0], o["xy"][1] + s * dl * u[1]
                    cz.append(rura([(x, y, o["z"] + (180 if "KLOSZ" in o["typ"] else 30 if "TUBA" in o["typ"] else 58)), (x, y, self.H)], 1.2, "CZARNY", n=6, nazwa="linka", plan=False))
                cz += swiat([walec(0, 0, self.H - 22, self.H, 55, "CZARNY", nazwa="rozeta", plan=False) if "KLOSZ" in o["typ"] else pudlo(-110, 110, -25, 25, self.H - 25, self.H, "CZARNY", r=2, nazwa="rozeta", plan=False)], (*o["xy"], 0), o["rot"])
            out.append(Element(o["id"], "oswietlenie", k["nazwa"], cz, tuple(k["ifc"]), o["pom"], o["typ"], meta=dict(**o, kat=k), rot=o["rot"], xyz=xyz))
        for l in self.inst["led"]:
            if not l.get("z") or l["id"] in ("J3", "S3", "Ku5", "Ku6"):
                continue
            cz = [pudlo(min(a[0], b[0]) - 8, max(a[0], b[0]) + 8, min(a[1], b[1]) - 8, max(a[1], b[1]) + 8, l["z"], l["z"] + 8, "LED", nazwa=f"LED {l['id']}", plan=False, widok=False) for a, b in l["linie"]]
            out.append(Element(l["id"], "oswietlenie", f"Profil LED {l['id']}", cz, ("IfcLightFixture", "USERDEFINED"), l["pom"], meta=l))
        return out

    @property
    def polwysep_wolny(self):
        """Wolna część blatu półwyspu [x0, y0, x1, y1]: od końca witryny (W1) albo od ściany (W2) do końca północnego."""
        x0, y0, x1, y1 = Polygon(self.zb["blaty"]["B-KC"]["poly"]).bounds
        if "KW" in self.zb["ciagi"]:
            w = self.zb["ciagi"]["KW"]
            y0 = w["pocz"][1] + w["moduly"][-1]["x"] + w["moduly"][-1]["szer"]
        return [x0, y0, x1, y1]

    # ------------------------------------------------------------ strefy
    def strefy(self, rodzaj="uzyt"):
        """[(id, wielokąt, z0, z1)] stref użytkowych lub serwisowych z metadanych biblioteki."""
        out = []
        for e in self.elementy:
            k = e.meta.get("kat")
            if isinstance(k, dict):
                out += [(e.id, *strefa(b, e.xyz, e.rot)) for b in k.get(rodzaj, [])]
        return out
